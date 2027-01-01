"""D9.M2 harness: compare baseline vs prior release v11.3.5 across all tests/stress.py sweep scenarios.

Metric: ratios (baseline / v11.3.5) of summed solve CPU ms, reference-normalized solve CPU,
kernel ms, solver evals, and simulate step-equivalents via `tests/stress.py:WORK_PROBE_DRIVER`
and `tests/stress.py:work_drift_compare`.

Command (from the repository root):
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_release_stress.py

Expected: reports shared/only_base/only_prev scenarios, covered/replanned/over/sim_over/cost_over
counts, and wood-two-tank simulate counts at both trees (wall/CPU ratios provisional: true).
Perturbation: runs `work_drift_compare(base, base)` null control (0 fired) and `base` with 2x evals
(over > 0), plus compares baseline against `v11.3.5` extracted with `git archive` into `$TMPDIR`.
Instrumented symbols: tests/stress.py:{WORK_PROBE_DRIVER,capture_work_rows,work_drift_compare,
solve_cpu_median,sweep_budget_verdict,reference_solve}.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; prior release tag: v11.3.5.
Machine: 4-core Linux x86_64.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

ROOT = os.getcwd()
PREV_REF = os.environ.get("M2_PREV_REF", "v11.3.5")


def emit(name: str, value: object, unit: str) -> None:
    text = f"{value:.6g}" if isinstance(value, float) else str(value)
    print(f"RESULT {name}={text} {unit}", flush=True)


def swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            return next(int(ln.split()[1]) for ln in fh if ln.startswith("pswpin"))
    except (OSError, StopIteration):
        return -1


def main() -> int:
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()

    sys.path[:0] = [
        os.path.join(ROOT, "tests"),
        os.path.join(ROOT, "tests", "hastub"),
        os.path.join(ROOT, "custom_components"),
    ]
    import stress  # noqa: E402

    prev_sha = subprocess.check_output(
        ["git", "rev-parse", f"{PREV_REF}^{{commit}}"], cwd=ROOT, text=True
    ).strip()
    base_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    emit("base_sha", base_sha[:12], "sha")
    emit("prev_ref", PREV_REF, "ref")
    emit("prev_sha", prev_sha[:12], "sha")

    tmp = tempfile.mkdtemp(prefix="m2_relstress_")
    prev_wt = os.path.join(tmp, "prev")
    os.makedirs(prev_wt, exist_ok=True)
    try:
        arch = subprocess.Popen(["git", "archive", "--format=tar", prev_sha], cwd=ROOT, stdout=subprocess.PIPE)
        untar = subprocess.run(["tar", "-x", "-C", prev_wt], stdin=arch.stdout, capture_output=True, text=True)
        assert arch.stdout is not None
        arch.stdout.close()
        if arch.wait() != 0 or untar.returncode != 0:
            raise RuntimeError(f"git archive failed: {untar.stderr[-300:]}")

        out_base = os.path.join(tmp, "work_base.json")
        out_prev = os.path.join(tmp, "work_prev.json")
        stress.reference_solve()  # warm-up
        rb0 = stress.reference_solve()[1]
        rows_base, note_b = stress.capture_work_rows(ROOT, out_base)
        rb1 = stress.reference_solve()[1]
        rp0 = stress.reference_solve()[1]
        rows_prev, note_p = stress.capture_work_rows(prev_wt, out_prev)
        rp1 = stress.reference_solve()[1]
        if rows_base is None or rows_prev is None:
            raise RuntimeError(f"work capture failed: base={note_b} prev={note_p}")

        ref_base_ms = 0.5 * (rb0 + rb1)
        ref_prev_ms = 0.5 * (rp0 + rp1)
        emit("stress_cmp.ref_base_ms", ref_base_ms, "ms")
        emit("stress_cmp.ref_prev_ms", ref_prev_ms, "ms")
        emit("stress_cmp.base_scenarios", len(rows_base), "count")
        emit("stress_cmp.prev_scenarios", len(rows_prev), "count")

        shared = sorted(set(rows_base) & set(rows_prev))
        only_base = sorted(set(rows_base) - set(rows_prev))
        only_prev = sorted(set(rows_prev) - set(rows_base))
        emit("stress_cmp.shared_scenarios", len(shared), "count")
        print(f"  only_base={only_base} only_prev={only_prev}", flush=True)

        sum_b_cpu = sum(rows_base[k]["solve_cpu_ms"] for k in shared)
        sum_p_cpu = sum(rows_prev[k]["solve_cpu_ms"] for k in shared)
        sum_b_kms = sum(rows_base[k]["kernel_ms"] for k in shared)
        sum_p_kms = sum(rows_prev[k]["kernel_ms"] for k in shared)
        sum_b_ev = sum(rows_base[k]["evals"] for k in shared)
        sum_p_ev = sum(rows_prev[k]["evals"] for k in shared)
        sum_b_sim = sum(rows_base[k]["simulate"] for k in shared)
        sum_p_sim = sum(rows_prev[k]["simulate"] for k in shared)
        emit("stress_cmp.sum_solve_cpu_ms_base", sum_b_cpu, "ms")
        emit("stress_cmp.sum_solve_cpu_ms_prev", sum_p_cpu, "ms")
        emit("stress_cmp.sum_solve_cpu_ratio", sum_b_cpu / max(sum_p_cpu, 1e-9), "ratio")
        emit("stress_cmp.sum_solve_cpu_refnorm_ratio",
             (sum_b_cpu / max(ref_base_ms, 1e-9)) / max(sum_p_cpu / max(ref_prev_ms, 1e-9), 1e-9), "ratio")
        emit("stress_cmp.sum_kernel_ratio", sum_b_kms / max(sum_p_kms, 1e-9), "ratio")
        emit("stress_cmp.sum_evals_ratio", sum_b_ev / max(sum_p_ev, 1e-9), "ratio")
        emit("stress_cmp.sum_sim_ratio", sum_b_sim / max(sum_p_sim, 1e-9), "ratio")

        table = stress.load_budget_table()
        # Null control and 2x perturbation on comparator
        null_d = stress.work_drift_compare(
            {k: rows_base[k]["evals"] for k in rows_base},
            {k: rows_base[k]["simulate"] for k in rows_base},
            {k: rows_base[k]["objective"] for k in rows_base},
            {k: rows_base[k]["kernel_ms"] for k in rows_base},
            rows_base, table=table,
        )
        p2_d = stress.work_drift_compare(
            {k: rows_base[k]["evals"] * 2 for k in rows_base},
            {k: rows_base[k]["simulate"] for k in rows_base},
            {k: rows_base[k]["objective"] for k in rows_base},
            {k: rows_base[k]["kernel_ms"] for k in rows_base},
            rows_base, table=table,
        )
        emit("stress_cmp.null_over", len(null_d.over), "count")
        emit("stress_cmp.pert2x_over", len(p2_d.over), "count")

        drift = stress.work_drift_compare(
            {k: rows_base[k]["evals"] for k in rows_base},
            {k: rows_base[k]["simulate"] for k in rows_base},
            {k: rows_base[k]["objective"] for k in rows_base},
            {k: rows_base[k]["kernel_ms"] for k in rows_base},
            rows_prev, table=table,
        )
        med, n_med = stress.solve_cpu_median(
            {k: rows_base[k]["solve_cpu_ms"] for k in rows_base},
            {k: rows_base[k]["evals"] for k in rows_base},
            {k: rows_base[k]["simulate"] for k in rows_base},
            rows_prev, drift.covered,
        )
        sw_ok, _, _ = stress.sweep_budget_verdict(
            0.0, {k: rows_base[k]["solve_cpu_ms"] for k in rows_base}, rows_prev
        )
        emit("stress_cmp.covered", len(drift.covered), "count")
        emit("stress_cmp.replanned", len(drift.replanned), "count")
        emit("stress_cmp.over", len(drift.over), "count")
        emit("stress_cmp.sim_over", len(drift.sim_over), "count")
        emit("stress_cmp.cost_over", len(drift.cost_over), "count")
        emit("stress_cmp.solve_cpu_median", -1.0 if med is None else med, "ratio")
        emit("stress_cmp.solve_cpu_median_n", n_med, "count")
        emit("stress_cmp.sweep_sum_ok", int(sw_ok), "bool")
        emit("stress_cmp.wood_prev_sim", rows_prev.get("summer/2z/space/wood-two-tank", {}).get("simulate", -1), "count")
        emit("stress_cmp.wood_base_sim", rows_base.get("summer/2z/space/wood-two-tank", {}).get("simulate", -1), "count")
        for line in drift.over + drift.sim_over + drift.cost_over:
            print(f"  DRIFT: {line}", flush=True)
        for line in drift.replanned[:15]:
            print(f"  REPLANNED: {line}", flush=True)
        movers = sorted(
            ((rows_base[k]["solve_cpu_ms"] / max(rows_prev[k]["solve_cpu_ms"], 1e-9), k,
              rows_prev[k]["solve_cpu_ms"], rows_base[k]["solve_cpu_ms"],
              rows_prev[k]["evals"], rows_base[k]["evals"],
              rows_prev[k]["simulate"], rows_base[k]["simulate"])
             for k in shared),
            reverse=True,
        )
        print("  TOP 5 SLOWER (base/prev):", flush=True)
        for m in movers[:5]:
            print(f"    {m[1]}: cpu {m[2]:.1f}->{m[3]:.1f} ({m[0]:.3f}x) evals {m[4]}->{m[5]} sim {m[6]}->{m[7]}", flush=True)
        print("  TOP 5 FASTER (base/prev):", flush=True)
        for m in movers[-5:]:
            print(f"    {m[1]}: cpu {m[2]:.1f}->{m[3]:.1f} ({m[0]:.3f}x) evals {m[4]}->{m[5]} sim {m[6]}->{m[7]}", flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    d_cpu = time.process_time() - t_cpu0
    d_thr = time.thread_time() - t_thr0
    emit("thread_factor", d_cpu / max(d_thr, 1e-9), "ratio")
    emit("load1", float(os.getloadavg()[0]), "load")
    emit("swapins", swapins(), "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
