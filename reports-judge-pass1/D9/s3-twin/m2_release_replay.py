"""D9.M2 harness: alternating A/B comparison of baseline vs prior release v11.3.5 on real/committed replayed houses.

Metric: ratios (baseline / v11.3.5) of process CPU ms, solver CPU ms, kernel ms, evals,
simulate step-equivalents, DHW steps, reference-normalized cpu_ratio, loop_cpu_ratio, and
peak_kib across `tests/replay/*.json`, alternating AB/BA on one host.

Command (from the repository root):
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_release_replay.py

Expected: baseline_vs_baseline null control ratio ~1.00; 2x optimize() perturbation ~2.00;
baseline_vs_v11.3.5 reports measured ratios (all wall/CPU/RSS figures provisional: true).
Perturbation: A/A null control and a 2x `HeatPumpOptimizer.optimize` injection on `synthetic-dhw-only.json`.
Instrumented symbols: tests/replay.py:run_fixture, tests/stress.py:reference_solve,
optimizer:HeatPumpOptimizer.optimize, optimizer:_scoped_minimize,
thermal_model:ThermalModel.{simulate_step,simulate_trajectory_batch,simulate_dhw_step}.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; prior release tag: v11.3.5.
Machine: 4-core Linux x86_64.
"""
from __future__ import annotations

import json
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
REPLAY_PAIRS = int(os.environ.get("M2_REPLAY_PAIRS", "2"))
INSTALL_STEP_MIN = int(os.environ.get("M2_INSTALL_STEP_MIN", "60"))


def emit(name: str, value: object, unit: str) -> None:
    text = f"{value:.6g}" if isinstance(value, float) else str(value)
    print(f"RESULT {name}={text} {unit}", flush=True)


def swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            return next(int(ln.split()[1]) for ln in fh if ln.startswith("pswpin"))
    except (OSError, StopIteration):
        return -1


REPLAY_DRIVER = r'''
import json, os, sys, time
from pathlib import Path
root, fixture_path, step_min_s, double_opt_s = sys.argv[1:5]
step_min = None if step_min_s == "none" else int(step_min_s)
double_opt = double_opt_s == "1"
os.chdir(root)
for part in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(root, part))
for t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(t, "1")
import stress, replay
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer.thermal_model import ThermalModel

work = {"opt_calls": 0, "evals": 0, "sim_steps": 0, "dhw_steps": 0, "kernel_ms": 0.0, "solve_cpu_ms": 0.0}
_orig_opt = opt_mod.HeatPumpOptimizer.optimize
_orig_sm = opt_mod._scoped_minimize
_orig_step = ThermalModel.simulate_step
_orig_batch = ThermalModel.simulate_trajectory_batch
_orig_dhw = ThermalModel.simulate_dhw_step

def _sm(*a, **k):
    res = _orig_sm(*a, **k)
    work["evals"] += int(getattr(res, "nfev", 0) or 0) + int(getattr(res, "njev", 0) or 0)
    return res

def _st(*a, **k):
    work["sim_steps"] += 1
    t0 = time.process_time()
    r = _orig_step(*a, **k)
    work["kernel_ms"] += (time.process_time() - t0) * 1000.0
    return r

def _bt(*a, **k):
    m = a[2] if len(a) > 2 else k["power_matrix"]
    work["sim_steps"] += int(m.shape[0] * m.shape[1])
    t0 = time.process_time()
    r = _orig_batch(*a, **k)
    work["kernel_ms"] += (time.process_time() - t0) * 1000.0
    return r

def _dw(*a, **k):
    work["dhw_steps"] += 1
    t0 = time.process_time()
    r = _orig_dhw(*a, **k)
    work["kernel_ms"] += (time.process_time() - t0) * 1000.0
    return r

def _opt(self, *a, **k):
    work["opt_calls"] += 1
    t0 = time.process_time()
    if double_opt:
        _orig_opt(self, *a, **k)
    r = _orig_opt(self, *a, **k)
    work["solve_cpu_ms"] += (time.process_time() - t0) * 1000.0
    return r

opt_mod._scoped_minimize = _sm
ThermalModel.simulate_step = _st
ThermalModel.simulate_trajectory_batch = _bt
ThermalModel.simulate_dhw_step = _dw
opt_mod.HeatPumpOptimizer.optimize = _opt

c0, th0, w0 = time.process_time(), time.thread_time(), time.perf_counter()
out = replay.run_fixture(Path(fixture_path), step_min)
c1, th1, w1 = time.process_time(), time.thread_time(), time.perf_counter()
ref_wall, ref_cpu, ref_thr = stress.reference_solve()
res = {
    "cycles": out["cycles"],
    "cost": out["cost"],
    "work": work,
    "proc_cpu_ms": (c1 - c0) * 1000.0,
    "thread_cpu_ms": (th1 - th0) * 1000.0,
    "wall_ms": (w1 - w0) * 1000.0,
    "ref_cpu_ms": ref_cpu,
    "thread_factor": (c1 - c0) / max(th1 - th0, 1e-9),
}
print("<<<M2>>>" + json.dumps(res), flush=True)
'''


