"""The surface seam's feature checks, beside the frozen feature suite.

    PYTHONPATH=tests/hastub python3 tests/features_surface.py

A seam script of the R11-OWNER-FEATURES-SPLIT freeze
(dev/audit/harnesses/features_freeze.py): each span here is one whose home,
by that harness's module table, is the `surface` seam.
"""
from __future__ import annotations

import json as _fl_json
import pathlib as _fl_pathlib
import sys

from harness import FakeEntry, FakeHass, FakeState, Results
from harness import ha_setup_entry as _fl_setup_entry, ha_unload_entry as _fl_unload_entry

import heatpump_optimizer as _fl_integ
from heatpump_optimizer import device_prefill as _fl_dp
from heatpump_optimizer import modbus_prefill as _fl_mp
from datetime import datetime, timedelta, timezone
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

sys.path.insert(0, str(_fl_pathlib.Path(__file__).resolve().parent.parent / "tools/devices"))
import gen_device_fixtures as _fl_gen  # noqa: E402

R = Results("Feature modules: the surface seam")

# An offline entity price feed: a token config has no HTTP under the stub, and
# an entry's first refresh fetches.
_FL_LC_DATA = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
    "weather_entity": "weather.home",
}


def _fl_seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(entity_id, FakeState(str(base), attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1 * (h % 4), 3)}
        for h in range(hours)]}))


# The device's records come from the generated fixture
# (tools/devices/gen_device_fixtures.py), never typed here.
_FL_FIXTURE = _fl_gen.load("tuya_heat_pump_000004k4z6.json")
_FL_SLUG = _FL_FIXTURE["device_name"].lower().replace(" ", "_").replace("-", "_")


def _fl_records(drop=()):
    """The fixture's records as EntityRecords, less the unique ids in ``drop``."""
    return [_fl_dp.EntityRecord(
        platform=row["platform"], unique_id=row["unique_id"], entity_id=row["entity_id"],
        original_name=row["original_name"], translation_key=row["translation_key"],
        device_class=row["device_class"], unit=row["unit"], state_class=row["state_class"],
    ) for row in _FL_FIXTURE["records"] if row["unique_id"] not in drop]


# ---------------------------------------------------------------------------
# R11-OWNER-FAULT-TEXT (#3857): the pump's fault record, shown in diagnostics
# ---------------------------------------------------------------------------
R.section("The pump's fault record (R11-OWNER-FAULT-TEXT)")
import asyncio as _fl_aio  # noqa: E402
import types as _fl_types  # noqa: E402
from datetime import datetime as _fl_dt, timezone as _fl_tz  # noqa: E402
from homeassistant.const import CONF_NAME as _FL_CONF_NAME, EVENT_HOMEASSISTANT_STOP as _FL_STOP  # noqa: E402
from homeassistant.helpers import storage as _fl_storage  # noqa: E402
from harness import FakeEntry as _fl_entry  # noqa: E402
from heatpump_optimizer import diagnostics as _fl_diag  # noqa: E402
from heatpump_optimizer import const as _FL_C  # noqa: E402
from heatpump_optimizer import fault_log as _fl  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig as _FlConfig  # noqa: E402
from heatpump_optimizer import replay_doc as _fl_rd  # noqa: E402
from heatpump_optimizer.store import admitted as _fl_storage_admitted  # noqa: E402


def _fl_feed(readings, log=None):
    """``(seconds, [member states])`` readings into a record, through code_text and note."""
    log = log or _fl.Log(0)
    for t, states in readings:
        _fl.note(log, t, _fl.code_text(states))
    return log


# 1 and 2: rows from a single member.
_fl_one = _fl_feed([(0, ["OK"]), (10, ["E5"]), (50, ["OK"])])
_fl_null = _fl_feed([(0, ["OK"]), (40, ["OK"])])
R.check(
    "OK, E5, OK 40 s apart is one row of 40 s with E5; null control, OK then OK makes no row; "
    "ok, Ok and OK all read healthy",
    _fl_one.episodes == [[10, 50, "E5", False]] and _fl_one.open is None and _fl_null.episodes == []
    and _fl_null.open is None and all(_fl.code_text([w]) is None for w in ("ok", "Ok", "OK", " OK "))
    and _fl.note(_fl.Log(0), 5, None) is False and _fl.note(_fl.Log(0), 5, "E5") is True
    and _fl.note(_fl.Log(0, open=[1, "E5"]), 5, "E5") is False,
    f"{_fl_one.episodes} {_fl_null.episodes}",
)
_fl_two = _fl_feed([(0, ["E5"]), (10, ["E5, P3"])])
R.check(
    "E5 then E5, P3 closes the E5 row and opens the next at the same instant",
    _fl_two.episodes == [[0, 10, "E5", False]] and _fl_two.open == [10, "E5, P3"],
    f"{_fl_two.episodes} {_fl_two.open}",
)

# 3: several members, truncation.
_FL_B3 = "IPM protection (P6), 3x high discharge temp in 100 min (H6)"
_fl_gchv = _fl.code_text(["Low pressure (P3)", "OK", _FL_B3, "OK"])
_fl_many_items = [f"item {i} (E{i})" for i in range(30)]
_fl_many = _fl.code_text([", ".join(_fl_many_items)])
_fl_kept = _fl_many.rsplit(" +", 1)[0].split(", ")
_fl_long = "x" * 200 + " overheat (H9)" + "y" * 86
_fl_tail = _fl.code_text([_fl_long])
_fl_at = _fl.code_text(["a" * 79 + ", " + "b" * 79 + ", c"])
_fl_over = _fl.code_text(["a" * 79 + ", " + "b" * 80])
_fl_whole = _fl.code_text(["z" * 160])
R.check(
    "the 160-character budget is inclusive: two items joining to exactly 160 characters are both kept, "
    "one character more drops the second; a single item of exactly 160 is kept whole, without an ellipsis",
    _fl_at == "a" * 79 + ", " + "b" * 79 + " +1" and _fl_over == "a" * 79 + " +1" and _fl_whole == "z" * 160,
    f"{_fl_at[-6:]!r} {_fl_over[-6:]!r} {len(_fl_whole)}",
)
R.check(
    "two faulted GCHV members keep their items in slot order and the (P6) and (H6) names whole; "
    "30 items keep a whole-item prefix with +N counting the rest, within 168 characters; a single "
    "300-character item keeps its last 160 characters behind an ellipsis",
    _fl_gchv == "Low pressure (P3), " + _FL_B3
    and _fl_kept == _fl_many_items[:len(_fl_kept)] and _fl_many.endswith(f" +{30 - len(_fl_kept)}")
    and len(_fl_kept) < 30 and len(_fl_many) <= 168
    and _fl_tail == "…" + _fl_long[-160:] and len(_fl_tail) == 161,
    f"{_fl_gchv!r} {_fl_many!r} {len(_fl_many)} {_fl_tail[:12]!r}",
)

# 4 and 5: the flag slot's strict reading, and the text slot's decision.
R.check(
    "the flag slot: on and off on a binary sensor read as a flag fault and healthy; 2080 and 2080.0 "
    "give 0x0820; heating on a sensor fault slot is no reading (strict); null control, the same "
    "state on a binary_sensor reads through the flag path",
    _fl.flag_text("binary_sensor.f", "on") == ("flag", _fl.NO_CODE)
    and _fl.flag_text("binary_sensor.f", "off") == ("flag", None)
    and _fl.flag_text("sensor.f", "2080") == _fl.flag_text("sensor.f", "2080.0") == ("bitmap", "0x0820")
    and _fl.flag_text("sensor.f", "1.5") == ("flag", _fl.NO_CODE)
    and _fl.flag_text("sensor.f", "1") == ("bitmap", "0x0001")
    and _fl.flag_text("sensor.f", "-5") == ("bitmap", _fl.NO_CODE)
    and _fl.flag_text("sensor.f", "0") == ("bitmap", None)
    and _fl.flag_text("sensor.f", str(0xFFFFFFFF)) == ("bitmap", "0xFFFFFFFF")
    and _fl.flag_text("sensor.f", str(0x100000000)) == ("bitmap", _fl.NO_CODE)
    and _fl.flag_text("sensor.f", "heating") is None
    and _fl.flag_text("binary_sensor.f", "heating") == ("flag", _fl.NO_CODE),
    f"{_fl.flag_text('sensor.f', 'heating')} {_fl.flag_text('binary_sensor.f', 'heating')}",
)
R.check(
    "the text slot: heating and idle record nothing; defrosting and Unit in heat mode are recorded as codes",
    _fl.code_text(["heating"]) is None and _fl.code_text(["idle"]) is None
    and _fl.code_text(["defrosting"]) == "defrosting"
    and _fl.code_text(["Unit in heat mode"]) == "Unit in heat mode",
    f"{_fl.code_text(['defrosting'])}",
)
R.check(
    "an empty item between or after commas records nothing: E5, reads E5 and E5,,E6 reads E5, E6; "
    "null control, a lone comma is no item, so the member reads healthy",
    _fl.code_text(["E5,"]) == "E5" and _fl.code_text(["E5,,E6"]) == "E5, E6"
    and _fl.code_text([" , "]) is None and _fl.code_text(["E5, E6"]) == "E5, E6",
    f"{_fl.code_text(['E5,'])!r} {_fl.code_text(['E5,,E6'])!r} {_fl.code_text([' , '])!r}",
)

# 7: the ring and the tally.
_fl_ring = _fl.Log(0)
for _fl_i in range(250):
    _fl.note(_fl_ring, 100 * _fl_i, f"E{_fl_i % 40}")
    _fl.note(_fl_ring, 100 * _fl_i + 7 + _fl_i % 3, None)
R.check(
    "250 episodes keep the newest 200 and count 50 dropped; 40 texts tally 32 plus other, and the "
    "tallied seconds equal the sum over all 250 episodes",
    len(_fl_ring.episodes) == _fl.EPISODES_MAX == 200 and _fl_ring.dropped == 50
    and _fl_ring.episodes[0][0] == 5000
    and len(_fl_ring.codes) == 33 and _fl.OTHER in _fl_ring.codes
    and sum(c[0] for c in _fl_ring.codes.values()) == 250
    and sum(c[1] for c in _fl_ring.codes.values()) == sum(7 + i % 3 for i in range(250)),
    f"{len(_fl_ring.episodes)} {_fl_ring.dropped} {len(_fl_ring.codes)}",
)
_fl_back = _fl.Log(0, open=[100, "E5"])
_fl.note(_fl_back, 40, None)
_fl_fwd = _fl.Log(0, open=[100, "E5"])
_fl.note(_fl_fwd, 130, None)
R.check(
    "a reading stamped before the open row's start closes it at its start: zero seconds, never a "
    "negative row or tally; null control, a reading 30 s after the start closes a 30 s row",
    _fl_back.episodes == [[100, 100, "E5", False]] and _fl_back.codes == {"E5": [1, 0, 100]}
    and _fl_fwd.episodes == [[100, 130, "E5", False]] and _fl_fwd.codes == {"E5": [1, 30, 130]},
    f"{_fl_back.episodes} {_fl_back.codes} {_fl_fwd.episodes}",
)
_fl_short = _fl.loaded({**_fl.stored(_fl_ring), "episodes": [[1, 2, "E5"], [3, 4, "P3", False]]}, 77)
_fl_off = _fl.loaded({**_fl.stored(_fl_ring), "dropped": -1}, 77)
_fl_bare = _fl.loaded({"since_s": 5}, 77)
R.check(
    "the store round-trips the record and declares every field; a row of the wrong shape is dropped "
    "alone; a field outside its declaration starts the record afresh at the load's time",
    _fl.stored(_fl.loaded(_fl.stored(_fl_ring), 1)) == _fl.stored(_fl_ring)
    and _fl_storage_admitted("fault_log", _fl.stored(_fl_ring))
    and _fl_short.episodes == [[3, 4, "P3", False]] and _fl_short.since_s == 0
    and _fl_off.episodes == [] and _fl_off.since_s == 77 and _fl_off.codes == {}
    and (_fl_bare.since_s, _fl_bare.dropped, _fl_bare.episodes, _fl_bare.open) == (5, 0, [], None),
    f"{_fl_short.episodes} {_fl_off.since_s}",
)
_FL_ROWS = [[i, i + 1, "E5", False] for i in range(250)]
_fl_big = _fl.loaded({**_fl.stored(_fl_ring), "episodes": _FL_ROWS}, 77)
_fl_cap = _fl.loaded({**_fl.stored(_fl_ring), "episodes": _FL_ROWS[:200]}, 77)
R.check(
    "a stored document of 250 rows, which the store's declaration admits, loads as its newest 200; "
    "null control, a document of exactly 200 rows loads whole",
    _fl_storage_admitted("fault_log", {**_fl.stored(_fl_ring), "episodes": _FL_ROWS})
    and _fl_big.episodes == _FL_ROWS[-200:] and _fl_cap.episodes == _FL_ROWS[:200],
    f"{len(_fl_big.episodes)} {_fl_big.episodes[0]} {len(_fl_cap.episodes)}",
)


# 6: the listener, the save limiter, stop, unload and restart, through async_setup.
class _FlHass(FakeHass):
    """Runs the record's save tasks on the test's loop, as Home Assistant does."""

    def async_create_task(self, coro):
        return _fl_aio.get_running_loop().create_task(coro)


_FL_CLOCK = [1000.0]
_fl.time = _fl_types.SimpleNamespace(monotonic=lambda: _FL_CLOCK[0])
_FL_T0 = _fl_dt(2026, 11, 1, tzinfo=_fl_tz.utc)
_FL_TEXT = {_FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fd"]}


def _fl_state(text, seconds):
    return FakeState(text, last_updated=_fl_dt.fromtimestamp(_FL_T0.timestamp() + seconds, _fl_tz.utc))


async def _fl_fire(hass, entity_id, text, seconds):
    for ids, action in list(getattr(hass, "state_listeners", [])):
        if entity_id in ids:
            action(_fl_types.SimpleNamespace(data={"entity_id": entity_id, "new_state": _fl_state(text, seconds)}))
    for _ in range(3):
        await _fl_aio.sleep(0)


def _fl_key(entry):
    return f"heatpump_optimizer_{entry.entry_id}_fault_log"


async def _fl_flaps(entry_id, min_s):
    _fl.SAVE_MIN_S, saved_min = min_s, _fl.SAVE_MIN_S
    try:
        hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id=entry_id)
        await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
        for k in range(120):
            _FL_CLOCK[0] += 1.0
            await _fl_fire(hass, "sensor.fd", "E5" if k % 2 == 0 else "OK", k + 1)
        timers = list(getattr(hass, "timers", []))
        _FL_DELAYS[entry_id] = [delay for delay, _a in timers]
        for _delay, action in timers:
            action(None)
        for _ in range(3):
            await _fl_aio.sleep(0)
        doc = _fl_json.loads(_fl_storage._DISK.get(_fl_key(entry), "{}"))
        saves = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
        live = _fl.stored(_fl._RECORDS[entry].log)
        _FL_CLOCK[0] += 61.0
        await _fl_fire(hass, "sensor.fd", "P3", 200)
        _FL_AFTER[entry_id] = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0) - saves
        return saves, doc.get("data", doc), live
    finally:
        _fl.SAVE_MIN_S = saved_min


_FL_DELAYS, _FL_AFTER = {}, {}
_fl_saves, _fl_last_doc, _fl_live = _fl_aio.run(_fl_flaps("fl_flap", _fl.SAVE_MIN_S))
_fl_saves0, _, _ = _fl_aio.run(_fl_flaps("fl_flap_null", 0.0))
R.check(
    "120 flaps in 120 s write at most 3 saves, the last state saved by the deferred timer; null "
    "control, with the limiter's window at zero every one of the 120 opens and closes is a save",
    1 <= _fl_saves <= 3 and _fl_last_doc == _fl_live and len(_fl_live["episodes"]) == 60
    and _fl_saves0 == 120 and _FL_DELAYS["fl_flap"] == [_fl.SAVE_MIN_S - 1.0] == [59.0]
    and _FL_AFTER["fl_flap"] == 1,
    f"saves={_fl_saves} null={_fl_saves0} rows={len(_fl_live['episodes'])}",
)


async def _fl_restart():
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id="fl_restart")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
    await _fl_fire(hass, "sensor.fd", "E5", 30)
    unavailable_open = None
    await _fl_fire(hass, "sensor.fd", "unavailable", 40)
    unavailable_open = list(_fl._RECORDS[entry].log.open or [])
    stops = hass.bus.listeners_for(_FL_STOP)
    before = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
    for stop in stops:
        await stop(None)
    _FL_STOPPED.extend([_fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0) - before, len(hass.state_listeners)])
    hass2, entry2 = _FlHass({"sensor.fd": _fl_state("E5", 30)}), _fl_entry(entry_id="fl_restart")
    await _fl.async_setup(hass2, entry2, _FlConfig.from_mapping(_FL_TEXT))
    continued = _fl._RECORDS[entry2].log
    return len(stops), unavailable_open, continued.open, continued.episodes


_FL_STOPPED = []
_fl_stops, _fl_unav, _fl_cont_open, _fl_cont_rows = _fl_aio.run(_fl_restart())
_FL_S30 = int(_FL_T0.timestamp()) + 30
R.check(
    "unavailable mid-episode does not close the row; open, the stop event, then a reload whose first "
    "read is the same code: the row continues with its original start",
    _fl_stops == 1 and _fl_unav == [_FL_S30, "E5"] and _fl_cont_open == [_FL_S30, "E5"] and _fl_cont_rows == []
    and _FL_STOPPED == [1, 0],
    f"stops={_fl_stops} unavailable={_fl_unav} open={_fl_cont_open} rows={_fl_cont_rows}",
)


async def _fl_unload():
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id="fl_unload")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
    _FL_CLOCK[0] += 1000.0
    await _fl_fire(hass, "sensor.fd", "P3", 10)
    action = hass.state_listeners[0][1]
    await _fl.async_close(entry)
    await _fl.async_close(entry)
    saves = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
    action(_fl_types.SimpleNamespace(data={"entity_id": "sensor.fd", "new_state": _fl_state("OK", 20)}))
    for _ in range(3):
        await _fl_aio.sleep(0)
    rec = _fl._RECORDS[entry]
    return (saves, _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0), rec.log.open, rec.log.episodes,
            hass.state_listeners, getattr(hass, "timers", []))


_fl_ul = _fl_aio.run(_fl_unload())
R.check(
    "open, then unload, then an event fired after close: no row and no save, the listener is gone "
    "and a second close saves nothing",
    _fl_ul[0] == _fl_ul[1] == 2 and _fl_ul[2] == [int(_FL_T0.timestamp()) + 10, "P3"] and _fl_ul[3] == []
    and _fl_ul[4] == [] and _fl_ul[5] == [],
    f"{_fl_ul}",
)


async def _fl_failed_setup(failed):
    """An open row closed inside the save window, the entry's end, a second setup, one event."""
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id=f"fl_failed_{failed}")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
    _FL_CLOCK[0] += 1000.0
    await _fl_fire(hass, "sensor.fd", "P3", 5)
    await _fl_fire(hass, "sensor.fd", "OK", 6)  # deferred: only the entry's end saves this row
    if not failed:  # the unload path: async_unload_entry closes, then Home Assistant runs the callbacks
        await _fl.async_close(entry)
    # A setup that raises after fault_log's runs only the entry's on_unload callbacks.
    for unload in list(entry._on_unload):
        unload()
    entry._on_unload.clear()
    left = len(hass.state_listeners), len(getattr(hass, "timers", []))
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))  # no yield first
    restored = [list(r) for r in _fl._RECORDS[entry].log.episodes]
    for _ in range(3):
        await _fl_aio.sleep(0)
    _FL_CLOCK[0] += 1000.0
    before = _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0)
    await _fl_fire(hass, "sensor.fd", "E5", 10)
    return (*left, restored, len(hass.state_listeners),
            _fl_storage.SAVE_COUNTS.get(_fl_key(entry), 0) - before)


_fl_fs = _fl_aio.run(_fl_failed_setup(True))
_fl_fs_null = _fl_aio.run(_fl_failed_setup(False))
_FL_P3 = [[int(_FL_T0.timestamp()) + 5, int(_FL_T0.timestamp()) + 6, "P3", False]]
R.check(
    "a setup that fails after the record's (only the entry's on_unload callbacks run) releases the "
    "listener and the deferred save, and its last save lands before the next setup loads: that setup "
    "holds the P3 row watched to its end, one listener, and one event is one save; null control, the "
    "unload path (close, then the callbacks) reads the same, the callbacks releasing nothing twice",
    _fl_fs == _fl_fs_null == (0, 0, _FL_P3, 1, 1),
    f"failed={_fl_fs} unload={_fl_fs_null}",
)


async def _fl_late():
    hass, entry = _FlHass({"sensor.fd": _fl_state("P3", 5)}), _fl_entry(entry_id="fl_late")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
    await _fl.async_close(entry)
    hass2, entry2 = _FlHass({"sensor.fd": _fl_state("OK", 500)}), _fl_entry(entry_id="fl_late")
    await _fl.async_setup(hass2, entry2, _FlConfig.from_mapping(_FL_TEXT))
    await _fl_fire(hass2, "sensor.fd", "E5", 600)
    await _fl_fire(hass2, "sensor.fd", "OK", 640)
    return _fl._RECORDS[entry2].log


_fl_late_log = _fl_aio.run(_fl_late())
R.check(
    "a stored P3 whose first read after a restart is OK closes at that read, marked late; the next row, "
    "watched from start to end, is not",
    _fl_late_log.open is None
    and _fl_late_log.episodes == [[int(_FL_T0.timestamp()) + 5, int(_FL_T0.timestamp()) + 500, "P3", True],
                                  [int(_FL_T0.timestamp()) + 600, int(_FL_T0.timestamp()) + 640, "E5", False]],
    f"{_fl_late_log.episodes}",
)


