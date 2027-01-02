"""Several minimisations side by side, their batches evaluated as one.

A row of a batch objective does not read the other rows, and most of a
batch's cost is per call, not per row. scipy's minimiser does not return
between evaluations (its stepping interface is private and changes between
releases), so each runs in a thread of its own; the threads are
coroutines, not parallelism: one runs at a time, in a fixed order, and the
batches are evaluated in the caller's thread. No result depends on timing.

It also ranks a multi-start's candidates.
"""
from __future__ import annotations

import contextvars
import logging
import queue
import threading
import time
from collections.abc import Callable, Sequence
from functools import partial
from hashlib import sha256
from typing import Any

import numpy as np

from . import work

_LOGGER = logging.getLogger(__name__)

#: Slept each time a run ends beside others, seconds. A run is Python-heavy and
#: holds the GIL even from an executor thread, so on the weak hardware Home
#: Assistant usually runs on a long solve starves the event loop and the whole
#: instance reads as frozen. The sleep lets the loop breathe; it changes no number.
PAUSE_S = 0.002
#: A batch objective: a value per row of its matrix.
Batch = Callable[..., np.ndarray]


class _Stopped(BaseException):
    """Raised inside a run whose caller is gone; no ``except Exception`` on its way holds it."""


class _Lane:
    """One run: its thread, the batch it waits for, and how it ended."""

    def __init__(self, work: Callable[[], Any]) -> None:
        self.go: queue.SimpleQueue[None] = queue.SimpleQueue()
        self.back: queue.SimpleQueue[None] = queue.SimpleQueue()
        self.asked: tuple[Batch, np.ndarray, tuple[Any, ...]]  # set by ``ask``; read once the lane waits
        self.answer: Any = None
        self.outcome: Any = None
        self.ended = False
        context = contextvars.copy_context()
        self.thread = threading.Thread(target=context.run, args=(self._run, work), daemon=True)

    def _run(self, work: Callable[[], Any]) -> None:
        self.go.get()
        try:
            if not isinstance(self.answer, _Stopped):
                self.outcome = work()
        except BaseException as err:  # noqa: BLE001 - handed to the caller, who decides
            self.outcome = err
        self.ended = True
        self.back.put(None)

    def proceed(self) -> None:
        """Run until the next batch it asks for, or its end."""
        self.go.put(None)
        self.back.get()

    def stop(self) -> None:
        """End the run where it stands, and its thread."""
        if self.thread.ident is None:
            return
        self.answer = _Stopped()
        while not self.ended:
            self.proceed()
        self.thread.join()

    def ask(self, batch: Batch, rows: np.ndarray, args: tuple[Any, ...]) -> np.ndarray:
        """From the lane's own thread: hand over a batch and wait for its values."""
        self.asked = (batch, rows, args)
        self.back.put(None)
        self.go.get()
        if isinstance(self.answer, BaseException):
            raise self.answer
        values: np.ndarray = self.answer
        return values


class _Shared:
    """A batch objective as lane ``index`` calls it: evaluated with what the other lanes ask."""

    def __init__(self, lanes: list[_Lane], index: int, batch: Batch) -> None:
        self.lanes, self.index = lanes, index
        self.asks = batch  # whose descents ``fd_gradient.run_once`` keeps

    def __call__(self, rows: np.ndarray, *args: Any) -> np.ndarray:
        return self.lanes[self.index].ask(self.asks, rows, args)


#: Maximum rows evaluated in one concatenated batch call (four 24h/15m
#: gradient batches, each with its base row), keeping concurrent lanes from multiplying
#: ``simulate_trajectory_batch`` peak memory.
MAX_BATCH_ROWS = 388


