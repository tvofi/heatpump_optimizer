"""The pump's power switch: its one writer, and the time after which it comes on again without an order.

The time (``heat_pump_switch_return_minutes``) is the switch's own: a relay's timer, or a script on the device. With none
entered an off that stands is sent every cycle. With one it is sent again each quarter of the time, so two orders may be lost,
only while it is the optimizer's own off, and never where the switch is about to come on. Home Assistant gone, nobody sends
it, and the switch comes on. Seen once, that is the proof; until then no off is repeated, so the first long pause is the test.
"""
from __future__ import annotations

import asyncio
import contextlib
import logging
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.util import dt as dt_util

from . import const, duty_ledger, fault_hold, off_restore, write_door
from .arbiter_record import state_for
from .drift import stored_instant, utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import switch_reads
from .log_latch import log_held
from .write_record import Sent, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

#: The hold of the power switch.
SUPPLY = "pump_arbiter_supply"
#: An off this near its end is left to run out, and a return this late is still the switch's own.
MARGIN, LATE = timedelta(minutes=2), timedelta(minutes=5)
#: How long a switch may still read on after an off.
ECHO = timedelta(seconds=60)
#: How long a seen return or failure speaks for the switch.
PROOF_FOR = timedelta(days=60)
#: How long lending back mode and set-points (lock wait included) may take before the off goes anyway.
LEND_TIMEOUT_S = 10.0
#: The ledger slots lent back before a timed off.
_TIMED_KEYS = tuple(key for key, kind in off_restore.HOLDS.items() if off_restore.TIMED in kind.exits)


@dataclass
class _SwitchState:
    """In-memory state of the switch's timed off across one run."""

    sent_off: datetime | None = None
    pause_start: datetime | None = None
    repeats: int = 0
    ordered_on: bool = False
    bare_retry: bool = False
    needs_lend: bool = False
    returned: bool = False


_STATE: WeakKeyDictionary[Any, _SwitchState] = WeakKeyDictionary()


def _state(entry: HeatPumpOptimizerConfigEntry) -> _SwitchState:
    return _STATE.setdefault(entry, _SwitchState())


def on_off_service(entity_id: str, on: bool) -> tuple[str, str]:
    """The ``(domain, service)`` that switches ``entity_id`` on or off (#1526).

    Routed by the target's own domain: Home Assistant resolves
    ``switch.turn_on`` only against ``switch.*`` entities, and the heat-pump
    slot also accepts ``input_boolean`` and ``climate`` targets.
    """
    return entity_id.split(".", 1)[0], "turn_on" if on else "turn_off"


async def send(hass: Any, entity_id: str, on: float) -> Sent:
    return await write_door.call(hass, *on_off_service(entity_id, bool(on)), {"entity_id": entity_id},
                                 lambda: switch_reads(hass, entity_id) is bool(on))


def limit(config: Any) -> timedelta | None:
    """The switch's own time, where one in range is entered for a ``switch.*``: a helper passes no repeat on."""
    cfg = EntryConfig.from_mapping(config)
    minutes = cfg.heat_pump_switch_return_minutes
    in_range = minutes is not None and const.HEAT_PUMP_SWITCH_RETURN_MIN_MINUTES <= minutes <= const.HEAT_PUMP_SWITCH_RETURN_MAX_MINUTES
    return timedelta(minutes=minutes) if in_range and minutes is not None and str(cfg.heat_pump_switch_entity or "").startswith("switch.") else None


def _age_s(now: datetime, then: datetime | None) -> float | None:
    """Elapsed real UTC seconds from ``then`` to ``now``; None when unknown or ahead of ``now`` (S8)."""
    if then is None:
        return None
    elapsed = utc_elapsed_seconds(now, then)
    return None if elapsed < 0 else elapsed


def _fresh(row: Mapping[str, Any], key: str, now: datetime) -> datetime | None:
    at = stored_instant(row.get(key))
    age = _age_s(now, at)
    return at if age is not None and age < PROOF_FOR.total_seconds() else None


def _identity(config: Any) -> dict[str, Any]:
    cfg = EntryConfig.from_mapping(config)
    return {"entity": cfg.heat_pump_switch_entity, "minutes": cfg.heat_pump_switch_return_minutes}