async def _fl_members():
    states = {"sensor.b1": _fl_state("OK", 0), "sensor.b3": _fl_state(_FL_B3, 0)}
    hass, entry = _FlHass(dict(states)), _fl_entry(entry_id="fl_members")
    config = {_FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.b1", "sensor.b3"]}
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(config))
    await _fl.async_close(entry)
    hass2, entry2 = _FlHass(dict(states)), _fl_entry(entry_id="fl_members")
    await _fl.async_setup(hass2, entry2, _FlConfig.from_mapping(config))
    return _fl._RECORDS[entry2].log


_fl_mem = _fl_aio.run(_fl_members())
R.check(
    "a restart whose first member reads OK and second still carries the code continues the row: the "
    "slot is read whole, never its first member alone",
    _fl_mem.episodes == [] and _fl_mem.open == [int(_FL_T0.timestamp()), _FL_B3],
    f"{_fl_mem.episodes} {_fl_mem.open}",
)


async def _fl_none():
    hass, entry = _FlHass({}), _fl_entry(entry_id="fl_none")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({}))
    return _fl.diagnostics_view(entry), getattr(hass, "state_listeners", []), hass.bus.listeners


_fl_no = _fl_aio.run(_fl_none())
R.check(
    "no fault source: no record, no listener, no stop hook, no store, and the section is null",
    _fl_no == (None, [], []) and _fl_key(_fl_entry(entry_id="fl_none")) not in _fl_storage._DISK,
    f"{_fl_no}",
)


async def _fl_view():
    hass, entry = _FlHass({"binary_sensor.alarm": _fl_state("off", 0)}), _fl_entry(entry_id="fl_view")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({_FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.alarm"}))
    await _fl_fire(hass, "binary_sensor.alarm", "on", 60)
    await _fl_fire(hass, "binary_sensor.alarm", "off", 90)
    rec = _fl._RECORDS[entry]
    rec.log.episodes.append([int(_FL_T0.timestamp()) + 100, int(_FL_T0.timestamp()) + 160, "Pumphouse", False])
    rec.log.codes["Pumphouse"] = [1, 60, int(_FL_T0.timestamp()) + 160]
    return _fl.diagnostics_view(entry)


_fl_v = _fl_aio.run(_fl_view())
_fl_private = frozenset(_fl_diag._private_values([{_FL_CONF_NAME: "Pumphouse"}, {}]))
_fl_red = _fl_diag._without_values({"fault_log": _fl_v}, _fl_private)["fault_log"]
R.check(
    "the flag slot's section: source flag, the 30 s row with a null code, newest last; a code text "
    "equal to the entry's name comes out redacted, row and tally key alike, while E-codes are kept",
    _fl_v["source"] == "flag" and _fl_v["entities"] == ["binary_sensor.alarm"]
    and _fl_v["episodes"][0]["seconds"] == 30 and _fl_v["episodes"][0]["code"] is None
    and _fl_v["episodes"][0]["start"] == _fl_dt.fromtimestamp(_FL_T0.timestamp() + 60, _fl_tz.utc).isoformat()
    and len("Pumphouse") >= _fl_rd.LEAK_MIN_CHARS
    and _fl_red["episodes"][1]["code"] != "Pumphouse" and "Pumphouse" not in _fl_red["codes"]
    and _fl_v["open"] is None and _fl_v["dropped"] == 0 and set(_fl_v["codes"]) == {"Pumphouse"},
    f"{_fl_v} {_fl_red}",
)

async def _fl_bitmap():
    hass, entry = _FlHass({"sensor.fault_code": _fl_state("0", 0)}), _fl_entry(entry_id="fl_bitmap")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({_FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "sensor.fault_code"}))
    await _fl_fire(hass, "sensor.fault_code", "2080", 10)
    mid = list(_fl._RECORDS[entry].log.open or [])
    await _fl_fire(hass, "sensor.fault_code", "heating", 20)
    held = list(_fl._RECORDS[entry].log.open or [])
    await _fl_fire(hass, "sensor.fault_code", "0", 30)
    return mid, held, _fl.diagnostics_view(entry)


_fl_bm_mid, _fl_bm_held, _fl_bm = _fl_aio.run(_fl_bitmap())
_FL_S10 = int(_FL_T0.timestamp()) + 10
R.check(
    "a sensor fault slot reading a register: 2080 opens a 0x0820 row, heating mid-episode is no reading "
    "and leaves it open, 0 closes it after 20 s; the section names the source bitmap",
    _fl_bm_mid == _fl_bm_held == [_FL_S10, "0x0820"] and _fl_bm["source"] == "bitmap"
    and [(e["seconds"], e["code"]) for e in _fl_bm["episodes"]] == [(20, "0x0820")],
    f"{_fl_bm_mid} {_fl_bm_held} {_fl_bm}",
)

async def _fl_edges():
    hass, entry = _FlHass({"sensor.fd": _fl_state("OK", 0)}), _fl_entry(entry_id="fl_edges")
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
    rec = _fl._RECORDS[entry]
    rec.saved_at = _FL_CLOCK[0] - (_fl.SAVE_MIN_S - 1.0)
    _fl._request_save(rec)
    delays = [delay for delay, _a in getattr(hass, "timers", [])]

    class _Refusing:
        async def async_save(self, data):
            raise OSError("disk full")

    rec.store = _Refusing()
    await _fl._save(rec)
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping({}))
    return delays, _fl.diagnostics_view(entry)


_fl_edge_delays, _fl_edge_view = _fl_aio.run(_fl_edges())
R.check(
    "one second before the save window ends a change waits one second, never saves at once; a save that "
    "raises is logged, not raised; setting the entry up again with no fault slot drops the old record",
    _fl_edge_delays == [1.0] and _fl_edge_view is None,
    f"{_fl_edge_delays} {_fl_edge_view}",
)


async def _fl_v1(version):
    """A record an install saved at store ``version``, then a setup whose first read is the same code."""
    hass, entry = _FlHass({"sensor.fd": _fl_state("E5", 900)}), _fl_entry(entry_id=f"fl_v{version}")
    _fl_storage._DISK[_fl_key(entry)] = _fl_json.dumps(
        _fl.stored(_fl.Log(7, source="text", episodes=[[1, 2, "P3", False]], open=[100, "E5"],
                           codes={"P3": [1, 1, 2]})))
    _fl_storage._VERSIONS[_fl_key(entry)] = version
    await _fl.async_setup(hass, entry, _FlConfig.from_mapping(_FL_TEXT))
    log = _fl._RECORDS[entry].log
    await _fl.async_close(entry)
    return log.since_s, log.episodes, log.open, _fl_storage._VERSIONS[_fl_key(entry)]


_fl_v1_read = _fl_aio.run(_fl_v1(1))
_fl_v2_read = _fl_aio.run(_fl_v1(2))
R.check(
    "a fault record saved at store version 1 loads whole and saves back at 1: its row, its open E5 "
    "continued by an E5 read, its start; null control, a document stamped version 2 is refused, so the "
    "record starts afresh with the E5 opened at the read",
    _fl_v1_read == (7, [[1, 2, "P3", False]], [100, "E5"], 1)
    and _fl_v2_read[1] == [] and _fl_v2_read[2] == [int(_FL_T0.timestamp()) + 900, "E5"]
    and _fl_v2_read[0] != 7,
    f"v1={_fl_v1_read} v2={_fl_v2_read}",
)

_fl_now_real = _fl._now_s
_fl._now_s = lambda: 5000  # noqa: E731
_fl_entry_key = _fl_entry(entry_id="fl_skew")
try:
    _fl._RECORDS[_fl_entry_key] = _fl._Record(
        None, None, "text", ["sensor.fd"], _fl.Log(4000, source="text", open=[5300, "E5"]))
    _fl_skew = _fl.diagnostics_view(_fl_entry_key)["open"]
    _fl._RECORDS[_fl_entry_key].log.open = [4970, "E5"]
    _fl_skew_null = _fl.diagnostics_view(_fl_entry_key)["open"]
finally:
    _fl._now_s = _fl_now_real
R.check(
    "an open row stamped 300 s after the view's clock (a state's last_changed ahead of this host) shows "
    "0 open seconds, never a negative span; null control, one stamped 30 s before shows 30",
    _fl_skew["seconds"] == 0 and _fl_skew["code"] == "E5" and _fl_skew_null["seconds"] == 30,
    f"{_fl_skew} {_fl_skew_null}",
)

