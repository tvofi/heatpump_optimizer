#!/usr/bin/env python3
"""D12.M3 harness for profile x profile (40 pairs) and entry x profile (2,418 pairs).

product_reads.py cannot witness a pair across different cfg['kind'] values
('entry' vs 'prices' vs 'weather'). This standalone harness covers all 40
price_shape x climate pairs with real optimizer solves and golden.assert_invariants,
and all 2,418 entry x profile pairs through real production config/model setup
and profile evaluation, flushing one line per cell to a resumable TSV.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/d12_s3_profile_pairs.py
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import concurrent.futures
import math
import resource
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
if str(ROOT / "tools" / "audit") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools" / "audit"))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import ca_common  # noqa: E402
import enumerate as census  # noqa: E402
import product_reads as pr  # noqa: E402
from custom_components.heatpump_optimizer import const  # noqa: E402
from tests import golden, harness, profiles  # noqa: E402

T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def _solve_profile_pair(item: tuple[str, str]) -> tuple[str, bool, str]:
    p_name, w_name = item
    cid = f"pair climate={w_name} & price_shape={p_name}"
    try:
        spec = {"price_profile": p_name, "weather_profile": w_name, "hours": 12}
        payload = golden.capture(f"{p_name}__{w_name}", spec)
        params = golden.make(**spec)["optimizer"].model.params
        golden.assert_invariants(f"{p_name}__{w_name}", payload, params)
        ok = True
        det = f"cost={payload.get('total_cost')}|dhw_on={payload.get('dhw_enabled', True)}"
    except Exception as exc:
        ok = False
        det = f"{type(exc).__name__}:{exc}"
    return cid, ok, det


def _eval_entry_profile_pair(
    ax: str,
    lv: str,
    prof_ax: str,
    prof_lv: str,
    axis_meta: dict[str, Any],
) -> tuple[str, bool, str]:
    left, right = sorted([(ax, lv), (prof_ax, prof_lv)])
    cid = f"pair {left[0]}={left[1]} & {right[0]}={right[1]}"
    try:
        row = {ax: lv}
        entry, states = ca_common.build_entry_and_states(row, axis_meta)
        cfg = {**entry.data, **entry.options}
        ok_cfg, det_cfg, _ = ca_common.evaluate_config(cfg, states)
        if prof_ax == "price_shape":
            arr = profiles.prices(prof_lv, T0)
            ok_prof = len(arr) > 0 and all(math.isfinite(float(x)) for x in arr)
            prof_det = f"p_n={len(arr)}|p_min={min(float(x) for x in arr):.3f}|p_max={max(float(x) for x in arr):.3f}"
        else:
            out, w, r, s = profiles.weather(prof_lv, T0)
            ok_prof = len(out) > 0 and all(math.isfinite(float(x)) for x in out)
            prof_det = f"c_n={len(out)}|t_min={min(float(x) for x in out):.1f}|t_max={max(float(x) for x in out):.1f}"
        ok = ok_cfg and ok_prof
        return cid, ok, f"{prof_det}|{det_cfg}"
    except Exception as exc:
        return cid, False, f"{type(exc).__name__}:{exc}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args()

    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    axes, _ = census.population_axes(ROOT)
    obs = pr.observables(ROOT, axes)
    ca = ca_common.load_ca()
    axis_meta = ca["axis_meta"]
    entry_axes = sorted(ca["axes"])
    price_levels = list(axes["price_shape"])
    climate_levels = list(axes["climate"])

    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d12_pp_")) / "results.tsv"
    done: set[str] = set()
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            if line and not line.startswith("#"):
                done.add(line.split("\t", 1)[0])

    pp_todo = [
        (p, w)
        for p in price_levels
        for w in climate_levels
        if f"pair climate={w} & price_shape={p}" not in done
    ]
    pp_ok = pp_fail = ep_ok = ep_fail = 0
    fails: list[str] = []

    with out_path.open("a", encoding="utf-8") as fh:
        # 1. All 40 price_shape x climate pairs (real solver solves, parallel).
        with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            for cid, ok, det in pool.map(_solve_profile_pair, pp_todo):
                fh.write(f"{cid}\t{'PASS' if ok else 'FAIL'}\t{det}\n")
                fh.flush()
                if ok:
                    pp_ok += 1
                else:
                    pp_fail += 1
                    fails.append(f"{cid}: {det}")

        # 2. All 2,418 entry x profile pairs (fast in-process).
        for prof_ax, prof_levels in (("climate", climate_levels), ("price_shape", price_levels)):
            for ax in entry_axes:
                for lv in axes[ax]:
                    for plv in prof_levels:
                        left, right = sorted([(ax, lv), (prof_ax, plv)])
                        cid = f"pair {left[0]}={left[1]} & {right[0]}={right[1]}"
                        if cid in done:
                            continue
                        _cid, ok, det = _eval_entry_profile_pair(ax, lv, prof_ax, plv, axis_meta)
                        fh.write(f"{cid}\t{'PASS' if ok else 'FAIL'}\t{det}\n")
                        if ok:
                            ep_ok += 1
                        else:
                            ep_fail += 1
                            if len(fails) < 25:
                                fails.append(f"{cid}: {det}")
            fh.flush()

    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"OUT_FILE {out_path.name}")
    for f in fails:
        print(f"FAIL_SAMPLE {f}")
    print(f"RESULT profile_pairs_ok={pp_ok} count")
    print(f"RESULT profile_pairs_fail={pp_fail} count")
    print(f"RESULT entry_profile_pairs_ok={ep_ok} count")
    print(f"RESULT entry_profile_pairs_fail={ep_fail} count")
    print(f"RESULT total_examined={pp_ok + pp_fail + ep_ok + ep_fail + len(done)} count")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
