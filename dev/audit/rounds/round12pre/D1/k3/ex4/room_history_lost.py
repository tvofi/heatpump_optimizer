"""D1 k3 ex4: one failed read of the room-history store discards the record on the next save.

Metric: rows_after = rows of the room history a third setup loads, after
(1) a setup that closed 100 half-hour rows and flushed them, then
(2) a setup whose first ``QuarantiningStore.async_load`` raised once (a
transient read error: ``HomeAssistantError`` wrapping ``OSError``, as Home
Assistant's ``Store`` raises one) and then closed 12 rows (one save).
Count key: ``len(room_history.loaded(raw).times)`` of what the store holds.
Instrumented symbol: heatpump_optimizer.room_record:_load (its broad
``except Exception``, which marks the record loaded and empty) and
room_record.async_note_cycle/_persist, which then save over the store.
Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/room_history_lost.py [--perturb]
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox):
  injected arm rows_after=12 (the 100 flushed rows lost), null arm (no injected error) rows_after=113;
  --perturb (a failed read leaves ``rec.loaded`` False, so the next cycle reads again): rows_after=113.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import asyncio
import logging
import tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
TMP = tempfile.mkdtemp(prefix="ex4_room_")
logging.basicConfig(level=logging.CRITICAL)

from harness import FakeHass  # noqa: E402
from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.helpers import storage as st  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402
from heatpump_optimizer import room_record, room_history  # noqa: E402
from heatpump_optimizer.rooms import RoomReading  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore  # noqa: E402

PERTURB = "--perturb" in sys.argv
T0 = datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc)

if PERTURB:
    async def _load(rec):  # one-line edit: a failed read does not mark the record loaded
        try:
            raw = await rec.store.async_load()
        except Exception:  # noqa: BLE001
            return
        rec.history, rec.loaded = room_history.loaded(raw), True
    room_record._load = _load


class Entry:
    entry_id = "ex4r"


class Coord:
    def __init__(self, hass):
        self.hass, self.entry = hass, Entry()


async def setup(hass, start_slot, slots, fail_first=False):
    coord = Coord(hass)
    orig = QuarantiningStore.async_load
    state = {"armed": fail_first}

    async def flaky(self):
        if state["armed"] and self._store_key.endswith("_room_history"):
            state["armed"] = False
            raise HomeAssistantError("Error while loading: [Errno 5] Input/output error") from OSError(5, "EIO")
        return await orig(self)
    QuarantiningStore.async_load = flaky
    try:
        for i in range(start_slot, start_slot + slots + 1):  # +1: the last half hour closes the one before
            now = T0 + timedelta(minutes=30 * i + 1)
            dtu.freeze(now)
            await room_record.async_note_cycle(
                coord, now, [RoomReading("sensor.room", 21.0)], room_record.House(-2.0, 30.0, 1.0, True))
    finally:
        QuarantiningStore.async_load = orig
    return coord


async def rows_on_disk(hass):
    raw = await QuarantiningStore(hass, 1, "heatpump_optimizer_ex4r_room_history").async_load()
    return len(room_history.loaded(raw).times)


async def arm(inject):
    st._reset_store_disk()
    hass = FakeHass()
    c1 = await setup(hass, 0, 100)
    await room_record.async_flush(c1)
    before = await rows_on_disk(hass)
    await setup(hass, 101, 12, fail_first=inject)  # a restart: a new coordinator, a new record
    after = await rows_on_disk(hass)
    return before, after


t, tt = time.process_time(), time.thread_time()
try:
    b1, a1 = asyncio.run(arm(True))
    b0, a0 = asyncio.run(arm(False))
finally:
    dtu.freeze(None)
print(f"# perturb={PERTURB} injected: rows before restart={b1} after={a1}; null: before={b0} after={a0}")
print(f"RESULT rows_after_injected={a1} rows")
print(f"RESULT rows_after_null={a0} rows")
pc, tc = time.process_time() - t, time.thread_time() - tt
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
sw = 0
try:
    for line in open("/proc/vmstat"):
        if line.startswith("pswpin"):
            sw = int(line.split()[1])
except OSError:
    pass
print(f"RESULT swapins={sw}")
