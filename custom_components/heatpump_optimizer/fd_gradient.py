"""The solver's batched finite-difference gradient: scipy's own 2-point rule, one batch per point (#97).

Also the reuse of a descent already run on one batch objective (:func:`run_once`).
"""
from __future__ import annotations

import copy
import pickle
from collections.abc import Callable
from functools import partial
from hashlib import sha256
from typing import Any
from weakref import WeakKeyDictionary

import numpy as np

#: Each batch objective's answers, which die with the function.
_DESCENTS_RUN: WeakKeyDictionary[Any, dict[bytes, Any]] = WeakKeyDictionary()


def run_once(
    minimize: Callable[..., Any], batch: Callable[..., Any] | None, fun: Callable[..., Any],
    x0: np.ndarray, **settings: Any,
) -> Any:
    """``minimize(fun, x0, **settings)``, run once per distinct input on ``batch``'s function.

    The answers are stored under that function, one solve's objective closure,
    and die with it. The key holds what a partial binds, ``x0`` and every setting.
    What the closure reads besides must stay constant while it lives. A caller
    that cannot promise that passes no ``batch``. A start's own view of a batch
    beside others (``lockstep.run_together``) counts as the batch it ``asks``.
    """
    if batch is None:
        return minimize(fun, x0, **settings)
    func: Any = getattr(batch, "asks", batch)
    bound: Any = None
    if isinstance(func, partial):
        func, bound = func.func, (func.args, func.keywords)
    done = _DESCENTS_RUN.setdefault(func, {})
    key = sha256(pickle.dumps((bound, x0, settings))).digest()
    if key not in done:
        done[key] = minimize(fun, x0, **settings)
        done[key].pop("hess_inv", None)  # scipy's step history, most of the answer's size and read by no caller
    return copy.deepcopy(done[key])


def batch_fd_gradient(
    batch_objective: Callable[..., Any],
    args: tuple[Any, ...],
    x0: np.ndarray,
    f0: float | None,
    eps: float,
    bounds: list[tuple[float, float]],
) -> np.ndarray:
    """The gradient scipy would estimate itself -- computed as ONE batch.

    Replicates, exactly, what ``approx_derivative`` does for L-BFGS-B with
    ``jac=None`` and the ``eps`` option: a 2-point forward difference with
    the absolute step ``eps``, adjusted one-sided at the bounds by
    scipy's own rule (flip the step when it fits; otherwise take the full
    distance to the roomier side), and the division ``((x0+h)-x0)`` on
    the same footing. Byte-identical to scipy's estimate wherever the
    batched objective's rows are byte-identical to the scalar one --
    which is the batched simulation's contract (issue #97).

    The perturbed schedules, 97 where every one of 96 steps is free, are
    evaluated by ONE call to ``batch_objective``: the simulation, which is
    nearly the whole cost, runs vectorized across the batch instead of once
    per schedule.

    A FIXED variable (``lb == ub``) is the one place this deliberately
    departs from scipy (D9-01): there the one-sided rule leaves a zero step
    and scipy's own divided difference is 0/0 = NaN. That NaN is not a
    derivative, it is an artefact of dividing by a step the bounds forbade,
    and the true derivative of a variable that cannot move is 0.0 -- which
    is what this returns. It matters because scipy survives its own NaN
    only by accident (its first Fortran evaluation lands one ULP off the
    pin, x=4.44e-16 against a (0, 0) bound, turning 0/0 into -0.0), while a
    NaN arriving in a SUPPLIED jac kills L-BFGS-B in the first line search
    at status 2, nit 0. Free variables are untouched: their entries are
    still bit-for-bit scipy's, asserted per variable by
    ``tests/features.py::_grad_parity``.

    ``f0=None`` puts ``x0`` itself at the head of the batch as row 0 and
    differences against that row, so a caller that needs ``f(x0)`` as well
    reads it from the same batch instead of the scalar objective
    (``_fused_value_and_gradient``, R9 D9-s1-02).

    The batch holds one row per FREE variable. A fixed variable's step is
    zero, so its row would be ``x0`` again: a whole simulated horizon whose
    value the division then never reads. A committed mask, a full DHW block
    and a manual plan fix most of the horizon, so those rows were most of
    such a gradient's cost. The free rows are the same rows as before, and
    each row's value does not depend on which other rows share its batch
    (the batched simulation's contract, #97), so no entry moves.
    """
    h, free = _fd_steps(x0, eps, bounds)
    lead = 1 if f0 is None else 0
    if lead == 0 and not free.any():
        return np.zeros(x0.size, dtype=float)
    f = batch_objective(_fd_rows(x0, h, lead, free), *args)
    if f0 is None:
        f0 = float(f[0])
    return _fd_divide(f[lead:], f0, x0, h, free)


def _fd_steps(
    x0: np.ndarray, eps: float, bounds: list[tuple[float, float]],
) -> tuple[np.ndarray, np.ndarray]:
    """scipy's 2-point steps for ``x0`` under ``bounds``, and which are free."""
    n = x0.size
    lb = np.array([b[0] for b in bounds], dtype=float)
    ub = np.array([b[1] for b in bounds], dtype=float)
    free = lb < ub
    h = np.full(n, eps, dtype=float)
    # scipy's zero-step fallback, replicated (issue #97): when x0 + eps
    # lands on the same float -- a zero-range bound, which the with-DHW
    # solve produces for space heating inside a full DHW block -- scipy
    # falls back to a relative step of sqrt(machine eps). Without this
    # the difference is 0/0 NaN and the iterate path diverges.
    sign_x0 = (x0 >= 0).astype(float) * 2 - 1
    dx_probe = (x0 + h) - x0
    h = np.where(
        dx_probe == 0,
        np.finfo(np.float64).eps ** 0.5 * sign_x0 * np.maximum(1.0, np.abs(x0)),
        h,
    )
    lower_dist = x0 - lb
    upper_dist = ub - x0
    x = x0 + h
    violated = (x < lb) | (x > ub)
    fitting = np.abs(h) <= np.maximum(lower_dist, upper_dist)
    h[violated & fitting] *= -1
    forward = (upper_dist >= lower_dist) & ~fitting
    h[forward] = upper_dist[forward]
    backward = (upper_dist < lower_dist) & ~fitting
    h[backward] = -lower_dist[backward]
    return h, free


def _fd_rows(
    x0: np.ndarray, h: np.ndarray, lead: int, free: np.ndarray,
) -> np.ndarray:
    """``lead`` copies of ``x0``, then one row per free variable, stepped by ``h``."""
    stepped = np.flatnonzero(free)
    rows = np.tile(x0, (lead + stepped.size, 1))
    rows[lead + np.arange(stepped.size), stepped] = (x0 + h)[stepped]
    return rows


def _fd_divide(
    f: np.ndarray, f0: float, x0: np.ndarray, h: np.ndarray, free: np.ndarray,
) -> np.ndarray:
    """The free rows' divided differences against ``f0``; 0.0 at a fixed variable."""
    dx = (x0 + h) - x0
    # ``f`` holds the free variables' rows only (``_fd_rows``), so a fixed
    # entry keeps the 0.0 it starts as and its 0/0 is never computed. A free
    # entry is elementwise the IEEE division it always was, bit for bit.
    grad = np.zeros(x0.size, dtype=float)
    grad[free] = (f - f0) / dx[free]
    return grad
