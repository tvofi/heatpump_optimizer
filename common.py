"""A house on the repository's own test coordinator, its clock, its sensors and the record (live review probe)."""
import asyncio, json, sys, os, contextlib, random
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
import harness  # noqa
from harness import FakeState
from plants import _t2_coord
from homeassistant.util import dt as sdt
from homeassistant.helpers import storage
import heatpump_optimizer.coordinator as co
from heatpump_optimizer import day_record as dr, ledger, running_signal as rs, rooms

T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def price(at):
    return 1.0 + (at.timestamp() // 900 % 37) / 50.0


READS = mock.patch.object(co, "_price_reads", lambda _c: ledger.PriceReads(
    lambda starts: [price(s) for s in starts], lambda a, b: 0.45, lambda s, w: None))


def house(at, minutes=30, entry_id="lv", sensors=None, **options):
    sdt.freeze(at)
    sensors = {"indoor_temp_entity": ("sensor.in", 21.3), "outdoor_temp_entity": ("sensor.out", -4.0),
               "dhw_temp_entity": ("sensor.dhw", 48.0)} if sensors is None else sensors
    c = _t2_coord(**options, **{k: e for k, (e, _v) in sensors.items()}, optimization_interval=minutes)
    c.entry.entry_id = entry_id
    c._get_current_price = lambda: price(sdt.now())
    for entity, value in sensors.values():
        c.hass.states.set(entity, FakeState(str(value), unit="\u00b0C"))
    c._current_state.room_temperature = 20.5
    return c


async def cycle(c, at, reason="cheap_price", *, kw=2.0, dhw_kw=0.0, measured=1.9, step=0.0, mode="optimizing"):
    """One interval's close, the next one's action, and the record's own step ``step`` seconds later."""
    sdt.freeze(at)
    c._measured_power = measured if "heat_pump_power_entity" in c.entry.data else None
    rs.refresh(rs.signal_for(c), at)
    c.adopt_action({"mode": mode, "power": kw, "dhw_power": dhw_kw, "space_reason": reason,
                    "dhw_reason": "dhw_window" if dhw_kw else "idle"})
    if step:
        at = at + timedelta(seconds=step)
        sdt.freeze(at)
    c._record_accuracy()
    await dr.async_note_cycle(c, at)


def cells(rec, column, start, count):
    first = int(start.timestamp()) // 900
    out = []
    for q in range(first, first + count):
        v = rec.ring.cells[column][q % dr.QUARTERS] if rec.ring.has(q) else dr.NONE
        out.append(None if v == dr.NONE else rec.ring.codes[v] if column in dr.WHY else v / dr.COLUMNS[column][0])
    return out


def run(body):
    with READS:
        return asyncio.run(body())