def _evaluate_chunk(lanes: Sequence[_Lane]) -> None:
    """Answer one chunk of lanes asking the same batch of the same arguments."""
    batch, _, args = lanes[0].asked
    if len(lanes) == 1:
        try:
            lanes[0].answer = batch(np.asarray(lanes[0].asked[1]), *args)
        except Exception as err:  # noqa: BLE001 - the lane whose rows raise gets the error
            lanes[0].answer = err
        return
    rows = [lane.asked[1] for lane in lanes]
    try:
        values = np.split(batch(np.concatenate(rows), *args), np.cumsum([len(r) for r in rows])[:-1])
    except Exception:  # noqa: BLE001 - the lane whose rows raise gets the error
        for lane in lanes:
            _evaluate_chunk([lane])
        return
    for lane, own in zip(lanes, values):
        lane.answer = own


def _evaluate(lanes: Sequence[_Lane]) -> None:
    """Answer lanes that ask the same batch of the same arguments, chunked to cap peak memory."""
    chunk: list[_Lane] = []
    total = 0
    for lane in lanes:
        count = len(lane.asked[1])
        if chunk and total + count > MAX_BATCH_ROWS:
            _evaluate_chunk(chunk)
            chunk, total = [], 0
        chunk.append(lane)
        total += count
    if chunk:
        _evaluate_chunk(chunk)


def _step_drive(lanes: list[_Lane]) -> None:
    """Let every started lane run to its end, a round of batches at a time."""
    running, left = lanes, len(lanes)
    while running:
        for lane in running:
            lane.proceed()
            if lane.ended:
                left -= 1
                if left:
                    time.sleep(PAUSE_S)
        running = [lane for lane in running if not lane.ended]
        groups: dict[tuple[int, ...], list[_Lane]] = {}
        for lane in running:
            batch, _, args = lane.asked
            groups.setdefault((id(batch), *map(id, args)), []).append(lane)
        for group in groups.values():
            _evaluate(group)


def run_together(works: Sequence[Callable[[Callable[[Batch | None], Batch | None]], Any]]) -> list[Any]:
    """Each work's result, or the exception it raised, in order.

    A work gets ``shared``: it wraps a batch objective into one whose calls
    are evaluated with the other works' calls of the same objective and
    arguments. No objective stays none.
    """
    if len(works) == 1:  # nothing to share: no thread
        try:
            return [works[0](lambda batch: batch)]
        except Exception as err:  # noqa: BLE001 - as beside others
            return [err]
    lanes: list[_Lane] = []

    def shares(index: int) -> Callable[[Batch | None], Batch | None]:
        return lambda batch: None if batch is None else _Shared(lanes, index, batch)

    try:
        for index, work in enumerate(works):
            lanes.append(_Lane(partial(work, shares(index))))
            lanes[index].thread.start()
        _step_drive(lanes)
    finally:  # an interrupted caller leaves no thread behind
        for lane in lanes:
            lane.stop()
    for lane in lanes:
        if isinstance(lane.outcome, BaseException) and not isinstance(lane.outcome, Exception):
            raise lane.outcome
    return [lane.outcome for lane in lanes]


def point_key(x: np.ndarray) -> bytes:
    """What an evaluation memo knows a point by: a digest, a twelfth of the bytes of a day's 96 steps."""
    return sha256(np.asarray(x, dtype=float).tobytes()).digest()


def batch_scores(
    points: Sequence[np.ndarray],
    score_of: Callable[[np.ndarray], float],
    batch_score: Callable[[np.ndarray], Any] | None = None,
    memo: dict[bytes, Any] | None = None,
) -> list[float]:
    """Score ``points`` once per distinct array, reusing ``memo`` (by :func:`point_key`) and ``batch_score`` when available."""
    seen: dict[bytes, float] = {}
    missing: dict[bytes, np.ndarray] = {}
    keys: list[bytes] = []
    for pt in points:
        arr = np.asarray(pt, dtype=float)
        k = point_key(arr)
        keys.append(k)
        if k in seen or k in missing:
            continue
        if memo is not None and k in memo:
            seen[k] = float(memo[k][0])
        else:
            missing[k] = arr
    if len(missing) > 1 and batch_score is not None:
        m_keys = list(missing)
        m_vals = np.asarray(batch_score(np.asarray([missing[k] for k in m_keys], dtype=float)), dtype=float)
        for k, v in zip(m_keys, m_vals):
            seen[k] = float(v)
    else:
        for k, arr in missing.items():
            seen[k] = float(score_of(arr))
    return [seen[k] for k in keys]


