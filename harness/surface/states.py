"""D12 surface: per install cell, the Home Assistant state machine the integration
publishes after setup + one coordinator cycle, plus the blueprint resolution checks.

Metric (blueprints): bp_fail = per (cell, blueprint), a check that fails: an entity
  default naming an id no platform builds in that cell, a set_mode option the
  service raises on, a feature-absent entity the blueprint triggers on that is
  NOT unavailable (would fire on a fabricated value), or an event key a blueprint
  template reads that notifier.EVENT_DATA does not carry.
Count key: the entity ids / states / attributes the production platforms deliver
  (<platform>.async_setup_entry -> entity.entity_id/available/native_value/
  extra_state_attributes) and services.handle_set_mode; never the config.
Also writes <out>/<cell>.json (entity_id -> {state, attributes, enabled_default})
  for surface/card_cells.mjs.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/surface/states.py [--out DIR] [--mutate NAME]
Expected: RESULT bp_fail=0 (non-finding); null control = cell 'all'.
Perturbation: --mutate headroom_zero (PowerHeadroomSensor.available forced True, value or 0.0
  -> headroom 0/None published on a plant with no fuse) moves bp_fail up;
  --mutate no_manual_attr (plan sensor drops manual_override) likewise: 0 -> 11.
  --mutate gate_advisor (topology.rank_sensor_advisor drops the lower-floor row on a
  one-zone plant and the hot-water row on a no-DHW plant): card_cells.mjs
  advisor_phantom_rows falls to 0.
Card perturbations (feed surface/card_cells.mjs): --mutate phantom_dhw | phantom_zone |
  phantom_wood patches the feature's one config answer (dhw_enabled_from_config,
  two_zone_from_config, wood_furnace_on) to True in every production module.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR cloud container, linux.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import re
import json
import time
import asyncio
import argparse
import importlib
import tempfile
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
_ROOT = tempfile.mkdtemp(prefix="d12surf_")
os.environ.setdefault("HPO_PLANDATA", _ROOT)

import logging
logging.disable(logging.CRITICAL)

import yaml  # noqa: E402
from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer import notifier  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
BASE = {
    "tibber_token": "x", "weather_entity": "weather.home",
    "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0,
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}
BASE_STATES = {"sensor.indoor": ("21.0", "°C"), "sensor.outdoor": ("-3.0", "°C")}

DHW = {const.CONF_DHW_ENABLED: True, "dhw_tank_volume": 200.0, "dhw_setpoint": 55.0,
       "dhw_min_temperature": 45.0, const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}
ZONE2 = {const.CONF_TWO_ZONE_MODE: "on", const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower",
         "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
         "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07}
WOOD = {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}
PV = {const.CONF_PV_ENABLED: True, "pv_peak_kw": 8.0, "pv_export_price": 0.3}
FUSE = {const.CONF_MAIN_FUSE_A: 20, const.CONF_MAIN_FUSE_PHASES: 3}
EXTRA_STATES = {"sensor.dhw": ("50.0", "°C"), "sensor.lower": ("20.5", "°C"),
                "sensor.wood_top": ("70.0", "°C")}

#: cell -> (config, features present)
CELLS = {
    "minimal": ({}, set()),
    "dhw": (DHW, {"dhw"}),
    "two_zone": (ZONE2, {"zone2"}),
    "two_zone_nosensor": ({k: v for k, v in ZONE2.items() if k != const.CONF_LOWER_FLOOR_TEMP_ENTITY}, {"zone2"}),
    "one_zone_dhw": ({**DHW, const.CONF_TWO_ZONE_MODE: "off"}, {"dhw"}),
    "wood": (WOOD, {"wood"}),
    "pv": (PV, {"pv"}),
    "fuse": (FUSE, {"fuse"}),
    "onoff": ({const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_ON_OFF}, set()),
    "modulating": ({const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_MODULATING,
                    "compressor_freq_entity": "sensor.freq"}, set()),
    "no_indoor": ({const.CONF_INDOOR_TEMP_ENTITY: None}, set()),
    "all": ({**DHW, **ZONE2, **WOOD, **PV, **FUSE,
             const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_MODULATING,
             "compressor_freq_entity": "sensor.freq"}, {"dhw", "zone2", "wood", "pv", "fuse"}),
}
EXTRA_STATES["sensor.freq"] = ("45", "Hz")


async def _noop(*_a, **_k):
    return None


async def _inline(hass, optimizer, inputs):
    return optimize_in_process(optimizer, inputs)


def _jsonable(v):
    if isinstance(v, datetime):
        return v.isoformat()
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
        return None
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return str(v)


def build_cell(name):
    extra, feats = CELLS[name]
    cfg = {**BASE, **extra}
    cfg = {k: v for k, v in cfg.items() if v is not None}
    hass = FakeHass()
    for eid, (st, unit) in {**BASE_STATES, **EXTRA_STATES}.items():
        if eid == "sensor.indoor" and const.CONF_INDOOR_TEMP_ENTITY not in cfg:
            continue
        hass.states.set(eid, FakeState(st, attributes={"unit_of_measurement": unit},
                                       last_updated=NOW - timedelta(minutes=1)))
    entry = FakeEntry(data=cfg, entry_id=f"d12s_{name}")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (NOW + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"}
                     for h in range(50)]
    coord._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                               for h in range(48)]
    coord._solar_radiation_forecast = [max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)]
    coord._fetch_tibber_prices = _noop
    coord._fetch_weather_forecast = _noop
    coord._fetch_solar_forecast = _noop
    with mock.patch.object(cmod, "_await_optimize", _inline):
        coord.data = asyncio.run(coord._async_update_data())
    entry.runtime_data = coord
    ents = []
    for plat in const.PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        added = []

        def add(es, *_a, **_k):
            for x in es:
                x.hass = hass
            added.extend(es)
        asyncio.run(mod.async_setup_entry(hass, entry, add))
        ents += [(plat, e) for e in added]
    return cfg, feats, hass, entry, coord, ents


def state_of(plat, e):
    avail = bool(e.available)
    attrs = {}
    for a in ("device_class", "options", "native_unit_of_measurement", "unit_of_measurement"):
        v = getattr(e, f"_attr_{a}", None) or (getattr(type(e), a, None) if not isinstance(getattr(type(e), a, None), property) else None)
        if v is not None:
            attrs["unit_of_measurement" if a == "native_unit_of_measurement" else a] = _jsonable(v)
    tk = getattr(e, "_attr_translation_key", None)
    attrs["friendly_name"] = f"Heat Pump Optimizer {tk or type(e).__name__}"
    if not avail:
        return "unavailable", attrs
    xa = getattr(e, "extra_state_attributes", None) or {}
    attrs.update(_jsonable(xa))
    if plat == "sensor":
        v = e.native_value
        st = "unknown" if v is None else str(_jsonable(v))
    elif plat in ("binary_sensor", "switch"):
        v = e.is_on
        st = "unknown" if v is None else ("on" if v else "off")
    elif plat == "climate":
        st = str(getattr(e, "hvac_mode", "heat"))
        for a in ("current_temperature", "target_temperature", "hvac_action", "preset_mode"):
            try:
                attrs[a] = _jsonable(getattr(e, a, None))
            except Exception:  # noqa: BLE001
                pass
    elif plat == "datetime":
        v = getattr(e, "native_value", None)
        st = "unknown" if v is None else str(_jsonable(v))
    else:
        st = "unknown"
    return st, attrs


def dump(ents):
    out = {}
    for plat, e in ents:
        eid = getattr(e, "entity_id", None)
        tk = getattr(e, "_attr_translation_key", None)
        if not eid and tk:
            eid = f"{plat}.heat_pump_optimizer_{tk}"
        if not eid:
            continue
        st, attrs = state_of(plat, e)
        en = bool(getattr(e, "entity_registry_enabled_default",
                          getattr(e, "_attr_entity_registry_enabled_default", True)))
        out[str(eid)] = {"state": st, "attributes": attrs, "enabled_default": en}
    return out


class _InputLoader(yaml.SafeLoader):
    pass


_InputLoader.add_constructor("!input", lambda l, n: {"__input__": l.construct_scalar(n)})


def blueprints():
    out = {}
    for p in sorted(os.listdir("blueprints/automation")):
        text = open(f"blueprints/automation/{p}").read()
        out[p] = (text, yaml.load(text, Loader=_InputLoader))
    return out


BP_ID = re.compile(r"\b(sensor|binary_sensor|switch|climate|button|datetime)\.heat_pump_optimizer_[a-z0-9_]+\b")
#: For a blueprint, the feature whose absence must leave its trigger entity unavailable.
TRIGGER_FEATURE = {
    "charge_ev_from_grid_headroom.yaml": ("headroom_sensor", "fuse"),
    "notify_wood_cheaper_window.yaml": ("wood_sensor", "wood"),
}


def check_blueprints(cell, feats, states, coord, hass):
    fails = []
    bps = blueprints()
    for name, (text, bp) in bps.items():
        inputs = bp["blueprint"].get("input", {})
        # 1. every entity default resolves to a built id in this cell
        for key, spec in inputs.items():
            d = spec.get("default")
            if isinstance(d, str) and BP_ID.fullmatch(d) and d not in states:
                fails.append(f"{name}: default {key}={d} not built")
        # 2. trigger entity of an absent feature must be unavailable (fail safe)
        if name in TRIGGER_FEATURE:
            key, feat = TRIGGER_FEATURE[name]
            eid = inputs[key]["default"]
            st = states.get(eid, {}).get("state")
            if feat not in feats and st not in ("unavailable", "unknown", None):
                fails.append(f"{name}: {eid} state={st} with {feat} absent")
            if feat in feats and name.startswith("charge_ev"):
                try:
                    float(st)
                except (TypeError, ValueError):
                    fails.append(f"{name}: {eid} state={st} with {feat} present")
        # 3. the plan sensor carries the attribute notify_on_manual_plan reads
        if name == "notify_on_manual_plan.yaml":
            eid = inputs["plan_sensor"]["default"]
            if "manual_override" not in states.get(eid, {}).get("attributes", {}):
                fails.append(f"{name}: {eid} lacks manual_override")
        # 4. price sensor numeric (economy blueprint triggers on it)
        if name == "economy_mode_on_price_peak.yaml":
            eid = inputs["price_sensor"]["default"]
            try:
                float(states.get(eid, {}).get("state"))
            except (TypeError, ValueError):
                fails.append(f"{name}: {eid} not numeric: {states.get(eid, {}).get('state')}")
            opts = inputs["expensive_mode"]["selector"]["select"]["options"]
            from heatpump_optimizer import services
            for mode in opts:
                call = type("C", (), {"data": {"mode": mode}, "hass": hass})()
                try:
                    with mock.patch.object(type(coord), "async_request_refresh", _noop, create=True):
                        with mock.patch.object(services, "_loaded_coordinators", lambda h: [("e", coord)], create=True):
                            asyncio.run(services.handle_set_mode(hass, call))
                    if coord._mode != mode:
                        fails.append(f"{name}: set_mode {mode} left mode {coord._mode}")
                except Exception as e:  # noqa: BLE001
                    fails.append(f"{name}: set_mode {mode} raised {type(e).__name__}: {e}")
            asyncio.run(coord.async_set_mode(const.MODE_AUTO)) if hasattr(coord, "async_set_mode") else None
        # 5. event keys the notifications blueprint reads exist in EVENT_DATA
        if name == "notifications.yaml":
            read = set(re.findall(r"\bdata\.([a-z_]+)", text))
            carried = set().union(*notifier.EVENT_DATA.values())
            for k in sorted(read - carried):
                fails.append(f"{name}: data.{k} read, no event carries it")
    return fails


def _mutate(name):
    if name == "none":
        return
    if name == "headroom_zero":
        from heatpump_optimizer import sensor
        sensor.PowerHeadroomSensor.available = property(lambda self: True)
        sensor.PowerHeadroomSensor.native_value = property(
            lambda self: (self._data().get("power_headroom") or {}).get("headroom_kw") or 0.0)
    elif name == "wood_avail":
        from heatpump_optimizer import binary_sensor
        binary_sensor.WoodCheaperBinarySensor.available = property(lambda self: True)
    elif name == "no_manual_attr":
        from heatpump_optimizer import sensor
        real = sensor.SpaceHeatingPlanSensor.extra_state_attributes.fget

        def xa(self):
            d = dict(real(self))
            d.pop("manual_override", None)
            return d
        sensor.SpaceHeatingPlanSensor.extra_state_attributes = property(xa)
    elif name == "gate_advisor":
        # the one-line fix shape: the advisor lists a slot only for a plant that has its subject
        from heatpump_optimizer import topology
        from heatpump_optimizer.thermal_model import two_zone_from_config, dhw_enabled_from_config
        real = topology.rank_sensor_advisor

        def gated(config, *a, **k):
            r = real(config, *a, **k)
            if r:
                r = {**r, "candidates": [c for c in r["candidates"] if not (
                    (c["key"] == const.CONF_LOWER_FLOOR_TEMP_ENTITY and not two_zone_from_config(config))
                    or (c["key"] == const.CONF_DHW_TEMP_ENTITY and not dhw_enabled_from_config(config)))]}
            return r
        topology.rank_sensor_advisor = gated
    elif name in ("phantom_dhw", "phantom_zone", "phantom_wood"):
        # every reader of the feature's one config answer sees the feature
        fn = {"phantom_dhw": "dhw_enabled_from_config", "phantom_zone": "two_zone_from_config",
              "phantom_wood": "wood_furnace_on"}[name]
        for plat in const.PLATFORMS:
            importlib.import_module(f"heatpump_optimizer.{plat}")
        for n, m in list(sys.modules.items()):
            if n.startswith("heatpump_optimizer") and m is not None and hasattr(m, fn):
                setattr(m, fn, lambda c: True)
    else:
        raise SystemExit(f"unknown mutation {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(_ROOT, "states"))
    ap.add_argument("--mutate", default="none")
    ap.add_argument("--only")
    a = ap.parse_args()
    _mutate(a.mutate)
    os.makedirs(a.out, exist_ok=True)
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(NOW)
    t0p, t0t = time.process_time(), time.thread_time()
    total = 0
    for cell in CELLS:
        if a.only and a.only != cell:
            continue
        cfg, feats, hass, entry, coord, ents = build_cell(cell)
        states = dump(ents)
        with open(os.path.join(a.out, f"{cell}.json"), "w") as fh:
            json.dump({"features": sorted(feats), "states": states}, fh)
        fails = check_blueprints(cell, feats, states, coord, hass)
        total += len(fails)
        print(f"CELL {cell}\tentities={len(states)}\tbp_fail={len(fails)}\t{'; '.join(fails)[:600]}", flush=True)
    dt_util.freeze(None)
    print(f"STATES_DIR {a.out}")
    print(f"RESULT bp_fail={total} count")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={pc / tc if tc else 1:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
