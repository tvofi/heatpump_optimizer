#!/usr/bin/env python3
"""Measure round-13 archscore target (+22.2214) vs remaining headroom and 40% single-metric cap.

Metric: fraction of frozen weight already at zero, 30% fall dS on non-zero metrics, and duplication_copies share of target.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/target_headroom.py
Expected: zeroed_metrics=7 count, zeroed_weight_share=0.6080 ratio, target_30pct_all=22.2214 score, nonzero_30pct_dS=6.6174 score, dup_zero_share_of_target=0.8035 ratio
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7
"""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import math
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import score, vector  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    vec = vector.measure(ROOT)
    w = score.weights()
    total_w = sum(w[m] for m in vector.SCORE_METRICS)
    target = total_w * math.log2(1.0 / 0.7)

    zeroed = [m for m in vector.SCORE_METRICS if vec[m] == 0]
    nonzero = [m for m in vector.SCORE_METRICS if vec[m] > 0]
    zeroed_w = sum(w[m] for m in zeroed)
    max_all = sum(score.term(w[m], vec[m], 0) for m in vector.SCORE_METRICS)
    nz_30 = sum(score.term(w[m], vec[m], vec[m] * 0.7) for m in nonzero)
    floor_all_max = sum(score.term(w[m], vec[m], 0) for m in nonzero if m != "duplication_copies")
    floor_non_state_max = sum(
        score.term(w[m], vec[m], 0)
        for m in nonzero
        if m not in ("duplication_copies", "coord_footprint", "coordinator_multiassigned_attrs")
    )

    # Perturbation: zero duplication_copies (3 -> 0) and step (3 -> 1) via score.delta.
    cur_dup0 = {**vec, "duplication_copies": 0}
    cur_dup1 = {**vec, "duplication_copies": 1}
    d_base = score.delta(vec, vec, w)
    d_dup0 = score.delta(vec, cur_dup0, w)
    d_dup1 = score.delta(vec, cur_dup1, w)
    base_share = d_base["dS"] / target
    dup0_share = d_dup0["dS"] / target
    dup1_share = d_dup1["dS"] / target
    non_dup_needed_dup0 = d_dup0["dS"] / 0.4 - d_dup0["dS"]
    non_dup_needed_dup1 = d_dup1["dS"] / 0.4 - d_dup1["dS"]

    print(f"ZEROED {zeroed}")
    print(f"NONZERO {[(m, vec[m]) for m in nonzero]}")
    print(f"RESULT scored_metrics={len(vector.SCORE_METRICS)} count")
    print(f"RESULT zeroed_metrics={len(zeroed)} count")
    print(f"RESULT nonzero_metrics={len(nonzero)} count")
    print(f"RESULT total_weight={total_w:.4f} weight")
    print(f"RESULT zeroed_weight={zeroed_w:.4f} weight")
    print(f"RESULT zeroed_weight_share={zeroed_w / total_w:.4f} ratio")
    print(f"RESULT target_30pct_all={target:.4f} score")
    print(f"RESULT max_dS_all_to_zero={max_all:.4f} score")
    print(f"RESULT nonzero_30pct_dS={nz_30:.4f} score")
    print(f"RESULT nonzero_150pct_of_30pct_dS={1.5 * nz_30:.4f} score")
    print(f"RESULT floor_all_max_dS={floor_all_max:.4f} score")
    print(f"RESULT floor_excl_coord_and_multi_max_dS={floor_non_state_max:.4f} score")
    print(f"RESULT base_dup_share_of_target={base_share:.4f} ratio")
    print(f"RESULT dup_zero_dS={d_dup0['dS']:.4f} score")
    print(f"RESULT dup_zero_share_of_target={dup0_share:.4f} ratio")
    print(f"RESULT dup_zero_non_dup_needed_for_40pct_cap={non_dup_needed_dup0:.4f} score")
    print(f"RESULT dup_one_dS={d_dup1['dS']:.4f} score")
    print(f"RESULT dup_one_share_of_target={dup1_share:.4f} ratio")
    print(f"RESULT dup_one_non_dup_needed_for_40pct_cap={non_dup_needed_dup1:.4f} score")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
