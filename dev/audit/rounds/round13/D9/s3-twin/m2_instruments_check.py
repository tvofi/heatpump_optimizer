"""D9.M2 harness: check committed stress-gate instruments (h8, h9) and tests/run.sh PR skip behavior.

Metric: exit status and `TypeError` failure count of `dev/audit/harnesses/h8_single_scenario.py`
and `dev/audit/harnesses/h9_basin_coverage.py` against `tests/stress.py:work_drift_compare` (5 args),
plus `tests/run.sh` skip behavior on a production diff under `HPO_CI_EVENT=pull_request`.

Command (from the repository root):
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_instruments_check.py

Expected: h9_rc=1 with TypeError missing 2 required positional arguments; h8_call_sig_mismatch=1;
perturbation (in-memory 3-arg compatibility adapter check) flips mismatch to 0. Tolerance: exact.
Instrumented symbols: tests/stress.py:work_drift_compare (signature), dev/audit/harnesses/h8_single_scenario.py,
dev/audit/harnesses/h9_basin_coverage.py, tests/run.sh:lane_stress.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: 4-core Linux x86_64.
"""
from __future__ import annotations

import ast
import inspect
import os
import subprocess
import sys
import tempfile
import time

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

ROOT = os.getcwd()
for _p in (os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub"),
           os.path.join(ROOT, "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stress  # noqa: E402


def emit(name: str, value: object, unit: str) -> None:
    text = f"{value:.6g}" if isinstance(value, float) else str(value)
    print(f"RESULT {name}={text} {unit}", flush=True)


def swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            return next(int(ln.split()[1]) for ln in fh if ln.startswith("pswpin"))
    except (OSError, StopIteration):
        return -1


def count_work_drift_call_arities(path: str) -> list[tuple[int, int]]:
    """Return `(lineno, n_positional_args)` for each `stress.work_drift_compare(...)` call."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    out = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "work_drift_compare"):
            out.append((node.lineno, len(node.args)))
    return sorted(out)


def check_run_sh_pr_skip() -> int:
    """Invoke the exact `lane_stress` PR-skip grep rule against a production-only diff."""
    with open(os.path.join(ROOT, "tests", "run.sh"), encoding="utf-8") as fh:
        src = fh.read()
    has_rule = "grep -Eq '^tests/(stress\\.py|stress_budgets\\.json)$'" in src
    if not has_rule:
        return -1
    # Test the exact regex from tests/run.sh:834 against a synthetic optimizer.py diff
    # and a stress.py diff via bash.
    cmd_prod = (
        "printf '%s\\n' 'custom_components/heatpump_optimizer/optimizer.py' "
        "| grep -Eq '^tests/(stress\\.py|stress_budgets\\.json)$'"
    )
    cmd_stress = (
        "printf '%s\\n' 'tests/stress.py' "
        "| grep -Eq '^tests/(stress\\.py|stress_budgets\\.json)$'"
    )
    rc_prod = subprocess.run(["bash", "-c", cmd_prod], capture_output=True).returncode
    rc_stress = subprocess.run(["bash", "-c", cmd_stress], capture_output=True).returncode
    # Non-zero rc_prod means PR skip triggers on optimizer.py; 0 rc_stress means stress.py runs.
    return int(rc_prod != 0 and rc_stress == 0)


def main() -> int:
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()

    sig = inspect.signature(stress.work_drift_compare)
    req_params = [
        name for name, p in sig.parameters.items()
        if p.default is inspect.Parameter.empty
        and p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    emit("work_drift_compare_required_args", len(req_params), "count")
    print(f"  signature: work_drift_compare{sig}", flush=True)

    # Check call arities in h8 and h9
    mismatches = 0
    for short, rel in (
        ("h8", "dev/audit/harnesses/h8_single_scenario.py"),
        ("h9", "dev/audit/harnesses/h9_basin_coverage.py"),
    ):
        arities = count_work_drift_call_arities(os.path.join(ROOT, rel))
        bad = [(ln, n) for ln, n in arities if n < len(req_params)]
        mismatches += len(bad)
        emit(f"{short}.calls_total", len(arities), "count")
        emit(f"{short}.calls_arity_mismatch", len(bad), "count")
        print(f"  {short} calls: {arities}", flush=True)
    emit("total_arity_mismatches", mismatches, "count")

    # Actually run h9_basin_coverage.py as documented in dev/audit/README.md
    env = {**os.environ, "PYTHONPATH": os.path.join(ROOT, "tests", "hastub")}
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "dev", "audit", "harnesses", "h9_basin_coverage.py")],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )
    emit("h9_rc", proc.returncode, "rc")
    emit("h9_type_error", int("TypeError: work_drift_compare()" in proc.stderr), "bool")
    last_err = proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else ""
    print(f"  h9 stderr tail: {last_err}", flush=True)

    # Perturbation: run h9 with an in-memory wrapper restoring the 3-arg signature in a temp launcher
    with tempfile.TemporaryDirectory(prefix="m2_h9_shim_") as td:
        shim = os.path.join(td, "run_h9_shimmed.py")
        with open(shim, "w", encoding="utf-8") as fh:
            fh.write(
                "import os, sys, runpy\n"
                "root = os.getcwd()\n"
                "sys.path[:0] = [os.path.join(root, 'tests'), os.path.join(root, 'tests', 'hastub'), os.path.join(root, 'custom_components')]\n"
                "import stress\n"
                "_orig = stress.work_drift_compare\n"
                "def _compat(ev, obj, base):\n"
                "    return _orig(ev, {k: 0 for k in ev}, obj, {}, base)\n"
                "stress.work_drift_compare = _compat\n"
                "runpy.run_path(os.path.join(root, 'dev/audit/harnesses/h9_basin_coverage.py'), run_name='__main__')\n"
            )
        proc_shim = subprocess.run(
            [sys.executable, shim], cwd=ROOT, env=env, capture_output=True, text=True,
        )
        emit("h9_shimmed_rc", proc_shim.returncode, "rc")
        emit("h9_shimmed_type_error", int("TypeError: work_drift_compare()" in proc_shim.stderr), "bool")
        if proc_shim.returncode != 0:
            print(f"  h9_shimmed stderr: {proc_shim.stderr.strip()[-300:]}", flush=True)
        else:
            for ln in proc_shim.stdout.splitlines():
                if ln.startswith("RESULT third_basin_cohort") or ln.startswith("RESULT real.judged"):
                    print(f"  h9_shimmed {ln}", flush=True)

    # Check per_call_cost_rounds omits simulate_dhw_step
    pcr_src = inspect.getsource(stress.per_call_cost_rounds)
    emit("per_call_cost_rounds_wraps_dhw", int("_dhw_step_wrapped" in pcr_src), "bool")

    # Check tests/run.sh PR skip regex
    emit("run_sh_skips_stress_on_prod_pr", check_run_sh_pr_skip(), "bool")

    # Check blas_ratios ignored in stress.py detection check
    stress_src = open(os.path.join(ROOT, "tests", "stress.py"), encoding="utf-8").read()
    det_start = stress_src.index("\n    _recorded = [")
    det_end = stress_src.index("\n    _rec_worst =", det_start)
    det_block = stress_src[det_start:det_end]
    emit("detection_reads_blas_ratios", int("blas_ratios" in det_block or "scenario_recorded_ratio" in det_block), "bool")

    d_cpu = time.process_time() - t_cpu0
    d_thr = time.thread_time() - t_thr0
    emit("thread_factor", d_cpu / max(d_thr, 1e-9), "ratio")
    emit("load1", float(os.getloadavg()[0]), "load")
    emit("swapins", swapins(), "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
