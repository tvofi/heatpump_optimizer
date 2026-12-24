"""Several minimisations side by side, their batches evaluated as one.

A row of a batch objective does not read the other rows, and most of a
batch's cost is per call, not per row. scipy's minimiser does not return
between evaluations, so each runs in a thread of its own; the threads are
coroutines, not parallelism: one runs at a time, in a fixed order, and the
batches are evaluated in the caller's thread. No result depends on timing.
"""
from __future__ import annotations

import contextvars
import threading
import time
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np

#: Slept each time a run ends beside others, seconds. A run is Python-heavy and
#: holds the GIL even from an executor thread, so on the weak hardware Home
#: Assistant usually runs on a long solve starves the event loop and the whole
#: instance reads as frozen. The sleep lets the loop breathe; it changes no number.
PAUSE_S = 0.002
#: A batch objective: a value per row of its matrix.
Batch = Callable[..., np.ndarray]


class _Lane:
    """One run: its thread, the batch it waits for, and how it ended."""

    def __init__(self, work: Callable[[], Any]) -> None:
        self.go, self.back = threading.Semaphore(0), threading.Semaphore(0)
        self.asked: tuple[Batch, np.ndarray, tuple[Any, ...]] | None = None
        self.answer: Any = None
        self.outcome: Any = None
        context = contextvars.copy_context()
        self.thread = threading.Thread(target=context.run, args=(self._run, work), daemon=True)
        self.thread.start()

    def _run(self, work: Callable[[], Any]) -> None:
        self.go.acquire()
        try:
            self.outcome = work()
        except Exception as err:  # noqa: BLE001 - handed to the caller, who decides
            self.outcome = err
        finally:
            self.back.release()

    def proceed(self) -> None:
        """Run until the next batch it asks for, or its end."""
        self.asked = None
        self.go.release()
        self.back.acquire()

    def ask(self, batch: Batch, rows: np.ndarray, args: tuple[Any, ...]) -> np.ndarray:
        """From the lane's own thread: hand over a batch and wait for its values."""
        self.asked = (batch, rows, args)
        self.back.release()
        self.go.acquire()
        if isinstance(self.answer, Exception):
            raise self.answer
        values: np.ndarray = self.answer
        return values


def _evaluate(lanes: Sequence[_Lane]) -> None:
    """Answer lanes that ask the same batch: together, or each alone where together raises."""
    batch, _, args = lanes[0].asked  # type: ignore[misc]
    rows = [lane.asked[1] for lane in lanes]  # type: ignore[index]
    try:
        values = np.split(batch(np.concatenate(rows), *args), np.cumsum([len(r) for r in rows])[:-1])
    except Exception as err:  # noqa: BLE001 - the lane whose rows raise gets the error
        if len(lanes) == 1:
            lanes[0].answer = err
            return
        for lane in lanes:
            _evaluate([lane])
        return
    for lane, own in zip(lanes, values):
        lane.answer = own


def run_together(works: Sequence[Callable[[Callable[[Batch | None], Batch | None]], Any]]) -> list[Any]:
    """Each work's result, or the exception it raised, in order.

    A work gets ``shared``: it wraps a batch objective into one whose calls
    are evaluated with the other works' calls of the same objective. No
    objective stays none.
    """
    lanes: list[_Lane] = []
    for index, work in enumerate(works):
        def shared(batch: Batch | None, index: int = index) -> Batch | None:
            return None if batch is None else lambda rows, *args: lanes[index].ask(batch, rows, args)
        lanes.append(_Lane(lambda work=work, shared=shared: work(shared)))  # type: ignore[misc]
    running, left = lanes, len(lanes)
    while running:
        for lane in running:
            lane.proceed()
            if lane.asked is None:
                left -= 1
                if left:
                    time.sleep(PAUSE_S)
        running = [lane for lane in running if lane.asked is not None]
        groups: dict[int, list[_Lane]] = {}
        for lane in running:
            groups.setdefault(id(lane.asked[0]), []).append(lane)  # type: ignore[index]
        for group in groups.values():
            _evaluate(group)
    for lane in lanes:
        lane.thread.join()
    return [lane.outcome for lane in lanes]