def scored_outcomes(
    outcomes: Sequence[Any],
    score_of: Callable[[np.ndarray], float],
    batch_score: Callable[[np.ndarray], Any] | None = None,
    memo: dict[bytes, Any] | None = None,
) -> tuple[list[tuple[float, Any]], Exception | None]:
    """Score non-failing ``outcomes`` (best-effort batch/memo), returning ``(ended, last_error)``."""
    good_res = [o[0] for o in outcomes if not isinstance(o, Exception)]
    last_error = next((o for o in reversed(outcomes) if isinstance(o, Exception)), None)
    vals = batch_scores([r.x for r in good_res], score_of, batch_score, memo)
    return [(s, r) for s, r in zip(vals, good_res) if np.isfinite(s)], last_error


def ranked_starts(
    score_of: Callable[[np.ndarray], float],
    candidates: Sequence[np.ndarray],
    batch_score: Callable[[np.ndarray], Any] | None = None,
) -> list[np.ndarray]:
    """The candidates that score finite, best first."""
    scored: list[tuple[float, np.ndarray]] = []
    if batch_score is not None and len(candidates) > 1:
        try:
            vals = batch_scores(candidates, score_of, batch_score)
            scored = [(s, g) for s, g in zip(vals, candidates) if np.isfinite(s)]
        except (ValueError, ArithmeticError, RuntimeError):
            _LOGGER.debug("Batch start scoring failed; falling back to scalar", exc_info=True)
    if not scored:
        for guess in candidates:
            try:
                score = score_of(guess)
            except (ValueError, ArithmeticError, RuntimeError):
                _LOGGER.debug("Start candidate skipped: its objective raised", exc_info=True)
                continue
            if np.isfinite(score):
                scored.append((score, guess))
    if not scored:
        raise ValueError("no usable starting point")
    return [guess for _, guess in sorted(scored, key=lambda item: item[0])]


def side_by_side(works: Sequence[Callable[[Any], Any]]) -> list[Any]:
    """Each work's result, one batch for what all ask. Under a budget they run one after the other, since each takes its share of
    what the ones before it left. The first that raised raises here."""
    if work.current().budget is None:
        ran = run_together(works)
    else:
        ran = [run_together([one])[0] for one in works]
    for outcome in ran:
        if isinstance(outcome, Exception):
            raise outcome
    return ran


def run_in_order(descend: Callable[[int, bool, Any], tuple[Any, bool]], count: int) -> list[Any]:
    """What ``count`` works give one after the other, run side by side.

    ``descend(index, turned, shared)`` returns its result and whether it is
    turned; once one is, every later work runs turned: one that finished unturned
    behind a turn runs again. Under a budget each waits for the one before it.
    """
    ran: list[Any] = []
    if work.current().budget is not None:
        for i in range(count):
            ran += run_together([partial(descend, i, _turned(ran))])
        return ran
    ran = run_together([partial(descend, i, False) for i in range(count)])
    overtaken = [i for i in range(count) if _turned(ran[:i]) and not _turned(ran[i:i + 1])]
    for i, again in zip(overtaken, run_together([partial(descend, i, True) for i in overtaken])):
        ran[i] = again
    return ran


def evaluations_in_order(starts: Sequence[Any]) -> int:
    """What the starts evaluate one after the other: behind the first that met the ceiling's law, all run under it alone."""
    total, law = 0, False
    for start in starts:
        total += start.lawful + (0 if law else start.lifted)
        law = law or start.batch is start.law
    return total


def _turned(ran: list[Any]) -> bool:
    """Whether any of these runs turned; one that raised did not."""
    return any(not isinstance(outcome, Exception) and outcome[1] for outcome in ran)
