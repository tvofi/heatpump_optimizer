"""D9.M2 (first half): does the stress gate catch a 2x injected at each solve seam?

Metric: per line of `tools/audit/enumerate.py d9-solves`, the number of the
gate's count verdicts (tests/stress.py:work_drift_compare over / sim_over,
cold, over its own sweep_combinations()) that fire when the call at that line
is executed TWICE; plus `hits`, how often the line ran in the sweep at all.
A seam with hits=0 is one the sweep never executes: no channel of the gate can
judge it, whatever the injected factor.

Key of the count: the callee's execution at the seam's file:line (an AST
rewrite of the call, or of the reference handed over for a `(ref)` line), and
the verdict functions of tests/stress.py itself, never a copy of their rule.

The baseline pass rewrites ALL seams at factor 1 and counts, per scenario, which
seams run. An arm then solves only the scenarios its seam runs in: in the others
the injected tree executes the same instructions as the baseline (the --factor 1
null shows the rewrite itself moves no count).

Command (from the export root; the shards run WORKERS at a time):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/seam_2x.py [--workers 3] [--arms SUBSTR]
Expected: exact counts (load-immune); see REPORT.md for the table.
Instrumented symbols: optimizer:HeatPumpOptimizer.optimize and every callee the
enumerator names; stress:build_case, stress:work_drift_compare.
Perturbation: --factor 1 leaves each seam single: every verdict count is 0 (null).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import ast
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import time

ROOT = os.getcwd()
PKG = "custom_components/heatpump_optimizer/"
sys.path[:0] = [os.path.join(ROOT, p) for p in ("tests/hastub", "custom_components", "tests")]

HITS: dict = {}
FACTOR = 2


def _twice(fn, seam):
    """fn executed FACTOR times per call; the last result is delivered."""
    def run(*a, **k):
        HITS[seam] = HITS.get(seam, 0) + 1
        for _ in range(FACTOR - 1):
            fn(*a, **k)
        return fn(*a, **k)
    return run


class _Rewrite(ast.NodeTransformer):
    """Wrap the callee named `name` where its reference sits on `line`."""

    def __init__(self, name, line, seam):
        self.name, self.line, self.seam, self.done = name, line, seam, 0

    def _hit(self, node, name):
        if name == self.name and node.lineno == self.line and isinstance(node.ctx, ast.Load):
            self.done += 1
            return ast.copy_location(
                ast.Call(ast.Name("_seam_twice", ast.Load()), [node, ast.Constant(self.seam)], []), node)
        return node

    def visit_Name(self, node):
        return self._hit(node, node.id)

    def visit_Attribute(self, node):
        self.generic_visit(node)
        return self._hit(node, node.attr)


def seams():
    out = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d9-solves"],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for ln in out.splitlines():
        head, where = ln.split(" <- ")
        kind, name = head.split()
        path, line = where.split()[0].rsplit(":", 1)
        rows.append({"seam": ln.replace(PKG, ""), "name": name, "path": path, "line": int(line)})
    return rows


def worker(spec):
    """One arm on one shard of the sweep: {label: evals, simulate, objective, hits}."""
    global FACTOR
    FACTOR = spec["factor"]
    with contextlib.redirect_stdout(io.StringIO()):
        import importlib
        import stress
        from heatpump_optimizer import optimizer
    trees = {}
    for arm in spec["arms"]:
        if arm["path"] not in trees:
            with open(os.path.join(ROOT, arm["path"])) as fh:
                trees[arm["path"]] = ast.parse(fh.read())
        rw = _Rewrite(arm["name"], arm["line"], arm["seam"])
        trees[arm["path"]] = rw.visit(trees[arm["path"]])
        if rw.done != 1:
            print("WORKER " + json.dumps({"error": f"{arm['seam']}: {rw.done} references"}))
            return
    # Re-executed under the real filename in the optimizer's own namespace, so
    # later lookups reach the rewritten functions. coordinator.py and whatif.py
    # are never imported by the sweep (IMPORTED below is the evidence).
    path = optimizer.__file__
    mine = next((t for p, t in trees.items() if os.path.samefile(os.path.join(ROOT, p), path)), None)
    if mine is not None:
        optimizer.__dict__["_seam_twice"] = _twice
        exec(compile(ast.fix_missing_locations(mine), path, "exec"), optimizer.__dict__)  # noqa: S102
        stress.HeatPumpOptimizer = optimizer.HeatPumpOptimizer
        stress.SolverWork._wrapped = staticmethod(optimizer._scoped_minimize)
        for nm in ("OptimizationConfig", "SolveInputs"):
            if hasattr(stress, nm):
                setattr(stress, nm, getattr(optimizer, nm))
    combos = stress.sweep_combinations()
    rows, cpu, thread = {}, 0.0, 0.0
    for combo in combos:
        combo = dict(combo)
        label = combo.pop("label")
        if label not in spec["labels"]:
            continue
        HITS.clear()
        run = stress.build_case(**combo)
        cpu += run["solve_cpu_ms"]
        thread += run["solve_thread_ms"]
        rows[label] = {"evals": run["solver_evals"], "simulate": run["solver_simulate_steps"],
                       "objective": float(run["result"].objective_value), "hits": dict(HITS),
                       "cpu": run["solve_cpu_ms"]}
    print("WORKER " + json.dumps({"rows": rows, "cpu": cpu, "thread": thread,
                                  "imported": [m for m in ("coordinator", "whatif")
                                               if "heatpump_optimizer." + m in sys.modules]}))


def run_shards(jobs, workers):
    """Run (key, spec) jobs, at most `workers` processes at once."""
    env = {**os.environ, "PYTHONPATH": "tests/hastub"}
    out, live, jobs = {}, [], list(jobs)
    with tempfile.TemporaryDirectory() as tmp:
        while jobs or live:
            while jobs and len(live) < workers:
                key, spec = jobs.pop(0)
                log = open(os.path.join(tmp, f"{len(out)}-{len(jobs)}.log"), "w+")
                live.append((key, log, subprocess.Popen(
                    [sys.executable, os.path.abspath(__file__), "--worker", json.dumps(spec)],
                    stdout=log, stderr=subprocess.STDOUT, env=env)))
            time.sleep(0.05)
            for item in list(live):
                key, log, proc = item
                if proc.poll() is None:
                    continue
                live.remove(item)
                log.seek(0)
                text = log.read()
                log.close()
                line = next((x for x in text.splitlines() if x.startswith("WORKER ")), None)
                out.setdefault(key, []).append(
                    json.loads(line[7:]) if line else {"error": text[-600:]})
    return out


def shards(labels, cost, n):
    """Longest first onto the lightest shard."""
    bins = [[0.0, []] for _ in range(n)]
    for lb in sorted(labels, key=lambda x: -cost.get(x, 1.0)):
        b = min(bins, key=lambda x: x[0])
        b[0] += cost.get(lb, 1.0)
        b[1].append(lb)
    return [b[1] for b in bins if b[1]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--arms", default="")
    ap.add_argument("--factor", type=int, default=2)
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    if args.worker:
        return worker(json.loads(args.worker))
    with contextlib.redirect_stdout(io.StringIO()):
        import stress
    table = stress.load_budget_table()
    cost = {k: float(v.get("ratio") or 1.0) for k, v in table.items() if isinstance(v, dict)}
    labels = [c["label"] for c in stress.sweep_combinations()]
    print(f"RESULT scenarios={len(labels)} count")

    def arm_jobs(key, some, lbs, n, factor):
        return [(key, {"arms": some, "labels": s, "factor": factor})
                for s in shards(lbs, cost, n)]

    every = seams()
    base_parts = run_shards(arm_jobs("base", every, labels, args.workers, 1), args.workers)["base"]
    for p in base_parts:
        if "error" in p:
            raise SystemExit(p["error"])
    base = {k: v for p in base_parts for k, v in p["rows"].items()}
    print(f"RESULT modules_the_sweep_imports={sorted({m for p in base_parts for m in p['imported']})}")
    arms = [s for s in every if args.arms in s["seam"]]
    ran_in = {s["seam"]: [k for k, v in base.items() if v["hits"].get(s["seam"])] for s in arms}
    jobs = []
    for s in arms:
        lbs = ran_in[s["seam"]]
        jobs += arm_jobs(s["seam"], [s], lbs, 4 if len(lbs) > 8 else 1, args.factor) if lbs else []
    jobs.sort(key=lambda j: -sum(cost.get(x, 1.0) for x in j[1]["labels"]))
    got = run_shards(jobs, args.workers)
    summary = {}
    for s in arms:
        parts = got.get(s["seam"], [])
        err = next((p["error"] for p in parts if "error" in p), None)
        if err:
            summary[s["seam"]] = {"error": err}
            print(f"RESULT seam[{s['seam']}]=ERROR {err!r}")
            continue
        rows = {k: v for p in parts for k, v in p["rows"].items()}
        verdict = stress.work_drift_compare(
            {k: v["evals"] for k, v in rows.items()},
            {k: v["simulate"] for k, v in rows.items()},
            {k: v["objective"] for k, v in rows.items()}, {},
            {k: {"evals": v["evals"], "simulate": v["simulate"], "objective": v["objective"]}
             for k, v in base.items() if k in rows})
        ran = list(rows)
        ratio = {k: max(rows[k]["evals"] / base[k]["evals"],
                        rows[k]["simulate"] / base[k]["simulate"]) for k in ran}
        flagged = {x.split(":")[0].split(" at ")[0].split(" ")[0]
                   for x in list(verdict.over) + list(verdict.sim_over)}
        rec = {"hits": sum(v["hits"].get(s["seam"], 0) for v in base.values()), "ran_in": len(ran),
               "flagged": len(flagged), "covered": len(verdict.covered),
               "replanned": len(verdict.replanned),
               "work_min": min(ratio.values(), default=1.0),
               "work_max": max(ratio.values(), default=1.0),
               "work_ge2": sum(r >= 1.98 for r in ratio.values()),
               "cpu_ratio_where_run": sum(v["cpu"] for v in rows.values())
               / max(sum(base[k]["cpu"] for k in rows), 1e-9)}
        summary[s["seam"]] = rec
        print("RESULT seam[" + s["seam"] + "] " + " ".join(
            f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}" for k, v in rec.items()), flush=True)
    ok = [r for r in summary.values() if "error" not in r]
    print(f"RESULT seams_examined={len(ok)} count")
    print(f"RESULT seams_never_run_by_sweep={sum(r['hits'] == 0 for r in ok)} count")
    print(f"RESULT seams_flagged={sum(r['flagged'] > 0 for r in ok)} count")
    cpu = sum(p["cpu"] for p in base_parts)
    print(f"RESULT thread_factor={cpu / max(sum(p['thread'] for p in base_parts), 1e-9):.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    with open("/proc/vmstat") as fh:
        print("RESULT swapins=" + next(x.split()[1] for x in fh if x.startswith("pswpin")) + " count")
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(summary, fh, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
