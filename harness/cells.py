"""D12 s1 (M1+M6): every population level cell, setup + one coordinator cycle.

Metric: cells_failing = level cells (enumerate.py d12-cells, kind "level") whose
  plant fails the D12 usable bar: the coordinator cycle raises, no plan is
  published and no named refusal is recorded, a platform's async_setup_entry
  raises, an added entity's state/attributes raise, or the plan invents a
  plant the config omitted (DHW power with no tank, wood trajectory with no
  wood furnace, lower-zone trajectory with two-zone mode off).
Count key: per cell, the first failing step as the production seams deliver it
  (coordinator._async_update_data, coord._optimization_result,
  <platform>.async_setup_entry, entity.native_value/extra_state_attributes).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/cells.py [--only SUBSTR] [--ledger PATH]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR cloud container, linux.
Perturbation: --perturb drop_indoor maps the reference plant without the
  indoor sensor (and similar: drop_dhw, drop_wood, drop_pv, drop_zone); the
  fail count of the affected cells moves; --perturb none is the null control.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
import asyncio
import argparse
import importlib
import subprocess
import tempfile
import traceback
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d12cells_"))

import logging
logging.disable(logging.CRITICAL)

from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402
from heatpump_optimizer.thermal_model import dhw_enabled_from_config, two_zone_from_config  # noqa: E402

#: entity key pattern -> predicate "feature configured"; an entity of an
#: unconfigured feature that reports available is a published value for a
#: plant the config omitted.
FEATURE_GATES = (
    ("dhw", lambda c: dhw_enabled_from_config(c) or bool(c.get(const.CONF_DHW_COMBI_TANK_ENABLED))),
    ("wood", lambda c: bool(c.get(const.CONF_WOOD_FURNACE_ENABLED))),
    ("pv_", lambda c: bool(c.get(const.CONF_PV_ENABLED))),
    ("lower_floor", two_zone_from_config),
)

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)

BASE = {
    "tibber_token": "x",
    "weather_entity": "weather.home",
    "target_temperature": 21.0,
    "min_temperature": 17.0,
    "max_temperature": 23.0,
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}
BASE_STATES = {"sensor.indoor": ("21.0", "°C"), "sensor.outdoor": ("-3.0", "°C")}


def _state_for(name: str):
    """A plausible (state, unit, domain) for an optional entity slot by its name."""
    n = name.upper()
    if "PV_FORECAST" in n:
        return None
    if any(k in n for k in ("SWITCH_ENTITY", "FLAG", "DEFROST", "FAULT", "ONLINE",
                            "BACKUP_HEATER", "CAPACITY_LIMITED", "BOOSTER",
                            "AVAILABILITY", "PRESENCE", "DISINFECTION", "PUMP_ENTITY")):
        dom = "switch" if "SWITCH" in n or "PUMP_ENTITY" in n else "binary_sensor"
        return ("off", None, dom)
    if "CALENDAR" in n:
        return ("off", None, "calendar")
    if "SCENARIO" in n or "MODE_ENTITY" in n or "DUTY_ENTITY" in n:
        return ("Heating", None, "select")
    if "HUMIDITY" in n:
        return ("45", "%", "sensor")
    if "HEAT_ENERGY" in n or n.endswith("ENERGY_ENTITY"):
        return ("1234.5", "kWh", "sensor")
    if "FLOW_METER" in n:
        return ("0.30", "kg/s", "sensor")
    if "COMPRESSOR_FREQ" in n:
        return ("45", "Hz", "sensor")
    if "COP" in n:
        return ("3.2", None, "sensor")
    if "PRICE" in n or "COST" in n or "GRID_FEE" in n:
        return ("1.2", "SEK/kWh", "sensor")
    if "RADIATION" in n:
        return ("120", "W/m²", "sensor")
    if "POWER" in n:
        return ("1.5", "kW", "sensor")
    if "HYSTERESIS" in n:
        return ("5", "°C", "number")
    if "DISPLACE" in n:
        return ("0", "°C", "number")
    if "SETPOINT" in n or "TARGET" in n or "WRITE" in n:
        dom = "number"
        return ("50" if "DHW" in n else "35", "°C", dom)
    if "WOOD_TANK_TOP" in n:
        return ("70", "°C", "sensor")
    if "WOOD_TANK_BOTTOM" in n:
        return ("40", "°C", "sensor")
    if "DHW" in n:
        return ("50", "°C", "sensor")
    if "SUPPLY" in n or "OUTLET" in n:
        return ("38", "°C", "sensor")
    if "RETURN" in n or "FLOOR" in n or "BUFFER" in n:
        return ("30", "°C", "sensor")
    if "EXTERNAL_HEAT" in n:
        return ("0", "kW", "sensor")
    return ("21.0", "°C", "sensor")


PAIRS = False


def _enumerate_levels():
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d12-cells"] + (["--pairs"] if PAIRS else []),
                         capture_output=True, text=True, check=True).stdout
    return [line.split("\t")[0] for line in out.splitlines() if line.strip()]


UNIT_AXES = {"power_unit": "POWER", "temperature_unit": "TEMP", "energy_unit": "ENERGY", "flow_unit": "FLOW"}


class NotDrivable(Exception):
    pass


def cell_config(cell: str):
    """(config, states, env) for one 'level A=v' or 'pair A=v & B=w' cell; None = not drivable."""
    kind, _, rest = cell.partition(" ")
    if kind not in ("level", "pair"):
        return None
    cfg = dict(BASE)
    states = dict(BASE_STATES)
    env = {"mode": const.MODE_AUTO}
    try:
        for part in rest.split(" & "):
            axis, _, val = part.partition("=")
            r = apply_level(axis, val, cfg, states, env)
            if r is None:
                return None
    except NotDrivable:
        return None
    return cfg, states, env


def apply_level(axis, val, cfg, states, env):
    """Mutate cfg/states/env for one level; None when the level is not drivable here."""
    mode = env["mode"]
    if axis.startswith("CONF_"):
        key = getattr(const, axis, None)
        if key is None:
            return None
        if axis in ("CONF_INDOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY"):
            if val == "absent":
                cfg.pop(key, None)
            return True
        if val == "present":
            if axis == "CONF_PV_FORECAST_ENTITIES":
                cfg[key] = ["sensor.pv_forecast"]
                cfg[const.CONF_PV_ENABLED] = True
                cfg["pv_peak_kw"] = 8.0
                t0 = NOW
                states["sensor.pv_forecast"] = ("0", None, {"detailedForecast": [
                    {"period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                     "pv_estimate": 2.0 if 12 <= i <= 36 else 0.0} for i in range(48)]})
                return True
            st, unit, dom = _state_for(axis)
            eid = f"{dom}.{key}"
            cfg[key] = eid
            states[eid] = (st, unit)
        return True
    if axis == "layout":
        cfg[const.CONF_TOPOLOGY_LAYOUT] = val
    elif axis == "pump_duty_mode":
        cfg[const.CONF_PUMP_DUTY_MODE] = val
    elif axis == "compressor_modulation":
        cfg[const.CONF_COMPRESSOR_MODULATION] = val
    elif axis == "heat_curve_target_kind":
        cfg[const.CONF_HEAT_CURVE_TARGET_KIND] = val
    elif axis == "mixing_valve_mode":
        cfg[const.CONF_MIXING_VALVE_MODE] = val
    elif axis == "valve_write_target":
        cfg[const.CONF_MIXING_VALVE_WRITE_TARGET_KIND] = val
    elif axis == "combi_tank":
        cfg[const.CONF_DHW_COMBI_TANK_ENABLED] = True
        cfg[const.CONF_DHW_COMBI_TANK_TYPE] = val
        cfg[const.CONF_DHW_TANK_VOLUME] = 200.0
    elif axis == "two_zone_mode":
        cfg[const.CONF_TWO_ZONE_MODE] = val
    elif axis == "space_setpoint_unit":
        cfg[const.CONF_SPACE_SETPOINT_UNIT] = val
    elif axis in ("wood_type", "wood_packing"):
        cfg[const.CONF_WOOD_FURNACE_ENABLED] = True
        cfg[const.CONF_WOOD_TYPE if axis == "wood_type" else const.CONF_WOOD_PACKING] = val
    elif axis == "price_source":
        cfg[const.CONF_PRICE_SOURCE] = val
        if val == const.PRICE_SOURCE_ENTITY:
            cfg[const.CONF_PRICE_ENTITY] = "sensor.price"
            states["sensor.price"] = ("1.2", "SEK/kWh")
    elif axis == "solar_source":
        cfg["solar_source"] = val
    elif axis == "grid_fee_mode":
        cfg[const.CONF_GRID_FEE_MODE] = val
        if val == "rules":
            cfg["grid_fee_rules"] = "Mon-Fri 06:00-22:00 = 0.25"
        elif val == "entity":
            cfg[const.CONF_GRID_FEE_ENTITY] = "sensor.grid_fee"
            states["sensor.grid_fee"] = ("0.25", "SEK/kWh")
    elif axis == "operation_mode":
        env["mode"] = val
    elif axis == "price_shape":
        env["price_shape"] = val
    elif axis == "climate":
        env["climate"] = val
    elif axis == "language":
        env["language"] = val
    elif axis == "structure":
        cfg[const.CONF_BUILDING_STRUCTURE] = val
    elif axis == "foundation":
        cfg[const.CONF_BUILDING_FOUNDATION] = val
    elif axis == "era":
        cfg[const.CONF_BUILDING_ERA] = val
    elif axis == "emitter":
        cfg[const.CONF_UPPER_EMITTER] = val
    elif axis == "tank_volume":
        cfg[const.CONF_DHW_TANK_VOLUME] = {"min": 50.0, "default": 200.0, "max": 1500.0}[val]
    elif axis == "house_size":
        lv = {"min": (20, 0.01), "default": (140, 0.15), "max": (1000, None)}[val]
        cfg[const.CONF_HEATED_AREA] = lv[0]
        if lv[1] is not None:
            cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = lv[1]
        else:
            import json
            pop = json.load(open("dev/audit/config/objective.json"))["population"]
            hs = [a for a in pop if a["axis"] == "house_size"][0]["levels"]["max"]
            cfg[const.CONF_HEATED_AREA] = hs["heated_area_m2"]
            cfg[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT] = hs["heat_loss_kw_per_c"]
    elif axis in UNIT_AXES:
        tag = UNIT_AXES[axis]
        if tag == "TEMP":
            cfg[const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = "sensor.hp_supply"
            conv = {"C": 38, "°C": 38, "degC": 38, "F": 100.4, "°F": 100.4, "degF": 100.4, "K": 311.15}
            states["sensor.hp_supply"] = (str(conv[val]), val)
            states["sensor.indoor"] = (str({38: 21.0, 100.4: 69.8, 311.15: 294.15}[conv[val]]), val)
            states["sensor.outdoor"] = (str({38: -3.0, 100.4: 26.6, 311.15: 270.15}[conv[val]]), val)
        elif tag == "POWER":
            cfg[const.CONF_POWER_ENTITY] = "sensor.hp_power"
            states["sensor.hp_power"] = (str({"W": 1500, "kW": 1.5, "MW": 0.0015, "mW": 1500000}[val]), val)
        elif tag == "ENERGY":
            cfg[const.CONF_ENERGY_ENTITY] = "sensor.hp_energy"
            states["sensor.hp_energy"] = (str({"Wh": 1234500, "kWh": 1234.5, "MWh": 1.2345}[val]), val)
        elif tag == "FLOW":
            cfg[const.CONF_FLOW_METER_ENTITY] = "sensor.flow"
            states["sensor.flow"] = ("1.0", val)
    else:
        # ha_version_*: the stub carries one HA version; not drivable here
        return None
    return True


async def _noop(*_a, **_k):
    return None


async def _inline(hass, optimizer, inputs):
    return optimize_in_process(optimizer, inputs)


def run_cell(cfg, states, env, entry_id):
    mode = env["mode"]
    """Return (first_failing_step or None, detail)."""
    hass = FakeHass()
    for eid, spec in states.items():
        attrs = {}
        if len(spec) == 3:
            st, unit, attrs = spec
        else:
            st, unit = spec
        if unit:
            attrs = {**attrs, "unit_of_measurement": unit}
        hass.states.set(eid, FakeState(st, attributes=attrs, last_updated=NOW - timedelta(minutes=1)))
    if "language" in env:
        hass.config.language = env["language"]
    entry = FakeEntry(data=cfg, entry_id=entry_id)
    try:
        coord = HeatPumpOptimizerCoordinator(hass, entry)
    except Exception as e:  # noqa: BLE001
        return "construct", f"{type(e).__name__}: {e}"
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (NOW + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"}
                     for h in range(50)]
    coord._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                               for h in range(48)]
    if "price_shape" in env or "climate" in env:
        import profiles
        start = NOW.replace(tzinfo=None) - timedelta(hours=2)
        if "price_shape" in env:
            pr = profiles.prices(env["price_shape"], start)
            coord._prices = [{"total": round(float(pr[i]), 4), "level": "NORMAL",
                              "starts_at": (NOW + timedelta(hours=-2 + i * profiles.DT)).isoformat()}
                             for i in range(profiles.N)]
        if "climate" in env:
            t, wind, rain, _sol = profiles.weather(env["climate"], NOW.replace(tzinfo=None))
            coord._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(),
                                        "temperature": float(t[4 * h]), "wind_speed": float(wind[4 * h]),
                                        "precipitation": float(rain[4 * h]), "humidity": 80.0}
                                       for h in range(24)]
            hass.states.set("sensor.outdoor", FakeState(str(round(float(t[0]), 1)),
                            attributes={"unit_of_measurement": "°C"}, last_updated=NOW - timedelta(minutes=1)))
    coord._fetch_tibber_prices = _noop
    coord._fetch_weather_forecast = _noop
    coord._fetch_solar_forecast = _noop
    try:
        if mode != const.MODE_AUTO:
            coord._mode = mode
        with mock.patch.object(cmod, "_await_optimize", _inline):
            data = asyncio.run(coord._async_update_data())
        coord.data = data
    except Exception as e:  # noqa: BLE001
        tb = traceback.extract_tb(e.__traceback__)[-1]
        return "cycle", f"{type(e).__name__}: {e} @ {os.path.basename(tb.filename)}:{tb.lineno}"
    res = coord._optimization_result
    reason = getattr(getattr(cmod, "solve_gate", None), "gate_for", None)
    gate_reason = None
    try:
        gate_reason = cmod.solve_gate.gate_for(coord).reason
    except Exception:  # noqa: BLE001
        pass
    if mode in (const.MODE_AUTO, const.MODE_ECONOMY):
        if res is None and not gate_reason:
            return "plan", "no plan and no named refusal"
    # invention checks
    if res is not None:
        if not dhw_enabled_from_config(cfg) and not cfg.get(const.CONF_DHW_COMBI_TANK_ENABLED) \
                and any((p or 0) > 1e-6 for p in (res.dhw_power_schedule or [])):
            return "invent", f"dhw power {max(res.dhw_power_schedule):.2f} kW with no tank"
        if not cfg.get(const.CONF_WOOD_FURNACE_ENABLED) and any(
                t is not None for t in (res.wood_temp_trajectory or [])):
            return "invent", "wood trajectory with no furnace"
        tz = getattr(coord._thermal_params, "two_zone_enabled", None)
        if tz is not None and bool(tz) != two_zone_from_config(cfg):
            return "invent", f"model two_zone_enabled={tz} but config says {two_zone_from_config(cfg)}"
    entry.runtime_data = coord
    for plat in const.PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        added = []

        def add(ents, *_a, **_k):
            for x in ents:
                x.hass = hass
            added.extend(ents)
        try:
            asyncio.run(mod.async_setup_entry(hass, entry, add))
        except Exception as e:  # noqa: BLE001
            tb = traceback.extract_tb(e.__traceback__)[-1]
            return f"setup:{plat}", f"{type(e).__name__}: {e} @ {os.path.basename(tb.filename)}:{tb.lineno}"
        for ent in added:
            key = str(getattr(ent, "_key", None) or getattr(ent, "_attr_unique_id", None) or type(ent).__name__)
            measured = any(cfg.get(slot) for slot in getattr(ent, "_input_slots", ()) or ())
            for pat, on in FEATURE_GATES:
                if pat in key.lower() and not on(cfg) and not measured:
                    try:
                        av = ent.available
                    except Exception:  # noqa: BLE001
                        av = False
                    if av:
                        return f"invent:{plat}", f"{key} available with its feature unconfigured"
            for attr in ("native_value", "is_on", "extra_state_attributes", "available",
                         "current_temperature", "hvac_mode", "hvac_action"):
                if not hasattr(type(ent), attr) and not hasattr(ent, attr):
                    continue
                try:
                    getattr(ent, attr)
                except Exception as e:  # noqa: BLE001
                    tb = traceback.extract_tb(e.__traceback__)[-1]
                    key = getattr(ent, "_key", None) or type(ent).__name__
                    return f"entity:{plat}", f"{key}.{attr} {type(e).__name__}: {e} @ {os.path.basename(tb.filename)}:{tb.lineno}"
    return None, ("plan" if res is not None else f"refusal={gate_reason}")


PERTURB = {
    "none": lambda c, s: None,
    "drop_indoor": lambda c, s: c.pop(const.CONF_INDOOR_TEMP_ENTITY, None),
    "drop_outdoor": lambda c, s: c.pop(const.CONF_OUTDOOR_TEMP_ENTITY, None),
    "drop_dhw": lambda c, s: (c.pop(const.CONF_DHW_TANK_VOLUME, None), c.pop(const.CONF_DHW_COMBI_TANK_ENABLED, None)),
    "drop_wood": lambda c, s: c.pop(const.CONF_WOOD_FURNACE_ENABLED, None),
    "drop_pv": lambda c, s: (c.pop(const.CONF_PV_ENABLED, None), c.pop(const.CONF_PV_FORECAST_ENTITIES, None)),
    "drop_zone": lambda c, s: c.__setitem__(const.CONF_TWO_ZONE_MODE, "off"),
}


def _mutate(name):
    """In-memory production mutations: the M6 sensitivity arms (the count must rise)."""
    import heatpump_optimizer as pkg
    mods = [m for n, m in list(sys.modules.items()) if n.startswith("heatpump_optimizer") and m]
    if name == "none":
        return
    if name == "phantom_dhw":      # every reader of the DHW switch sees a tank
        for m in mods:
            if hasattr(m, "dhw_enabled_from_config"):
                setattr(m, "dhw_enabled_from_config", lambda c: True)
    elif name == "phantom_zone":   # every reader of the zone answer sees two zones
        for m in mods:
            if hasattr(m, "two_zone_from_config"):
                setattr(m, "two_zone_from_config", lambda c: True)
    elif name == "cycle_raise_no_indoor":  # the cycle raises when the indoor slot is empty
        real = HeatPumpOptimizerCoordinator._build_data_dict

        def bdd(self, *a, **k):
            if not self.config_entry.data.get(const.CONF_INDOOR_TEMP_ENTITY):
                raise RuntimeError("mutant: no indoor")
            return real(self, *a, **k)
        HeatPumpOptimizerCoordinator._build_data_dict = bdd
    else:
        raise SystemExit(f"unknown mutation {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--ledger")
    ap.add_argument("--perturb", default="none", choices=sorted(PERTURB))
    ap.add_argument("--mutate", default="none",
                    choices=("none", "phantom_dhw", "phantom_zone", "cycle_raise_no_indoor"))
    ap.add_argument("--pairs", action="store_true", help="the pair universe (levels are skipped)")
    ap.add_argument("--shard", default="0/1", help="i/n: run every n-th drivable cell from i")
    ap.add_argument("--skip-reducible", action="store_true",
                    help="pairs: skip a pair with an '=absent' side other than indoor/outdoor; it is the other level's cell")
    a = ap.parse_args()
    global PAIRS
    PAIRS = a.pairs
    si, sn = (int(x) for x in a.shard.split("/"))
    _mutate(a.mutate)
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(NOW)
    t0p, t0t = time.process_time(), time.thread_time()
    levels = _enumerate_levels()
    rows, fails, run, notdrivable = [], [], 0, []
    for i, cell in enumerate(levels):
        if a.only and a.only not in cell:
            continue
        if a.pairs and not cell.startswith("pair"):
            continue
        if a.pairs and a.skip_reducible:
            parts = cell[5:].split(" & ")
            if any(p.endswith("=absent") and not p.startswith(("CONF_INDOOR", "CONF_OUTDOOR")) for p in parts):
                continue
        if i % sn != si:
            continue
        spec = cell_config(cell)
        if spec is None:
            notdrivable.append(cell)
            continue
        cfg, states, env = spec
        PERTURB[a.perturb](cfg, states)
        step, detail = run_cell(cfg, states, env, f"d12c{i}")
        run += 1
        rows.append((cell, step or "ok", detail))
        if step:
            fails.append((cell, step, detail))
        print(f"CELL {cell}\t{step or 'ok'}\t{detail}", flush=True)
    if a.ledger:
        with open(a.ledger, "w") as fh:
            for cell, step, detail in rows:
                fh.write(f"{cell}\tsimulation\tdev/audit/rounds/round12/D12/cells.py::{step}\n")
    for c in notdrivable:
        print(f"NOTDRIVABLE {c}")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT universe_levels={len(levels)} cells")
    print(f"RESULT cells_run={run} cells")
    print(f"RESULT cells_not_drivable={len(notdrivable)} cells")
    print(f"RESULT cells_failing={len(fails)} cells")
    print(f"RESULT thread_factor={pc / tc if tc else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
    except Exception:  # noqa: BLE001
        sw = "0"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
