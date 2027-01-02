"""Batched reductions whose rows are numpy's own scalar summation order.

One primitive is shared by the solver's batch twins (``optimizer.py``'s cost
terms since R9 F2.2, ``tariff.py``'s capacity term since R9 F2.5). A row
of the batched reduction must be the scalar ``np.sum`` of that row's
freshly built 1-D array to the bit, on every numpy backend. A reduction
numpy schedules itself -- ``np.sum(m, axis=1)`` over a batch, or over a row
VIEW of one -- treats stride and alignment as inputs and picks its path by
backend. In #948 it was bit-identical on the arm64 seat that wrote it, and
re-planned 19 of 51 stress scenarios on CI's x86_64, at production width only.
So the order is reproduced here as explicit column arithmetic instead:
every addition is one elementwise ``+`` across the batch's column, an exact
IEEE operation whatever the memory order around it (fixer.md step 15).
"""
from __future__ import annotations

from typing import Any

import numpy as np

#: The two sides of every boundary between consecutive steps of a ``[B, n]``
#: batch: each step but the last, and the step after it.
BEFORE, AFTER = np.s_[:, :-1], np.s_[:, 1:]

#: numpy's unrolled pairwise block: under this width a fresh 1-D sum is
#: eight interleaved partials combined in a fixed tree, above it halving.
#: The value is numpy's own (``PW_BLOCKSIZE`` in ``loops_utils.h``); the
#: replication below is what pins it, at the widths either side of it.
PAIRWISE_BLOCK = 128


def row_sums(rows: np.ndarray) -> np.ndarray:
    """``np.sum`` of each row of a [B, n] array, one pass for the whole batch.

    numpy sums a fresh 1-D array pairwise: under ``PAIRWISE_BLOCK`` elements
    as eight interleaved partial sums combined in a fixed tree, above it by
    halving. This runs exactly that order of additions, but each addition is
    one elementwise ``+`` across the batch's column. Row ``b`` is then the
    scalar ``np.sum`` of ``rows[b]`` to the bit, and the interpreter works
    once per column block rather than once per row. Only elementwise ufuncs
    touch the values, and they are exact IEEE operations on every numpy
    backend, whatever the memory order or alignment of ``rows`` -- which is
    what ``fixer.md`` step 15 asks of a batch: elementwise end to end. The
    scalar twins call this on a one-row batch, so their agreement with the
    batch is by construction, not by measurement (R9 D9-s1-01, RC-sw1;
    tariff's peak twin since R9 F2.5, RC-rca1).
    """
    n = rows.shape[1]
    if n > PAIRWISE_BLOCK:
        half = n // 2
        half -= half % 8
        halves: np.ndarray = row_sums(rows[:, :half]) + row_sums(rows[:, half:])
        return halves
    if n < 8:
        total = np.full(rows.shape[0], -0.0)
        for j in range(n):
            total = total + rows[:, j]
        summed: np.ndarray = 0.0 + total
        return summed
    partial = rows[:, :8].copy()
    stop = n - n % 8
    for j in range(8, stop, 8):
        partial += rows[:, j:j + 8]
    total = (
        (partial[:, 0] + partial[:, 1]) + (partial[:, 2] + partial[:, 3])
    ) + ((partial[:, 4] + partial[:, 5]) + (partial[:, 6] + partial[:, 7]))
    for j in range(stop, n):
        total = total + rows[:, j]
    result: np.ndarray = 0.0 + total
    return result


def rounded_hinge(
    over: np.ndarray, width: float, out: np.ndarray | None = None, scratch: np.ndarray | None = None,
) -> np.ndarray:
    """``max(0, over)``, its corner a parabola of ``width`` where one is given; elementwise.

    When ``out`` is given, writes into it in place and reuses ``scratch``; ``over`` may alias ``scratch``, never ``out``.
    """
    target = np.empty_like(over, dtype=float) if out is None else out
    if width <= 0.0:
        np.maximum(0.0, over, out=target)
        return target
    work = np.empty_like(target) if scratch is None else scratch
    half = 0.5 * width
    np.add(over, half, out=target)
    np.clip(target, 0.0, width, out=target)
    np.multiply(target, target, out=target)
    np.divide(target, 2.0 * width, out=target)
    np.subtract(over, half, out=work)
    np.maximum(0.0, work, out=work)
    np.add(target, work, out=target)
    return target


def padded_nonneg(values: Any, n_steps: int) -> np.ndarray:
    """A per-step series clipped at zero and fitted to the horizon: cut to
    ``n_steps``, or padded with zeros when the forecast is shorter."""
    head = np.clip(np.asarray(values, dtype=float), 0.0, None)[:n_steps]
    return np.pad(head, (0, n_steps - head.size))