# 9: the prefill rows (the device route's roles are pinned in W1067-G7b-1's table above).
_fl_dev = {"sensor.rw_fault_description": FakeState("OK"), "binary_sensor.rw_fault_alarm": FakeState("off")}
_fl_dev_roles = {
    _FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: _fl_mp.ResolvedRole(("sensor.rw_fault_description",)),
    _FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: _fl_mp.ResolvedRole(("binary_sensor.rw_fault_alarm",)),
}
_fl_dev_snap = _fl_mp.snapshot(_fl_dev.get, _fl_dev_roles)
_fl_gchv_snap = _fl_mp.snapshot({"binary_sensor.hp_alarm": FakeState("off")}.get, _fl_mp.candidates("hp"))
_fl_set = {_FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.mine",
           _FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.mine"]}
R.check(
    "pre-fill: a signed Tuya device suggests a one-member text list and its fault binary sensor; a GCHV "
    "prefix suggests binary_sensor.<p>_alarm and no text slot; null controls, slots already set are not "
    "suggested, and a device whose records lack the signature resolves neither",
    {k: v for k, v in _fl_mp.infer(_fl_dev_snap, {}).items() if "fault" in k} == {
        _FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.rw_fault_description"],
        _FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.rw_fault_alarm"}
    and {k: v for k, v in _fl_mp.infer(_fl_gchv_snap, {}).items() if "fault" in k} == {
        _FL_C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_alarm"}
    and not any("fault" in k for k in _fl_mp.infer(_fl_dev_snap, _fl_set))
    and not any("fault" in k for k in _fl_dp.resolve(_fl_records(drop={
        f"{_FL_SLUG}_T4", f"{_FL_SLUG}_Tin", f"{_FL_SLUG}_night_mode", f"{_FL_SLUG}_DHWSET"}))),
    f"{_fl_mp.infer(_fl_dev_snap, {})} {_fl_mp.infer(_fl_gchv_snap, {})}",
)

# The entry's own path: setup subscribes, the download carries the section, unload saves.
async def _fl_entry_path(entry_id, options):
    hass = FakeHass({"sensor.fd": FakeState("E5")})
    _fl_seed_prices(hass)
    entry = FakeEntry(data=_FL_LC_DATA, options=options, entry_id=entry_id)
    await _fl_setup_entry(_fl_integ, hass, entry)
    diag = await _fl_diag.async_get_config_entry_diagnostics(hass, entry)
    unloaded = await _fl_unload_entry(_fl_integ, hass, entry)
    doc = _fl_json.loads(_fl_storage._DISK.get(_fl_key(entry), "null") or "null")
    return diag["coordinator"].get("fault_log", "missing"), unloaded, doc


_fl_ep_view, _fl_ep_ok, _fl_ep_doc = _fl_aio.run(
    _fl_entry_path("fl_entry", {_FL_C.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fd"]}))
_fl_ep_null = _fl_aio.run(_fl_entry_path("fl_entry_none", {}))
R.check(
    "through async_setup_entry: the download's coordinator.fault_log shows the open E5 read at setup, and "
    "async_unload_entry saves it; null control, an entry with no fault slot has a null section and no store",
    _fl_ep_ok and _fl_ep_view["source"] == "text" and _fl_ep_view["open"]["code"] == "E5"
    and (_fl_ep_doc or {}).get("data", _fl_ep_doc or {}).get("open", [None, None])[1] == "E5"
    and _fl_ep_null[0] is None and _fl_ep_null[1] and _fl_ep_null[2] is None,
    f"view={_fl_ep_view} doc={_fl_ep_doc} null={_fl_ep_null}",
)

# 10: a synthetic day (no install data): one multi-hour P3 and twelve sub-minute E5s.
_fl_day = [(0, ["OK"]), (2 * 3600, ["P3"]), (6 * 3600, ["OK"])]
for _fl_h in range(8, 20):
    _fl_day += [(_fl_h * 3600 + 600, ["E5"]), (_fl_h * 3600 + 640, ["OK"])]


def _fl_state_at(t):
    return next(s for at, s in reversed(_fl_day) if at <= t)


_fl_events = _fl_feed(_fl_day)
_fl_cycles = _fl_feed([(t, _fl_state_at(t)) for t in range(0, 86400, 1800)])
R.check(
    "a synthetic day of one 4-hour P3 and twelve 40-second E5s gives 13 rows and an E5 tally of 12; "
    "null control, sampling the same day once per 30-minute cycle, today's path, sees at most 2",
    len(_fl_events.episodes) == 13 and _fl_events.codes["E5"][0] == 12 and _fl_events.codes["P3"][1] == 4 * 3600
    and _fl_events.codes["E5"][2] == 19 * 3600 + 640
    and len(_fl_cycles.episodes) <= 2,
    f"events={len(_fl_events.episodes)} cycles={len(_fl_cycles.episodes)}",
)

# --- R10-DRAW-MAP-EVIDENCE part B (design/R10-DRAW-MAP-EVIDENCE at 9aa450f5,
# approved at design-verdict f10dd418, its notes r12 and r14 to r18, and the
# owner's rulings of 2026-11-14). This is the power-response sweep, armed only by its
# own button. It holds up to five levels of the band at one set-point each. Its
# intervals feed the map rows and, at the band top, the ceiling store, and
# nothing else; and the button arms the ceiling probe before the fit where
# the pump's top is unlearned. Synthetic fixtures throughout.
R.section("R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence")
# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
from profiles import solve_inputs  # noqa: E402
import numpy as np
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.sysid import (
    HousePlant,
    PHASE_ARMED,
    PHASE_DONE,
    SysIdConfig,
    SystemIdentification,
)
from heatpump_optimizer.thermal_model import (
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
_spread_prices = np.full(96, 1.80)
_spread_prices[np.arange(96) * 0.25 < 5] = 0.90
_spread_prices[(np.arange(96) * 0.25 >= 16) & (np.arange(96) * 0.25 < 20)] = 7.40
from datetime import datetime, timezone as _tz_wf
from types import SimpleNamespace as _PaNS  # noqa: E402
from harness import FakeEntry as _pa_entry  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
import asyncio as _cp_aio  # noqa: E402
from types import SimpleNamespace as _CpNS  # noqa: E402
from harness import FakeEntry as _CpEntry  # noqa: E402
from heatpump_optimizer import boost as _cp_boost  # noqa: E402
from heatpump_optimizer import coordinator as _cp_cmod  # noqa: E402
from heatpump_optimizer import draw_range as _cp_dr  # noqa: E402
from heatpump_optimizer import sysid as _cp_sid  # noqa: E402
_CP_T0 = datetime(2026, 1, 10, 23, 0, tzinfo=UTC)
_CP_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
_CP_LEAKY = _cp_sid.HousePlant(ua=0.35, capacity=12.0, gains=0.3)
_CP_TIGHT = _cp_sid.HousePlant(ua=0.12, capacity=4.0, gains=0.3)
_CP_WEE = _cp_sid.HousePlant(ua=0.05, capacity=1.2, gains=0.3)
def _cp_cfg(**kw):
    return _cp_sid.SysIdConfig(**kw)
_CP_COORD_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
_CP_PROBE_CFG = {
    "pump_duty_mode": "control", "space_setpoint_unit": "flow",
    "space_setpoint_entity": "number.water_set", "heat_pump_power_entity": "sensor.hp_power",
}
def _cp_coord(samples=482, **config):
    c = _cp_cmod.HeatPumpOptimizerCoordinator(FakeHass(), _CpEntry(data={**_CP_COORD_DATA, **config}))
    c._house_heat_loss_samples = samples
    with_config(c, {"system_identification_enabled": True})

    c.arm_system_identification()
    return c
def _cp_sysid_cycle(host):
    async def _unusable(hass, fn, *args):
        raise _cp_cmod.ProcessWorkerUnavailable("features: executor route")

    real, _cp_cmod._await_process = _cp_cmod._await_process, _unusable
    try:
        return _cp_aio.run(host._run_system_identification(np.array([1.0])))
    finally:
        _cp_cmod._await_process = real
_CPD_CAP = _CpNS(plan_writes_power=lambda: False)
def _cp_begin(house, cop=3.0, kind="fit"):
    s = _cp_sid.SystemIdentification(_cp_cfg())
    # The fit on an install that cannot probe: one that can arms the probe first.
    s.arm(_CP_T0, learner_samples=0 if kind == "fit" else 482, probe=None if kind == "fit" else _cp_dr.DrawRange())
    s.phase, s._baseline_temp = _cp_sid.PHASE_SETTLING, 21.0
    s._begin_step_phase(_CP_T0, 2.0, 5.0, cop, house)
    return s.phase == _cp_sid.PHASE_STEP, s._step_power, s.phase
class _CpOnCfg(dict):
    system_identification_enabled = True
import asyncio as _fb_aio  # noqa: E402
import random as _fb_random  # noqa: E402
from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
_FB_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=UTC)
_FB_SET = "number.fb_return_set"
_FB_RETURN = "sensor.fb_return"
_FB_IDS = __import__("itertools").count()
_FB_LIMIT_KEYS = ("space_setpoint_low_limit_entity", "space_setpoint_high_limit_entity")
_FB_LIMITS = ("sensor.fb_low_limit", "sensor.fb_high_limit")
class _FbCoord:
    """The published surface the arbiter reads, with the meter and defrost
    flag the simulation sets each pass."""

    def __init__(self, *, unit="return", power_entity=True, feedback=None, lift=0.5,
                 ceiling=32.0, plan_kw=0.53, step=0.1, mode=None, limits=(None, None)):
        self.hass = FakeHass({
            _FB_SET: FakeState("26.0", attributes={"min": 15, "max": 45, "step": step}),
            _FB_RETURN: FakeState("25.9", unit="°C"),
        })
        config = {
            "pump_duty_mode": "control", "space_setpoint_entity": _FB_SET,
            "space_setpoint_unit": unit, "heat_pump_return_temp_entity": _FB_RETURN,
            "flow_min_lift_k": lift, "flow_heat_c": ceiling,
        }
        # The controller's own limits on the set-point as sensors (a Luxtronik's
        # inputs 10104 and 10103): a FakeState, or a state string, per side.
        for key, entity, limit in zip(_FB_LIMIT_KEYS, _FB_LIMITS, limits):
            if limit is not None:
                config[key] = entity
                self.hass.states.set(entity, limit if isinstance(limit, FakeState)
                                     else FakeState(str(limit), unit="°C"))
        if power_entity:
            config["heat_pump_power_entity"] = "sensor.fb_power"
        if feedback is not None:
            config["space_setpoint_power_feedback"] = feedback
        self._config = EntryConfig.from_mapping(config)
        self._mode = mode or _PA_AUTO
        self._current_action = {"mode": "eco"}
        stamps = [_FB_T0 + timedelta(minutes=15 * i) for i in range(24)]
        plan = list(plan_kw) if isinstance(plan_kw, (list, tuple)) else [plan_kw] * 24
        self._optimization_result = _PaNS(
            timestamps=stamps, power_schedule=plan,
            dhw_power_schedule=[0.0] * 24, optimal_setpoints=[21.0] * 24)
        self._thermal_model = _PaNS(
            params=_PaNS(min_electrical_power=0.53), curve_flow_temp=lambda _o: 34.0)
        self._thermal_params = _PaNS(
            dhw_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=0.53, max_electrical_power=2.2)
        self._current_state = _PaNS(outdoor_temperature=4.0, room_temperature=21.0)
        # Weak-referenceable, as a real entry is: a space write arms off_restore.
        self.entry = _pa_entry(entry_id=f"fb{next(_FB_IDS)}")
        self.power = None
        self.defrosting = False

    def arbiter_inputs(self):
        return _fb_pa.ArbiterInputs(
            hass=self.hass, config=self._config, mode=self._mode,
            plan=self._optimization_result, plan_stale=False, entry_released=False,
            state=self._current_state, thermal=self._thermal_model,
            params=self._thermal_params, action=self._current_action,
            measured_power_kw=self.power, disinfecting=False, defrosting=self.defrosting)
def _fb_draw_kw(hz):
    return 0.0 if hz <= 0 else 0.5 + (hz - 26.0) * 0.0269
def _fb_sim(*, minutes=180, hyst=0.5, stop_hyst=None, clamp=(10.0, 50.0), revert_at=None,
            defrost=(), seed=7, **coord_kw):
    """Run the controller and the arbiter for ``minutes``; a dict of traces.

    One pass at each minute, plus a listener pass at a random second in about
    a third of the minutes; the physics steps every 10 s. ``revert_at`` (min)
    drops the register to 35.0 degC with the compressor still running (the
    SHI's 600 s volatility); ``defrost`` is a set of minutes the flag reads on.
    """
    rng = _fb_random.Random(seed)
    coord = _FbCoord(**coord_kw)
    held = _fb_pa.state_for(coord)
    held.loaded = True
    stop_hyst = hyst if stop_hyst is None else stop_hyst
    ret, reg, hz, prog = 25.9, 26.0, 0.0, 0.0
    starts, writes, trace, issues_seen = 0, [], [], []
    seen = 0
    for minute in range(minutes):
        passes = [0] + ([rng.randint(5, 55)] if rng.random() < 0.34 else [])
        for second in range(0, 60, 10):
            now = _FB_T0 + timedelta(minutes=minute, seconds=second)
            for at in passes:
                if second <= at < second + 10:
                    coord.power = round(_fb_draw_kw(hz), 3)
                    coord.defrosting = minute in defrost
                    coord.hass.states.get(_FB_RETURN).state = f"{ret:.2f}"
                    _fb_aio.run(_fb_pa._arbitrate(
                        coord, held, coord.arbiter_inputs(), "control",
                        now + timedelta(seconds=at - second)))
                    for _d, _s, data in coord.hass.services.calls[seen:]:
                        if (data or {}).get("entity_id") == _FB_SET:
                            sent = float(data["value"])
                            reg = min(max(sent, clamp[0]), clamp[1])
                            writes.append((minute, sent, round(ret, 2)))
                            coord.hass.states.get(_FB_SET).state = f"{reg:.1f}"
                    seen = len(coord.hass.services.calls)
                    if held.retry:
                        issues_seen.append(minute)
            if revert_at is not None and minute == revert_at and second == 0:
                reg = 35.0
                coord.hass.states.get(_FB_SET).state = "35.0"
            dt = 10.0 / 60.0
            if hz <= 0 and ret <= reg - hyst + 1e-9:
                hz, prog, starts = 52.0, 3.0, starts + 1
            elif hz > 0 and ret >= reg + stop_hyst - 1e-9:
                hz = 0.0
            elif hz > 0 and prog > 0:
                prog -= dt
            elif hz > 0:
                hz = min(max(hz + 0.9 * (reg - ret) * dt, 26.0), 90.0)
            ret += (25.0 + 3.0 * _fb_draw_kw(hz) - ret) * dt / 60.0
        run = held.feedback
        trace.append((minute, hz, _fb_draw_kw(hz), reg, ret,
                      None if run is None else run.start))
    return {"coord": coord, "held": held, "starts": starts, "writes": writes,
            "trace": trace, "issues": issues_seen}
import asyncio as _fb_aio  # noqa: E402
from types import SimpleNamespace as _DspNS  # noqa: E402
import heatpump_optimizer.optimizer as _dsp_om  # noqa: E402
from heatpump_optimizer import duty_legs as _dsp_dl, pump_arbiter as _dsp_pa  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _DspPlanner  # noqa: E402
from heatpump_optimizer.optimizer import (  # noqa: E402
    HeatPumpOptimizer as _DspOpt,
    OptimizationConfig as _DspCfg,
)
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel as _DspTM,
    ThermalParameters as _DspTP,
    ThermalState as _DspTS,
)
_DSP_STEPS = np.arange(96)
_DSP_PRICES = 1.3 + 0.9 * np.sin(2 * np.pi * (_DSP_STEPS - 30) / 96.0)
_DSP_PAIR, _DSP_OFF = (1.0, 0.0), (501.0, 0.0)
def _dsp_opt(pair=(0.0, 0.0), off=(0.0, 0.0), *, clamp=False, p_min=1.5, p_max=5.5, cyc=0.3,
             unlatched=(False, False)):
    params = _DspTP()
    params.mixing_valve_mode = "none"
    params.buffer_tank_volume = 750.0
    params.min_electrical_power, params.max_electrical_power = p_min, p_max
    params.dhw_enabled = True
    cfg = _DspCfg(clamp_planned_levels=clamp, cycling_cost=cyc)
    if pair is not None:
        cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = pair, off
        cfg.duty_switch_unlatched = unlatched
    return _DspOpt(_DspTM(params), cfg)
def _dsp_solve(pair=(0.0, 0.0), off=(0.0, 0.0), *, pins=None, legionella_h=20.0, out_mean=2.0,
               unlatched=(False, False), **install):
    """One full ``optimize``; the planner builds, the published simulation's
    inputs and the objective closures are recorded beside the result."""
    opt = _dsp_opt(pair, off, unlatched=unlatched, **install)
    seen = _DspNS(
        builds=[], sims=[], objectives=[], solves=[], solved=[], min_runs=[],
        energy=[None], vectors=[0], vectors_outside=[0], solving=[0], stages=[], opt=opt,
    )
    real_build, real_stage = _DspPlanner._build_dhw_requirements, _dsp_om._commit_runs
    real_sim, real_objectives = opt.model.simulate_trajectory_with_dhw, opt._solve_objectives
    real_solve, real_min_run = opt._solve_space, _DspPlanner._apply_dhw_min_run

    real_energy, real_vector = opt._energy_cost_fn, _dsp_om._stop_availability

    def solve_space(*args):
        seen.solves.append(args)
        seen.solving[0] += 1
        try:
            seen.solved.append(real_solve(*args))
        finally:
            seen.solving[0] -= 1
        return seen.solved[-1]

    def energy_cost_fn(*args):
        cost_of = real_energy(*args)

        def recorded(power):
            seen.energy[0] = np.array(power, float)
            return cost_of(power)
        return recorded

    def vector(*args):
        seen.vectors[0] += 1
        seen.vectors_outside[0] += not seen.solving[0]
        return real_vector(*args)

    def min_run(self, **kwargs):
        out = real_min_run(self, **kwargs)
        seen.min_runs.append((np.array(kwargs["plan"], float), np.array(out, float)))
        return out

    def build(self, h, **kwargs):
        out = real_build(self, h, **kwargs)
        seen.builds.append((kwargs, out, h, self))
        return out

    def sim(**kwargs):
        seen.sims.append(kwargs)
        return real_sim(**kwargs)

    def objectives(h):
        out = real_objectives(h)
        seen.objectives.append(out)
        return out

    def stage(*args):
        seen.stages.append((args, real_stage(*args)))
        return seen.stages[-1][1]

    opt.model.simulate_trajectory_with_dhw, opt._solve_objectives = sim, objectives
    opt._solve_space, opt._energy_cost_fn = solve_space, energy_cost_fn
    _dsp_om._stop_availability, _dsp_om._commit_runs = vector, stage
    _DspPlanner._build_dhw_requirements = build
    _DspPlanner._apply_dhw_min_run = min_run
    outdoor = out_mean + 3.0 * np.sin(2 * np.pi * (_DSP_STEPS - 50) / 96.0)
    try:
        seen.result = opt.optimize(inputs=solve_inputs(
            initial_state=_DspTS(
                room_temperature=20.5, upper_floor_temperature=20.5,
                lower_floor_temperature=20.5, slab_temperature=21.0,
                outdoor_temperature=float(outdoor[0]),
                buffer_tank_temperature=30.0, dhw_temperature=45.0,
                dhw_hours_since_legionella=legionella_h,
            ),
            prices=_DSP_PRICES, outdoor_temps=outdoor,
            start_time=datetime(2026, 1, 10, tzinfo=UTC), dhw_pins=pins,
        ))
    finally:
        _DspPlanner._build_dhw_requirements = real_build
        _DspPlanner._apply_dhw_min_run = real_min_run
        _dsp_om._stop_availability, _dsp_om._commit_runs = real_vector, real_stage
    seen.space = np.asarray(seen.result.power_schedule, float)
    seen.dhw = np.asarray(seen.result.dhw_power_schedule, float)
    seen.bans = [k["placement_ban"] for k, *_ in seen.builds if "placement_ban" in k]
    return seen
_dsp_pin = np.full(96, np.nan)
_dsp_pin[12] = 1.0
_dsp_leg = _dsp_solve(None, legionella_h=200.0, pins=_dsp_pin)
_dsp_leg_kw, (_dsp_leg_plan, _dsp_leg_req), _dsp_leg_h, _dsp_leg_planner = _dsp_leg.builds[0]
_dsp_g_step = int(_dsp_leg_plan.legionella_step)
_dsp_g_space = np.zeros(96)
_dsp_g_space[_dsp_g_step + 1 : _dsp_g_step + 3] = 3.0
_dsp_g_ban = _dsp_dl.switch_ban(_dsp_g_space, _DSP_PAIR, None)
_dsp_om._dhw_build = lambda *a, **k: (_dsp_leg_plan, _dsp_leg_req)
_dsp_g_half = np.full(96, np.nan)
_dsp_g_half[_dsp_g_ban & (np.asarray(_dsp_leg_plan.schedule, float) > 0)] = 0.5
_dsp_om._dhw_build = lambda *a, **k: (_dsp_leg_plan, _dsp_leg_req)
_dsp_g_trickle = np.asarray(_dsp_leg_plan.schedule, float).copy()
_dsp_g_trickle[_dsp_g_ban] = np.where(_dsp_g_trickle[_dsp_g_ban] > 0, 0.8, 0.0)
_dsp_om._dhw_build = lambda *a, **k: (
    _DspNS(schedule=_dsp_g_trickle, draw_rates=_dsp_leg_plan.draw_rates), _dsp_leg_req
)
_dsp_real_plans, _dsp_real_term = _dsp_om._relaxed_plans, _dsp_om._switch_cost_fn
_dsp_descents = []
_dsp_real_min = _dsp_om._multi_start_minimize
_dsp_caps, _dsp_call_caps = [], []
def _dsp_counted_plans(*args):
    """The real relaxed plans, their count and the caps their multi-starts ran under."""
    seen = len(_dsp_caps)
    out = _dsp_real_plans(*args)
    _dsp_descents.append(len(out[1]))
    _dsp_call_caps.append(tuple(_dsp_caps[seen:]))
    return out
def _dsp_capped_min(*args, **kw):
    _dsp_caps.append(kw.get("maxiter"))
    return _dsp_real_min(*args, **kw)
_dsp_om._relaxed_plans, _dsp_om._multi_start_minimize = _dsp_counted_plans, _dsp_capped_min
_dsp_marked = np.full(96, 0.5)
_dsp_om._commit_runs = lambda _opt, _h, scope, relaxed, *_rest: (relaxed[0], (*scope[:3], _dsp_marked))
import asyncio as _mr_aio  # noqa: E402
from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
from heatpump_optimizer import pump_arbiter as _mr_pa  # noqa: E402
from heatpump_optimizer import store as _mr_store  # noqa: E402
from dataclasses import replace as _mr_dc_replace  # noqa: E402
_MR_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=timezone.utc)
_MR_MIN0 = int(_MR_T0.timestamp() // 60)
def _mr_pass(minute, written=35.0, drawn=2.0, *, level=2.0, duty="space", origin="plan",
             inlet=30.0, defrost=False):
    return _mr_dr.PassRecord(
        _MR_T0 + timedelta(minutes=minute), written, 25.0, 45.0, 31.0, level, 0.5, 4.0, 45.0,
        inlet, drawn, 4.0, duty, "heat", defrost, origin)
_mr_plain = _mr_dr.DrawRange()
class _MrParams:
    min_electrical_power, max_electrical_power, flow_lift_power_floor_kw = 0.5, 4.0, 0.4
_mr_now = _MR_T0 + timedelta(hours=1)
from heatpump_optimizer import button as _sw_button  # noqa: E402
from heatpump_optimizer import sysid as _sw_sid  # noqa: E402
from heatpump_optimizer.thermal_model import FLOW_MIN_LIFT_K as _SW_LIFT  # noqa: E402
from heatpump_optimizer.thermal_model import flow_setpoint_for_level as _sw_map  # noqa: E402

_SW_T0 = datetime(2026, 1, 12, 23, 0, tzinfo=UTC)
_SW_S0 = _SW_T0.timestamp()
_SW_LEVELS = tuple((0, kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0))
_SW_HEAVY = HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
_SW_FLAT = np.full(96, 0.5)


def _sw_cfg(**kw):
    return _sw_sid.SysIdConfig(**kw)


def _sw_store(n, days_ago, source=_mr_dr.SOURCE_PROBE, kw=3.0):
    d = _mr_dr.DrawRange()
    for i in range(n):
        d.observe_ceiling(kw, _SW_S0 - days_ago * 86400.0 - (n - 1 - i) * 1800.0, source)
    return d


# The levels and the arm (sysid.armable, the one place a press becomes a kind).
R.check(
    "the sweep's levels are the band's five fractions in run order, low first; a "
    "band with no minimum drops the level the plan books as off; a fixed-speed "
    "band is one level",
    _sw_sid.SWEEP_FRACTIONS == (0.0, 0.5, 0.25, 1.0, 0.75)
    and _sw_sid.sweep_levels_kw(1.0, 4.0) == (1.0, 2.5, 1.75, 4.0, 3.25)
    and _sw_sid.sweep_levels_kw(0.0, 4.0) == (2.0, 1.0, 4.0, 3.0)
    and _sw_sid.sweep_levels_kw(3.0, 3.0) == (3.0,),
    f"{_sw_sid.sweep_levels_kw(1.0, 4.0)} {_sw_sid.sweep_levels_kw(0.0, 4.0)}",
)
_sw_unasked = {
    _sw_sid.armable(_sw_cfg(), _SW_T0, last, samples, probe, None)[0]
    for last in (None, _SW_T0 - timedelta(days=3))
    for samples in (150, 482)
    for probe in (None, _mr_dr.DrawRange(), _sw_store(12, 31), _sw_store(4, 3))
}
_sw_asked = _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS)
R.check(
    "no press but the sweep button's arms a sweep: over 16 arms without its levels "
    "the kind is the fit, the probe or none; with them it is the sweep, on a house "
    "converged or not, and its reason is the upper cost bound, every level at the "
    "band top (5 x 0.5 h x 4.0 kW)",
    _sw_unasked == {"fit", "ceiling_probe", None}
    and _sw_asked[0] == _sw_sid.KIND_SWEEP == "power_sweep"
    and _sw_asked[1].startswith("up to 10.0 kWh (5 levels of 30 minutes at the 4.0 kW band top)")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(12, 1), _SW_T0, _SW_LEVELS)[0] == "power_sweep"
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None,
                        ((0, 1.0), (0, 4.0), (0, 2.5)))[1].startswith("up to 6.0 kWh (3 levels"),
    f"{_sw_unasked} {_sw_asked}",
)
R.check(
    "a sweep is refused, with the reason, where the install has no metered flow "
    "set-point, and where the band holds fewer than two levels (one refuses, two arm)",
    _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, None, None, _SW_LEVELS)
    == (None, "no metered flow set-point to sweep")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS[:1])
    == (None, "the configured power band is too narrow to sweep")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS[:2])[0] == "power_sweep",
)
# [CE] 2 (owner ruling S3): the probe before the fit where the top is unlearned.
_sw_ce = {
    "unlearned": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None),
    "no probe": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, None, None),
    "learned": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(12, 31), None),
    "learned, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(12, 1), None),
    "unlearned, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(4, 3), None),
    "unlearned, due": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(4, 7), None),
    "converged, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 3), None),
    "attempt": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), _SW_T0 - timedelta(days=3)),
}
R.check(
    "[CE] 2: an unconverged house whose pump's top is unlearned arms the probe first, "
    "with the reason; only unlearned, capable and clock-allowed moves -- with no "
    "probe install (null), a learned top, or the probe's clock waiting, the fit arms "
    "as before, naming the probe's wait where there is one",
    _sw_ce["unlearned"] == ("ceiling_probe", "the pump's top is not learned yet")
    and _sw_ce["unlearned, due"] == ("ceiling_probe", "the pump's top is not learned yet")
    and _sw_ce["no probe"] == ("fit", "") and _sw_ce["learned"] == ("fit", "")
    and _sw_ce["learned, waits"] == ("fit", "the ceiling probe ran 1.0 days ago, waiting for the 30 day minimum")
    and _sw_ce["unlearned, waits"] == ("fit", "the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum")
    and _sw_ce["attempt"] == ("fit", "the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum")
    and _sw_ce["converged, waits"] == (
        None, "house already converged; the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum"),
    f"{_sw_ce}",
)
# r14: the probe's clock reads probe rows only; the lapse and the solve band read every row.
_sw_mixed = _sw_store(11, 50)
_sw_mixed.observe_ceiling(3.0, _SW_S0 - 86400.0, _mr_dr.SOURCE_SWEEP)
_sw_only = _sw_store(12, 1, _mr_dr.SOURCE_SWEEP)
_sw_over = _sw_store(6, 2)
for _sw_i in range(6):
    _sw_over.observe_ceiling(3.0, _SW_S0 - 3600.0, _mr_dr.SOURCE_SWEEP)
_sw_over_n = len(_sw_over.ceiling)
for _sw_i in range(_mr_dr.CEILING_OVERDRAWS):
    _sw_over.observe(4.0, 4.0, 1.0, 5.0, (55.0, 55.0))
R.check(
    "r14: twelve sweep-only samples learn a top and leave the probe's clock unset, so "
    "a sweep sample never postpones a probe (four sweep samples a day old still arm "
    "it, four probe samples a day old do not); the lapse runs from the newest sample "
    "of either source; and an overdraw clears both sources alike",
    _sw_only.learned_max_kw(_SW_S0) == 3.0 and _sw_only.probe_since() is None
    and _sw_only.ceiling_since() == _SW_S0 - 86400.0
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 1, _mr_dr.SOURCE_SWEEP), None)[0] == "ceiling_probe"
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 1), None)[0] is None
    and _sw_mixed.learned_max_kw(_SW_S0) == 3.0 and _sw_store(11, 50).learned_max_kw(_SW_S0) is None
    and _sw_mixed.probe_since() == _SW_S0 - 50 * 86400.0
    and _sw_mixed.ceiling_since() == _SW_S0 - 86400.0
    and _sw_over_n == 12 and len(_sw_over.ceiling) == 0,
    f"{_sw_only.probe_since()} {_sw_mixed.probe_since()} {len(_sw_over.ceiling)}",
)
_sw_src_doc = _sw_mixed.as_dict()
_sw_src_back = _mr_dr.DrawRange.from_dict(_sw_src_doc)
R.check(
    "the ceiling row's source: a sweep's is a third cell, a probe's row keeps its two "
    "(a store with no sweep is unchanged); a two-cell row reads the probe's, an "
    "unknown source is dropped alone, and store.DOMAINS declares the cell",
    _sw_src_doc["ceiling"][0] == [3.0, _SW_S0 - 50 * 86400.0 - 18000.0]
    and _sw_src_doc["ceiling"][-1] == [3.0, _SW_S0 - 86400.0, "sweep"]
    and [c[2] for c in _sw_src_back.ceiling] == ["probe"] * 11 + ["sweep"]
    and list(_sw_src_back.ceiling) == list(_sw_mixed.ceiling)
    and [c[2] for c in _mr_dr.DrawRange.from_dict(
        {"ceiling": [[3.0, 1.0], [3.0, 2.0, "x"], [3.0, 3.0, "sweep"]]}).ceiling] == ["probe", "sweep"]
    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": _sw_src_doc}}) == []
    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": {
        **_sw_src_doc, "ceiling": [[3.0, 1.0, 7]]}}}) == ["accuracy/draw/ceiling/0/2"],
    f"{_sw_src_doc['ceiling'][-2:]}",
)


def _sw_arm(samples=150, probe=True, sweep=None, **cfg):
    s = _sw_sid.SystemIdentification(_sw_cfg(**cfg))
    before = s.result
    probe = _mr_dr.DrawRange() if probe is True else probe or None
    return s, s.arm(_SW_T0, learner_samples=samples, probe=probe, sweep=sweep), before


_sw_a_probe, _sw_a_fit, _sw_a_none, _sw_a_sweep = (
    _sw_arm(), _sw_arm(probe=_sw_store(4, 3)), _sw_arm(probe=False), _sw_arm(sweep=_SW_LEVELS))
