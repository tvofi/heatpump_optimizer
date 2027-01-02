"""What the record costs: memory, CPU seconds on the loop, writes and bytes written, in a small house and in one with 32 rooms."""
import gc, time, tracemalloc
from common import *


def cpu(f, n=20):
    best = []
    for _ in range(n):
        t = time.process_time()
        f()
        best.append(time.process_time() - t)
    return sorted(best)[len(best) // 2] * 1000


async def week(rooms_n, minutes, days=15):
    storage._DISK.clear()
    storage.SAVE_COUNTS.clear()
    opts = {"room_temperature_entities": [f"sensor.r{i}" for i in range(rooms_n)]} if rooms_n else {}
    c = house(T0, minutes, heat_pump_power_entity="sensor.p", compressor_freq_sensor="sensor.hz", **opts)
    if rooms_n:
        rooms.record(c, [rooms.RoomReading(f"sensor.r{i}", 20.0 + i / 32) for i in range(rooms_n)])
    sig, spent, n = rs.signal_for(c), 0.0, 0
    grown = []
    tracemalloc.start()
    for k in range(days * 1440 // minutes + 1):
        at = T0 + timedelta(minutes=minutes * k)
        await cycle(c, at, dhw_kw=1.5 if k % 9 == 0 else 0.0)
        rs._publish(sig, (at + timedelta(minutes=3), True))
        rs._publish(sig, (at + timedelta(minutes=8), False))
        if k in (min(200, days * 720 // minutes), days * 1440 // minutes):
            gc.collect()
            snap = tracemalloc.take_snapshot().filter_traces([tracemalloc.Filter(True, "*day_record.py"), tracemalloc.Filter(True, "*room_history.py")])
            grown.append((k, sum(s.size for s in snap.statistics("filename"))))
    tracemalloc.stop()
    rec = dr.record_of(c)
    doc = dr.stored(rec.ring)
    text = json.dumps({"version": 1, "minor_version": 1, "key": "x", "data": doc}, indent=2)
    saves = storage.SAVE_COUNTS.get("heatpump_optimizer_lv_day_record")
    print(f"{rooms_n} rooms, {minutes} min: file {len(text)} bytes, {saves} writes in {days} days; held by the two modules at cycle "
          f"{grown[0][0]}: {grown[0][1]} B, at {grown[1][0]}: {grown[1][1]} B ({(grown[1][1]-grown[0][1])/max(1, grown[1][0]-grown[0][0]):.2f} B a cycle); "
          f"waiting {len(rec.waiting)}, codes {len(rec.ring.codes)}")
    raw = json.loads(json.dumps(doc))
    print(f"   CPU ms here: build the document {cpu(lambda: dr.stored(rec.ring)):.2f}, its JSON {cpu(lambda: json.dumps(doc)):.2f}, read it back {cpu(lambda: dr.loaded(raw)):.2f}")
    # one cycle's own step, with and without the record
    spent = []
    for k in range(60):
        at = sdt.now() + timedelta(minutes=minutes)
        sdt.freeze(at)
        c.adopt_action({"mode": "optimizing", "power": 2.0, "dhw_power": 0.0, "space_reason": "cheap_price", "dhw_reason": "idle"})
        c._measured_power = 1.9
        c._record_accuracy()
        rec.saved_at = rec.ring.last
        t = time.process_time()
        await dr.async_note_cycle(c, at)
        spent.append(time.process_time() - t)
    print(f"   the cycle's step without a save: median {sorted(spent)[30]*1000:.3f} ms, worst {max(spent)*1000:.3f} ms")


async def unreadable():
    """A file that is never read: what waits."""
    storage._DISK.clear()
    c = house(T0, 10, heat_pump_power_entity="sensor.p", compressor_freq_sensor="sensor.hz")
    rec = dr.record_of(c)

    async def bad():
        raise OSError("no")
    rec.store.async_load = bad
    tracemalloc.start()
    sizes = []
    for k in range(1441):
        at = T0 + timedelta(minutes=10 * k)
        await cycle(c, at)
        if k in (72, 720, 1440):
            gc.collect()
            seen, size, left = set(), 0, [rec.settled, rec.waiting]
            while left:
                o = left.pop()
                if id(o) in seen or isinstance(o, (type, type(dr), type(dr.record_of), type(rec.take), type(rec))):
                    continue
                seen.add(id(o))
                size += sys.getsizeof(o)
                left.extend(o.values() if isinstance(o, dict) else o if isinstance(o, (list, tuple, set)) or hasattr(o, "maxlen") else ())
            sizes.append((k, len(rec.settled), len(rec.waiting), size))
    tracemalloc.stop()
    print("a file never read, 10 min interval: (cycle, settlements held, facts held, bytes held)", sizes)


with READS:
    for args in ((0, 30), (32, 10), (32, 120)):
        asyncio.run(week(*args))
    asyncio.run(unreadable())
