"""The minute pass: what runs each minute between two cycles, in the cycle's own order (ADR-R13-002).

The solve runs every 30 minutes and a plan step is 15, so a step change would otherwise reach the pump up to one cycle
late (#2492). :func:`supply_tick` is that one pass: the arbiter's row, the power switch, the tail of step-derived writers.
The cycle arms it (:func:`note_supply`) and a transition between two passes goes through :func:`step_transition`. What each
of them writes is :mod:`pump_arbiter`'s and the coordinator's.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .arbiter_record import ArbiterState
from .const import SOLVING_MODES
from .entry_config import EntryConfig
from .plan_step import plan_step_start
from .pump_arbiter import ArbiterInputs, each_minute, in_step, step_gate, step_supply


@dataclass(frozen=True)
class SupplyWiring:
    """What the step tick reads and writes through; built by :func:`note_supply`.

    The coordinator's ``arbiter_inputs`` builder, boost record and gated switch
    write, as ``early_cutoff`` takes them; they reach it, so :func:`.pump_arbiter.release` drops this.
    """

    inputs: Callable[[], ArbiterInputs]
    boosts: Any
    write: Callable[[bool], Awaitable[None]]
    #: The entry's :meth:`~.entry_tasks.EntryTasks.run`, which an unload awaits.
    run: Callable[[Any], Awaitable[None]]
    #: Cut the action again for the step covering now; called only where :func:`.pump_arbiter.step_gate` holds.
    recut: Callable[[], None] = lambda: None
    #: The step-derived writers' one tail (:func:`run_writers`); returns whether a write is still owed.
    tail: Callable[..., Awaitable[bool]] | None = None
    #: The arbiter's row (:func:`.pump_arbiter.apply`), the minute pass's second step; ``None`` leaves it to :func:`.pump_arbiter._listen`'s tick.
    row: Callable[[], Awaitable[Any]] | None = None
    #: The cycle's hand-back, where a cycle is in flight (``coordinator._async_owed_back``).
    owed_back: Callable[[], Awaitable[None]] | None = None
    #: Whether a pump in the other duty (:func:`.pump_arbiter.barred`), or a standing space pump while the house is heated (:func:`.pump_arbiter.heats_house`), owes a tail.
    kept: Callable[[], bool] = lambda: False


def note_supply(held: ArbiterState, wiring: SupplyWiring, on: bool, now: datetime | None = None) -> None:
    """Record the cycle's supply command for the step it was read in (``now``), so a switch slow past a
    boundary leaves the new step to the tick; arm the tick once, on every install: its step half needs no switch."""
    held.supply = (plan_step_start(now or dt_util.now()), on)
    if held.supply_unsub is not None:
        return
    inp, held.wiring = wiring.inputs(), wiring
    if wiring.row is not None:
        held.end_row_tick()  # the minute pass has the row in it

    async def _tick(_now: Any = None) -> None:
        await wiring.run(supply_tick(held, wiring))

    held.supply_unsub = each_minute(inp.hass, _tick)


async def supply_tick(held: ArbiterState, wiring: SupplyWiring, now: datetime | None = None) -> None:
    """The minute pass, in the cycle's own order (ADR-R13-002): the row, the supply, the tail.

    A hand-back owed while a cycle is in flight comes first. The row cuts a new step's action (:func:`.pump_arbiter._cut_step`). The tail
    (:func:`_step_writes`) runs for a new step, a write owed or a kept pass (``wiring.kept``). A pass that finds a row under way
    goes past it, and one that finds a tail ends there, so passes never queue.

    The cycle writes once per interval, so a step change would otherwise reach the pump up to one interval late (#2492).
    The supply half writes a change, a held write or one the cooling gate refused (``cooling_asked``), no early cut-off.
    """
    if wiring.owed_back is not None:  # ahead of the lock: a write that never returns holds it
        await wiring.owed_back()
    now = now or dt_util.now()
    if wiring.row is not None and not held.lock.locked():  # a row in a call that does not return keeps neither supply nor tail
        await wiring.row()
    if held.tail_lock.locked():
        return  # the cycle's tail runs: the next minute decides again
    step = plan_step_start(now)
    if EntryConfig.from_mapping(wiring.inputs().config).heat_pump_switch_entity:
        await _supply_half(held, wiring, step, now)
    if not held.tail_lock.locked() and (held.step_cut != step or held.step_pending or wiring.kept()):
        async with held.tail_lock:
            await _step_writes(held, wiring, now)


def _supply_due(held: ArbiterState, wiring: SupplyWiring, now: datetime) -> bool | None:
    """The supply the plan commands now, else the action's for a write held or owed that the plan does not speak for."""
    inp = wiring.inputs()
    if inp.entry_released:
        return None
    on = step_supply(inp, wiring.boosts, now)
    return _action_supply(inp) if on is None and (held.supply_held or held.supply_owed) else on


async def _supply_half(held: ArbiterState, wiring: SupplyWiring, step: datetime, now: datetime) -> None:
    """Write the supply where the plan's command for ``step`` changes, or retry a held or an owed write."""
    retry = held.supply_held or held.cooling_asked or held.supply_owed
    if held.supply is None or (held.supply[0] == step and not retry):
        return
    on = _supply_due(held, wiring, now)
    if on is None:
        held.end_hold(now)  # a held write dies with its command, an owed one too
        held.supply_told.asked = None
        return
    last = held.supply[1]
    if on and held.lock.locked() and (not last or retry):
        return  # a switch-on leads with the mode, which the row under way holds: the next minute's, and the tail waits for neither
    held.supply = step, on
    if on != last or retry:
        held.supply_told.asked = None  # unless this write asks again (:func:`.pump_arbiter.write_supply`)
        await wiring.write(on)


async def _step_writes(held: ArbiterState, wiring: SupplyWiring, now: datetime, **tail: Any) -> bool:
    """Under ``tail_lock``: where :func:`.pump_arbiter.step_gate` holds, re-cut a new step's action and run the tail;
    stamp the step either way. An experiment keeps its action, and has the tail run only for a write owed or a
    kept pass. False where nothing ran: Off and a stale plan are the release's (D16-s2-01, D16-s2-02)."""
    step, inp = plan_step_start(now), wiring.inputs()
    cuts, kept = step_gate(inp, now), wiring.kept()
    late = held.step_pending or kept
    run = wiring.tail if not inp.entry_released and (cuts or late and step_gate(replace(inp, action={}), now)) else None
    if run is not None:
        held.again = held.step_cut == step and not kept
        if cuts and held.step_cut != step:
            wiring.recut()
    held.step_cut = step
    await held.run_tail(run, **tail)
    return run is not None


async def run_writers(
    held: ArbiterState, inputs: Callable[[], ArbiterInputs], writers: Sequence[Callable[[], Awaitable[Any]]],
) -> bool:
    """The step-derived writers in order (D16-s2-01). True, and the tick cuts the action again and runs the tail
    once more, where a writer still owes its write or the step ended meanwhile. A released entry ends the run.
    A tick's run of the same step again is the owing writers' alone: what landed is not sent each minute."""
    due, held.owing, held.again = held.owing if held.again else set(), set(), False
    for i, write in enumerate(writers):
        if inputs().entry_released:
            return False
        if (not due or i in due) and await write():
            held.owing.add(i)
    return bool(held.owing) or not in_step(held, inputs, dt_util.now())


async def step_transition(
    held: ArbiterState, publish: Callable[[], Awaitable[None]], reason: str, now: datetime | None = None,
) -> None:
    """A transition between ticks (the peak guard's): at a step the tick has not reached, its re-cut and tail under
    ``reason`` (class N-stale-step-actuation); else ``publish``."""
    now = now or dt_util.now()
    async with held.tail_lock:
        if held.wiring is None or held.step_cut == plan_step_start(now) \
                or not await _step_writes(held, held.wiring, now, reason=reason):
            await publish()


def _action_supply(inp: ArbiterInputs) -> bool | None:
    """The action's supply where the cycle would write it in a plan mode, or ``None``: the retry for a held write
    :func:`.pump_arbiter.step_supply` gives no command for (an empty plan). A mode left, a stale plan or no action drops it."""
    if inp.mode not in SOLVING_MODES or inp.plan_stale or not inp.action:
        return None
    return bool(inp.action.get("heat_pump_on"))
