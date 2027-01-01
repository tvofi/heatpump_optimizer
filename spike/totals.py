"""Prototype measurements of R13-DAY-RECORD. PYTHONPATH=tests/hastub:tests:custom_components python spike/measure.py"""
import asyncio, gc, json, math, sys, time, tracemalloc
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from homeassistant.util import dt
from homeassistant.helpers import storage
import plants  # noqa: F401  (puts the package on the path as the tests do)
from plants import _t2_coord
from harness import FakeState
from heatpump_optimizer import running_signal, ledger

T0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)
HOUSES = {
    "meter, one zone, hot water": dict(heat_pump_power_entity="sensor.p", dhw_temp_entity="sensor.dhw", indoor_temp_entity="sensor.in", outdoor_temp_entity="sensor.out"),
    "no sensor at all": {},
    "no meter, frequency": dict(compressor_freq_sensor="sensor.hz", indoor_temp_entity="sensor.in"),
    "two floors, buffer, valve": dict(heat_pump_power_entity="sensor.p", two_zone_enabled=True, lower_floor_temp_entity="sensor.low", buffer_tank_temp_entity="sensor.buf", indoor_temp_entity="sensor.in", dhw_enabled=False),
    "solar cells, fee": dict(heat_pump_power_entity="sensor.p", grid_fee=0.45),
    "wood stove and buffer": dict(heat_pump_power_entity="sensor.p", external_heat_entity="binary_sensor.stove", buffer_tank_temp_entity="sensor.buf", indoor_temp_entity="sensor.in"),
    "mixing valve written": dict(heat_pump_power_entity="sensor.p", two_zone_enabled=True, mixing_valve_mode="smart_write", indoor_temp_entity="sensor.in"),
    "no hot water": dict(heat_pump_power_entity="sensor.p", dhw_enabled=False, indoor_temp_entity="sensor.in"),
    "capacity tariff": dict(heat_pump_power_entity="sensor.p", peak_tariff_enabled=True, peak_tariff_price=60.0),
    "room list": dict(heat_pump_power_entity="sensor.p", room_temp_entities=["sensor.in"]),
}

def put(states, e, v):
    states.set(e, FakeState(str(v), unit="°C"))

def house(name, minutes, start=T0, record=True, days=2, fresh=True):
    if fresh:
        storage._DISK.clear()
    cfg = {**HOUSES[name], "optimization_interval": minutes}
    dt.freeze(start)
    c = _t2_coord(**cfg)
    sig = running_signal.signal_for(c)
    price = lambda t: round(1.0 + 0.8 * math.sin(t.timestamp() // 900 / 9.0), 4)
    c._get_current_price = lambda: price(dt.now())
    import heatpump_optimizer.coordinator as co
    reads = ledger.PriceReads(lambda ss: [price(s) for s in ss], lambda a, b: 0.45, lambda s, w: None)
    co._price_reads = lambda _c: reads
    metered = "heat_pump_power_entity" in cfg
    truth, on, n = [], False, int(days * 1440 / minutes)
    states = c.hass.states
    for e, v in (("sensor.in", 21.3), ("sensor.out", -4.0), ("sensor.dhw", 48.0), ("sensor.low", 20.1), ("sensor.buf", 38.0)):
        if e in cfg.values():
            put(states, e, v)
    async def go():
        nonlocal on
        t = start
        for k in range(n):
            dt.freeze(t)
            dhw = (k * minutes // 15) % 24 in (4, 5)
            kw = 2.0 if (k * minutes // 60) % 3 == 0 else 0.0
            c._measured_power = (1.9 if kw or dhw else 0.05) if metered else None
            c._current_state.room_temperature = 21.0 + 0.5 * math.sin(k / 9)
            act = {"mode": "optimizing", "power": kw, "dhw_power": 1.5 if dhw else 0.0,
                   "space_reason": "cheap_price" if kw else "idle_dearer", "dhw_reason": "dhw_window" if dhw else "idle"}
            c.adopt_action(act)
            c._record_accuracy()
            # one short run of seven minutes, two minutes into every other interval
            if k % 2 == 0 and minutes > 9:
                truth.append(7 * 60)
            t += timedelta(minutes=minutes)
        dt.freeze(t); c._record_accuracy()
    asyncio.run(go())
    dt.freeze(None)
    return c


import hashlib
for name in HOUSES:
    for minutes in (10, 30, 120):
        c = house(name, minutes)
        print(name, minutes, json.dumps(c._energy_totals, sort_keys=True), hashlib.sha256(json.dumps(c._ledger.as_dict(), sort_keys=True, default=str).encode()).hexdigest()[:16], len(c._accuracy.samples))