R.check(
    "what the button says: the armed result names the kind and why (the probe first, "
    "the fit beside the probe's wait, the sweep with its cost bound); an install that "
    "cannot probe arms the fit and its result is the object it was (null)",
    all(a[1] for a in (_sw_a_probe, _sw_a_fit, _sw_a_none, _sw_a_sweep))
    and _sw_a_probe[0].result.reason == "armed the ceiling probe: the pump's top is not learned yet"
    and _sw_a_fit[0].result.reason
    == "armed the fit: the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum"
    and (_sw_a_none[0].kind, _sw_a_none[0].result) == ("fit", _sw_a_none[2])
    and _sw_a_none[0].result is _sw_a_none[2]
    and _sw_a_sweep[0].result.reason.startswith("armed the power-response sweep: up to 10.0 kWh")
    and _sw_a_sweep[0].result.completed is False and _sw_a_sweep[0].kind == "power_sweep"
    and _sw_a_sweep[0]._sweep == _SW_LEVELS and _sw_a_probe[0]._sweep == (),
    f"{_sw_a_probe[0].result.reason!r} {_sw_a_fit[0].result.reason!r} {_sw_a_sweep[0].result.reason!r}",
)
_sw_two = ThermalParameters(two_zone_enabled=True)
R.check(
    "a sweep arms on the probe's branch: no slab identifiability gate, no slab pair, "
    "and a two-zone plant kept for the comfort prediction",
    (lambda s: s.arm(_SW_T0, plant=_sw_two, learner_samples=150, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
     and s._slab_pair is None and s._two_zone_plant is not None)(_sw_sid.SystemIdentification(_sw_cfg())),
)

# The comfort pre-check (r12): every level at the band top, and every level at none.
_sw_cc = lambda house, outdoor, top, most=5: _sw_sid.sweep_level_count(  # noqa: E731
    house, None, 21.0, outdoor, top, _sw_cfg(), most)
_sw_one = lambda house, outdoor, q, k: _sw_sid._predict_step_excursion_plant(  # noqa: E731
    house, 21.0, outdoor, q, k * 0.5, 2.0)[0]
R.check(
    "the sweep's comfort bound, both sides: on the leaky house at -5 degC five levels "
    "at the band top fit 0.8 K but five with no heat do not, so four run (r12's zero "
    "lower bound); on the tight house five with no heat fit but five at the top do "
    "not, so three run; the heavy house runs five",
    _sw_cc(_CP_LEAKY, -5.0, 12.0) == 4 and _sw_one(_CP_LEAKY, -5.0, 12.0, 5) <= 0.8 < _sw_one(_CP_LEAKY, -5.0, 0.0, 5)
    and _sw_cc(_CP_TIGHT, -5.0, 12.0) == 3 and _sw_one(_CP_TIGHT, -5.0, 0.0, 5) <= 0.8 < _sw_one(_CP_TIGHT, -5.0, 12.0, 5)
    and _sw_cc(_SW_HEAVY, 2.0, 12.0) == 5,
    f"{_sw_cc(_CP_LEAKY, -5.0, 12.0)} {_sw_cc(_CP_TIGHT, -5.0, 12.0)}",
)
R.check(
    "the count never exceeds the levels on offer, and under two it is None: the wee "
    "house fits none, and no house fits a sweep of one",
    _sw_cc(_SW_HEAVY, 2.0, 12.0, 3) == 3 and _sw_cc(_SW_HEAVY, 2.0, 12.0, 2) == 2
    and _sw_cc(_SW_HEAVY, 2.0, 12.0, 1) is None and _sw_cc(_CP_WEE, 2.0, 15.0) is None,
)
R.check(
    "a two-zone plant is predicted on its own model under the two-zone headroom",
    _sw_sid._whole_bound(_sw_cfg(), None) == (0.8, None)
    and _sw_sid._whole_bound(_sw_cfg(), _sw_two)[0] == 0.8 - _sw_sid.TWO_ZONE_SIZING_HEADROOM_C
    and _sw_sid._whole_bound(_sw_cfg(), _sw_two)[1].params is _sw_two,
)

# The hour, the price and the start gate.
_SW_SPIKE = np.where(np.arange(96) == 5, 2.0, 0.5)
R.check(
    "the cheap night cycles from now: twelve from 23:00 on a flat horizon or with "
    "none, three from 03:30; a dear quarter in the third half hour leaves two, and "
    "counted from the fourth it leaves the nine after it; a horizon that ends leaves "
    "the cycles it covers whole",
    _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT) == 12
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, None) == 12
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0.replace(hour=3, minute=30), _SW_FLAT) == 3
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0.replace(hour=12), _SW_FLAT) == 0
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE) == 2
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE, 3) == 9
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT, 11) == 1
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT, 12) == 0
    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, np.full(5, 0.5)) == 2
    and _sw_sid.cheap_night_cycles(_sw_cfg(start_hour=0, end_hour=24), _SW_T0, _SW_FLAT) == 48,
    f"{_sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE)}",
)
_sw_gate = lambda at, horizon: _sw_sid._sweep_start_refusal(_sw_cfg(), at, horizon)  # noqa: E731
R.check(
    "the sweep's start gate: two levels must fit the cheap night hours left once the "
    "settle and the cycle after it are over (02:30 starts, 03:00 does not); a dear "
    "quarter in the second level's half hour defers, one during the settle or in the "
    "third level's does not",
    _sw_gate(_SW_T0, _SW_FLAT) is None
    and _sw_gate(_SW_T0.replace(hour=2, minute=30), _SW_FLAT) is None
    and _sw_gate(_SW_T0.replace(hour=3), _SW_FLAT) == "too few cheap night hours are left for a sweep"
    and _sw_gate(_SW_T0, np.where(np.arange(96) == 8, 2.0, 0.5))
    == "too few cheap night hours are left for a sweep"
    and _sw_gate(_SW_T0, _SW_SPIKE) is None
    and _sw_gate(_SW_T0, np.where(np.arange(96) == 10, 2.0, 0.5)) is None,
)


def _sw_at(kind, phase, band, calls=None):
    s = _sw_sid.SystemIdentification(_sw_cfg())
    s.kind, s.phase = kind, phase

    def read():
        if calls is not None:
            calls.append(kind)
        return band

    return _sw_sid.sweep_hold_reason(s, read)


_sw_band_reads = []
R.check(
    "the sweep's hold on the water: armed or settling, a band of 8 K passes and one "
    "under it reads 'the water is too warm for a sweep'; with no band read it says "
    "so; once the levels run, and for any other kind, nothing is held and the band is "
    "not even read",
    _sw_at("power_sweep", _sw_sid.PHASE_ARMED, 8.0) is None
    and _sw_at("power_sweep", _sw_sid.PHASE_ARMED, 7.9) == _sw_sid.SWEEP_WARM_REASON
    == "the water is too warm for a sweep"
    and _sw_at("power_sweep", _sw_sid.PHASE_SETTLING, 7.9) == _sw_sid.SWEEP_WARM_REASON
    and _sw_at("power_sweep", _sw_sid.PHASE_SETTLING, 8.0) is None
    and _sw_at("power_sweep", _sw_sid.PHASE_ARMED, None) == "no flow set-point band is read"
    and all(_sw_at("power_sweep", phase, 1.0, _sw_band_reads) is None for phase in (
        _sw_sid.PHASE_STEP, _sw_sid.PHASE_DONE, _sw_sid.PHASE_ABORTED, _sw_sid.PHASE_IDLE))
    and all(_sw_at(kind, _sw_sid.PHASE_ARMED, 1.0, _sw_band_reads) is None for kind in ("fit", "ceiling_probe"))
    and _sw_band_reads == [],
    f"{_sw_band_reads}",
)


def _sw_run(prices=_SW_FLAT, price=0.5, band=20.0, cycles=10, at=_SW_T0, house=_SW_HEAVY, levels=_SW_LEVELS,
            sweep=True, **cfg):
    """An armed sweep (or, ``sweep`` False, a probe) stepped ``cycles`` times;
    ``prices``, ``price`` and ``band`` may be callables of the cycle index."""
    s = _sw_sid.SystemIdentification(_sw_cfg(**cfg))
    s.arm(at, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=levels if sweep else None)
    call = lambda v, k: v(k) if callable(v) else v  # noqa: E731
    out = []
    for k in range(cycles):
        # The coordinator's order: the hold first, then the step.
        why = _sw_sid.sweep_hold_reason(s, lambda: call(band, k))
        if why is not None:
            s.stand_down(why)
        out.append(None if why is not None else s.step(
            at + timedelta(minutes=30 * k), 21.0, 2.0, call(price, k), call(prices, k), 482, 4.0,
            cop=3.0, plan_power_kw=2.0, house=house))
    return s, out


_sw_full, _sw_full_out = _sw_run()
R.check(
    "a sweep night on a flat price (owner ruling S1): it settles an hour on the plan, "
    "commands its five levels for one cycle each in run order, then hands back to the "
    "plan; it fits and adopts nothing, never sets the fit's last run or the probe's "
    "clock, and its outcome counts the levels held",
    _sw_full_out == [None, None, None, 1.0, 2.5, 1.75, 4.0, 3.25, None, None]
    and _sw_full.phase == _sw_sid.PHASE_DONE and _sw_full.result.completed is False
    and _sw_full.result.reason
    == "power-response sweep held 5 of 5 levels; per-level yield in the draw diagnostics"
    and _sw_full.last_run is None and _sw_full.probe_run is None and _sw_full.held is None
    and _sw_full.as_dict()["kind"] == "power_sweep",
    f"{_sw_full_out} {_sw_full.result.reason!r}",
)
_sw_probe_flat, _sw_probe_flat_out = _sw_run(sweep=False)
R.check(
    "null: the same flat night arms a probe that never starts (only the probe "
    "refuses a flat price)",
    _sw_probe_flat.kind == "ceiling_probe" and _sw_probe_flat.phase == _sw_sid.PHASE_ARMED
    and _sw_probe_flat_out == [None] * 10,
)


def _sw_starve(prices, house, max_kw, nights=2):
    """[CE] 2's precondition (fix review of #3933): presses on an unconverged
    house with an unlearned top, one per night, each night stepped ten cycles;
    the kind, phase and reason each press ends in."""
    s, store, out = _sw_sid.SystemIdentification(_sw_cfg()), _mr_dr.DrawRange(), []
    for night in range(nights):
        at = _SW_T0 + timedelta(days=night)
        s.arm(at, learner_samples=150, probe=store)
        for k in range(10):
            s.step(at + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, prices, 150, max_kw,
                   cop=3.0, plan_power_kw=2.0, house=house)
        out.append((s.kind, s.phase, s.result.reason))
    return out


_SW_SPREAD = np.linspace(0.5, 2.0, 96)
_SW_LIGHT = HousePlant(ua=0.10, capacity=1.5, gains=0.3)
_sw_starved = {
    "flat": _sw_starve(_SW_FLAT, _SW_HEAVY, 4.0),
    "no step": _sw_starve(_SW_SPREAD, _SW_LIGHT, 8.0),
    "spread": _sw_starve(_SW_SPREAD, _SW_HEAVY, 4.0, nights=1),
}
R.check(
    "[CE] 2's precondition: a probe-first arm that cannot learn the top hands the next "
    "press to the fit -- on a flat price the armed probe stands down at its first night "
    "cycle, where no two-cycle step fits it aborts as before -- and the next press runs "
    "the fit; null, a spread price on the heavy house runs the probe itself",
    _sw_starved["flat"][0] == ("ceiling_probe", _sw_sid.PHASE_ABORTED,
                               "a flat price has no cheap hour to probe in; the next press arms the fit")
    and _sw_starved["flat"][1][:2] == ("fit", _sw_sid.PHASE_RELAX)
    and _sw_starved["no step"][0] == ("ceiling_probe", _sw_sid.PHASE_ABORTED,
                                      "no probe step of two cycles fits within the comfort bound")
    and _sw_starved["no step"][1][0] == "fit" and _sw_starved["no step"][1][1] != _sw_sid.PHASE_ARMED
    and _sw_starved["spread"] == [("ceiling_probe", _sw_sid.PHASE_DONE, "ceiling probe ran 2.0 h at 4.00 kW")],
    f"{_sw_starved}",
)
R.check(
    "[CE] 2's precondition, the arm: a missed probe skips the probe-first arm only while "
    "the fit may arm; a fit armed since clears it, and with the fit waiting or the house "
    "converged the probe arms on its clock as before",
    _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, probe_missed=True) == ("fit", "")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _mr_dr.DrawRange(), None, probe_missed=True)
    == ("ceiling_probe", "")
    and _sw_sid.armable(_sw_cfg(), _SW_T0, _SW_T0 - timedelta(days=1), 150, _mr_dr.DrawRange(), None,
                        probe_missed=True) == ("ceiling_probe", ""),
    "",
)
_sw_cleared = _sw_sid.SystemIdentification(_sw_cfg())
_sw_cleared.probe_missed = True
_sw_cleared.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
_sw_cleared_kind = _sw_cleared.kind
_sw_cleared.phase = _sw_sid.PHASE_IDLE
_sw_cleared.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
R.check(
    "a press after the fit armed tries the probe first again (the miss is cleared by "
    "the fit's arm, not by time)",
    (_sw_cleared_kind, _sw_cleared.kind, _sw_cleared.probe_missed) == ("fit", "ceiling_probe", False),
    f"{_sw_cleared_kind} {_sw_cleared.kind} {_sw_cleared.probe_missed}",
)
_sw_warm, _sw_warm_out = _sw_run(band=6.0, cycles=3)
_sw_cooled, _sw_cooled_out = _sw_run(band=lambda k: 6.0 if k < 2 else 20.0, cycles=4)
R.check(
    "an armed sweep on water too warm stays armed and publishes the reason as its "
    "hold; once the band opens it starts and the hold clears",
    _sw_warm.phase == _sw_sid.PHASE_ARMED and _sw_warm.held == "the water is too warm for a sweep"
    and _sw_warm_out == [None] * 3 and _sw_warm.as_dict()["held"] == _sw_warm.held
    and _sw_cooled.phase == _sw_sid.PHASE_SETTLING and _sw_cooled.held is None,
    f"{_sw_warm.phase} {_sw_warm.held!r} / {_sw_cooled.phase} {_sw_cooled.held!r}",
)
_sw_stale = _sw_sid.SystemIdentification(_sw_cfg())
_sw_stale.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
_sw_stale.stand_down("an open window")
_sw_stale.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
_sw_stale_noon = (_sw_stale.phase, _sw_stale.held)
_sw_stale.step(_SW_T0.replace(hour=3), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
_sw_stale_probe = _sw_sid.SystemIdentification(_sw_cfg())
_sw_stale_probe.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange())
_sw_stale_probe.stand_down("an open window")
_sw_stale_probe.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
R.check(
    "an armed sweep's hold is the cycle's own: a cycle nothing stood down clears an "
    "earlier hold while the hour is wrong, and at 03:00 names the short night; a "
    "probe's hold is untouched by this (as before)",
    _sw_stale_noon == (_sw_sid.PHASE_ARMED, None)
    and (_sw_stale.phase, _sw_stale.held) == (_sw_sid.PHASE_ARMED, "too few cheap night hours are left for a sweep")
    and _sw_stale_probe.held == "an open window",
    f"{_sw_stale_noon} {_sw_stale.held!r} {_sw_stale_probe.held!r}",
)
_sw_r15, _sw_r15_out = _sw_run(band=lambda k: 20.0 if k < 2 else 7.0)
_sw_running, _sw_running_out = _sw_run(band=lambda k: 20.0 if k < 3 else 2.0)
R.check(
    "r15: the band is read through the settle, to the cycle that maps the levels; "
    "collapsed there, the sweep ends with the reason and commands nothing; collapsed "
    "only once the levels run (the water has warmed under a held floor), it runs on",
    _sw_r15.phase == _sw_sid.PHASE_ABORTED and _sw_r15.result.reason == "the water is too warm for a sweep"
    and _sw_r15_out == [None] * 10 and _sw_running_out == _sw_full_out,
    f"{_sw_r15.phase} {_sw_r15.result.reason!r}",
)
_sw_late, _sw_late_out = _sw_run(at=_SW_T0.replace(hour=2) + timedelta(days=1), cycles=8)
_sw_edge, _sw_edge_out = _sw_run(at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), cycles=6)
R.check(
    "r15: the levels are cut to the cheap night cycles left after the settle: armed at "
    "02:00 three levels run (03:30 to 05:00), those first in run order since none "
    "holds a row; armed at 02:30 two do",
    _sw_late_out == [None, None, None, 1.0, 2.5, 1.75, None, None]
    and _sw_late.result.reason.startswith("power-response sweep held 3 of 3 levels")
    and _sw_edge_out == [None, None, None, 1.0, 2.5, None],
    f"{_sw_late_out} {_sw_edge_out}",
)
_sw_short, _ = _sw_run(prices=lambda k: _SW_FLAT if k < 2 else np.where(np.arange(96) == 4, 2.0, 0.5), cycles=4)
_sw_cold, _ = _sw_run(house=_CP_WEE, cycles=4)
R.check(
    "after the settle a sweep with under two cheap cycles left, or one no two levels "
    "of which fit the comfort bound, aborts with its own reason",
    _sw_short.phase == _sw_sid.PHASE_ABORTED
    and _sw_short.result.reason == "too few cheap night hours are left for a sweep"
    and _sw_cold.phase == _sw_sid.PHASE_ABORTED
    and _sw_cold.result.reason == "no sweep fits within the comfort bound",
    f"{_sw_short.result.reason!r} {_sw_cold.result.reason!r}",
)
_sw_dear, _sw_dear_out = _sw_run(price=lambda k: 0.5 if k < 5 else 1.5,
                                 prices=lambda k: _SW_FLAT if k < 5 else np.linspace(0.5, 2.0, 96))
_sw_unpriced, _sw_unpriced_out = _sw_run(price=lambda k: 0.5 if k < 6 else None)
_sw_noon, _ = _sw_run(cycles=5)
_sw_noon_kept = _sw_sid._sweep_level(_sw_noon, _SW_T0.replace(hour=12), 1.5, 0.5, _SW_FLAT)
R.check(
    "at a level boundary the hour and the price are read again: a price past the "
    "cutoff before the third level ends the sweep with two held, a price gone unread "
    "before the fourth with three, and an hour outside the night window ends it too; "
    "nothing is aborted and the levels held are counted",
    _sw_dear_out == [None, None, None, 1.0, 2.5, None, None, None, None, None]
    and _sw_dear.phase == _sw_sid.PHASE_DONE
    and _sw_dear.result.reason.startswith("power-response sweep held 2 of 5 levels")
    and _sw_unpriced_out == [None, None, None, 1.0, 2.5, 1.75, None, None, None, None]
    and _sw_unpriced.phase == _sw_sid.PHASE_DONE
    and _sw_unpriced.result.reason.startswith("power-response sweep held 3 of 5 levels")
    and _sw_noon_kept is False and _sw_noon.phase == _sw_sid.PHASE_DONE
    and _sw_noon.result.reason.startswith("power-response sweep held 2 of 5 levels"),
    f"{_sw_dear_out} {_sw_dear.result.reason!r} / {_sw_unpriced_out} / {_sw_noon.result.reason!r}",
)


def _sw_level_at(elapsed_h):
    s = _sw_sid.SystemIdentification(_sw_cfg())
    s.kind, s._sweep = _sw_sid.KIND_SWEEP, ((0, 1.0), (0, 2.5))
    try:
        return _sw_sid._sweep_level(s, _SW_T0, elapsed_h, 0.5, _SW_FLAT), s._step_power, s.phase
    except IndexError as err:
        return f"IndexError: {err}"


_sw_lv = {h: _sw_level_at(h) for h in (0.0, 0.1, _sw_sid.CYCLE_HOURS, 2 * _sw_sid.CYCLE_HOURS,
                                         3 * _sw_sid.CYCLE_HOURS, 9 * _sw_sid.CYCLE_HOURS)}
R.check(
    "a sweep's level index is clamped at both ends of its run: a pass at or minutes "
    "into the step, before the first boundary, holds the first level (not the last), "
    "and a tick landing a cycle or more past the last level holds the last one, still "
    "running, rather than indexing past the levels",
    _sw_lv[0.0][:2] == _sw_lv[0.1][:2] == _sw_lv[_sw_sid.CYCLE_HOURS][:2] == (True, 1.0)
    and _sw_lv[2 * _sw_sid.CYCLE_HOURS][:2] == (True, 2.5)
    and _sw_lv[3 * _sw_sid.CYCLE_HOURS][:2] == _sw_lv[9 * _sw_sid.CYCLE_HOURS][:2] == (True, 2.5)
    and all(v[2] != _sw_sid.PHASE_DONE for v in _sw_lv.values()),
    f"{_sw_lv}",
)
_sw_first_dear, _sw_first_dear_out = _sw_run(price=lambda k: 0.5 if k < 3 else 1.5,
                                             prices=lambda k: _SW_FLAT if k < 3 else np.linspace(0.5, 2.0, 96),
                                             cycles=5)
R.check(
    "the first level runs on the start's own judgement: a price that turned dear by "
    "its command still holds it, and the second boundary ends the sweep with one",
    _sw_first_dear_out == [None, None, None, 1.0, None]
    and _sw_first_dear.result.reason.startswith("power-response sweep held 1 of 5 levels"),
    f"{_sw_first_dear_out}",
)
_sw_rows = tuple((rows, kw) for rows, kw in zip((2, 0, 1, 3, 0), _sw_sid.sweep_levels_kw(1.0, 4.0)))
_sw_pick, _sw_pick_out = _sw_run(levels=_sw_rows, at=_SW_T0.replace(hour=2) + timedelta(days=1), cycles=8)
R.check(
    "successive presses complete the set: of three levels the night admits, the three "
    "holding the fewest rows at the arm run (2.5, 1.75 and 3.25 kW; the bottom and "
    "the top, with 2 and 3 rows, wait), still in run order",
    _sw_pick_out == [None, None, None, 2.5, 1.75, 3.25, None, None]
    and _sw_pick._sweep == ((0, 2.5), (1, 1.75), (0, 3.25)),
    f"{_sw_pick_out} {_sw_pick._sweep}",
)
_sw_p_run, _ = _sw_run(prices=np.linspace(0.5, 2.0, 96), sweep=False)
R.check(
    "a probe's outcome is worded as before, and its step power is not the sweep's to set",
    _sw_p_run.result.reason == "ceiling probe ran 2.0 h at 4.00 kW" and _sw_p_run.probe_run is not None,
    f"{_sw_p_run.result.reason!r}",
)
_sw_act = _sw_sid.override_action(
    {"power": 2.0, "dhw_power": 1.0, "mode": "eco", "space_reason": "cheap", "dhw_reason": "cheap"},
    3.25, "power_sweep", 4.0)
R.check(
    "the experiment's action has one owner: the plan's action with the command, its "
    "normalised power, the supply it books, the experiment's mode, its kind, and the "
    "experiment as both channels' reason; a zero command books the supply off and a "
    "zero band top does not divide by zero",
    _sw_act == {"power": 3.25, "dhw_power": 1.0, "mode": "system_identification", "kind": "power_sweep",
                "power_normalized": 0.8125, "heat_pump_on": True,
                "space_reason": "system_identification", "dhw_reason": "system_identification"}
    and _sw_sid.override_action({}, 0.0, "fit", 4.0)["heat_pump_on"] is False
    and _sw_sid.override_action({}, 0.05, "fit", 0.0)["power_normalized"] == 0.5,
    f"{_sw_act}",
)

