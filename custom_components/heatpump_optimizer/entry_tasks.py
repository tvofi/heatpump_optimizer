"""One config entry's background work, and the order an unload ends it in.

The coordinator owns one :class:`EntryTasks`; every module that starts work
for the entry starts it here, so an unload can refuse, cancel and await it.
"""
from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable, Coroutine
from functools import partial
from typing import TYPE_CHECKING, Any, TypeVar
from weakref import WeakKeyDictionary, WeakSet

from homeassistant.core import HassJob

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)
_T = TypeVar("_T")

#: How long an unload waits for cancelled work, then for the last saves, and a setup for what outlived both.
END_WAIT_S = 5.0

#: Entry -> what of its last run may still be running: the end itself, or work past it.
_LEFT: WeakKeyDictionary[Any, set[asyncio.Future[Any]]] = WeakKeyDictionary()
#: Work a setup stopped waiting for: it may finish, but arms no write (:func:`abandoned`).
_ABANDONED: WeakSet[asyncio.Future[Any]] = WeakSet()


class EntryTasks:
    """The tasks of one run of one entry: at its end store work is awaited, ``stop`` work cancelled."""

    def __init__(self, hass: Any, entry: HeatPumpOptimizerConfigEntry) -> None:
        self._hass, self._entry = hass, entry
        #: Every task still running, and the ones of them the end cancels.
        self._kept: set[Any] = set()
        self._stop: set[Any] = set()
        #: What each module still has to save, by its name (:meth:`at_end`).
        self._last: dict[str, Callable[[], Coroutine[Any, Any, None]]] = {}
        #: Takes :meth:`_at_stop` off Home Assistant's shutdown jobs.
        self._unhook: Callable[[], None] | None = None
        #: When :meth:`in_time` gives up, on the loop's clock, once the last saves run.
        self._due: float | None = None
        self.refused = False
        self._ended = False

    def spawn(self, coro: Coroutine[Any, Any, Any], *, stop: bool = False, background: str = "", eager: bool = True) -> Any:
        """Start and track ``coro``; None, and it never runs, once the entry lets go.

        Store work, a load or a save, is awaited, and taken until the end's wait is
        over: a save waits for its store's read, and a read cancelled under it
        would let it write fresh defaults over the record. ``stop``: anything
        else, cancelled. ``background`` names work start-up does not wait for. Not ``eager``:
        its first step waits for the loop's next turn, so a constructor that starts it has returned.
        """
        if self._ended or (self.refused and stop):
            coro.close()
            return None
        if background:
            task = self._entry.async_create_background_task(self._hass, coro, background)
        else:
            task = self._hass.async_create_task(coro, eager_start=eager)
        self._kept.add(task)
        task.add_done_callback(self._kept.discard)
        if stop:
            self._stop.add(task)
            task.add_done_callback(self._stop.discard)
        return task

    async def run(self, coro: Coroutine[Any, Any, Any]) -> None:
        """Await ``coro`` in the task Home Assistant started for a tick, tracked while it runs."""
        if self.refused:
            coro.close()
            return
        task = asyncio.current_task()
        self._stop.add(task)
        try:
            await coro
        finally:
            self._stop.discard(task)

    def at_end(self, name: str, save: Callable[[], Awaitable[Any]]) -> None:
        """Run ``save`` once as ``name``'s last: at the unload, or at Home Assistant's stop, which unloads no entry.

        A shutdown job, not the stop event: on that one the integrations whose meters a last save reads disconnect.
        """
        if self._unhook is None:
            self._unhook = self._hass.async_add_shutdown_job(HassJob(self._at_stop))
        self._last[name] = partial(_last_save, name, save)

    async def _at_stop(self) -> None:
        self._unhook = None  # left in place: taken out while Home Assistant walks its jobs, it would hide the next one
        self._start_last()
        self._leave(await self._over(set()))

    def _start_last(self) -> None:
        """Start every last save, side by side: one that hangs holds no other back."""
        last, self._last = self._last, {}
        if self._unhook is not None:
            self._unhook()
            self._unhook = None
        self._due = asyncio.get_running_loop().time() + END_WAIT_S / 2.0
        for start in last.values():
            self.spawn(start())

    async def in_time(self, step: Awaitable[_T]) -> _T | None:
        """What a last save waits for, or None once half the end's wait is over: the rest is the save's own."""
        try:
            async with asyncio.timeout_at(self._due):
                return await step
        except TimeoutError:
            return None

    async def _over(self, tasks: set[Any], passed: frozenset[Any] = frozenset()) -> set[Any]:
        """Wait, bounded, for ``tasks`` and all store work but ``passed``; what still runs then."""
        deadline = asyncio.get_running_loop().time() + END_WAIT_S
        while left := {t for t in (tasks | self._kept) - passed if t is not asyncio.current_task() and not t.done()}:
            if (left_s := deadline - asyncio.get_running_loop().time()) <= 0:
                break
            await asyncio.wait(left, timeout=left_s)
        return left

    def _leave(self, tasks: set[Any]) -> None:
        """Hand ``tasks`` to the entry's next setup, each until it is done: a finished one would hold its coordinator."""
        left = _LEFT.setdefault(self._entry, set())
        for task in tasks:
            left.add(task)
            task.add_done_callback(left.discard)

    async def end(self, landed: Awaitable[Any], refresh: asyncio.Task[Any] | None = None) -> None:
        """Refuse new work, let armed writes land, cancel the rest and await it, then run the last saves; both bounded.

        ``landed`` returns once no armed write is in flight, and takes no bound
        (ADR-R12-008): cancelling a call an executor thread is making does not
        stop it, so its write would land after the restore.
        """
        self.refused = True
        await landed
        if self._ended:  # Home Assistant runs the coordinator's shutdown again as an unload callback
            return
        stop = {t for t in (*self._stop, refresh) if t is not None and t is not asyncio.current_task()}
        for task in stop:
            task.cancel()
        left = await self._over(stop)
        self._start_last()  # after the cancelled work: what it left is what they save
        left |= await self._over(set(), frozenset(left))
        self._ended = True
        for task in left:  # a read and the save waiting for it, in one sweep: neither goes on alone
            task.cancel()
        if left:
            _, left = await asyncio.wait(left, timeout=1.0)
        if left:
            _LOGGER.warning("%d task(s) did not end within %g s of the unload: %s",
                            len(left), END_WAIT_S, _names(left))
            self._leave(left)

    def end_soon(self, landed: Coroutine[Any, Any, Any], refresh: asyncio.Task[Any] | None = None) -> None:
        """:meth:`end` for a failed setup, whose unload callbacks are synchronous; idempotent."""
        if self.refused:
            landed.close()
            return
        self.refused = True
        ending = self._hass.async_create_task(self.end(landed, refresh))
        # With the work it waits for: a setup that gives up on it gives up on both.
        self._leave({ending, *self._stop, *([refresh] if refresh else ())})


async def _last_save(name: str, save: Callable[[], Awaitable[Any]]) -> None:
    try:
        await save()
    except Exception:  # noqa: BLE001 - one module's failure costs no other its last save
        _LOGGER.exception("The last save of %s failed", name)


def _names(tasks: set[Any]) -> str:
    return ", ".join(sorted(t.get_coro().__qualname__ for t in tasks))


async def settled(entry: HeatPumpOptimizerConfigEntry) -> None:
    """Before a setup reads a store: wait, bounded, for what the last run left.

    Past the bound the setup goes on. What it stops waiting for may still
    finish a save of its own, and arms no write from then on.
    """
    left = {t for t in _LEFT.pop(entry, set()) if not t.done()}
    if not left:
        return
    _, left = await asyncio.wait(left, timeout=END_WAIT_S)
    if left:
        _ABANDONED.update(left)
        _LOGGER.warning("Setting up while %s of the last run still runs; it can command nothing", _names(left))


def abandoned() -> bool:
    """Whether the running task belongs to a run a later setup stopped waiting for."""
    return bool(_ABANDONED) and asyncio.current_task() in _ABANDONED
