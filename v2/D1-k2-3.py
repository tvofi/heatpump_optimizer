"""V2 for D1-k2-3. Real room_record.async_note_cycle (QuarantiningStore load ->
room_history.loaded -> note) through the stub disk.
Seed: a 48-row ring (24 h) whose last row is at the writer's clock. Arms: writer
48 h ahead of the reader vs writer = reader. Reader runs a cycle every 30 min from
NOW for 60 h on one coordinator (no restart).
Metric: rows the live ring gained in the first 4 h; and the reader hour at which
the first new row appears."""
import asyncio, json, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from homeassistant.helpers import storage as storage_stub
import homeassistant.util.dt as dt_mod
from harness import FakeEntry, FakeHass
from heatpump_optimizer import room_record, room_history, const
from heatpump_optimizer.rooms import RoomReading
NOW = datetime(2026, 1, 12, 12, 0, tzinfo=timezone.utc)
class Coord:
    def __init__(self): self.hass = FakeHass(); self.entry = FakeEntry(entry_id="rh")
def seed(last):
    h = room_history.History()
    last_min = int(last.timestamp()) // 60
    times = [last_min - 30 * (47 - i) for i in range(48)]
    h.times = times
    h.rooms = {"sensor.r": {"t": [2000] * 48, "target": [2100] * 48, "call": [5000] * 48}}
    h.house = {f: [100] * 48 for f in room_history.HOUSE_FIELDS}
    return room_history.stored(h)
async def run(ahead_h):
    storage_stub._reset_store_disk()
    storage_stub._DISK[f"{const.DOMAIN}_rh_room_history"] = json.dumps(seed(NOW + timedelta(hours=ahead_h)))
    c = Coord(); rd = [RoomReading("sensor.r", 20.0, 21.0, True)]
    hs = room_history.House(5.0, 30.0, 2.0, True)
    base = None; gained4 = None; first = None
    for k in range(0, 121):
        t = NOW + timedelta(minutes=30 * k)
        dt_mod.freeze(t)
        await room_record.async_note_cycle(c, t, rd, hs)
        n = len(room_record.record_of(c).history.times)
        if base is None: base = n
        if k == 8: gained4 = n - base
        if first is None and n > base: first = k / 2
    return base, gained4, first
for a in (48, 0):
    b, g, f = asyncio.run(run(a))
    print(f"RESULT v2_writer_ahead_{a}h rows_gained_first_4h={g} first_new_row_at_reader_h={f} (loaded rows {b})")