# The arbiter: the origin, the held floor, the hot-water bound.
_sw_in = _FbCoord().arbiter_inputs()
_sw_action = lambda kind, kw=2.0: {"mode": "system_identification", "power": kw, "kind": kind}  # noqa: E731
R.check(
    "pass_origin maps the sweep kind to the sweep origin, whatever duty the pass "
    "served; draw_range's routing reads the same word",
    _mr_pa.pass_origin(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep")), "space", False, None, _mr_now)
    == _mr_pa.pass_origin(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep")), "dhw", False, None, _mr_now)
    == _mr_pa.ORIGIN_SWEEP == _mr_dr.ORIGIN_SWEEP == "sweep"
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep"))) == "power_sweep"
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action={"mode": "system_identification"})) == ""
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action={"mode": "eco", "kind": "power_sweep"})) is None
    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action=None)) is None,
)


class _SwCoord:
    """The arbiter's coordinator surface on a flow set-point install with a
    return sensor, a meter and a tank: band 1.0-4.0 kW, ceiling 55 degC."""

    SET, INLET = "number.sw_set", "sensor.sw_return"

    def __init__(self, inlet=30.0, step=0.5):
        self.hass = FakeHass({
            self.SET: FakeState("35", attributes={"min": 25, "max": 63, "step": step}),
            self.INLET: FakeState(f"{inlet:.2f}", unit="°C"),
            "select.sw_mode": FakeState("Heating", attributes={"options": list(_CP_OPTS)}),
            "number.sw_dhw": FakeState("48", attributes={"min": 40, "max": 63}),
        })
        self._config = EntryConfig.from_mapping({
            "pump_duty_mode": "control", "space_setpoint_entity": self.SET, "space_setpoint_unit": "flow",
            "heat_pump_return_temp_entity": self.INLET, "heat_pump_power_entity": "sensor.sw_power",
            "heat_pump_mode_entity": "select.sw_mode", "dhw_setpoint_entity": "number.sw_dhw",
        })
        self._current_action = {"mode": "eco", "power": 2.0}
        self._thermal_params = _PaNS(dhw_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=1.0,
                                     max_electrical_power=4.0)
        self._optimization_result = _PaNS(
            timestamps=[_SW_T0 + timedelta(minutes=15 * i) for i in range(48)], power_schedule=[2.0] * 48,
            dhw_power_schedule=[0.0] * 48, optimal_setpoints=[21.0] * 48)
        self.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=None,
                           dhw_start_hysteresis_k=None)
        self.entry = _pa_entry(entry_id=f"sw{next(_FB_IDS)}")
        self.draw, self.power = _mr_dr.DrawRange(), None

    def _plan_is_stale(self):
        return False

    def arbiter_inputs(self):
        return _mr_pa.ArbiterInputs(
            hass=self.hass, config=self._config, mode=_PA_AUTO, plan=self._optimization_result,
            plan_stale=False, entry_released=False, state=self.state,
            thermal=_PaNS(params=self._thermal_params, curve_flow_temp=lambda _o: 34.2),
            params=self._thermal_params, action=self._current_action, measured_power_kw=self.power,
            disinfecting=False, draw=self.draw)


class _SwPump:
    """A synthetic pump behind ``_SwCoord``. It runs while the register sits
    above the inlet. It draws 0.4 kW + 0.25 kW per K of lift up to a 3.2 kW
    top under the configured 4.0. The inlet rises ``drift`` K a minute."""

    def __init__(self, coord, inlet=30.0, drift=0.02):
        self.coord, self.inlet, self.drift = coord, inlet, drift
        self.held = _mr_pa.state_for(coord)
        self.held.loaded = True
        self.register, self.seen, self.starts, self.running = 35.0, 0, 0, False
        self.readings = []

    def kw(self):
        lift = self.register - self.inlet
        return min(0.4 + 0.25 * lift, 3.2) if lift > 0.0 else 0.05

    def minute(self, now):
        c = self.coord
        c.power = round(self.kw(), 3)
        self.readings.append((now, c.power))
        c.hass.states.get(c.INLET).state = f"{self.inlet:.2f}"
        _mr_aio.run(_mr_pa._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
        sent = [float(d["value"]) for _dom, _s, d in c.hass.services.calls[self.seen:]
                if (d or {}).get("entity_id") == c.SET]
        self.seen = len(c.hass.services.calls)
        if sent:
            self.register = sent[-1]
            c.hass.states.get(c.SET).state = f"{self.register}"
        runs = self.register > self.inlet
        self.starts += runs and not self.running
        self.running = runs
        self.inlet += self.drift
        return self.register


def _sw_hold(kind, drift=0.05, minutes=30):
    """Five levels of ``minutes`` each under an experiment action naming
    ``kind``: the set-points written per level, and the floor held."""
    coord = _SwCoord(32.0, step=1.0)
    pump = _SwPump(coord, 32.0, drift)
    written, floors = [], []
    for i, kw in enumerate(_sw_sid.sweep_levels_kw(1.0, 4.0)):
        coord._current_action = {"mode": "system_identification", "power": kw, **kind}
        written.append(sorted({pump.minute(_SW_T0 + timedelta(minutes=minutes * i + m)) for m in range(minutes)}))
        floors.append(pump.held.sweep_floor_c)
    return written, floors, coord, pump


_sw_held, _sw_held_floors, _sw_held_c, _sw_held_p = _sw_hold({"kind": "power_sweep"})
_sw_remap, _sw_remap_floors, _, _ = _sw_hold({"kind": "fit"})
_sw_floor0 = _sw_held_floors[0]
R.check(
    "through the production _arbitrate, the inlet rising 0.05 K a minute: a sweep "
    "writes one set-point per level, each the map of its level on the floor its "
    "first pass read (the inlet then plus the lift), five distinct; the same levels "
    "under the fit's kind (null) re-map on the inlet of each pass and write several",
    all(len(w) == 1 for w in _sw_held) and len({w[0] for w in _sw_held}) == 5
    and _sw_held_floors == [_sw_floor0] * 5 and _sw_floor0 == 32.0 + _SW_LIFT
    and [w[0] for w in _sw_held] == [
        float(round(_sw_map(kw, 1.0, 4.0, 55.0, _sw_floor0))) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0)]
    and max(len(w) for w in _sw_remap) > 1 and _sw_remap_floors == [None] * 5,
    f"held {_sw_held} floor {_sw_held_floors} remap {_sw_remap}",
)
_sw_held_c._current_action = {"mode": "eco", "power": 2.0}
_sw_after = _sw_held_p.minute(_SW_T0 + timedelta(minutes=151))
_sw_after_floor = _sw_held_p.held.sweep_floor_c
_sw_live_floor = _sw_held_p.held.last_pass.floor_c
R.check(
    "r16: the first pass whose action is not a sweep's forgets the held floor, and "
    "the plan's level maps on the inlet of that pass (r1: a reload starts from a "
    "fresh state, which holds none)",
    _sw_after_floor is None and _mr_pa.ArbiterState().sweep_floor_c is None
    and abs(_sw_live_floor - (_sw_held_p.inlet - 0.05 + _SW_LIFT)) < 1e-6
    and _sw_live_floor > _sw_floor0 + 5.0,
    f"{_sw_after_floor} live {_sw_live_floor} held {_sw_floor0}",
)
_sw_idle_c = _SwCoord()
_sw_idle_c._current_action = _sw_action("power_sweep", 0.0)
_sw_idle_p = _SwPump(_sw_idle_c)
_sw_idle_p.held.sweep_floor_c = 40.0
_sw_idle_c._current_action = _sw_action("ceiling_probe", 4.0)
_sw_idle_p.minute(_SW_T0)
R.check(
    "r16: a probe's pass forgets a sweep's floor too (any kind but the sweep's)",
    _sw_idle_p.held.sweep_floor_c is None,
)
_sw_band_c = _SwCoord(30.0)
_sw_indoor = _SwCoord(30.0)
_sw_indoor._config = EntryConfig.from_mapping({**_sw_indoor._config.raw, "space_setpoint_unit": "indoor"})
R.check(
    "the band a sweep is gated on is the heating ceiling less the floor a level maps "
    "on now (55 - (30 + lift)); a warmer inlet narrows it; an install driving no flow "
    "set-point reads none",
    _mr_pa.sweep_band_k(_sw_band_c.arbiter_inputs()) == 55.0 - (30.0 + _SW_LIFT)
    and _mr_pa.sweep_band_k(_SwCoord(45.0).arbiter_inputs()) == 55.0 - (45.0 + _SW_LIFT)
    and _mr_pa.sweep_band_k(_sw_indoor.arbiter_inputs()) is None,
    f"{_mr_pa.sweep_band_k(_sw_band_c.arbiter_inputs())}",
)


def _sw_duty(kind, tank, hysteresis, kw=2.0):
    c = _SwCoord()
    c._current_action = _sw_action(kind, kw)
    c.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
                    dhw_start_hysteresis_k=hysteresis)
    return _mr_pa._planned_duty(c, c.arbiter_inputs(), _SW_T0)


R.check(
    "the sweep's hot-water bound: with the tank below the pump's own start "
    "temperature (48 - 5 = 43 degC) the pass serves hot water; at it, above it, with "
    "no tank reading or no hysteresis read it stays space; a probe and a fit keep "
    "today's suspension on the same cold tank",
    _sw_duty("power_sweep", 42.9, 5.0) == "dhw" and _sw_duty("power_sweep", 43.0, 5.0) == "space"
    and _sw_duty("power_sweep", 47.0, 5.0) == "space" and _sw_duty("power_sweep", None, 5.0) == "space"
    and _sw_duty("power_sweep", 30.0, None) == "space" and _sw_duty("power_sweep", 30.0, 5.0, kw=0.0) == "dhw"
    and _sw_duty("ceiling_probe", 30.0, 5.0) == "space" and _sw_duty("fit", 30.0, 5.0) == "space",
)
_sw_fb = _FbCoord(unit="flow", feedback=True, plan_kw=1.0)
_sw_fb_in = _sw_fb.arbiter_inputs()
R.check(
    "the power feedback is off in a sweep's hold: a plan step at the level is the "
    "loop's, the same level under the sweep's action is not",
    _mr_pa._feedback_on(_sw_fb_in, "space", _FB_T0, _cp_boost.BoostState()) is True
    and _mr_pa._feedback_on(_mr_dc_replace(_sw_fb_in, action=_sw_action("power_sweep", 1.0)), "space",
                            _FB_T0, _cp_boost.BoostState()) is False,
)

# draw_range: the routing invariant, the yield, the store.
_SW_CEIL, _SW_MID, _SW_GATE = (_mr_pa.FlowCommand(w, 25.0, 55.0) for w in (55.0, 40.0, 25.0))


def _sw_fold(draw, drawn, command, experiment=True, *, sweep_pass=True, split=(2.0, 0.0), **flags):
    if sweep_pass:
        _mr_dr.note_pass(draw, _mr_pass(0, origin="sweep"))
    kw = {"frozen": False, "distorted": False, "defrost": False, **flags}
    _mr_dr.fold(draw, drawn, split, _MrParams(), command=command,
                experiment_s=_SW_S0 if experiment else None, **kw)
    return len(draw.samples), len(draw.idle), [c[2] for c in draw.ceiling]


R.check(
    "the routing invariant (draw_range.fold, the one place): a sweep's interval below "
    "the band top reaches no window, no idle reading and no ceiling row; at the band "
    "top it is a ceiling row marked sweep and still no window sample; held at the "
    "gate it is no idle reading",
    _sw_fold(_mr_dr.DrawRange(), 2.0, _SW_MID) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL) == (0, 0, ["sweep"])
    and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0)) == (0, 0, []),
)
R.check(
    "null: the same three intervals with no sweep pass in them route as before -- "
    "the window, a ceiling row marked probe, an idle reading",
    _sw_fold(_mr_dr.DrawRange(), 2.0, _SW_MID, sweep_pass=False) == (1, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, sweep_pass=False) == (0, 0, ["probe"])
    and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0), sweep_pass=False) == (0, 1, []),
)
R.check(
    "a sweep's band-top interval is ceiling evidence only by the probe's own rule: "
    "not frozen, distorted or defrosting, running above standby, an experiment's "
    "interval, with no hot water asked",
    _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, frozen=True) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, distorted=True) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, defrost=True) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 0.2, _SW_CEIL) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), None, _SW_CEIL) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, experiment=False) == (0, 0, [])
    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, split=(2.0, 1.0)) == (0, 0, []),
)
_sw_seq = _mr_dr.DrawRange()
_sw_seq_first = _sw_fold(_sw_seq, 2.0, _SW_MID)
_sw_seq_flag = _sw_seq.map.sweep_seen
_sw_seq_next = _sw_fold(_sw_seq, 2.0, _SW_MID, experiment=False, sweep_pass=False)
_sw_dhw_pass = _mr_dr.DrawRange()
_mr_dr.note_pass(_sw_dhw_pass, _mr_pass(0, origin="sweep", duty="dhw"))
R.check(
    "the flag is the interval's: the fold reads and clears it, so the first plan "
    "interval after a sweep reaches the window again; a hot-water stand-down pass "
    "marks its interval a sweep's too",
    _sw_seq_first == (0, 0, []) and _sw_seq_flag is False and _sw_seq_next == (1, 0, [])
    and _sw_dhw_pass.map.sweep_seen is True
    and _sw_fold(_sw_dhw_pass, 2.0, _SW_MID, sweep_pass=False) == (0, 0, []),
)
R.check(
    "the idle rule by name: the gate held, no hot water asked, nothing blocked on the "
    "meter; one set-point step above the gate tolerance is not idle; and an interval "
    "with no reading is none",
    _mr_dr.is_idle_reading(0.0, _SW_GATE, blocked=False) is True
    and _mr_dr.is_idle_reading(0.0, _mr_pa.FlowCommand(25.25, 25.0, 55.0), blocked=False) is True
    and _mr_dr.is_idle_reading(0.0, _mr_pa.FlowCommand(25.3, 25.0, 55.0), blocked=False) is False
    and _mr_dr.is_idle_reading(1.0, _SW_GATE, blocked=False) is False
    and _mr_dr.is_idle_reading(0.0, _SW_GATE, blocked=True) is False
    and _mr_dr.is_idle_reading(0.0, None, blocked=False) is False
    and _sw_fold(_mr_dr.DrawRange(), None, _SW_GATE, split=(0.0, 0.0), sweep_pass=False) == (0, 0, []),
)


def _sw_level_pass(minute, level, written, drawn=2.0, duty="space", origin="sweep"):
    return _mr_dc_replace(_mr_pass(minute, written=written, drawn=drawn, level=level, duty=duty, origin=origin),
                          band_low_kw=1.0, band_high_kw=4.0)


_sw_y = _mr_dr.DrawRange()
for _sw_m in range(30):
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 1.0, 37.0, drawn=1.5 if _sw_m < 20 else 1.8))
for _sw_m in range(30, 60):  # a level whose compressor never ran: a level, and no row
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 2.5, 46.0, drawn=0.1))
for _sw_m in range(60, 70):  # the hot-water stand-down: its draw is the sweep's cost, no level
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 4.0, 25.0, drawn=3.0, duty="dhw"))
for _sw_m in range(70, 90):
    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 4.0, 55.0, drawn=3.2))
_mr_dr.note_pass(_sw_y, _mr_pass(90, origin="plan"))
_mr_dr.note_pass(_sw_y, _mr_pass(91, origin="plan", drawn=9.0))
_mr_dr.fold(_sw_y, 2.0, (2.0, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False, command=_SW_MID)
_sw_yield = _mr_dr.sweep_yield(_sw_y)
_sw_kwh = (20 * 1.5 + 10 * 1.8 + 30 * 0.1 + 10 * 3.0 + 20 * 3.2) / 60.0
R.check(
    "the yield report: per commanded level its fraction of the band, the set-point "
    "held, and its rows' steady minutes with the minute-weighted drawn and inlet "
    "means; a level whose compressor never ran is a level with zero steady minutes "
    "and no means, never a point; a hot-water stand-down is no level",
    [(lv["fraction"], lv["level_kw"], lv["held_c"], lv["steady_minutes"]) for lv in _sw_yield["levels"]]
    == [(0.0, 1.0, 37.0, 27), (0.5, 2.5, 46.0, 0), (1.0, 4.0, 55.0, 17)]
    and _sw_yield["levels"][0]["drawn_mean_kw"] == round((17 * 1.5 + 10 * 1.8) / 27, 3)
    and _sw_yield["levels"][0]["inlet_mean_c"] == 30.0
    and (_sw_yield["levels"][1]["drawn_mean_kw"], _sw_yield["levels"][1]["inlet_mean_c"]) == (None, None)
    and _sw_yield["levels"][2]["drawn_mean_kw"] == 3.2,
    f"{_sw_yield}",
)
R.check(
    "the sweep's metered energy is each sweep pass's reading held to the next pass, "
    "the stand-down's draw included, closed by the first pass after it and no "
    "further (null: the 9.0 kW plan minute after it adds nothing)",
    abs(_sw_yield["metered_kwh"] - round(_sw_kwh, 3)) < 1e-9 and _sw_yield["started_s"] == _MR_T0.timestamp()
    and _sw_y.map.sweep.open_kw is None,
    f"{_sw_yield['metered_kwh']} vs {_sw_kwh}",
)
_sw_y_doc = _sw_y.as_dict()
_sw_y_back = _mr_dr.DrawRange.from_dict(_sw_y_doc)
R.check(
    "the last sweep is stored beside the rows and read back to the same yield; "
    "store.DOMAINS declares its leaves; a record with none keeps no key; one that "
    "does not read whole reads none",
    _mr_dr.sweep_yield(_sw_y_back) == _sw_yield
    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": _sw_y_doc}}) == []
    and "sweep" not in _mr_plain.as_dict() and _mr_dr.sweep_yield(_mr_plain) is None
    and all(_mr_dr.DrawRange.from_dict({"sweep": bad}).map.sweep is None for bad in (
        None, "x", {}, {**_sw_y_doc["sweep"], "kwh": "x"}, {**_sw_y_doc["sweep"], "kwh": float("nan")},
        {**_sw_y_doc["sweep"], "levels": [[1.0, 1.0, 4.0]]}, {**_sw_y_doc["sweep"], "levels": 3})),
    f"{_sw_y_doc['sweep']}",
)
_sw_again = _mr_dr.DrawRange.from_dict(_sw_y_doc)
_mr_dr.note_pass(_sw_again, _sw_level_pass(89 + _mr_dr.SWEEP_GAP_MIN, 1.75, 41.0))
_sw_same = _sw_again.map.sweep.start_s
_mr_dr.note_pass(_sw_again, _sw_level_pass(90 + 2 * _mr_dr.SWEEP_GAP_MIN, 3.25, 50.0))
R.check(
    "sweep passes within SWEEP_GAP_MIN of the last are the same sweep; past it a new "
    "one opens, its levels and energy its own",
    _sw_same == _MR_T0.timestamp() and _sw_again.map.sweep.start_s > _sw_same
    and [lv[0] for lv in _sw_again.map.sweep.levels] == [3.25] and _sw_again.map.sweep.kwh == 0.0,
    f"{_sw_again.map.sweep}",
)
R.check(
    "the rows a level already holds (sysid's choice of levels reads it): sweep rows "
    "at that level only, to a stored cell's precision; none without a store",
    _mr_dr.sweep_rows_at(_sw_y, 1.0) == 1 and _mr_dr.sweep_rows_at(_sw_y, 1.0004) == 1
    and _mr_dr.sweep_rows_at(_sw_y, 1.002) == 0 and _mr_dr.sweep_rows_at(_sw_y, 2.5) == 0
    and _mr_dr.sweep_rows_at(_sw_y, 2.0) == 0 and _mr_dr.sweep_rows_at(None, 1.0) == 0,
)
R.check(
    "the draw diagnostics publish the last sweep (none: null)",
    _mr_dr.diagnostics_view(_sw_y, _MrParams(), _CPD_CAP, _SW_S0)["last_sweep"] == _sw_yield
    and _mr_dr.diagnostics_view(_mr_dr.DrawRange(), _MrParams(), _CPD_CAP, _SW_S0)["last_sweep"] is None,
)


# One sweep night through the production experiment, arbiter and fold, on the
# synthetic pump: the coordinator's pairing (an interval's own mode, split and
# command, folded a cycle later).
def _sw_night(sweep=True, levels=None, tank=None):
    coord = _SwCoord(30.0)
    if tank is not None:
        coord.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
                            dhw_start_hysteresis_k=5.0)
    pump = _SwPump(coord)
    s = _sw_sid.SystemIdentification(_sw_cfg())
    if sweep:
        assert s.arm(_SW_T0, learner_samples=482, probe=coord.draw, sweep=levels or tuple(
            (_mr_dr.sweep_rows_at(coord.draw, kw), kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0)))
    pending, taken, run_minutes = None, [], []
    for k in range(10):
        now = _SW_T0 + timedelta(minutes=30 * k)
        if pending is not None:
            before = len(coord.draw.ceiling)
            _mr_dr.fold(coord.draw, round(pump.kw(), 3), (pending["kw"], 0.0), coord._thermal_params,
                        frozen=False, distorted=False, defrost=False, command=pending["cmd"],
                        experiment_s=pending["when"] if pending["sid"] else None)
            taken += [round(pump.kw(), 3)] * (len(coord.draw.ceiling) - before)
        why = _sw_sid.sweep_hold_reason(s, lambda: _mr_pa.sweep_band_k(coord.arbiter_inputs()))
        assert why is None, why
        override = s.step(now, 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, cop=3.0, plan_power_kw=2.0,
                          house=_SW_HEAVY) if sweep else None
        coord._current_action = ({"mode": "eco", "power": 2.0} if override is None else
                                 _sw_sid.override_action({"mode": "eco"}, override, s.kind, 4.0))
        for m in range(30):
            pump.minute(now + timedelta(minutes=m))
            run_minutes += [pump.readings[-1][1]] if override is not None else []
        pending = {"sid": override is not None, "kw": 2.0 if override is None else override,
                   "when": now.timestamp(), "cmd": _mr_pa._flow_command(coord.arbiter_inputs(), pump.held)}
    return _PaNS(coord=coord, pump=pump, sysid=s, taken=taken, run_kwh=sum(run_minutes) / 60.0)