def _timer_row(entry: HeatPumpOptimizerConfigEntry, config: Any, *, create: bool = False) -> dict[str, Any]:
    kept = off_restore.consumer_state(entry, SUPPLY)
    want = _identity(config)
    row = kept.get("timer")
    if isinstance(row, dict) and want.items() <= row.items():
        return row
    if not create:
        return {}
    fresh: dict[str, Any] = dict(want)
    kept["timer"] = fresh
    return fresh


def _in_window(age_s: float | None, time_s: float) -> bool:
    return age_s is not None and time_s - MARGIN.total_seconds() <= age_s <= time_s + LATE.total_seconds()


def came_back(entry: HeatPumpOptimizerConfigEntry, config: Any, now: datetime) -> bool | None:
    """Whether the switch as entered came back by itself lately; False if noted missing; None not known."""
    row = _timer_row(entry, config)
    if not row:
        return None
    if _fresh(row, "came_at", now) is not None or (row.get("came") is True and _fresh(row, "at", now) is not None):
        return True
    if row.get("not_back") and _fresh(row, "at", now) is not None:
        return False
    return None


def proof_status(entry: HeatPumpOptimizerConfigEntry, config: Any, now: datetime) -> dict[str, Any]:
    """Current stop-proof and last-lend facts for the settings check."""
    row = _timer_row(entry, config)
    came_at = _fresh(row, "came_at", now) or (_fresh(row, "at", now) if row.get("came") is True else None)
    held_at = _fresh(row, "held_at", now)
    fail_at = _fresh(row, "fail_at", now)
    lend = off_restore.consumer_state(entry, SUPPLY).get("lend")
    return {
        "minutes": EntryConfig.from_mapping(config).heat_pump_switch_return_minutes,
        "came_min": row.get("came_min") if came_at is not None else None,
        "came_date": f"{came_at.day} {came_at.strftime('%B')}" if came_at is not None else "",
        "held_past": held_at is not None and bool(row.get("held_past")),
        "not_back": fail_at is not None and bool(row.get("not_back")),
        "other_twice": fail_at is not None and bool(row.get("other_twice")),
        "other_min": row.get("other_min") if fail_at is not None else None,
        "repeat_failed": fail_at is not None and bool(row.get("repeat_failed")),
        "lend": dict(lend) if isinstance(lend, Mapping) else {},
    }


def _last_off(entry: HeatPumpOptimizerConfigEntry | None) -> datetime | None:
    if entry is None:
        return None
    st = _STATE.get(entry)
    if st is not None:
        if st.sent_off is not None:
            return st.sent_off
        if st.returned:
            return None
    hold = off_restore.held_for(entry, SUPPLY)
    return None if hold is None else hold.last_off


def _last_on(entry: HeatPumpOptimizerConfigEntry) -> bool:
    """Whether the last order was our on, landed or not, which the switch may not show yet (S4)."""
    st = _STATE.get(entry)
    if st is not None and st.ordered_on:
        return True
    return bool(getattr(off_restore.held_for(entry, SUPPLY), "written", None))


def _owe_off(entry: HeatPumpOptimizerConfigEntry) -> None:
    coord = getattr(entry, "runtime_data", None)
    if coord is not None and not _last_on(entry):
        state_for(coord).supply_told.sending(0.0)


def _record_return(
    entry: HeatPumpOptimizerConfigEntry, config: Any, now: datetime, age_s: float | None, pause_s: float | None,
    repeats: int, time_s: float,
) -> None:
    row = _timer_row(entry, config, create=True)
    if repeats >= 1:
        if _in_window(pause_s, time_s):
            row["repeat_failed"], row["fail_at"] = True, now.isoformat()
        return
    if _in_window(age_s, time_s):
        row["came"], row["came_at"], row["at"] = True, now.isoformat(), now.isoformat()
        row["came_min"] = round((age_s or 0.0) / 60.0)
        _owe_off(entry)
        return
    if age_s is not None and age_s >= 60.0:
        mins = round(age_s / 60.0)
        prev = row.get("other_min")
        if isinstance(prev, (int, float)) and abs(prev - mins) <= MARGIN.total_seconds() / 60.0:
            row["other_twice"], row["fail_at"] = True, now.isoformat()
        row["other_min"] = mins


