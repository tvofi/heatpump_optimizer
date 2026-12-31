#!/usr/bin/env python3
# Metric: Direct behavioral contract violation counts for surviving D3-s1 mutants under baseline vs mutated source
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_s1_witness.py --case memo_eviction
# Expected: memo_eviction base evicted=88 len=512; --perturb evicted=0 len=600 (exact)
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --perturb (applies the surviving single-line mutation in a private temp copy and re-executes the hooked symbol)
from __future__ import annotations

import argparse
import importlib.util
import os
import resource
import sys
import tempfile
import time
from pathlib import Path
from unittest import mock

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

ROOT = Path.cwd()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests" / "hastub") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests" / "hastub"))


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


def _load_patched_module(rel_path: str, mod_name: str, line_no: int, old: str, new: str):
    """Load a mutated copy of a production module into a private module namespace without touching ROOT."""
    src_path = ROOT / rel_path
    lines = src_path.read_text(encoding="utf-8").splitlines(keepends=True)
    idx = line_no - 1
    nl = "\n" if lines[idx].endswith("\n") else ""
    body = lines[idx][:-1] if nl else lines[idx]
    if body != old:
        raise ValueError(f"{rel_path}:{line_no} mismatch: {body!r} != {old!r}")
    lines[idx] = new + nl
    tmpdir = Path(tempfile.mkdtemp(prefix="d3-witness-"))
    pkg_mod_path = tmpdir / Path(rel_path).name
    pkg_mod_path.write_text("".join(lines), encoding="utf-8")
    # Compile/exec inside the real package namespace so relative imports resolve cleanly.
    spec = importlib.util.spec_from_file_location(mod_name, pkg_mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "custom_components.heatpump_optimizer"
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod, tmpdir


def _cleanup(tmpdir: Path | None) -> None:
    if tmpdir is not None:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)


def run_memo_eviction(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_perturbed",
            1459,
            "        if len(memo) > _EVAL_MEMO_MAX_ENTRIES:",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        memo: dict[bytes, object] = {}
        bounds = [(0.0, 5.0), (0.0, 5.0)]
        def _dummy_batch(x_mat: np.ndarray) -> np.ndarray:
            return np.sum(x_mat * x_mat, axis=1)
        fn = mod._memoized_value_and_gradient(_dummy_batch, bounds, 1e-4, memo)
        n_calls = 600
        for i in range(n_calls):
            fn(np.array([i * 0.005, i * 0.003], dtype=float))
        max_e = int(mod._EVAL_MEMO_MAX_ENTRIES)
        return {
            "memo_len_after_600": len(memo),
            "evicted_entries": n_calls - len(memo),
            "excess_over_cap": max(0, len(memo) - max_e),
            "cap": max_e,
        }
    finally:
        _cleanup(tmpdir)


def run_memo_hit_bypass(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_hit_perturbed",
            1454,
            "        if hit is not None:",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        memo: dict[bytes, object] = {}
        bounds = [(0.0, 5.0), (0.0, 5.0)]
        calls = 0
        def _dummy_batch(x_mat: np.ndarray) -> np.ndarray:
            nonlocal calls
            calls += 1
            return np.sum(x_mat * x_mat, axis=1)
        fn = mod._memoized_value_and_gradient(_dummy_batch, bounds, 1e-4, memo)
        x = np.array([1.2, 2.3], dtype=float)
        fn(x)
        fn(x)
        fn(x)
        return {"batch_eval_calls_for_3_identical_x": calls}
    finally:
        _cleanup(tmpdir)


def run_one_state_deg_cap(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/sysid.py",
            "hpo_sysid_deg_perturbed",
            1125,
            "    if beta2 <= 1e-12:",
            "    if False:",
        )
    else:
        from custom_components.heatpump_optimizer import sysid as mod
    try:
        sol = np.array([0.05, 0.0, 0.0, 0.0])
        gram = np.eye(4)
        col_scale = np.ones(4)
        design = np.ones((10, 4))
        try:
            val = mod._one_state_ua_halfwidth(sol, gram, col_scale, 0.1, design)
            zero_div = 0
            is_inf = int(np.isinf(val))
        except ZeroDivisionError:
            zero_div = 1
            is_inf = 0
        # Also test beta2 = 1e-13 (just above zero, below 1e-12 guard)
        sol_tiny = np.array([0.05, 1e-13, 0.0, 0.0])
        val_tiny = mod._one_state_ua_halfwidth(sol_tiny, gram, col_scale, 0.1, design)
        return {
            "zero_div_at_beta2_0": zero_div,
            "returned_inf_at_beta2_0": is_inf,
            "finite_garbage_at_beta2_1e_13": int(np.isfinite(val_tiny)),
        }
    finally:
        _cleanup(tmpdir)


def run_one_state_neg_var(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/sysid.py",
            "hpo_sysid_var_perturbed",
            1137,
            "    if not np.isfinite(var_ua) or var_ua < 0.0:",
            "    if False:",
        )
    else:
        from custom_components.heatpump_optimizer import sysid as mod
    try:
        sol = np.array([0.05, 0.1, 0.0, 0.0])
        gram = np.diag([-1.0, -1.0, 1.0, 1.0])
        col_scale = np.ones(4)
        design = np.ones((10, 4))
        val = mod._one_state_ua_halfwidth(sol, gram, col_scale, 0.1, design)
        return {
            "returned_nan": int(np.isnan(val)),
            "returned_inf": int(np.isinf(val)),
        }
    finally:
        _cleanup(tmpdir)


def run_ridged_nonfinite(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/sysid.py",
            "hpo_sysid_ridge_perturbed",
            1061,
            "        if not bool(np.all(np.isfinite(e))):",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import sysid as mod
    try:
        def _bad_error(_x: np.ndarray) -> np.ndarray:
            return np.array([0.1, float("nan"), 0.2])
        r = mod._ridged(_bad_error, 0.5, 0.2)(np.array([0.0, 0.0, 0.5]))
        return {
            "nonfinite_elements": int(np.sum(~np.isfinite(r))),
            "sentinel_elements": int(np.sum(r == 1e12)),
        }
    finally:
        _cleanup(tmpdir)


def run_bucket_index_ret_del(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/defrost.py",
            "hpo_defrost_perturbed",
            157,
            "    return len(edges) - 2 if value >= edges[-1] else 0",
            "    pass",
        )
    else:
        from custom_components.heatpump_optimizer import defrost as mod
    try:
        out = mod._bucket_index(100.0, (-10.0, 0.0, 10.0))
        return {"returned_none_oob": int(out is None)}
    finally:
        _cleanup(tmpdir)


CASES = {
    "memo_eviction": run_memo_eviction,
    "memo_hit_bypass": run_memo_hit_bypass,
    "one_state_deg_cap": run_one_state_deg_cap,
    "one_state_neg_var": run_one_state_neg_var,
    "ridged_nonfinite": run_ridged_nonfinite,
    "bucket_index_ret_del": run_bucket_index_ret_del,
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=sorted(CASES), required=True)
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()

    p0 = time.process_time()
    t0 = time.thread_time()
    metrics = CASES[args.case](args.perturb)
    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]

    for k, v in metrics.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
