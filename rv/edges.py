"""Final review: a full disk, a newer release's file, a write cut short, writes and bytes a month, and a clock that jumps with a restart."""
import gc, logging, tracemalloc, collections
from common import *
from heatpump_optimizer import store as st
LOG = collections.Counter()
class H(logging.Handler):
    def emit(self, r):
        if r.levelno >= logging.WARNING and "day" in r.getMessage().lower(): LOG[(r.levelname, r.getMessage()[:70])] += 1
logging.getLogger("heatpump_optimizer").addHandler(H()); logging.getLogger().addHandler(H())
KEY = "heatpump_optimizer_lv_day_record"
M = dict(heat_pump_power_entity="sensor.p", compressor_freq_sensor="sensor.hz")

def rows(ring): return sum(v != dr.NONE for v in ring.cells["space"])

async def month(minutes, days=31):
    storage._DISK.clear(); storage.SAVE_COUNTS.clear(); written = [0]
    c = house(T0, minutes, **M); real = storage.Store.async_save
    async def save(self, data):
        await real(self, data)
        if self._key == KEY: written[0] += len(json.dumps(data, indent=2))
    with mock.patch.object(storage.Store, "async_save", save):
        for k in range(days * 1440 // minutes): await cycle(c, T0 + timedelta(minutes=minutes * k))
    print(f"a month at {minutes} min: {storage.SAVE_COUNTS[KEY]} writes, {written[0]/1e6:.1f} MB, file {len(storage._DISK[KEY])} bytes, rows {rows(dr.record_of(c).ring)}")

async def full_disk():
    storage._DISK.clear(); LOG.clear(); tries = [0]
    c = house(T0, 30, **M); rec = dr.record_of(c)
    for k in range(48): await cycle(c, T0 + timedelta(minutes=30 * k))
    kept = storage._DISK[KEY]; real = storage.Store.async_save
    async def full(self, data):
        if self._key == KEY: tries[0] += 1; raise OSError(28, "No space left on device")
        await real(self, data)
    with mock.patch.object(storage.Store, "async_save", full):
        for k in range(48, 96): await cycle(c, T0 + timedelta(minutes=30 * k))
    same, booked = storage._DISK[KEY] == kept, c._energy_totals["total_energy_kwh"]
    await cycle(c, T0 + timedelta(minutes=30 * 96))
    print(f"disk full for a day: {tries[0]} tries, old file whole {same}, log {dict(LOG)}; first cycle after: rows on disk {rows(dr.loaded(json.loads(storage._DISK[KEY])))} of {rows(rec.ring)}; kWh booked {c._energy_totals['total_energy_kwh']:.2f}, in rows {sum(v for n in ('space','dhw') for v in rec.ring.cells[n] if v != dr.NONE)/1e4:.2f}")

async def newer():
    storage._DISK.clear(); LOG.clear(); st._NEWER_ON_DISK.clear()
    storage._DISK[KEY] = '{"future": [1, 2]}'; storage._VERSIONS[KEY] = 2
    c = house(T0, 10, **M); rec = dr.record_of(c); tracemalloc.start(); size = []
    for k in range(1008):
        await cycle(c, T0 + timedelta(minutes=10 * k))
        if k in (600, 1007):
            gc.collect(); size.append(sum(s.size for s in tracemalloc.take_snapshot().filter_traces([tracemalloc.Filter(True, "*day_record.py"), tracemalloc.Filter(True, "*ledger.py")]).statistics("filename")))
    tracemalloc.stop(); await dr.async_flush(c)
    print(f"a newer release's file, a week: untouched {storage._DISK[KEY] == '{\"future\": [1, 2]}'}, log {dict(LOG)}, waiting {len(rec.waiting)} settled {len(rec.settled)}, bytes at 600 and 1007 cycles {size}, kWh booked {c._energy_totals['total_energy_kwh']:.1f}")
    c.entry.runtime_data = c; await dr.async_forget(c.hass, c.entry); print("   after a removal on disk:", KEY in storage._DISK)

async def cut():
    storage._DISK.clear(); LOG.clear()
    c = house(T0, 30, **M)
    for k in range(48): await cycle(c, T0 + timedelta(minutes=30 * k))
    text = storage._DISK[KEY]
    for name, doc in (("whole (null control)", text), ("half a file", text[: len(text) // 2]), ("empty", ""), ("zeros", "\0" * 500)):
        storage._DISK[KEY] = doc
        d = house(T0 + timedelta(days=1), 30, **M)
        for k in range(3): await cycle(d, T0 + timedelta(days=1, minutes=30 * k))
        print(f"a file read after a cut: {name}: rows {rows(dr.record_of(d).ring)}, saved again {rows(dr.loaded(json.loads(storage._DISK[KEY])))}")

async def jump(hours, restart):
    """A day, then one hour on a clock ``hours`` off, saved and (or not) restarted there, then two right hours."""
    storage._DISK.clear(); c = house(T0, 30, **M); day = T0 + timedelta(days=1)
    for k in range(49): await cycle(c, T0 + timedelta(minutes=30 * k))
    before = {q: dr.record_of(c).ring.cells["space"][q % dr.QUARTERS] for q in range(int(T0.timestamp()) // 900, int(day.timestamp()) // 900)}
    wrong = day + timedelta(hours=hours)
    for k in range(3): await cycle(c, wrong + timedelta(minutes=30 * k))
    if restart:
        await dr.async_flush(c); c = house(wrong + timedelta(hours=1), 30, **M)
        await cycle(c, wrong + timedelta(hours=1, minutes=1))
    now = day + timedelta(hours=2)
    for k in range(5): await cycle(c, now + timedelta(minutes=30 * k))
    r = dr.record_of(c).ring
    got = cells(dr.record_of(c), "space", now, 8)
    print(f"clock {hours:+} h{', restarted there' if restart else ''}: {sum(r.has(q) and r.cells['space'][q % dr.QUARTERS] == v for q, v in before.items())} of 96 old rows, right rows after {got.count(0.475)} of 8, most energy in one quarter {max(v for v in r.cells['space'] if v != dr.NONE)/1e4}")
for m_ in (10, 120): run(lambda: month(m_))
run(full_disk); run(newer); run(cut)
for h in (-1, 1, 2.5, 24 * 13, 24 * 20, -24 * 20, -24 * 365):
    for r in (False, True): run(lambda: jump(h, r))