_sw_n, _sw_n_plan = _sw_night(), _sw_night(sweep=False)
_sw_n_y = _mr_dr.sweep_yield(_sw_n.coord.draw)
_sw_n_rows = [r for r in _sw_n.coord.draw.map.rows if r[15] == "sweep"]
R.check(
    "the synthetic sweep night: five levels held at five distinct set-points mapped "
    "on the floor the first step pass read, each one segment of 27 steady minutes "
    "(the rule's 30 less the settle), their draws rising with the set-point up to "
    "the pump's 3.2 kW top, every row marked sweep and space",
    [lv["fraction"] for lv in _sw_n_y["levels"]] == [0.0, 0.5, 0.25, 1.0, 0.75]
    and len({lv["held_c"] for lv in _sw_n_y["levels"]}) == 5
    and [lv["steady_minutes"] for lv in _sw_n_y["levels"]] == [27] * 5
    and len(_sw_n_rows) == 5 and all(r[16] == "space" for r in _sw_n_rows)
    and len({r[5] for r in _sw_n_rows}) == 1
    and _sw_n_y["levels"][0]["drawn_mean_kw"] < _sw_n_y["levels"][2]["drawn_mean_kw"]
    < _sw_n_y["levels"][3]["drawn_mean_kw"] == 3.2,
    f"{_sw_n_y}",
)
R.check(
    "the cost: the published metered energy equals the meter's own minute readings "
    "summed over the run, and sits under the published bound (5 x 0.5 h x 4.0 kW)",
    abs(_sw_n_y["metered_kwh"] - round(_sw_n.run_kwh, 3)) < 1e-9 and _sw_n_y["metered_kwh"] < 10.0
    and _sw_n.sysid.result.reason.startswith("power-response sweep held 5 of 5 levels"),
    f"{_sw_n_y['metered_kwh']} vs {_sw_n.run_kwh}",
)
R.check(
    "where the night's draws went: the band-top level is the one ceiling row, marked "
    "sweep, and the probe's clock is unmoved; no sweep interval reached the window "
    "(4 plan intervals folded, against 9 on the same night with no sweep) or an idle "
    "reading",
    [c[2] for c in _sw_n.coord.draw.ceiling] == ["sweep"] and _sw_n.coord.draw.probe_since() is None
    and len(_sw_n.coord.draw.samples) == 4 and len(_sw_n_plan.coord.draw.samples) == 9
    and not _sw_n.coord.draw.idle and not _sw_n_plan.coord.draw.ceiling,
    f"{list(_sw_n.coord.draw.ceiling)} window {len(_sw_n.coord.draw.samples)}",
)
_sw_no_top = _sw_night(levels=tuple((0, kw) for kw in (1.0, 2.5, 1.75, 3.25)))
R.check(
    "null: the same night without its band-top level leaves the ceiling store empty",
    not _sw_no_top.coord.draw.ceiling and len(_mr_dr.sweep_yield(_sw_no_top.coord.draw)["levels"]) == 4,
)
_sw_top_row = [r for r in _sw_n_rows if r[6] == 4.0][0]
R.check(
    "r17: the store takes the meter's reading at the close of the band-top interval, "
    "the probe's pairing; on this run it equals that segment's steady drawn mean",
    _sw_n.taken == [3.2] and abs(_sw_top_row[13] - _sw_n.taken[0]) < 1e-9
    and _sw_n.coord.draw.ceiling[0][0] == 3.2,
    f"{_sw_n.taken} row {_sw_top_row[13]}",
)
R.check(
    "r2: the sweep night starts the compressor no more often than the same night "
    "under the plan at one level; and the floor it held is forgotten by the night's end",
    _sw_n.pump.starts <= _sw_n_plan.pump.starts == 1 and _sw_n.pump.held.sweep_floor_c is None,
    f"{_sw_n.pump.starts} vs {_sw_n_plan.pump.starts}",
)
_sw_readers = lambda n: (  # noqa: E731
    _mr_dr.ask_evidence(n.coord.draw), n.coord.draw.engaged, list(n.coord.draw.idle),
    _mr_dr.power_floor_kw(n.coord.draw, _MrParams()))
_sw_plan_only = _mr_dr.DrawRange()
for _sw_s, _sw_c in zip(_sw_n.coord.draw.samples, _sw_n.coord.draw.commands):
    _sw_plan_only.observe(_sw_s[0], _sw_s[1], 1.0, 4.0, _sw_c)
R.check(
    "null: the window after the sweep night holds only its plan intervals -- "
    "samples, commands, the latch and the ask evidence are those of a window fed "
    "those four intervals and nothing else",
    list(_sw_plan_only.samples) == list(_sw_n.coord.draw.samples)
    and list(_sw_plan_only.commands) == list(_sw_n.coord.draw.commands)
    and _sw_plan_only.engaged == _sw_n.coord.draw.engaged
    and _mr_dr.ask_evidence(_sw_plan_only) == _mr_dr.ask_evidence(_sw_n.coord.draw)
    and all(a == 2.0 for _d, a in _sw_n.coord.draw.samples),
)
_sw_tank = _sw_night(tank=30.0)
_sw_tank_y = _mr_dr.sweep_yield(_sw_tank.coord.draw)
R.check(
    "a sweep night on a tank below its start temperature serves hot water on every "
    "pass: no level is held and no row kept, the passes are still the sweep's (the "
    "window gets none of them), and the energy is metered",
    _sw_tank_y["levels"] == [] and not [r for r in _sw_tank.coord.draw.map.rows if r[15] == "sweep"]
    and len(_sw_tank.coord.draw.samples) == 4 and not _sw_tank.coord.draw.ceiling
    and _sw_tank_y["metered_kwh"] > 0.0,
    f"{_sw_tank_y}",
)

# The sweep's hot-water stand-down and the minimum mode legs (#3859). The
# stand-down passes them by, as a boost, a block and a disinfection hold do.
# A pass outside the experiment, on the same tank, leg and plan, still keeps
# the heating leg the pump is in.
_sw_ds, _sw_pm = _mr_pa.duty_switch, _mr_pa.pump_mode  # the arbiter's own, the module under test


def _sw_legged(action):
    """(planned duty, the duty a hot-water ask is served, the minimum hot-water
    leg, the minutes the plan keeps hot water) on a tank at 30 degC below its
    43 degC start, a heating leg one minute old."""
    coord = _SwCoord(30.0)
    coord._config = EntryConfig.from_mapping({**coord._config, "mode_leg_dhw_min_minutes": 10})
    coord.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=30.0,
                        dhw_start_hysteresis_k=5.0)
    coord._current_action = action
    rec = _sw_ds.record_for(coord)
    rec.loaded, rec.leg = True, (_sw_pm.MODE_HEAT, _SW_T0 - timedelta(minutes=1), None)
    inp = coord.arbiter_inputs()
    i = _mr_pa.plan_step_index(inp.plan, _SW_T0)
    rule = _sw_ds.leg_rule(rec, inp.config)
    legs = _sw_ds._plan_legs(inp.plan, rule, _mr_pa.PLAN_STEP_MINUTES)
    return (_mr_pa._planned_duty(coord, inp, _SW_T0), _mr_pa._served(coord, inp, "dhw", _SW_T0),
            _mr_pa._share(coord, inp, "dhw", _SW_T0),
            rule.dhw_min, _sw_ds._kept_minutes(legs[i:], inp.plan.timestamps[i], _SW_T0, "dhw"))


_sw_leg_sweep = _sw_legged({**_sw_action("power_sweep"), "heat_pump_on": True})
_sw_leg_plan = _sw_legged({"mode": "eco", "power": 2.0})
R.check(
    "a sweep pass on a tank below its start temperature serves hot water at once, "
    "past a 10-minute minimum hot-water leg the plan keeps for 0 minutes and a "
    "heating leg one minute old; the plan step's own share still keeps that leg "
    "(null: a plan pass on the same tank, leg and plan, asked for hot water, "
    "is served the heating leg)",
    _sw_leg_sweep == ("dhw", "dhw", "space", 10.0, 0.0) and _sw_leg_plan == ("space", "space", "space", 10.0, 0.0),
    f"sweep {_sw_leg_sweep} plan {_sw_leg_plan}",
)


# The coordinator and the buttons.
_sw_c_sweep = _cp_coord(samples=150, **_CP_PROBE_CFG)
_sw_c_sweep._sysid.phase = _sw_sid.PHASE_IDLE
_sw_c_sweep.arm_system_identification(sweep=True)
_sw_c_none = _cp_coord(samples=150)
_sw_c_none._sysid.phase = _sw_sid.PHASE_IDLE
_sw_c_none_refused = _sw_c_none.arm_system_identification(sweep=True)
_sw_c_first = _cp_coord(samples=150, **_CP_PROBE_CFG)
_sw_c_p = _sw_c_sweep._ctx._thermal_params if hasattr(_sw_c_sweep, "_ctx") else _sw_c_sweep._thermal_params
R.check(
    "the coordinator's route: the sweep press arms the sweep on a flow-metered "
    "install, its levels the hub's band beside the rows held, and is refused with the "
    "reason on one that cannot run it; the system-identification press on an "
    "unconverged, unlearned install arms the probe first and says so",
    _sw_c_sweep._sysid.kind == "power_sweep" and _sw_c_sweep._sysid.active
    and [kw for _n, kw in _sw_c_sweep._sysid._sweep]
    == list(_sw_sid.sweep_levels_kw(_sw_c_p.min_electrical_power, _sw_c_p.max_electrical_power))
    and all(n == 0 for n, _kw in _sw_c_sweep._sysid._sweep)
    and not _sw_c_none._sysid.active and _sw_c_none._sysid.result.reason == "no metered flow set-point to sweep"
    and _sw_c_none_refused == "no metered flow set-point to sweep"
    and _sw_c_first._sysid.kind == "ceiling_probe"
    and _sw_c_first._sysid.result.reason == "armed the ceiling probe: the pump's top is not learned yet",
    f"{_sw_c_sweep._sysid.kind} {_sw_c_sweep._sysid._sweep} {_sw_c_none._sysid.result.reason!r}",
)
_sw_seen_band = []
_sw_band_real = _mr_pa.sweep_band_k
_sw_hold_real = _sw_sid.hold_reason
_sw_band_now = [20.0]
_mr_pa.sweep_band_k = lambda inp: _sw_seen_band.append(inp) or _sw_band_now[0]
_sw_sid.hold_reason = lambda *args: None  # these stub installs configure no room sensor
try:
    _sw_band_now[0] = 3.0
    _cp_sysid_cycle(_sw_c_sweep)
    _sw_c_held = (_sw_c_sweep._sysid.phase, _sw_c_sweep._sysid.held)
    _sw_band_now[0] = 20.0
    _cp_sysid_cycle(_sw_c_sweep)
    _sw_band_calls = len(_sw_seen_band)
    _cp_sysid_cycle(_sw_c_first)
finally:
    _mr_pa.sweep_band_k, _sw_sid.hold_reason = _sw_band_real, _sw_hold_real
R.check(
    "through the coordinator's cycle: an armed sweep on warm water waits, held with "
    "the reason, and once the band opens that hold is gone; the band is read from the "
    "arbiter's inputs for a sweep's cycle only -- an armed probe's cycle reads no "
    "entity for it",
    _sw_c_held == (_sw_sid.PHASE_ARMED, "the water is too warm for a sweep")
    and _sw_c_sweep._sysid.held is None
    and _sw_band_calls == 2 and len(_sw_seen_band) == 2
    and all(isinstance(i, _mr_pa.ArbiterInputs) for i in _sw_seen_band),
    f"{_sw_c_held} {_sw_c_sweep._sysid.phase} {_sw_band_calls} {len(_sw_seen_band)}",
)


class _SwPress:
    """The coordinator half a button press reaches."""

    system_identification_active = False
    last_update_success = True

    def __init__(self):
        self.armed = []

    def arm_system_identification(self, sweep=False):
        self.armed.append(sweep)

    async def async_request_refresh(self):
        pass


class _SwEntry:
    """The entry a press hands its work to; run here, after the press returned."""

    def __init__(self):
        self.work = []

    def async_create_background_task(self, hass, work, name=None):
        self.work.append(work)


_sw_press, _sw_entry = _SwPress(), _SwEntry()
for _sw_cls in (_sw_button.SystemIdentificationButton, _sw_button.PowerResponseSweepButton):
    _sw_b = object.__new__(_sw_cls)
    _sw_b.coordinator, _sw_b.hass, _sw_b._entry = _sw_press, None, _sw_entry
    _cp_aio.run(_sw_cls.async_press(_sw_b))
    _cp_aio.run(_sw_entry.work.pop())
R.check(
    "the two buttons: the system-identification press asks for no sweep, the "
    "power-response press asks for one, and the sweep button is the "
    "system-identification button's kind (its gate and its busy state)",
    _sw_press.armed == [False, True]
    and issubclass(_sw_button.PowerResponseSweepButton, _sw_button.SystemIdentificationButton),
    f"{_sw_press.armed}",
)


# The boundaries and wiring the block above does not reach on its way.
_sw_pred_real = _sw_sid._predict_step_excursion_plant
_sw_sid._predict_step_excursion_plant = lambda *args, **kw: (0.8, 5.0)
try:
    _sw_at_bound = _sw_cc(_SW_HEAVY, 2.0, 12.0)
finally:
    _sw_sid._predict_step_excursion_plant = _sw_pred_real
R.check(
    "the comfort bound reads the predicted peak, not the final, and a peak exactly on "
    "the bound fits",
    _sw_at_bound == 5,
    f"{_sw_at_bound}",
)
_sw_night_of = lambda start, end: [  # noqa: E731
    h for h in range(24) if _sw_sid._in_night(_sw_cfg(start_hour=start, end_hour=end), h)]
R.check(
    "the night window: 23 to 5 wraps midnight and excludes 5; 1 to 5 does not wrap; "
    "a window whose two ends are the same hour is empty",
    _sw_night_of(23, 5) == [0, 1, 2, 3, 4, 23] and _sw_night_of(1, 5) == [1, 2, 3, 4]
    and _sw_night_of(3, 3) == [],
    f"{_sw_night_of(23, 5)} {_sw_night_of(1, 5)} {_sw_night_of(3, 3)}",
)
_sw_hp = lambda price, horizon, spread=False, at=_SW_T0: _sw_sid._hour_price_refusal(  # noqa: E731
    _sw_cfg(), at, price, horizon, spread)
_SW_RAMP = np.linspace(0.5, 1.0, 96)
R.check(
    "the hour and the price: outside the window refuses first; a price above the "
    "horizon's 30th percentile refuses and one on it does not; with no horizon no "
    "price refuses; and only a kind that needs a spread (the probe) refuses a flat "
    "horizon or none, a spread of half a krona being one",
    _sw_hp(0.5, _SW_FLAT, at=_SW_T0.replace(hour=12)) == "outside the night window"
    and _sw_hp(float(np.percentile(_SW_RAMP, 30.0)), _SW_RAMP) is None
    and _sw_hp(float(np.percentile(_SW_RAMP, 30.0)) + 1e-9, _SW_RAMP) == "electricity is not cheap enough"
    and _sw_hp(9.0, None) is None and _sw_hp(0.5, _SW_FLAT) is None
    and _sw_hp(0.5, _SW_FLAT, True) == _sw_hp(0.5, None, True) == "a flat price has no cheap hour to probe in"
    and _sw_hp(0.5, _SW_RAMP, True) is None,
)
_SW_THIN = HousePlant(ua=0.05, capacity=0.8, gains=0.3, slab_mass=0.1, slab_transfer=1.0)
R.check(
    "the COP floor a probe's heat is sized on is 0.1, not more: at a COP of 0.15 the "
    "thin house's top is 0.75 kW of heat, which holds no two cycles, and the probe "
    "aborts; at 0.2 it is 1.0 kW and the probe steps",
    _cp_begin(_SW_THIN, cop=0.15, kind="probe")[2] == _sw_sid.PHASE_ABORTED
    and _cp_begin(_SW_THIN, cop=0.2, kind="probe")[0] is True,
    f"{_cp_begin(_SW_THIN, cop=0.15, kind='probe')} {_cp_begin(_SW_THIN, cop=0.2, kind='probe')}",
)
R.check(
    "the cheap-cycle count stops at a day: an all-day window with no horizon is 48",
    _sw_sid.cheap_night_cycles(_sw_cfg(start_hour=0, end_hour=24), _SW_T0, None) == 48,
)
R.check(
    "an experiment never armed holds no sweep levels, so a step driven on it reads none",
    _sw_sid.SystemIdentification()._sweep == (),
)
_sw_p_wee, _ = _sw_run(prices=np.linspace(0.5, 2.0, 96), sweep=False, house=_CP_WEE, cycles=4)
_sw_edge8, _sw_edge8_out = _sw_run(band=8.0)
_sw_two_wee, _ = _sw_run(house=_CP_WEE, at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), cycles=4)
R.check(
    "after the settle: a probe no two cycles of which fit aborts with its own reason "
    "and leaves its clock unset (it never ran); a sweep on a band of exactly 8 K "
    "runs; and with exactly two cheap cycles left a sweep the comfort bound refuses "
    "says so, not that the night is short",
    _sw_p_wee.phase == _sw_sid.PHASE_ABORTED
    and _sw_p_wee.result.reason == "no probe step of two cycles fits within the comfort bound"
    and _sw_p_wee.probe_run is None
    and _sw_edge8_out == _sw_full_out and _sw_edge8.phase == _sw_sid.PHASE_DONE
    and _sw_two_wee.result.reason == "no sweep fits within the comfort bound",
    f"{_sw_p_wee.result.reason!r} {_sw_edge8_out} {_sw_two_wee.result.reason!r}",
)
_sw_afc_draw = _mr_dr.DrawRange()
_sw_afc_draw.map.rows.append((_MR_MIN0, 5) + (None,) * 4 + (2.5,) + (None,) * 8 + ("sweep", "space"))
_sw_afc_plant = ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0)
_sw_afc, _sw_afc_sweep = (_sw_sid.SystemIdentification(_sw_cfg()) for _ in range(2))
_sw_afc_armed = (
    _sw_sid.arm_from_config(_sw_afc, _SW_T0, _CpOnCfg(_CP_PROBE_CFG), _sw_afc_plant, 482, _sw_afc_draw),
    _sw_sid.arm_from_config(_sw_afc_sweep, _SW_T0, _CpOnCfg(_CP_PROBE_CFG), _sw_afc_plant, 482, _sw_afc_draw, True),
)
R.check(
    "arm_from_config arms no sweep unless told the press was the sweep button's; "
    "told so, the levels are the plant's band, each beside the sweep rows the store "
    "holds for it",
    _sw_afc_armed == (True, True) and _sw_afc.kind == "ceiling_probe" and _sw_afc._sweep == ()
    and _sw_afc_sweep.kind == "power_sweep"
    and _sw_afc_sweep._sweep == ((0, 1.0), (1, 2.5), (0, 1.75), (0, 4.0), (0, 3.25)),
    f"{_sw_afc.kind} {_sw_afc_sweep._sweep}",
)
_sw_c_sweep._sysid.phase = _sw_sid.PHASE_STEP
_sw_c_sweep._sysid.phase_started = _cp_cmod.dt_util.now() - timedelta(minutes=30)
_sw_c_sweep._sysid._baseline_temp = _sw_c_sweep._current_state.room_temperature
_sw_c_sweep._sysid._step_hours = 2.5
_sw_sid.hold_reason = lambda *args: None
_sw_price_real = _sw_c_sweep._get_current_price
_sw_c_sweep._get_current_price = lambda: 1.0
try:
    _cp_sysid_cycle(_sw_c_sweep)
finally:
    _sw_sid.hold_reason = _sw_hold_real
R.check(
    "a sweep's step cycle through the coordinator adopts the experiment's action: its "
    "mode, the sweep kind and the first level's power",
    _sw_c_sweep._current_action.get("mode") == "system_identification"
    and _sw_c_sweep._current_action.get("kind") == "power_sweep"
    and _sw_c_sweep._current_action.get("power") == _sw_c_sweep._sysid._sweep[0][1],
    f"{_sw_c_sweep._current_action}",
)
R.check(
    "the sweep's stored energy is rounded to four decimals, a ceiling sample to three",
    _mr_dr.SweepRun(0.0, 0.0, 0.123456).as_dict()["kwh"] == 0.1235
    and (lambda d: d.observe_ceiling(3.14159, 1.0) or d.as_dict()["ceiling"])(_mr_dr.DrawRange()) == [[3.142, 1.0]],
)
_sw_e = _mr_dr.DrawRange()
_mr_dr.note_pass(_sw_e, _sw_level_pass(0, 1.0, 37.0, drawn=3.6))
_mr_dr.note_pass(_sw_e, _mr_dc_replace(_sw_level_pass(0, 1.0, 37.0, drawn=1.2), at=_MR_T0 + timedelta(seconds=30)))
_sw_e_30s = _sw_e.map.sweep.kwh
_mr_dr.note_pass(_sw_e, _mr_dc_replace(_sw_level_pass(0, 1.0, 37.0, drawn=7.2), at=_MR_T0 + timedelta(seconds=10)))
_sw_e_behind = _sw_e.map.sweep.kwh
_mr_dr.note_pass(_sw_e, _mr_dc_replace(_mr_pass(0, origin="plan"),
                                       at=_MR_T0 + timedelta(seconds=30, minutes=_mr_dr.SWEEP_GAP_MIN)))
