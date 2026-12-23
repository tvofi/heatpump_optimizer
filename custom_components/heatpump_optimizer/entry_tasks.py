"""One config entry's background work, and the order an unload ends it in.

The coordinator owns one :class:`EntryTasks`; every module that starts work
for the entry starts it here, so an unload can refuse, cancel and await it.
"""
from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Coroutine
from typing import Any
from weakref import WeakKeyDictionary, WeakSet

_LOGGER = logging.getLogger(__name__)

#: How long an unload waits for cancelled work, and a setup for what outlived that.
END_WAIT_S = 5.0

#: Entry -> what of its last run may still be running: the end itself, or work past it.
_LEFT: WeakKeyDictionary[Any, set[asyncio.Future[Any]]] = WeakKeyDictionary()
#: Work a setup stopped waiting for: it may finish, but arms no write (:func:`abandoned`).
_ABANDONED: WeakSet[asyncio.Future[Any]] = WeakSet()


class EntryTasks:
    """The tasks of one run of one entry: ``saves`` are awaited at the end, the rest cancelled."""

    def __init__(self, hass: Any, entry: Any) -> None:
        self._hass, self._entry = hass, entry
        self._work: set[Any] = set()
        self._saves: set[Any] = set()
        self.refused = False
        self._ended = False

    def spawn(self, coro: Coroutine[Any, Any, Any], *, save: bool = False, background: str = "") -> Any:
        """Start and track ``coro``; None, and it never runs, once the entry lets go.

        ``save``: a store write, awaited and never cancelled, and taken until the
        end's wait is over. ``background`` names work start-up does not wait for.
        """
        if self._ended or (self.refused and not save):
            coro.close()
            return None
        task = (self._hass.async_create_background_task(coro, background) if background
                else self._hass.async_create_task(coro))
        if task is None:  # the bare test stub closes the coroutine
            return None
        kept = self._saves if save else self._work
        kept.add(task)
        task.add_done_callback(kept.discard)
        return task

    async def run(self, coro: Coroutine[Any, Any, Any]) -> None:
        """Await ``coro`` in the task Home Assistant started for a tick, tracked while it runs."""
        if self.refused:
            coro.close()
            return
        task = asyncio.current_task()
        self._work.add(task)
        try:
            await coro
        finally:
            self._work.discard(task)

    async def end(self, landed: Awaitable[Any], refresh: asyncio.Task[Any] | None = None) -> None:
        """Refuse new work, let armed writes land, cancel the rest and await it, bounded.

        ``landed`` returns once no armed write is in flight, and takes no bound
        (ADR-R12-008): cancelling a call an executor thread is making does not
        stop it, so its write would land after the restore.
        """
        self.refused = True
        await landed
        if self._ended:  # Home Assistant runs the coordinator's shutdown again as an unload callback
            return
        me = asyncio.current_task()
        for task in (stop := {t for t in (*self._work, refresh) if t is not None and t is not me and not t.done()}):
            task.cancel()
        deadline = asyncio.get_running_loop().time() + END_WAIT_S
        while left := {t for t in stop | self._saves if t is not me and not t.done()}:
            if (left_s := deadline - asyncio.get_running_loop().time()) <= 0:
                break
            await asyncio.wait(left, timeout=left_s)
        self._ended = True
        if left:
            _LOGGER.warning("%d task(s) did not end within %g s of the unload: %s",
                            len(left), END_WAIT_S, _names(left))
            _LEFT.setdefault(self._entry, set()).update(left)

    def end_soon(self, landed: Coroutine[Any, Any, Any]) -> None:
        """:meth:`end` for a failed setup, whose unload callbacks are synchronous; idempotent."""
        if self.refused:
            landed.close()
            return
        self.refused = True
        task = self._hass.async_create_task(self.end(landed))
        if task is not None:
            _LEFT.setdefault(self._entry, set()).add(task)


def _names(tasks: set[Any]) -> str:
    return ", ".join(sorted(getattr(t.get_coro(), "__qualname__", repr(t)) for t in tasks))


async def settled(entry: Any) -> None:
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
