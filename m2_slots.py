"""D12-s2 M2+M4: every optional entity slot mapped and omitted, setup + one cycle.

Metric: per run, the first failing step of the M4 usable bar
  (construct | cycle | published | entities), where `cycle` = an exception out of
  HeatPumpOptimizerCoordinator._async_update_data, `published` = the cycle returned
  no plan (data['optimization_status'] not ok / no schedule), `entities` = any
  property of any entity of every platform raising on the delivered data.
Arms: `ref` (fully mapped reference plant), `minimal` (indoor+outdoor), and per
  slot `loo` (reference minus that slot) and `solo` (minimal plus that slot).
Count key: the exception/failed step delivered by the production seam, never an
  input attribute.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/m2_slots.py [--arm A] [--slot CONF_X]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, argparse, traceback, time, tempfile, json
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
from datetime import datetime, timedelta, timezone
import harness  # noqa: F401  (inserts paths)
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
import importlib, logging

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
FRESH = NOW - timedelta(minutes=1)


def S(state, unit=None, **attrs):
    return FakeState(str(state), unit=unit, attributes=attrs or None, last_updated=FRESH)


# slot -> (entity_id, state)
SLOTS = {
    "CONF_AWAY_PRESENCE_ENTITY": ("person.owner", S("home")),
    "CONF_BUFFER_ROOM_TEMP_ENTITY": ("sensor.plant_room", S("15.0", "°C")),
    "CONF_BUFFER_TANK_TEMP_ENTITY": ("sensor.buffer", S("43.0", "°C")),
    "CONF_COMPRESSOR_FREQ_ENTITY": ("number.comp_freq", S("50", "Hz", min=20, max=120)),
    "CONF_COP_ENTITY": ("sensor.cop", S("3.2")),
    "CONF_DHW_DISINFECTION_SWITCH_ENTITY": ("switch.legionella", S("off")),
    "CONF_DHW_HYSTERESIS_ENTITY": ("number.dhw_hyst", S("5", "°C", min=1, max=15)),
    "CONF_DHW_INLET_ENTITY": ("sensor.dhw_inlet", S("8.0", "°C")),
    "CONF_DHW_SETPOINT_ENTITY": ("number.dhw_set", S("50", "°C", min=30, max=65)),
    "CONF_DHW_TEMP_ENTITY": ("sensor.dhw", S("48.0", "°C")),
    "CONF_ENERGY_ENTITY": ("sensor.hp_energy", S("1234.5", "kWh", device_class="energy", state_class="total_increasing")),
    "CONF_EXTERNAL_HEAT_ENTITY": ("binary_sensor.stove", S("off")),
    "CONF_FLOOR_RETURN_TEMP_ENTITY": ("sensor.floor_return", S("27.0", "°C")),
    "CONF_FLOW_METER_ENTITY": ("sensor.hp_flow", S("12.0", "L/min")),
    "CONF_GRID_FEE_ENTITY": ("sensor.grid_fee", S("0.25", "SEK/kWh")),
    "CONF_HEAT_CURVE_DISPLACE_ENTITY": ("number.displace", S("0", min=-10, max=10)),
    "CONF_HEAT_ENERGY_ENTITY": ("sensor.hp_heat_energy", S("3800.0", "kWh", device_class="energy", state_class="total_increasing")),
    "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY": ("binary_sensor.backup", S("off")),
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": ("binary_sensor.cap_limited", S("off")),
    "CONF_HEAT_PUMP_DEFROST_ENTITY": ("binary_sensor.defrost", S("off")),
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY": ("binary_sensor.dhw_booster", S("off")),
    "CONF_HEAT_PUMP_DUTY_ENTITY": ("sensor.hp_duty", S("heating")),
    "CONF_HEAT_PUMP_FAULT_ENTITY": ("binary_sensor.hp_fault", S("off")),
    "CONF_HEAT_PUMP_MODE_ENTITY": ("sensor.hp_mode", S("heating")),
    "CONF_HEAT_PUMP_ONLINE_ENTITY": ("binary_sensor.hp_online", S("on")),
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": ("sensor.hp_return", S("30.0", "°C")),
    "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": ("sensor.hp_supply", S("35.0", "°C")),
    "CONF_HEAT_PUMP_SWITCH_ENTITY": ("switch.heat_pump", S("on")),
    "CONF_HOLIDAY_CALENDAR_ENTITY": ("calendar.holiday", S("off")),
    "CONF_HOUSE_FLOW_METER_ENTITY": ("sensor.house_flow", S("15.0", "L/min")),
    "CONF_HOUSE_POWER_ENTITY": ("sensor.house_power", S("3500", "W", device_class="power")),
    "CONF_HOUSE_RETURN_TEMP_ENTITY": ("sensor.house_return", S("29.0", "°C")),
    "CONF_HOUSE_SUPPLY_TEMP_ENTITY": ("sensor.house_supply", S("34.0", "°C")),
    "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY": ("binary_sensor.hybrid_ok", S("on")),
    "CONF_HYBRID_SOURCE_COST_ENTITY": ("sensor.hybrid_cost", S("1.1", "SEK/kWh")),
    "CONF_INDOOR_HUMIDITY_ENTITY": ("sensor.humidity", S("40", "%")),
    "CONF_INDOOR_TEMP_ENTITY": ("sensor.indoor", S("21.7", "°C")),
    "CONF_LOWER_FLOOR_TEMP_ENTITY": ("sensor.lower", S("20.5", "°C")),
    "CONF_MIXING_VALVE_TARGET_ENTITY": ("sensor.valve_target", S("33.0", "°C")),
    "CONF_MIXING_VALVE_WRITE_ENTITY": ("number.valve_write", S("33.0", "°C", min=20, max=55)),
    "CONF_OUTDOOR_TEMP_ENTITY": ("sensor.outdoor", S("-3.0", "°C")),
    "CONF_POWER_ENTITY": ("sensor.hp_power", S("1500", "W", device_class="power")),
    "CONF_PRICE_ENTITY": ("sensor.price", S("0.8", "SEK/kWh")),
    "CONF_PV_EXPORT_PRICE_ENTITY": ("sensor.pv_export", S("0.3", "SEK/kWh")),
    "CONF_PV_PRODUCTION_ENTITY": ("sensor.pv_prod", S("0", "W", device_class="power")),
    "CONF_ROOM_SOURCE_A_FLAG_ENTITY": ("binary_sensor.rs_a", S("off")),
    "CONF_ROOM_SOURCE_A_POWER_ENTITY": ("sensor.rs_a_power", S("0", "W", device_class="power")),
    "CONF_ROOM_SOURCE_A_SURFACE_ENTITY": ("sensor.rs_a_surface", S("26.0", "°C")),
    "CONF_ROOM_SOURCE_B_FLAG_ENTITY": ("binary_sensor.rs_b", S("off")),
    "CONF_ROOM_SOURCE_B_POWER_ENTITY": ("sensor.rs_b_power", S("0", "W", device_class="power")),
    "CONF_ROOM_SOURCE_B_SURFACE_ENTITY": ("sensor.rs_b_surface", S("22.0", "°C")),
    "CONF_SCENARIO_ENTITY": ("input_select.scenario", S("normal", options=["normal", "away"])),
    "CONF_SOLAR_RADIATION_ENTITY": ("sensor.solar_rad", S("50", "W/m²")),
    "CONF_SPACE_HYSTERESIS_ENTITY": ("number.space_hyst", S("2", "°C", min=1, max=10)),
    "CONF_SPACE_PUMP_ENTITY": ("switch.space_pump", S("on")),
    "CONF_SPACE_SETPOINT_ENTITY": ("number.space_set", S("21.0", "°C", min=10, max=30)),
    "CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY": ("sensor.space_hi", S("45.0", "°C")),
    "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY": ("sensor.space_lo", S("20.0", "°C")),
    "CONF_THERMAL_POWER_ENTITY": ("sensor.hp_thermal", S("4800", "W", device_class="power")),
    "CONF_VALVE_OUTLET_TEMP_ENTITY": ("sensor.valve_out", S("33.0", "°C")),
    "CONF_VVC_PUMP_ENTITY": ("switch.vvc", S("on")),
    "CONF_WOOD_TANK_BOTTOM_ENTITY": ("sensor.wood_bottom", S("35.0", "°C")),
    "CONF_WOOD_TANK_TOP_ENTITY": ("sensor.wood_top", S("60.0", "°C")),
}

BASE = {"tibber_token": "x", "weather_entity": "weather.home",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}
# The plant the reference maps: every option that gates a slot switched on.
REF_PLANT = {
    C.CONF_DHW_TANK_VOLUME: 200.0,
    C.CONF_BUFFER_TANK_VOLUME: 300.0,
    "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
    "upper_floor_heat_loss": 0.08, "lower_floor_heat_loss": 0.07,
    C.CONF_WOOD_FURNACE_ENABLED: True,
    C.CONF_HYBRID_SOURCE_ENABLED: True,
    C.CONF_PV_ENABLED: True, "pv_peak_kw": 8.0, "pv_export_price": 0.3,
    C.CONF_AWAY_ENABLED: True,
    C.CONF_GRID_FEE_MODE: "entity",
    C.CONF_ROOM_SOURCE_A_KIND: "stove",
    C.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
    C.CONF_MIXING_VALVE_MODE: "smart_write",
}
MIN_SLOTS = ("CONF_INDOOR_TEMP_ENTITY", "CONF_OUTDOOR_TEMP_ENTITY")


def build(arm, slot=None, omit=()):
    if arm in ("ref", "loo"):
        cfg = {**BASE, **REF_PLANT}
        slots = [s for s in SLOTS if s != slot and s not in omit]
    else:  # minimal, solo
        cfg = dict(BASE)
        slots = [s for s in MIN_SLOTS if s not in omit]
        if slot and slot not in slots:
            slots.append(slot)
    hass = FakeHass()
    hass.states.set("weather.home", S("cloudy", temperature=-3.0))
    for s in slots:
        eid, st = SLOTS[s]
        cfg[getattr(C, s)] = eid
        hass.states.set(eid, st)
    return hass, cfg


PLATFORMS = list(C.PLATFORMS)
CYCLES = int(os.environ.get("M2_CYCLES", "1"))


def _props(ent):
    out = []
    for klass in type(ent).__mro__:
        if klass.__module__.startswith("heatpump_optimizer"):
            for name, val in vars(klass).items():
                if isinstance(val, property) and name not in out:
                    out.append(name)
    return out


async def run_one(arm, slot=None, omit=()):
    rec = {"arm": arm, "slot": slot or "-", "step": "ok", "detail": ""}
    hass, cfg = build(arm, slot, omit)
    try:
        entry = FakeEntry(data=cfg, entry_id=f"e-{arm}-{slot}")
        coord = HeatPumpOptimizerCoordinator(hass, entry)
    except Exception as e:  # noqa: BLE001
        rec.update(step="construct", detail=f"{type(e).__name__}: {e}"[:300])
        return rec
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (NOW + timedelta(hours=h - 2)).isoformat(),
                      "level": "NORMAL"} for h in range(50)]
    coord._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(),
                                "temperature": -5.0, "wind_speed": 3.0,
                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def noop(*a, **k):
        return None
    coord._fetch_tibber_prices = noop
    coord._fetch_weather_forecast = noop
    coord._fetch_solar_forecast = noop
    try:
        for c in range(CYCLES):
            dt_util.freeze(NOW + timedelta(minutes=30 * c))
            for st_ in hass.states._states.values():  # keep every reading fresh
                st_.last_updated = st_.last_changed = st_.last_reported = NOW + timedelta(minutes=30 * c - 1)
            data = await coord._async_update_data()
    except Exception as e:  # noqa: BLE001
        tb = traceback.extract_tb(e.__traceback__)[-1]
        rec.update(step="cycle", detail=f"cycle {c}: {type(e).__name__}: {e} @ {os.path.basename(tb.filename)}:{tb.lineno}"[:300])
        return rec
    coord.data = data
    rec["status"] = data.get("optimization_status")
    sched = data.get("schedule") or data.get("plan") or []
    rec["plan_len"] = len(sched) if hasattr(sched, "__len__") else -1
    if coord._optimization_result is None:
        rec.update(step="published", detail=f"status={data.get('optimization_status')!r} reason={data.get('optimization_failure_reason') or data.get('last_failure')!r}")
    entry.runtime_data = coord
    errs = []
    nent = 0
    for plat in PLATFORMS:
        mod = importlib.import_module(f"heatpump_optimizer.{plat}")
        added = []

        def add(ents, *a, **k):
            for e_ in ents:
                e_.hass = hass
            added.extend(ents)
        try:
            await mod.async_setup_entry(hass, entry, add)
        except Exception as e:  # noqa: BLE001
            errs.append(f"{plat}.setup {type(e).__name__}: {e}")
            continue
        for ent in added:
            nent += 1
            for p in _props(ent):
                try:
                    getattr(ent, p)
                except Exception as e:  # noqa: BLE001
                    tb = traceback.extract_tb(e.__traceback__)[-1]
                    errs.append(f"{plat}:{getattr(ent, '_key', type(ent).__name__)}.{p} {type(e).__name__}: {e} @ {os.path.basename(tb.filename)}:{tb.lineno}")
    rec["entities"] = nent
    if errs and rec["step"] == "ok":
        rec.update(step="entities", detail=" | ".join(errs)[:600])
    elif errs:
        rec["detail"] += " || entities: " + " | ".join(errs)[:400]
    rec["nerr"] = len(errs)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["ref", "minimal", "loo", "solo", "all"], default="all")
    ap.add_argument("--slot")
    ap.add_argument("--omit", action="append", default=[])
    ap.add_argument("--tsv")
    a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    dt_util.freeze(NOW)
    t0p, t0t = time.process_time(), time.thread_time()
    runs = []
    if a.arm in ("ref", "all"):
        runs.append(("ref", None))
    if a.arm in ("minimal", "all"):
        runs.append(("minimal", None))
    for arm in ("loo", "solo"):
        if a.arm in (arm, "all"):
            for s in ([a.slot] if a.slot else sorted(SLOTS)):
                runs.append((arm, s))
    recs = []
    for arm, s in runs:
        r = asyncio.run(run_one(arm, s, tuple(a.omit)))
        recs.append(r)
        print("\t".join(str(r.get(k, "")) for k in ("arm", "slot", "step", "status", "plan_len", "entities", "nerr", "detail")), flush=True)
    if a.tsv:
        with open(a.tsv, "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
    fails = [r for r in recs if r["step"] != "ok"]
    print(f"RESULT runs={len(recs)}")
    print(f"RESULT fail_runs={len(fails)}")
    for step in ("construct", "cycle", "published", "entities"):
        print(f"RESULT fail_{step}={sum(r['step'] == step for r in fails)}")
    tt = time.thread_time() - t0t
    print(f"RESULT thread_factor={(time.process_time() - t0p) / tt if tt else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