_sw_e_gap = _sw_e.map.sweep.kwh
_sw_e2 = _mr_dr.DrawRange()
_mr_dr.note_pass(_sw_e2, _sw_level_pass(0, 1.0, 37.0, drawn=3.6))
_mr_dr.note_pass(_sw_e2, _mr_dc_replace(_mr_pass(0, origin="plan"),
                                        at=_MR_T0 + timedelta(seconds=1, minutes=_mr_dr.SWEEP_GAP_MIN)))
R.check(
    "the energy between passes: a listener's pass 30 seconds on holds the reading for "
    "those 30 seconds; a pass stamped behind the last holds it for none; the pass "
    "that closes a sweep exactly SWEEP_GAP_MIN later counts that whole gap, one a "
    "second later counts none",
    abs(_sw_e_30s - 3.6 * 30 / 3600.0) < 1e-12 and _sw_e_behind == _sw_e_30s
    and abs(_sw_e_gap - (_sw_e_behind + 7.2 * _mr_dr.SWEEP_GAP_MIN / 60.0)) < 1e-12
    and _sw_e2.map.sweep.kwh == 0.0,
    f"{_sw_e_30s} {_sw_e_behind} {_sw_e_gap} {_sw_e2.map.sweep.kwh}",
)
_sw_w = _mr_dr.DrawRange()
for _sw_m in range(30):  # one stop at minute 13: two runs of one level
    _mr_dr.note_pass(_sw_w, _mr_dc_replace(
        _sw_level_pass(_sw_m, 2.0, 41.0, drawn=0.1 if _sw_m == 13 else 2.0 if _sw_m < 13 else 2.6),
        inlet_c=30.0 if _sw_m < 13 else 32.0))
for _sw_m in range(30, 40):
    _mr_dr.note_pass(_sw_w, _mr_dc_replace(_sw_level_pass(_sw_m, 1.23456, 39.0), band_low_kw=4.0))
_sw_w.map.take_pass(None)
_sw_w.map.commit_runs(True)
_sw_w.map.rows.append((_MR_MIN0 + 50, 5) + (None,) * 13 + ("sweep", "space"))
_sw_w_y = _mr_dr.sweep_yield(_sw_w)
R.check(
    "the yield's arithmetic: two runs of one level weigh by their steady minutes (10 "
    "and 13: the drawn mean 2.339, the inlet mean 31.13); the fraction is to three "
    "decimals (a third is 0.333) and none on a band with no width; the level is to "
    "three decimals; a sweep row with an unread level belongs to no level",
    [lv["steady_minutes"] for lv in _sw_w_y["levels"]] == [23, 7]
    and _sw_w_y["levels"][0]["drawn_mean_kw"] == round((10 * 2.0 + 13 * 2.6) / 23, 3) == 2.339
    and _sw_w_y["levels"][0]["inlet_mean_c"] == round((10 * 30.0 + 13 * 32.0) / 23, 3)
    and _sw_w_y["levels"][0]["fraction"] == 0.333
    and (_sw_w_y["levels"][1]["fraction"], _sw_w_y["levels"][1]["level_kw"]) == (None, 1.235)
    and _mr_dr.sweep_rows_at(_sw_w, 2.0) == 2 and _mr_dr.sweep_rows_at(_sw_w, 1.2346) == 1,
    f"{_sw_w_y}",
)
R.check(
    "a stored ceiling row drawing exactly RUNNING_FLOOR_KW is dropped, as one under "
    "it; hot water asked at any level is no idle reading",
    [c[0] for c in _mr_dr.DrawRange.from_dict(
        {"ceiling": [[_mr_dr.RUNNING_FLOOR_KW, 1.0], [0.26, 2.0], [0.1, 3.0]]}).ceiling] == [0.26]
    and _mr_dr.is_idle_reading(0.5, _SW_GATE, blocked=False) is False,
)
_sw_loop = _fb_sim(minutes=30, unit="flow")
R.check(
    "the feedback loop still runs through desired on a water set-point (the state "
    "it and the sweep's floor are read from)",
    _sw_loop["held"].feedback is not None,
)
_sw_built = []
_sw_c_first.config_entry.runtime_data = _sw_c_first
_cp_aio.run(_sw_button.async_setup_entry(None, _sw_c_first.config_entry, _sw_built.extend))
R.check(
    "the platform adds the sweep button beside the system-identification one, under "
    "its own key and translation key",
    [type(b).__name__ for b in _sw_built].count("PowerResponseSweepButton") == 1
    and len(_sw_built) == 7
    and [(b._key, b._attr_translation_key) for b in _sw_built if type(b) is _sw_button.PowerResponseSweepButton]
    == [("power_response_sweep", "learning_measure_power_response")],
    f"{[type(b).__name__ for b in _sw_built]}",
)


R.section("R11-SEAM-cycle-reporting: how a failure is reported (D1-s3-05, D1-s3-06, D1-s3-07, D10-s1-01, D7-s2-03)")
import ast as _cr_ast  # noqa: E402
import asyncio as _cr_aio  # noqa: E402
import logging as _cr_logging  # noqa: E402
import pathlib as _cr_path  # noqa: E402
from dataclasses import replace as _cr_replace  # noqa: E402
from types import SimpleNamespace as _CrNS  # noqa: E402

from harness import FakeEntry as _CrEntry  # noqa: E402
from homeassistant.exceptions import ServiceValidationError as _CrSVE  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed as _CrUF  # noqa: E402
from heatpump_optimizer import coordinator as _cr_cm  # noqa: E402
from heatpump_optimizer import diagnostics as _cr_diag  # noqa: E402
from heatpump_optimizer import early_cutoff as _cr_ec  # noqa: E402
from heatpump_optimizer import optimizer as _cr_opt  # noqa: E402
from heatpump_optimizer import services as _cr_svc  # noqa: E402
from heatpump_optimizer import store as _cr_store  # noqa: E402

_CR_PKG = _cr_path.Path(_cr_cm.__file__).parent
_CR_CFG = {"tibber_token": "x", "price_source": "tibber", "weather_entity": "weather.home",
           "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}


class _CrLog(_cr_logging.Handler):
    """Every record the package logs, as (level, message, carries a traceback)."""

    def __init__(self):
        super().__init__(_cr_logging.DEBUG)
        self.rows = []

    def emit(self, record):
        self.rows.append((record.levelname, record.getMessage(), record.exc_info is not None))

    def count(self, level, needle, *, traced=None):
        return sum(1 for lv, msg, tb in self.rows
                   if lv == level and needle in msg and (traced is None or tb == traced))

    def above_debug(self):
        return [r for r in self.rows if r[0] != "DEBUG"]


def _cr_logged(fn):
    log, logger = _CrLog(), _cr_logging.getLogger(_cr_cm.__name__.rsplit(".", 1)[0])
    old = logger.level
    logger.addHandler(log)
    logger.setLevel(_cr_logging.DEBUG)
    try:
        fn()
    finally:
        logger.removeHandler(log)
        logger.setLevel(old)
    return log


def _cr_coord():
    return Coord(FakeHass(), _CrEntry(data=dict(_CR_CFG)))


class _CrStore:
    """A store whose save fails while ``fail`` is set; ``saved`` holds what landed."""

    def __init__(self):
        self.fail, self.saved = True, []

    async def async_wait_for_read(self):
        return None

    async def async_save(self, data):
        if self.fail:
            raise OSError("disk full")
        self.saved.append(data)


# -- D1-s3-05: a persistently failing save is reported once per outage ------
_cr_st, _cr_landed = _CrStore(), []


def _cr_held_run():
    for fail in (True, True, True, False, True):
        _cr_st.fail = fail
        _cr_landed.append(_cr_aio.run(_cr_store.save_held(
            _cr_st, "probe store", lambda: _cr_st.async_save({"k": 1}))))


_cr_held = _cr_logged(_cr_held_run)
_cr_ok_st, _cr_ok_st.fail = _CrStore(), False
_cr_ok = _cr_logged(lambda: _cr_aio.run(_cr_store.save_held(
    _cr_ok_st, "probe store", lambda: _cr_ok_st.async_save({"k": 1}))))
R.check(
    "D1-s3-05: a save failing on three passes logs one ERROR with its traceback, DEBUG while it "
    "holds, Resolved on the save that lands, and ERROR again when it recurs; it never raises; "
    "null control, a save that lands logs nothing above DEBUG",
    _cr_landed == [False, False, False, True, False]
    and _cr_held.count("ERROR", "Could not persist probe store: disk full", traced=True) == 2
    and _cr_held.count("DEBUG", "Still: Could not persist probe store") == 2
    and _cr_held.count("INFO", "Resolved: persist probe store") == 1
    and len(_cr_held.above_debug()) == 3 and _cr_ok.above_debug() == [] and _cr_ok_st.saved == [{"k": 1}],
    f"landed={_cr_landed} rows={_cr_held.rows} ok={_cr_ok.rows}",
)

# A payload builder that raises is held like a failing save, not raised into the cycle.
_cr_bug_st = _CrStore()
_cr_bug_st.fail = False
_cr_bug = _cr_logged(lambda: _cr_landed.append(_cr_aio.run(_cr_store.save_held(
    _cr_bug_st, "probe payload", lambda: _cr_bug_st.async_save({"k": 1 / 0})))))
R.check(
    "D1-s3-05: a payload builder that raises is held as the store's failure (ERROR with its "
    "traceback), not raised into the caller, and nothing is saved",
    _cr_landed[-1] is False and _cr_bug_st.saved == []
    and _cr_bug.count("ERROR", "Could not persist probe payload: division by zero", traced=True) == 1,
    f"{_cr_bug.rows}",
)

# A production persist handler, driven with its store failing on every pass.
_cr_led = _cr_coord()
_cr_led._ledger_store = _CrStore()
_cr_led_log = _cr_logged(lambda: [_cr_aio.run(_cr_led._async_save_ledger()) for _ in range(3)])
_cr_led._ledger_store.fail = False
_cr_led_ok = _cr_logged(lambda: _cr_aio.run(_cr_led._async_save_ledger()))
R.check(
    "D1-s3-05: the coordinator's ledger save failing on three cycles logs one ERROR (it was DEBUG "
    "on every cycle), and the save that lands logs Resolved and stores the ledger",
    _cr_led_log.count("ERROR", "Could not persist ledger", traced=True) == 1
    and len(_cr_led_log.above_debug()) == 1
    and _cr_led_ok.count("INFO", "Resolved: persist ledger") == 1
    and len(_cr_led._ledger_store.saved) == 1 and "ledger" in _cr_led._ledger_store.saved[0],
    f"fail={_cr_led_log.rows} ok={_cr_led_ok.rows}",
)


def _cr_save_sites():
    """Each store save call in the package: (file, line, how a failure is reported).

    ``held``: inside a callable handed to ``store.save_held``. ``propagates``: under no
    broad handler, so a failure reaches the caller. ``swallowed``: under a broad handler
    with neither, the shape D1-s3-05 found at every persist handler.
    """
    out = []
    for path in sorted(_CR_PKG.glob("*.py")):
        if path.name == "store.py":  # the store's own wrappers of the base class's save
            continue
        tree = _cr_ast.parse(path.read_text())
        parents = {c: p for p in _cr_ast.walk(tree) for c in _cr_ast.iter_child_nodes(p)}
        handed = set()  # the callables handed to save_held: lambdas, and local defs by name
        for call in _cr_ast.walk(tree):
            if isinstance(call, _cr_ast.Call) and getattr(call.func, "id", None) == "save_held":
                arg = call.args[2]
                handed.add(arg if isinstance(arg, _cr_ast.Lambda) else ("def", arg.id, parents[call]))
        for call in _cr_ast.walk(tree):
            fn = call.func if isinstance(call, _cr_ast.Call) else None
            if not (isinstance(fn, _cr_ast.Attribute) and fn.attr in ("async_save", "async_save_if_changed")):
                continue
            if isinstance(fn.value, _cr_ast.Name) and fn.value.id == "self":  # a method's own wrapper
                continue
            how, node = "propagates", call
            while node in parents:
                node = parents[node]
                if node in handed or (isinstance(node, _cr_ast.AsyncFunctionDef) and any(
                        h[0] == "def" and h[1] == node.name for h in handed if isinstance(h, tuple))):
                    how = "held"
                    break
                if isinstance(node, _cr_ast.Try) and any(
                        h.type is None or _cr_ast.unparse(h.type) in ("Exception", "BaseException")
                        for h in node.handlers):
                    how = "swallowed"
                    break
            out.append((path.name, call.lineno, how))
    return out


_cr_sites = _cr_save_sites()
_cr_by = {how: [s for s in _cr_sites if s[2] == how] for how in ("held", "propagates", "swallowed")}
R.check(
    "D1-s3-05 census: every store save in the package is held through save_held or propagates to "
    "its caller, none swallowed under a broad handler; precondition, the census finds the 18 "
    "persist handlers persist_seams.py enumerated at the merge base, each now held",
    _cr_by["swallowed"] == [] and len(_cr_by["held"]) >= 18
    and {f for f, _, _ in _cr_by["held"]} >= {
        # the pump duty record's save lives in arbiter_record.py, moved out of pump_arbiter.py
        "arbiter_record.py", "away.py", "boost.py", "coordinator.py", "debugger.py", "dhw_learning.py",
        "duty_switch.py", "legionella.py", "notifier.py", "off_restore.py", "room_record.py"},
    f"{_cr_by}",
)

# -- D1-s3-06: the update cycle's generic arm logs a persisting failure once ---
_cr_up = _cr_coord()
_cr_up_outcomes = []


async def _cr_noop(*_a, **_k):
    return None


async def _cr_broken(*_a, **_k):
    raise RuntimeError("sensor bus down")


def _cr_update_run():
    for first in (False, False, True):  # two cycles, then a setup-time refresh
        _cr_up._skip_solve_once = first
        try:
            _cr_aio.run(_cr_up._async_update_data())
            _cr_up_outcomes.append("ok")
        except _CrUF as err:
            _cr_up_outcomes.append(err.translation_key)


for _cr_name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast",
                 "_async_learn_price_shape"):
    setattr(_cr_up, _cr_name, _cr_noop)
_cr_up._update_current_state = _cr_broken


def _cr_retry_run():
    """Two cycles and a setup-time refresh, then a setup retry: a new coordinator, same entry."""
    global _cr_up
    _cr_update_run()
    first = _cr_up
    _cr_aio.run(first.async_shutdown())  # a failed setup shuts its coordinator down, forgetting hass's latches
    _cr_up = Coord(first.hass, first.entry)
    for _name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast",
                  "_async_learn_price_shape"):
        setattr(_cr_up, _name, _cr_noop)
    _cr_up._update_current_state = _cr_broken
    _cr_up._skip_solve_once = True
    try:
        _cr_aio.run(_cr_up._async_update_data())
    except _CrUF as err:
        _cr_up_outcomes.append(err.translation_key)


_cr_up_log = _cr_logged(_cr_retry_run)
_cr_up._update_current_state = _cr_noop
_cr_up._build_data_dict = lambda: {"recovered": True}


def _cr_recover_run():
    _cr_up._skip_solve_once = True
    _cr_up_outcomes.append(_cr_aio.run(_cr_up._async_update_data()))
    _cr_up._update_current_state = _cr_broken
    _cr_update_run()


_cr_rec_log = _cr_logged(_cr_recover_run)
R.check(
    "D1-s3-06: an unexpected failure persisting over two cycles, a setup-time refresh and a setup "
    "retry's new coordinator logs one ERROR with its traceback (it was ERROR on every cycle and "
    "every retry), each a translated UpdateFailed; the "
    "refresh that succeeds logs Resolved, and the recurrence is an ERROR again (null control: "
    "the transition is still reported)",
    _cr_up_outcomes[:4] == ["update_failed"] * 4
    and _cr_up_log.count("ERROR", "Error updating Heat Pump Optimizer: sensor bus down", traced=True) == 1
    and len(_cr_up_log.above_debug()) == 1
    and _cr_up_outcomes[4] == {"recovered": True}
    and _cr_rec_log.count("INFO", "Resolved: update failed") == 1
    and _cr_rec_log.count("ERROR", "Error updating Heat Pump Optimizer: sensor bus down") == 1,
    f"outcomes={_cr_up_outcomes} first={_cr_up_log.rows} recover={_cr_rec_log.rows}",
)

# -- D1-s3-07: a broad handler that swallows leaves a record ------------------
_cr_best = _CrNS(x=[0.5])
_cr_restart_log = _cr_logged(lambda: _cr_landed.append(_cr_opt._lbfgsb_restart(
    _cr_best, lambda x, *a: (_ for _ in ()).throw(RuntimeError("objective blew up")),
    [(0.0, 1.0)], (), 5, None)))
_cr_sum_coord = _CrNS(_accuracy=_CrNS(summary=lambda: 1 / 0))
_cr_sum_log = _cr_logged(lambda: _cr_landed.append(
    _cr_cm.CoordinatorDiagnostics.of(_cr_sum_coord).learner_summaries))
_cr_view_log = _cr_logged(lambda: _cr_landed.append(
    _cr_diag._never_breaks(lambda c: 1 / 0, None)))
R.check(
    "D1-s3-07: the L-BFGS-B restart, a learner summary and a diagnostics view that raise keep "
    "their fallbacks (the start's point, 'summary unavailable', 'unavailable') and now each "
    "leave a DEBUG record carrying the traceback; nothing above DEBUG",
    _cr_landed[-3] is _cr_best and _cr_landed[-2] == {"accuracy": "summary unavailable"}
    and _cr_landed[-1] == "unavailable"
    and all(log.count("DEBUG", "", traced=True) >= 1 and log.above_debug() == []
            for log in (_cr_restart_log, _cr_sum_log, _cr_view_log)),
    f"restart={_cr_restart_log.rows} summary={_cr_sum_log.rows} view={_cr_view_log.rows}",
)

# _capture_diagnosis_inputs: a state that cannot be copied is no evidence (None), a weather
# read that raises records wind 0.0; each now leaves a DEBUG record.
_cr_dx = _cr_coord()
_cr_dx_state = _cr_dx._ctx._current_state
_cr_dx._ctx = _cr_replace(_cr_dx._ctx, _current_state=object())
_cr_dx_none_log = _cr_logged(lambda: _cr_landed.append(_cr_dx._capture_diagnosis_inputs()))
_cr_dx._ctx = _cr_replace(_cr_dx._ctx, _current_state=_cr_dx_state)
_cr_dx._current_weather = lambda: (_ for _ in ()).throw(RuntimeError("no weather"))
_cr_dx_wind_log = _cr_logged(lambda: _cr_landed.append(_cr_dx._capture_diagnosis_inputs()))
R.check(
    "D1-s3-07: diagnosis inputs whose state cannot be copied are None, and a weather read that "
    "raises records the plan's wind as 0.0; each leaves a DEBUG record with its traceback",
    _cr_landed[-2] is None and isinstance(_cr_landed[-1], dict)
    and _cr_landed[-1]["planned"]["wind_speed"] == 0.0
    and _cr_dx_none_log.count("DEBUG", "Diagnosis inputs not captured", traced=True) == 1
    and _cr_dx_wind_log.count("DEBUG", "Diagnosis wind not captured", traced=True) == 1,
    f"none={_cr_landed[-2]!r} wind={_cr_landed[-1] if isinstance(_cr_landed[-1], str) else 'dict'} "
    f"logs={_cr_dx_none_log.rows} {_cr_dx_wind_log.rows}",
)

# diagnosis.attribute: a baseline the model cannot simulate is no report (None), recorded.
from heatpump_optimizer import diagnosis as _cr_dg  # noqa: E402


def _cr_attribute():
    try:
        return _cr_dg.attribute(_CrNS(simulate_step=lambda *a, **k: 1 / 0), _cr_dx_state, {}, {}, 21.0)
    except Exception as err:  # a mutant that runs on without its baseline fails the check
        return repr(err)


_cr_dg_log = _cr_logged(lambda: _cr_landed.append(_cr_attribute()))
R.check(
    "D1-s3-07 seam rule: a diagnosis whose baseline cannot be simulated is no report (None), and "
    "leaves a DEBUG record with its traceback",
    _cr_landed[-1] is None and _cr_dg_log.count("DEBUG", "Diagnosis baseline not simulated", traced=True) == 1,
    f"{_cr_landed[-1]!r} {_cr_dg_log.rows}",
)


def _cr_silent(path, func):
    """The broad handlers of ``func`` in ``path`` that neither raise nor call anything logging."""
    tree = _cr_ast.parse((_CR_PKG / path).read_text())
    fns = [n for n in _cr_ast.walk(tree) if isinstance(n, (_cr_ast.FunctionDef, _cr_ast.AsyncFunctionDef))
           and n.name == func]
    assert len(fns) == 1, (path, func, len(fns))
    broad = [h for n in _cr_ast.walk(fns[0]) if isinstance(n, _cr_ast.Try) for h in n.handlers
             if h.type is None or _cr_ast.unparse(h.type) in ("Exception", "BaseException")]
    silent = [h.lineno for h in broad if not any(
        isinstance(c, (_cr_ast.Raise,)) or (isinstance(c, _cr_ast.Call) and "_LOGGER" in _cr_ast.unparse(c.func))
        for c in _cr_ast.walk(_cr_ast.Module(body=h.body, type_ignores=[])))]
    return len(broad), silent


