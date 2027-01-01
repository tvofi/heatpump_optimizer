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
from heatpump_optimizer import day_record as dr, running_signal, ledger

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

c_reader = SimpleNamespace(read=lambda key: SimpleNamespace(ok_value=20.0))

def put(states, e, v):
    states.set(e, FakeState(str(v), unit="°C"))

def house(name, minutes, start=T0, record=True, days=2, fresh=True):
    if fresh:
        storage._DISK.clear()
    cfg = {**HOUSES[name], "optimization_interval": minutes}
    dt.freeze(start)
    c = _t2_coord(**cfg)
    sig = running_signal.signal_for(c)
    if not record:
        dr_note = dr.DayRecord.note_settled, dr.DayRecord.note_action
        dr.DayRecord.note_settled = dr.DayRecord.note_action = lambda *a, **k: None
    price = lambda t: round(1.0 + 0.8 * math.sin(t.timestamp() // 900 / 9.0), 4)
    c._get_current_price = lambda: price(dt.now())
    import heatpump_optimizer.coordinator as co
    reads = ledger.PriceReads(lambda ss: [price(s) for s in ss], lambda a, b: 0.45, lambda s, w: None)
    co._price_reads = lambda _c: reads
    metered = "heat_pump_power_entity" in cfg
    truth, on, n = [], False, int(days * 1440 / minutes)
    rec = dr.record_of(c)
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
            if record:
                await dr.async_note_cycle(c, t)
            # one short run of seven minutes, two minutes into every other interval
            if k % 2 == 0 and minutes > 9:
                for off, state in ((2, True), (9, False)):
                    rec.note_run((t + timedelta(minutes=off), state))
                truth.append(7 * 60)
            t += timedelta(minutes=minutes)
        dt.freeze(t); c._record_accuracy(); await dr.async_flush(c)
    asyncio.run(go())
    dt.freeze(None)
    if not record:
        dr.DayRecord.note_settled, dr.DayRecord.note_action = dr_note
    return c, rec, sum(truth)

def total(rec, name):
    return sum(v for v in rec.ring.cells[name] if v != dr.NONE) / dr.COLUMNS[name][0]

print("== the record against the ledger, two days")
for name in HOUSES:
    for minutes in (10, 30, 120):
        c, rec, run = house(name, minutes)
        plain, _, _ = house(name, minutes, record=False)
        led = c._energy_totals
        same = json.dumps(led, sort_keys=True, default=str) == json.dumps(plain._energy_totals, sort_keys=True, default=str) and c._ledger.as_dict() == plain._ledger.as_dict()
        filled = {k: sum(v != dr.NONE for v in rec.ring.cells[k]) for k in dr.COLUMNS}
        cost = led.get("total_cost", 0.0)
        print(f"{name:28s} {minutes:4d} min  kWh {total(rec,'space')+total(rec,'dhw'):8.3f} / {led['total_energy_kwh']:8.3f}  cost {total(rec,'cost'):8.4f} / {cost:8.4f}"
              f"  run s {total(rec,'on'):.0f}/{run}  null control {same}  temps {[filled[k] for k in ('room','lower','outdoor','tank','buffer')]} why {filled['why_space']}")

print("== a restart in the middle: day two on the disk of day one")
a, ra, _ = house("meter, one zone, hot water", 30, days=1)
b, rb, _ = house("meter, one zone, hot water", 30, start=T0 + timedelta(days=1), days=1, fresh=False)
print("quarters with energy", sum(v != dr.NONE for v in rb.ring.cells["space"]), "of 192; kWh", round(total(rb, "space") + total(rb, "dhw"), 3))

print("== the file cannot be read for the first six hours")
real = dr.loaded; calls = [0]
def late(raw):
    calls[0] += 1
    if calls[0] <= 12: raise OSError("not yet")
    return real(raw)
dr.loaded = late
c, rec, run = house("meter, one zone, hot water", 30); dr.loaded = real
print("kWh", round(total(rec, "space") + total(rec, "dhw"), 3), "of", round(c._energy_totals["total_energy_kwh"], 3), "; run s", round(total(rec, "on")), "of", run, "; reasons", sum(v != dr.NONE for v in rec.ring.cells["why_space"]), "of 192")

print("== clock faults")
def faulty(shift, label):
    c, rec, _ = house("meter, one zone, hot water", 30, days=2)
    before = sum(v != dr.NONE for v in rec.ring.cells["space"])
    last = rec.ring.last
    wrong = T0 + timedelta(days=2) + shift
    rec.note_action({"mode": "optimizing", "space_reason": "cheap_price"}, wrong)
    rec.note_action(None, wrong + timedelta(minutes=5)); rec.note_action(None, T0 + timedelta(days=2, minutes=31))
    mid = sum(v != dr.NONE for v in rec.ring.cells["space"])
    right = T0 + timedelta(days=2, minutes=30)
    part = ledger.interval_parts({"when": right, "spot_price": 1.0, "grid_fee": 0.0}, 0.5)
    rec.note_settled(SimpleNamespace(actual_power_kw=None, actual_temp=None), part, None, None, c_reader); rec.take()
    print(f"{label:34s} rows before {before}, while wrong {mid}, after one right interval {sum(v != dr.NONE for v in rec.ring.cells['space'])}; newest row right {rec.ring.last == int((right.timestamp() + 1799) // 900)}")
faulty(timedelta(hours=-1), "one hour behind")
faulty(timedelta(days=-20000), "boots in 1972")
faulty(timedelta(days=3), "three days ahead, then right")
faulty(timedelta(days=400), "a year ahead, then right")

print("== size, memory, time: full two weeks at 10 minutes")
c, rec, _ = house("meter, one zone, hot water", 10, days=15)
doc = dr.stored(rec.ring)
t0 = time.perf_counter(); text = json.dumps(doc); t1 = time.perf_counter()
back = dr.loaded(json.loads(text)); t2 = time.perf_counter()
enc = []
for _ in range(9):
    s = time.perf_counter(); dr.stored(rec.ring); enc.append(time.perf_counter() - s)
print("file", len(text), "bytes; ring", sum(len(a) * a.itemsize for a in rec.ring.cells.values()), "bytes; build ms", round(sorted(enc)[4] * 1e3, 2), "json ms", round((t1 - t0) * 1e3, 2), "load ms", round((t2 - t1) * 1e3, 2))
print("round trip", back.last == rec.ring.last and back.cells == rec.ring.cells and back.codes == rec.ring.codes, "writes in 15 days", 15 * 4)
day = {name: [None if (v := rec.ring.cells[name][q % dr.QUARTERS]) == dr.NONE else rec.ring.codes[v] if name in dr.WHY else v / dr.COLUMNS[name][0]
              for q in range(rec.ring.last - 95, rec.ring.last + 1)] for name in dr.COLUMNS}
print("one day for the page", len(json.dumps(day)), "bytes")

print("== retained growth, 200 intervals in then 600 measured (ring not yet full)")
ring = dr.DayRecord(None); run = [T0]
def step():
    at = run[0]
    ring.note_action({"mode": "optimizing", "space_reason": "cheap_price", "dhw_reason": "idle"}, at)
    ring.note_settled(SimpleNamespace(actual_power_kw=1.9, actual_temp=21.0), ledger.interval_parts({"when": at, "spot_price": 1.234567, "grid_fee": 0.1}, 1 / 6), ledger.Metered(0.3, 0.1, 1 / 3, ("", 0.0), 1.9), None, c_reader)
    ring.take(); ring.note_run((at, True)); run[0] = at + timedelta(minutes=10)
for _ in range(200): step()
gc.collect(); tracemalloc.start(); step(); gc.collect(); m0 = tracemalloc.get_traced_memory()[0]
t0 = time.perf_counter()
for _ in range(600): step()
spent = (time.perf_counter() - t0) / 600; gc.collect()
print("bytes per cycle", round((tracemalloc.get_traced_memory()[0] - m0) / 600, 2), "of 199;  ms per cycle (traced)", round(spent * 1e3, 3))
tracemalloc.stop()

print("== a price missing for one quarter")
gap = dr.DayRecord(None)
rows = [(T0, 1.0, 0.1, None, None), (T0 + timedelta(minutes=15), None, 0.1, None, None), (T0 + timedelta(minutes=30), 3.0, 0.1, None, None)]
gap.note_settled(SimpleNamespace(actual_power_kw=2.0, actual_temp=21.0), ledger.interval_parts({"when": T0, "price_steps": rows}, 0.75), ledger.Metered(1.5, 0, 0, ("", 0.0), 2.0), None, c_reader); gap.take()
q0 = int(T0.timestamp()) // 900
print({n: [None if (v := gap.ring.cells[n][(q0 + i) % dr.QUARTERS]) == dr.NONE else v / dr.COLUMNS[n][0] for i in range(3)] for n in ("space", "price", "cost")})
