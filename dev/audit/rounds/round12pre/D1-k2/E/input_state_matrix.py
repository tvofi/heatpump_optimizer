"""D1-k2 E: each slot-E input's consumer value under the staleness states of D1 step 3.

Metric: per input (config key) and per state -- fresh, unavailable, unknown,
missing, future (last_reported 2 h ahead), stale_onchange (stamped 25 h ago,
never re-reported), stale_polling (re-reported, last 25 h ago), returning (fresh
again after missing) -- the value the production consumer delivers, printed as
`RESULT <key>__<state>=<value>`; `RESULT accepted_bad_<key>=<n>` counts the
non-fresh states (unavailable, unknown, missing, future, stale_polling) whose
value is not None/refused. Key: the consumer's returned value, not the state.
stale_onchange is printed for reference (an on-change source may legitimately
hold a value; the age tables decide).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/input_state_matrix.py
Expected at baseline: accepted_bad_* = 0 for every key except
CONF_PV_EXPORT_PRICE_ENTITY (=2: future and stale_polling accepted; it is read
with no age gate) and the settings slots read by design without an age gate
(CONF_SPACE_HYSTERESIS_ENTITY, CONF_SPACE_SETPOINT_ENTITY,
CONF_SPACE_SETPOINT_LOW/HIGH_LIMIT_ENTITY, CONF_ROOM_SOURCE_*_FLAG_ENTITY,
CONF_SPACE_PUMP_ENTITY: =2, future and stale_polling), and
CONF_THERMAL_POWER_ENTITY (=1, future: an on-change source with the unbounded
on-change limit carries no age gate, hence no future-stamp gate, by design).
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared sandbox, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, flow_meter, pump_arbiter, room_source, slab_seed  # noqa: E402
from heatpump_optimizer import pv_forecast, scenario_savings  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.inputs import (entry_reader, read_room, read_setpoint,  # noqa: E402
                                       read_temperature_delta_k)

dt_util.freeze(None)
NOW = datetime.now(timezone.utc).replace(microsecond=0)
STATES = ("fresh", "unavailable", "unknown", "missing", "future",
          "stale_onchange", "stale_polling", "returning")
BAD = ("unavailable", "unknown", "missing", "future", "stale_polling")


def state_for(kind, value, unit=None, attrs=None):
    a = dict(attrs or {})
    if kind in ("fresh", "returning"):
        return FakeState(value, last_updated=NOW - timedelta(minutes=1), unit=unit, attributes=a)
    if kind in ("unavailable", "unknown"):
        return FakeState(kind, last_updated=NOW - timedelta(minutes=1))
    if kind == "future":
        return FakeState(value, last_updated=NOW + timedelta(hours=2), unit=unit, attributes=a)
    if kind == "stale_onchange":
        return FakeState(value, last_updated=NOW - timedelta(hours=25), unit=unit, attributes=a)
    if kind == "stale_polling":
        return FakeState(value, last_updated=NOW - timedelta(hours=26),
                         last_reported=NOW - timedelta(hours=25), unit=unit, attributes=a)
    return None


def pv_rows():
    start = NOW.replace(minute=0, second=0)
    return [{"period_start": (start + timedelta(minutes=30 * i)).isoformat(),
             "period_end": (start + timedelta(minutes=30 * (i + 1))).isoformat(),
             "pv_estimate": 1.5} for i in range(-4, 100)]


BASE = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}

# (key, entity, value, unit, attrs, extra config, consumer(hass, cfg) -> value)
def _coord(hass, cfg):
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))


CASES = [
    (const.CONF_PV_PRODUCTION_ENTITY, "sensor.pv", "2500", "W", None,
     {const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0},
     lambda h, c: (lambda co: co._pv_measured_production(co._pv_config()))(_coord(h, c))),
    (const.CONF_PV_EXPORT_PRICE_ENTITY, "sensor.export", "0.83", "SEK/kWh", None,
     {const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0, const.CONF_PV_EXPORT_PRICE: 0.10},
     lambda h, c: (lambda v: None if v == 0.10 else v)(_coord(h, c)._pv_export_price())),
    (const.CONF_PV_FORECAST_ENTITIES, "sensor.pvfc", "12.0", "kWh", {"detailedForecast": pv_rows()},
     {}, lambda h, c: (lambda r: None if r[1] is None or not r[1].any() else float(r[1].sum()))(
         pv_forecast.read_forecast(None, lambda: entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow),
                                   ["sensor.pvfc"], NOW.replace(hour=0, minute=0, second=0), 96, 0))),
    (const.CONF_ROOM_TEMPERATURE_ENTITIES, "sensor.room1", "20.5", "°C", None, {},
     lambda h, c: read_room(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow), "sensor.room1").temperature_c
     if read_room(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow), "sensor.room1").problem is None else None),
    (const.CONF_SOLAR_RADIATION_ENTITY, "sensor.sun", "400", "W/m²", None, {},
     lambda h, c: entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow).read(const.CONF_SOLAR_RADIATION_ENTITY).ok_value),
    (const.CONF_THERMAL_POWER_ENTITY, "sensor.heat", "6.0", "kW", None, {},
     lambda h, c: flow_meter.read_heat_output_kw(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow), c)),
    (const.CONF_VALVE_OUTLET_TEMP_ENTITY, "sensor.valve", "45", "°C", None, {},
     lambda h, c: entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow).read(const.CONF_VALVE_OUTLET_TEMP_ENTITY).ok_value),
    (const.CONF_WOOD_TANK_TOP_ENTITY, "sensor.wtop", "70", "°C", None, {},
     lambda h, c: entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow).read(const.CONF_WOOD_TANK_TOP_ENTITY).ok_value),
    (const.CONF_WOOD_TANK_BOTTOM_ENTITY, "sensor.wbot", "40", "°C", None, {},
     lambda h, c: entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow).read(const.CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value),
    (const.CONF_SPACE_PUMP_ENTITY, "binary_sensor.spump", "off", None, None, {},
     lambda h, c: True if slab_seed.loop_stopped(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow)) else None),
    (const.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, "sensor.lowlim", "22", "°C", None, {},
     lambda h, c: pump_arbiter._setpoint_limits_c(SimpleNamespace(hass=h, config=c))[0]),
    (const.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY, "sensor.highlim", "48", "°C", None, {},
     lambda h, c: pump_arbiter._setpoint_limits_c(SimpleNamespace(hass=h, config=c))[1]),
    (const.CONF_SPACE_HYSTERESIS_ENTITY, "number.hyst", "3", "K", None, {},
     lambda h, c: read_temperature_delta_k(h, "number.hyst")),
    (const.CONF_SPACE_SETPOINT_ENTITY, "number.ssp", "35", "°C", None, {},
     lambda h, c: read_setpoint(h, "number.ssp")),
]
for slot in ("A", "B"):
    CASES += [
        (getattr(const, f"CONF_ROOM_SOURCE_{slot}_POWER_ENTITY"), f"sensor.rs{slot}_p", "1200", "W", None,
         {getattr(const, f"CONF_ROOM_SOURCE_{slot}_KIND"): "air-to-air"},
         (lambda s: lambda h, c: (lambda r: r.value if r.ok else None)(
             getattr(room_source, f"_read_slot_{s.lower()}")(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow),
                                                         room_source.specs(c)[0])[1]))(slot)),
        (getattr(const, f"CONF_ROOM_SOURCE_{slot}_SURFACE_ENTITY"), f"sensor.rs{slot}_s", "80", "°C", None,
         {getattr(const, f"CONF_ROOM_SOURCE_{slot}_KIND"): "masonry"},
         (lambda s: lambda h, c: (lambda r: r.value if r.ok else None)(
             getattr(room_source, f"_read_slot_{s.lower()}")(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow),
                                                         room_source.specs(c)[0])[0]))(slot)),
        (getattr(const, f"CONF_ROOM_SOURCE_{slot}_FLAG_ENTITY"), f"binary_sensor.rs{slot}_f", "on", None, None,
         {getattr(const, f"CONF_ROOM_SOURCE_{slot}_KIND"): "stove"},
         (lambda s: lambda h, c: (lambda r: r.flag if r.ok else None)(
             getattr(room_source, f"_read_slot_{s.lower()}")(entry_reader(h, EntryConfig.from_mapping(c), now=dt_util.utcnow),
                                                         room_source.specs(c)[0])[2]))(slot)),
    ]

c0, t0 = time.process_time(), time.thread_time()
for key, ent, value, unit, attrs, extra, consumer in CASES:
    bad = 0
    for kind in STATES:
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.0", last_updated=NOW))
        hass.states.set("sensor.outdoor", FakeState("-2.0", last_updated=NOW))
        cfg = {**BASE, **extra}
        cfg[key] = [ent] if key in (const.CONF_PV_FORECAST_ENTITIES, const.CONF_ROOM_TEMPERATURE_ENTITIES) else ent
        if kind == "returning":
            consumer(hass, cfg)  # one read while missing first
        st = state_for(kind, value, unit, attrs)
        if st is not None:
            hass.states.set(ent, st)
        try:
            out = consumer(hass, cfg)
        except Exception as err:  # noqa: BLE001
            out = f"RAISED:{type(err).__name__}"
        print(f"RESULT {key}__{kind}={out}")
        if kind in BAD and out is not None:
            bad += 1
    print(f"RESULT accepted_bad_{key}={bad} states")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