_CR_SILENT_SEAMS = [  # D1-s3-07's seven, and the evidence fallbacks D1-s3-07's seam rule returns
    ("coordinator.py", "_record_accuracy"), ("coordinator.py", "_capture_diagnosis_inputs"),
    ("coordinator.py", "of"), ("diagnostics.py", "_coordinator_snapshot"),
    ("diagnostics.py", "_never_breaks"), ("optimizer.py", "_lbfgsb_restart"),
    ("coordinator.py", "_stored_fuse_advisor"), ("coordinator.py", "_track_curve_comfort"),
    ("coordinator.py", "_raise_cop_issue"), ("optimizer.py", "_solver_status"),
    ("config_flow.py", "_omit_unstored_computed"),
    ("config_flow.py", "_prefilled_values"), ("diagnosis.py", "attribute"),
]
_cr_silent_found = {s: _cr_silent(*s) for s in _CR_SILENT_SEAMS}
R.check(
    "D1-s3-07 census: each named handler's function holds a broad handler (precondition: the seam "
    "is where the census reads it) and none of them is silent",
    all(n >= 1 and silent == [] for n, silent in _cr_silent_found.values()),
    f"{_cr_silent_found}",
)

# -- D10-s1-01: set_away refuses a return time that neither clears nor parses --
_CR_BAD_RETURNS = ["18:00", "tomorrow", "2026-13-01T10:00:00", "not a date", "25:99", " x "]
_CR_GOOD_RETURNS = [None, "", "unknown", "unavailable", "2026-07-12T18:00:00+00:00", "2026-07-12 18:00"]


class _CrAwayCoord:
    def __init__(self):
        self.calls = []

    async def async_set_away(self, **kwargs):
        self.calls.append(kwargs)


_cr_away_coord = _CrAwayCoord()
_cr_loaded = _cr_svc._loaded_coordinators
_cr_svc._loaded_coordinators = lambda hass, target_entry=None: [("e1", _cr_away_coord)]
_cr_refused = []
try:
    for _cr_raw in _CR_BAD_RETURNS + _CR_GOOD_RETURNS:
        try:
            _cr_aio.run(_cr_svc.handle_set_away(FakeHass(), _CrNS(data={"active": True, "return_time": _cr_raw})))
        except _CrSVE as _cr_err:
            _cr_refused.append((_cr_raw, _cr_err.translation_key, _cr_err.translation_placeholders))
finally:
    _cr_svc._loaded_coordinators = _cr_loaded
R.check(
    "D10-s1-01: set_away refuses each of six return times that neither clear nor parse with the "
    "translated away_invalid_return_time, before any write; null control, the clearing values and "
    "two parseable times reach the coordinator unchanged",
    [r[0] for r in _cr_refused] == _CR_BAD_RETURNS
    and all(k == "away_invalid_return_time" and p == {"return_time": str(raw)} for raw, k, p in _cr_refused)
    and [c["return_time"] for c in _cr_away_coord.calls] == _CR_GOOD_RETURNS,
    f"refused={_cr_refused} calls={_cr_away_coord.calls}",
)

# -- D7-s2-03 / ADR-003: a change publishes a new context; the held cutoff reads it --
_cr_ctx = _cr_coord()
_cr_old = _cr_ctx._ctx
_cr_old_cfg = (_cr_old._opt_config.target_temp, _cr_old._opt_config.comfort_weight)
_cr_aio.run(_cr_ctx.async_set_target_temperature(_cr_old_cfg[0] + 1.0))
_cr_mid = _cr_ctx._ctx
_cr_ctx._comfort_weight = lambda: _cr_old_cfg[1] + 2.0
_cr_ctx._apply_comfort_weight()
R.check(
    "D7-s2-03: a target change and a comfort-weight change each publish a new context; a holder of "
    "the old context keeps the values it was handed (it saw both edits through the shared config)",
    (_cr_old._opt_config.target_temp, _cr_old._opt_config.comfort_weight) == _cr_old_cfg
    and _cr_mid is not _cr_old and _cr_mid._opt_config.target_temp == _cr_old_cfg[0] + 1.0
    and _cr_mid._opt_config.comfort_weight == _cr_old_cfg[1]
    and _cr_ctx._ctx is not _cr_mid and _cr_ctx._ctx._opt_config.comfort_weight == _cr_old_cfg[1] + 2.0
    and _cr_ctx._ctx._opt_config.target_temp == _cr_old_cfg[0] + 1.0,
    f"old={_cr_old._opt_config.target_temp, _cr_old._opt_config.comfort_weight} "
    f"mid={_cr_mid._opt_config.target_temp, _cr_mid._opt_config.comfort_weight} "
    f"live={_cr_ctx._ctx._opt_config.target_temp, _cr_ctx._ctx._opt_config.comfort_weight}",
)

# ADR-003's stale-holder acceptance: the cutoff armed with the coordinator's own inputs,
# then a published change, judges the next reading on the replaced configuration.
_cr_held_ec = _cr_ec.CutoffState()
_cr_now = datetime.now(timezone.utc)
# A plan colder than any comfort target, so the target is what sets the threshold.
_cr_ctx._optimization_result = _CrNS(timestamps=[_cr_now - timedelta(minutes=15), _cr_now + timedelta(minutes=15)],
                                     room_temp_trajectory=[5.0, 5.0, 5.0])
_cr_aio.run(_cr_ec.arm(_cr_held_ec, _cr_ctx.arbiter_inputs, None, lambda _f: None))


def _cr_threshold():
    """The held cutoff's threshold now; a mutant that drops the config fails the check below."""
    try:
        return _cr_ec.threshold(_cr_held_ec.wiring.inputs(), _cr_now)
    except AttributeError as err:
        return repr(err)


_cr_before = _cr_threshold()
_cr_cfg_now = _cr_ctx._ctx._opt_config
_cr_ctx._ctx.publish_config(_cr_ctx, comfort_temp_day=_cr_cfg_now.comfort_temp_day + 3.0,
                            comfort_temp_night=_cr_cfg_now.comfort_temp_night + 3.0)
_cr_seen = _cr_held_ec.wiring.inputs().opt_config
_cr_after = _cr_threshold()
R.check(
    "ADR-003 stale holder: after the cutoff is armed, a published configuration change is what the "
    "held cutoff reads at the next reading (its threshold rises by the 3.0 K the comfort target "
    "rose); null control, the threshold read before the change is the old target's",
    _cr_seen is _cr_ctx._ctx._opt_config and _cr_seen is not _cr_cfg_now
    and isinstance(_cr_before, float) and isinstance(_cr_after, float)
    and abs((_cr_after - _cr_before) - 3.0) < 1e-9,
    f"before={_cr_before} after={_cr_after} seen_is_live={_cr_seen is _cr_ctx._ctx._opt_config}",
)



R.section("fabric_learning: the fabric folds as functions of interval values")
# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
# -- fabric_learning: the fabric folds as functions of interval values -----
# The buffer, gains and house folds and the re-anchor law's tail are handed
# values and return the new parameter; the coordinator keeps the clock, the
# freeze question, the counters and the applies. Every expectation below is a
# literal worked from the documented constants, never the module's expression.
# The buffer's: -ln(30/40) * 25 °C is one hour's 60 -> 50 °C decay against the
# 20 °C ambient, at the 25 °C reference difference.
import dataclasses as _fab_dc  # noqa: E402
from datetime import datetime as _fab_datetime  # noqa: E402
from types import SimpleNamespace as _fab_ns  # noqa: E402

from heatpump_optimizer import fabric_learning as _fab  # noqa: E402
# The thermal model's two symbols, as the module under test binds them.
_FabParams, _fab_newton = _fab.ThermalParameters, _fab.learner_newton_step

_FAB_OBSERVED = 7.192051811294522
_FAB_BOUNDS = (0.5, 30.0)


def _fab_near(got, want, tol=1e-9):
    return got is not None and all(abs(g - w) <= tol for g, w in zip(got, want, strict=True))


_fab_up = _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, _FAB_BOUNDS)
_fab_down = _fab.fold_buffer_cooling(20.0, 60.0, 50.0, 1.0, _FAB_BOUNDS)
R.check(
    "fabric: the buffer envelope adopts a lower observation fast and a higher one slowly",
    _fab_near(_fab_up, (_FAB_OBSERVED, 0.98 * 6.0 + 0.02 * _FAB_OBSERVED))
    and _fab_near(_fab_down, (_FAB_OBSERVED, 0.75 * 20.0 + 0.25 * _FAB_OBSERVED)),
    f"up {_fab_up} down {_fab_down}",
)
_fab_gates = {
    "dt at the minimum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 0.15, (0.5, 60.0)),
    "dt below the minimum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 0.1499, (0.5, 60.0)),
    "dt at the maximum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 3.0, _FAB_BOUNDS),
    "dt above the maximum": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 3.0001, _FAB_BOUNDS),
    "dt not a number": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, float("nan"), _FAB_BOUNDS),
    "tank level": _fab.fold_buffer_cooling(6.0, 50.0, 50.0, 1.0, (-1.0, 30.0)),
    "tank warmed": _fab.fold_buffer_cooling(6.0, 50.0, 50.01, 1.0, (-1.0, 30.0)),
    "end at the useful difference": _fab.fold_buffer_cooling(6.0, 30.0, 24.0, 1.0, _FAB_BOUNDS),
    "end below the useful difference": _fab.fold_buffer_cooling(6.0, 30.0, 23.99, 1.0, _FAB_BOUNDS),
    "observed at both bounds": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, (_FAB_OBSERVED, _FAB_OBSERVED)),
    "observed under the low bound": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, (7.2, 30.0)),
    "observed over the high bound": _fab.fold_buffer_cooling(6.0, 60.0, 50.0, 1.0, (0.5, 7.19)),
}
_FAB_GATES_WANT = {
    "dt at the minimum": (47.94701207529682, 6.838940241505936),
    "dt below the minimum": None,
    "dt at the maximum": (2.3973506037648407, 5.0993376509412105),
    "dt above the maximum": None,
    "dt not a number": None,
    "tank level": (0.0, 4.5),
    "tank warmed": None,
    "end at the useful difference": (22.907268296853875, 6.338145365937077),
    "end below the useful difference": None,
    "observed at both bounds": (_FAB_OBSERVED, 0.98 * 6.0 + 0.02 * _FAB_OBSERVED),
    "observed under the low bound": None,
    "observed over the high bound": None,
}
_fab_gate_wrong = sorted(
    label for label, want in _FAB_GATES_WANT.items()
    if (want is None) != (_fab_gates[label] is None)
    or (want is not None and not _fab_near(_fab_gates[label], want))
)
R.check(
    "fabric: each buffer gate refuses past its edge and folds on it",
    not _fab_gate_wrong and len(_fab_gates) == len(_FAB_GATES_WANT),
    f"wrong: {_fab_gate_wrong} got {[(k, _fab_gates[k]) for k in _fab_gate_wrong]}",
)

# The gains fold. Defaults: 0.3 kW of gains, a 10 kWh/°C room. A 0.01 °C
# residual over a quarter hour is 0.4 kW, and a twentieth of it is folded.
_fab_p = _FabParams()
_fab_p2 = _fab_dc.replace(_fab_p, two_zone_enabled=True)
_FAB_T3 = _fab_datetime(2026, 1, 1, 3, 30)
_fab_seeded = _fab.fold_internal_gains(None, _fab_p, _FAB_T3, 0.01, 0.25)
R.check(
    "fabric: the gains fold seeds 24 hours at the configured gain and moves the interval's hour",
    _fab_seeded is not None
    and len(_fab_seeded) == 24
    and abs(_fab_seeded[3] - 0.32) < 1e-12
    and all(g == 0.3 for h, g in enumerate(_fab_seeded) if h != 3)
    and _fab.fold_internal_gains(None, _fab_p, _fab_datetime(2026, 1, 1, 23, 59), 0.01, 0.25)[23] != 0.3,
    f"profile {_fab_seeded}",
)
_fab_held = [0.3] * 24
_fab_held[3] = 0.6
_fab_before = list(_fab_held)
_fab_rest = _fab.fold_internal_gains(_fab_held, _fab_p, _FAB_T3, 0.0, 0.25)
_fab_nan_new = _fab.fold_internal_gains(None, _fab_p, _FAB_T3, float("nan"), 0.25)
_fab_nan_held = _fab.fold_internal_gains(_fab_held, _fab_p, _FAB_T3, float("nan"), 0.25)
R.check(
    "fabric: a zero residual leaves a learned hour where it is, and a non-finite one folds nothing",
    _fab_rest == _fab_before
    and _fab_nan_new == [0.3] * 24
    and _fab_nan_held == _fab_before,
    f"rest {_fab_rest[3]} nan-new {_fab_nan_new} nan-held {_fab_nan_held}",
)
_fab_moved = _fab.fold_internal_gains(_fab_held, _fab_p, _FAB_T3, 0.01, 0.25)
R.check(
    "fabric: the gains fold returns a new list and never writes the one it was handed",
    _fab_held == _fab_before
    and _fab_moved is not _fab_held
    and abs(_fab_moved[3] - 0.62) < 1e-12,
    f"held {_fab_held[3]} moved {_fab_moved[3]}",
)
R.check(
    "fabric: the gains fold clips an hour to [0, three times the configured gain], floored at 0.05 kW",
    abs(_fab.fold_internal_gains(None, _fab_p, _FAB_T3, 1.0, 0.25)[3] - 0.9) < 1e-12
    and _fab.fold_internal_gains(None, _fab_p, _FAB_T3, -1.0, 0.25)[3] == 0.0
    and abs(
        _fab.fold_internal_gains(
            None, _fab_dc.replace(_fab_p, internal_gains=0.0), _FAB_T3, 1.0, 0.25
        )[3]
        - 0.15
    )
    < 1e-12,
    "clip",
)
# `ThermalParameters` floors a thermal mass, so the mass gate is driven with a
# stand-in carrying the three fields the fold reads.
_FAB_MASSLESS = _fab_ns(
    two_zone_enabled=False, heat_loss_coefficient=0.15, room_thermal_mass=1e-6, internal_gains=0.3
)
R.check(
    "fabric: no interval start, no elapsed time or no thermal mass hands the profile back unseeded",
    _fab.fold_internal_gains(None, _fab_p, None, 0.01, 0.25) is None
    and _fab.fold_internal_gains(_fab_held, _fab_p, None, 0.01, 0.25) is _fab_held
    and _fab.fold_internal_gains(None, _fab_p, _FAB_T3, 0.01, 1e-6) is None
    and _fab.fold_internal_gains(None, _fab_p, _FAB_T3, 0.01, 2e-6) is not None
    and _fab.fold_internal_gains(None, _FAB_MASSLESS, _FAB_T3, 0.01, 0.25) is None,
    "gates",
)

# The house step: the Newton step about the fitted zone's terms. One zone
# fits 0.15 kW/°C on 10 kWh/°C, two zones the upper floor's 0.08 on 3.0; the
# 0.5 trust region and the 0.02 alpha are stated here, not read back.
_fab_house_1 = _fab.fold_house_heat_loss(1.0, _fab_p, 0.02, 15.0, 0.25)
_fab_house_2 = _fab.fold_house_heat_loss(1.0, _fab_p2, 0.02, 15.0, 0.25)
R.check(
    "fabric: the house step is learner_newton_step on the fitted zone's terms",
    _fab_near(_fab_house_1, (0.6444444444444444, 0.9928888888888888))
    and _fab_near(_fab_house_2, (0.8, 0.996))
    and _fab_house_1
    == _fab_newton(1.0, 0.15, 10.0, 0.02, 15.0, 0.25, trust_region=0.5, alpha=0.02)
    and _fab_house_2
    == _fab_newton(1.0, 0.08, 3.0, 0.02, 15.0, 0.25, trust_region=0.5, alpha=0.02)
    and _fab_near(_fab.fold_house_heat_loss(1.0, _fab_p, 0.05, 15.0, 0.25), (0.5, 0.99)),
    f"one zone {_fab_house_1} two zones {_fab_house_2}",
)

# The anchors: one zone is the coefficient; two zones the upper nameplate
# plus the lower one at the learned ratio, 0.08 + 0.07 * 1.7.
_fab_anchor_1 = _fab.heat_loss_anchors(_fab_p, {}, False, 1.7)
_fab_anchor_2 = _fab.heat_loss_anchors(_fab_p2, {}, False, 1.7)
R.check(
    "fabric: the stored anchors in one zone and in two",
    set(_fab_anchor_1)
    == {"house_heat_loss_anchor", "lower_floor_loss_anchor", "house_heat_loss_basis", "heat_loss_zone_entities"}
    and _fab_anchor_1["house_heat_loss_anchor"] == 0.15
    and _fab_anchor_1["lower_floor_loss_anchor"] is None
    and _fab_anchor_2["house_heat_loss_anchor"] == 0.199
    and _fab_anchor_2["lower_floor_loss_anchor"] == 0.07
    and _fab.heat_loss_anchors(_fab_p2, {}, False, 1.23456789)["house_heat_loss_anchor"] == 0.16642
    and _fab_anchor_1["house_heat_loss_basis"] == "commanded",
    f"one {_fab_anchor_1} two {_fab_anchor_2}",
)


def _fab_live(total, lower=None, basis="commanded"):
    return {
        "house_heat_loss_anchor": total,
        "lower_floor_loss_anchor": lower,
        "house_heat_loss_basis": basis,
        "heat_loss_zone_entities": None,
    }


_FabL = _fab.HeatLossLearned
_fab_ra = {
    "below the gate": _fab.reanchor_learned(_FabL(1.3, 200, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.156)),
    "no stored anchor": _fab.reanchor_learned(_FabL(1.3, 200, 1.0, 0), (0.0, 0.0), "commanded", _fab_live(0.30)),
    "unmoved, same basis": _fab.reanchor_learned(_FabL(1.3, 200, 1.0, 50), (0.15, 0.0), "commanded", _fab_live(0.15)),
    "unmoved, later basis": _fab.reanchor_learned(
        _FabL(1.3, 200, 1.0, 50), (0.15, 0.0), "commanded", _fab_live(0.15, basis="measured_heat")
    ),
    "doubled": _fab.reanchor_learned(_FabL(1.3, 200, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.30)),
    "doubled, no evidence": _fab.reanchor_learned(_FabL(1.3, 0, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.30)),
    "scale inexpressible": _fab.reanchor_learned(_FabL(1.3, 2000, 1.0, 0), (0.15, 0.0), "commanded", _fab_live(0.015)),
    "two zones, lower doubled": _fab.reanchor_learned(
        _FabL(1.2, 300, 1.5, 300), (0.08 + 0.07 * 1.5, 0.07), "commanded", _fab_live(0.08 + 0.14 * 1.5, 0.14)
    ),
    "ratio inexpressible": _fab.reanchor_learned(
        _FabL(1.2, 3000, 2.5, 3000), (0.08 + 0.07 * 2.5, 0.07), "commanded", _fab_live(0.08 + 0.002 * 2.5, 0.002)
    ),
}
_FAB_RA_WANT = {
    "below the gate": None,
    "no stored anchor": None,
    "unmoved, same basis": None,
    "unmoved, later basis": (1.0, 0, 1.0, 0),
    "doubled": (0.6561557813120026, 200, 1.0, 0),
    "doubled, no evidence": (1.0, 0, 1.0, 0),
    "scale inexpressible": (1.0, 0, 1.0, 0),
    "two zones, lower doubled": (1.1977141903286788, 300, 0.7520111453210727, 300),
    "ratio inexpressible": (1.0, 0, 1.0, 0),
}
_fab_ra_wrong = sorted(
    label for label, want in _FAB_RA_WANT.items()
    if (want is None) != (_fab_ra[label] is None)
    or (
        want is not None
        and not (
            _fab_near(_fab_ra[label], want)
            and (_fab_ra[label].scale_samples, _fab_ra[label].ratio_samples) == (want[1], want[3])
        )
    )
)
R.check(
    "fabric: the re-anchor is None below its gate, zeroes evidence a later basis voids, and resets with the count",
    not _fab_ra_wrong and len(_fab_ra) == len(_FAB_RA_WANT),
    f"wrong: {[(k, _fab_ra[k]) for k in _fab_ra_wrong]}",
)

R.check(
    "fabric: confidence is 0 with no evidence or a negative count, and one alpha after one sample",
    _fab.house_loss_confidence(0) == 0.0
    and _fab.house_loss_confidence(-3) == 0.0
    and abs(_fab.house_loss_confidence(1) - 0.02) < 1e-12
    and abs(_fab.house_loss_confidence(200) - 0.9824120533942785) < 1e-12,
    f"{_fab.house_loss_confidence(-3)} {_fab.house_loss_confidence(1)}",
)

# The coordinator still answers under the names it reads itself; the
# re-anchor's step gate, which it no longer reads, is the module's alone.
from heatpump_optimizer import coordinator as _fab_coord  # noqa: E402

R.check(
    "fabric: the coordinator holds the module's own objects, not copies",
    _fab_coord.house_loss_confidence is _fab.house_loss_confidence
    and _fab_coord._house_loss_terms is _fab.house_loss_terms
    and _fab_coord._zone_capacity is _fab.zone_capacity
    and _fab_coord._learned_zone_temperature is _fab.learned_zone_temperature
    and _fab_coord.HOUSE_LOSS_ALPHA == _fab.HOUSE_LOSS_ALPHA == 0.02
    and _fab.HOUSE_LOSS_MAX_STEP == 0.05
    and not hasattr(_fab_coord, "HOUSE_LOSS_MAX_STEP")
    and _fab_coord._LEARNER_TRUST_REGION == _fab.LEARNER_TRUST_REGION == 0.5
    and not hasattr(Coord, "_house_heat_loss_anchor"),
    "identity",
)

sys.exit(R.close("FEATURE CHECKS (surface)"))