def came_on(config: Any, entry: HeatPumpOptimizerConfigEntry, dropout: bool = False) -> None:
    """The held switch came on without an order or a person: prove the timer, or note a wrong return (S7)."""
    st = _state(entry)
    sent = st.sent_off if st.sent_off is not None else _last_off(entry)
    st.sent_off, st.returned = None, True
    pause_start, repeats = st.pause_start, st.repeats
    st.pause_start, st.repeats = None, 0
    time, now = limit(config), dt_util.now()
    if sent is None or time is None or dropout:
        return
    _record_return(entry, config, now, _age_s(now, sent), _age_s(now, pause_start or sent), repeats, time.total_seconds())


def going_off(entry: HeatPumpOptimizerConfigEntry | None, now: datetime) -> bool:
    """Whether a timed off was sent so lately that the switch may still read on (S6)."""
    age_s = _age_s(now, _last_off(entry))
    return age_s is not None and age_s < ECHO.total_seconds()


def off_again(entry: HeatPumpOptimizerConfigEntry, config: Any, now: datetime) -> bool:
    """Whether an off goes to a switch that already reads off (S1-S4, S7, S8)."""
    time = limit(config)
    if time is None:
        return True
    if off_restore.held_for(entry, SUPPLY) is None or _last_on(entry):
        return False
    sent = _last_off(entry)
    if sent is None:
        return True
    age_s, time_s = _age_s(now, sent), time.total_seconds()
    if age_s is None or _in_window(age_s, time_s):
        return False
    return age_s >= (time_s / 4.0 if came_back(entry, config, now) else time_s)


def _mark_elapsed(entry: HeatPumpOptimizerConfigEntry, config: Any, now: datetime, time: timedelta) -> bool:
    """Record ``not_back`` or ``held_past`` once N + 5 real minutes have elapsed while the switch stays off."""
    st = _state(entry)
    sent = _last_off(entry)
    if sent is None or off_restore.held_for(entry, SUPPLY) is None or _last_on(entry):
        return False
    limit_s = time.total_seconds() + LATE.total_seconds()
    if st.repeats == 0:
        age_s = _age_s(now, sent)
        if age_s is not None and age_s > limit_s:
            row = _timer_row(entry, config, create=True)
            if not row.get("not_back"):
                row["not_back"], row["fail_at"], row["at"] = True, now.isoformat(), now.isoformat()
                return True
        return False
    pause_s = _age_s(now, st.pause_start or sent)
    if pause_s is not None and pause_s > limit_s:
        row = _timer_row(entry, config, create=True)
        if not row.get("held_past"):
            row["held_past"], row["held_at"] = True, now.isoformat()
            return True
    return False


def _record_lend(entry: HeatPumpOptimizerConfigEntry, *, timed_out: bool) -> None:
    lend: dict[str, bool] = {}
    for key in _TIMED_KEYS:
        hold = off_restore.held_for(entry, key)
        if hold is None:
            lend[key] = not timed_out
        else:
            lend[key] = not timed_out and hold.before is not None and hold.written == hold.before
    off_restore.consumer_state(entry, SUPPLY)["lend"] = lend


async def _lend_then_order(
    hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, reason: str, *, repeat: bool,
) -> Sent:
    coord = getattr(entry, "runtime_data", None)
    lock = None if coord is None else state_for(coord).lock
    acquired = False
    timed_out = False
    try:
        async with asyncio.timeout(LEND_TIMEOUT_S):
            if lock is not None:
                await lock.acquire()
                acquired = True
            await off_restore.async_restore(hass, entry, config, off_restore.TIMED)
    except TimeoutError:
        timed_out = True
        _LOGGER.warning("Timed off for %s: lending back mode and set-points took over %g s; switching off anyway",
                        entity_id, LEND_TIMEOUT_S)
    _record_lend(entry, timed_out=timed_out)
    try:
        return await _order(hass, entry, config, entity_id, False, reason, repeat=repeat)
    finally:
        if acquired and lock is not None:
            lock.release()