def run_replay_child(tree: str, fixture_path: str, tz: str, step_min: int | None, double_opt: bool = False) -> dict:
    env = {
        **os.environ,
        "PYTHONPATH": os.path.join(tree, "tests", "hastub"),
        "HASTUB_TZ": tz,
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
        "VECLIB_MAXIMUM_THREADS": "1",
    }
    proc = subprocess.run(
        [sys.executable, "-c", REPLAY_DRIVER, tree, fixture_path,
         "none" if step_min is None else str(step_min), "1" if double_opt else "0"],
        capture_output=True, text=True, env=env, cwd=tree,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"replay child failed (rc={proc.returncode}): {proc.stderr[-600:]}")
    for ln in proc.stdout.splitlines():
        if ln.startswith("<<<M2>>>"):
            return json.loads(ln[len("<<<M2>>>"):])
    raise RuntimeError(f"no marker from replay child: {proc.stdout[-300:]}")


def median(vals: list[float]) -> float:
    s = sorted(vals)
    m = len(s) // 2
    return s[m] if len(s) % 2 else 0.5 * (s[m - 1] + s[m])


def main() -> int:
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()

    prev_sha = subprocess.check_output(
        ["git", "rev-parse", f"{PREV_REF}^{{commit}}"], cwd=ROOT, text=True
    ).strip()
    base_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    emit("base_sha", base_sha[:12], "sha")
    emit("prev_ref", PREV_REF, "ref")
    emit("prev_sha", prev_sha[:12], "sha")

    tmp = tempfile.mkdtemp(prefix="m2_relreplay_")
    prev_wt = os.path.join(tmp, "prev")
    os.makedirs(prev_wt, exist_ok=True)
    try:
        arch = subprocess.Popen(["git", "archive", "--format=tar", prev_sha], cwd=ROOT, stdout=subprocess.PIPE)
        untar = subprocess.run(["tar", "-x", "-C", prev_wt], stdin=arch.stdout, capture_output=True, text=True)
        assert arch.stdout is not None
        arch.stdout.close()
        if arch.wait() != 0 or untar.returncode != 0:
            raise RuntimeError(f"git archive failed: {untar.stderr[-300:]}")

        only = os.environ.get("M2_ONLY", "").strip()
        targets = [
            ("synthetic-dhw-only.json", None),
            ("install-away.json", INSTALL_STEP_MIN),
        ]
        if only:
            targets = [t for t in targets if only in t[0]]
        for fname, step_min in targets:
            fpath = os.path.join(ROOT, "tests", "replay", fname)
            tz = json.loads(open(fpath, encoding="utf-8").read()).get("time_zone") or "UTC"
            tag = fname.replace(".json", "").replace("-", "_")
            base_runs, prev_runs = [], []
            only_side = os.environ.get("M2_SIDE", "both").strip()
            for i in range(REPLAY_PAIRS):
                order = (("base", ROOT), ("prev", prev_wt)) if i % 2 == 0 else (("prev", prev_wt), ("base", ROOT))
                if only_side in ("base", "prev"):
                    order = tuple(x for x in order if x[0] == only_side)
                for side, tree in order:
                    out = run_replay_child(tree, fpath, tz, step_min, False)
                    (base_runs if side == "base" else prev_runs).append(out)
                    print(
                        f"  replay {fname} pair={i} side={side} cycles={out['cycles']} "
                        f"cpu_ms={out['proc_cpu_ms']:.0f} solve_cpu_ms={out['work']['solve_cpu_ms']:.0f} "
                        f"evals={out['work']['evals']} sim={out['work']['sim_steps']} dhw={out['work']['dhw_steps']} "
                        f"kernel_ms={out['work']['kernel_ms']:.0f} ref_ms={out['ref_cpu_ms']:.1f} "
                        f"cpu_ratio={out['cost']['cpu_ratio']} loop_ratio={out['cost']['loop_cpu_ratio']} "
                        f"peak_kib={out['cost']['peak_kib']} tf={out['thread_factor']:.3f}",
                        flush=True,
                    )

            def med_metric(runs, fn):
                return median([float(fn(r)) for r in runs])

            emit(f"replay.{tag}.cycles", (base_runs or prev_runs)[0]["cycles"], "count")
            for mname, fn, unit in (
                ("proc_cpu_ms", lambda r: r["proc_cpu_ms"], "ms"),
                ("solve_cpu_ms", lambda r: r["work"]["solve_cpu_ms"], "ms"),
                ("kernel_ms", lambda r: r["work"]["kernel_ms"], "ms"),
                ("evals", lambda r: r["work"]["evals"], "count"),
                ("sim_steps", lambda r: r["work"]["sim_steps"], "count"),
                ("dhw_steps", lambda r: r["work"]["dhw_steps"], "count"),
                ("cpu_ratio", lambda r: r["cost"]["cpu_ratio"], "ratio"),
                ("loop_cpu_ratio", lambda r: r["cost"]["loop_cpu_ratio"], "ratio"),
                ("peak_kib", lambda r: r["cost"]["peak_kib"], "KiB"),
            ):
                if base_runs:
                    emit(f"replay.{tag}.base_{mname}", med_metric(base_runs, fn), unit)
                if prev_runs:
                    emit(f"replay.{tag}.prev_{mname}", med_metric(prev_runs, fn), unit)
                if base_runs and prev_runs:
                    mb = med_metric(base_runs, fn)
                    mp = med_metric(prev_runs, fn)
                    emit(f"replay.{tag}.ratio_{mname}", mb / max(mp, 1e-9), "ratio")

            if fname == "synthetic-dhw-only.json" and base_runs:
                aa = run_replay_child(ROOT, fpath, tz, step_min, False)
                p2 = run_replay_child(ROOT, fpath, tz, step_min, True)
                emit("replay.synthetic_dhw_only.aa_ratio_solve_cpu",
                     aa["work"]["solve_cpu_ms"] / max(med_metric(base_runs, lambda r: r["work"]["solve_cpu_ms"]), 1e-9), "ratio")
                emit("replay.synthetic_dhw_only.pert2x_ratio_evals",
                     p2["work"]["evals"] / max(med_metric(base_runs, lambda r: r["work"]["evals"]), 1e-9), "ratio")
                emit("replay.synthetic_dhw_only.pert2x_ratio_solve_cpu",
                     p2["work"]["solve_cpu_ms"] / max(med_metric(base_runs, lambda r: r["work"]["solve_cpu_ms"]), 1e-9), "ratio")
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