async def switch_supply(hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, on: bool, reason: str) -> Sent:
    """Write the pump's power switch (one writer; off arms :data:`SUPPLY`; notes ``reason``); errors latched.

    Armed, booked and disarmed only for a switch that hears the call; one that is away is owed (D16-s2-76).
    Before a timed off the owner's mode and set-points are lent back, as the switch comes on to what it finds."""
    if log_held(entry, f"supply_away:{entity_id}", not delivers_to(hass.states.get(entity_id)),
                "Heat pump switch %s is missing or unavailable: not switched until it is back", entity_id):
        return Sent.OWED
    time = limit(config)
    if on or time is None:
        return await _order(hass, entry, config, entity_id, on, reason)
    now, st = dt_util.now(), _state(entry)
    if switch_reads(hass, entity_id) is False and not _last_on(entry):
        changed = _mark_elapsed(entry, config, now, time)
        if not off_again(entry, config, now):
            if changed:
                await off_restore.async_save_state(hass, entry)
            return Sent.HELD
        if st.needs_lend and not st.bare_retry:
            return await _lend_then_order(hass, entry, config, entity_id, reason, repeat=True)
        return await _order(hass, entry, config, entity_id, False, reason, repeat=True, bare_retry=st.bare_retry)
    if st.bare_retry:
        return await _order(hass, entry, config, entity_id, False, reason, bare_retry=True)
    return await _lend_then_order(hass, entry, config, entity_id, reason, repeat=False)


async def _order(
    hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, on: bool, reason: str,
    *, repeat: bool = False, bare_retry: bool = False,
) -> Sent:
    key, st, has_limit = f"supply_write:{entity_id}", _state(entry), limit(config) is not None
    try:
        async with off_restore.writing(hass, entry, SUPPLY):  # armed and sent before any restore of it
            if not await (off_restore.may_write(hass, entry) if on else off_restore.async_arm(hass, entry, config, SUPPLY)):
                return Sent.HELD
            _note_sending(st, on)
            if sent := await send(hass, entity_id, on):
                await _note_landed(hass, entry, config, entity_id, st, on, reason, has_limit=has_limit, repeat=repeat, bare_retry=bare_retry)
            elif not on and has_limit and not repeat and not bare_retry:
                st.bare_retry = True
            return sent
    except Exception as err:  # noqa: BLE001 -- the next tick writes again
        if not on and has_limit and not repeat and not bare_retry:
            st.bare_retry = True
        log_held(entry, key, True, "Error toggling heat pump switch %s: %s", entity_id, err, exc_info=err)
        return write_door.owed(hass, entity_id)


def _note_sending(st: _SwitchState, on: bool) -> None:
    st.ordered_on = on
    if on:
        st.sent_off, st.pause_start, st.repeats = None, None, 0
        st.bare_retry = st.needs_lend = st.returned = False


async def _note_landed(
    hass: Any, entry: HeatPumpOptimizerConfigEntry, config: Any, entity_id: str, st: _SwitchState, on: bool, reason: str,
    *, has_limit: bool, repeat: bool, bare_retry: bool,
) -> None:
    if on and switch_reads(hass, entity_id):  # the hold is over: a later off is not this one
        await off_restore.async_disarm(hass, entry, SUPPLY)
    log_held(entry, f"supply_write:{entity_id}", False)
    if (coord := getattr(entry, "runtime_data", None)) is not None:
        duty_ledger.note_write(state_for(coord), dt_util.now(), "supply", entity_id, bool(on), reason)
    if not on and has_limit:
        now = dt_util.now()
        st.sent_off, st.bare_retry, st.returned = now, False, False
        st.repeats = st.repeats + 1 if repeat else 0
        st.pause_start = st.pause_start or now if repeat else now
        if bare_retry:
            st.needs_lend = True
            off_restore.consumer_state(entry, SUPPLY)["lend"] = {}
        else:
            st.needs_lend = False
        await off_restore.landed(entry, SUPPLY, 0.0, last_off=now)
        return
    if on and has_limit:
        await off_restore.landed(entry, SUPPLY, 1.0, last_off=None)
        return
    await off_restore.landed(entry, SUPPLY, float(on))


async def renew(held: Any, wiring: Any, now: datetime) -> None:
    """The minute tick: send a standing off again in time. Nothing is decided here; the cycle and the step tick own the command."""
    inp = wiring.inputs()
    time = limit(inp.config)
    switch = EntryConfig.from_mapping(inp.config).heat_pump_switch_entity
    if (time is None or not switch or inp.entry_released or inp.mode not in const.SOLVING_MODES or inp.plan_stale
            or held.supply_held or held.supply_owed or fault_hold.held(inp.entry)
            or switch_reads(inp.hass, switch) is not False):
        return
    if _mark_elapsed(inp.entry, inp.config, now, time):
        await off_restore.async_save_state(inp.hass, inp.entry)
    if off_again(inp.entry, inp.config, now):
        await wiring.write(False)
