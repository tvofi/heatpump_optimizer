"""D9.M2 (both halves), on the replayed houses: which solve seams run there, and
what a 2x at each does to the solver work the replay spends.

Metric: per line of `tools/audit/enumerate.py d9-solves`, `hits` = executions of
the call at that file:line while tests/replay.py:run_fixture replays one house,
and `work` = simulate step-equivalents of the whole replay with the call run
FACTOR times, over the same replay with every call single.
Key of the count: the callee's execution at the seam (AST rewrite applied by the
import loader, so coordinator.py and whatif.py are covered as well) and
ThermalModel.simulate_step / simulate_trajectory_batch / simulate_dhw_step.

Command (from the export root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/replay_seams.py [--workers 4]
One replay of install-away.json is minutes of CPU; --double NAME|NAME limits the
2x arms to the seams that matter (the hits are always taken for every seam).
Expected: exact counts, load-immune; see REPORT.md.
Instrumented symbols: every callee the enumerator names, replay:run_fixture.
Perturbation: --factor 1 gives work=1.000 for every seam (null).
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
import importlib.machinery
import inspect
import io
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = os.getcwd()
sys.path[:0] = [os.path.join(ROOT, p) for p in ("tests/hastub", "custom_components", "tests")]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seam_2x  # noqa: E402  (the enumerator reader and the AST rewrite)

HITS: dict = {}


def worker(spec):
    factor = spec["factor"]

    def twice(fn, seam):
        many = factor if seam in spec["doubled"] else 1

        def count():
            HITS[seam] = HITS.get(seam, 0) + 1

        if fn.__name__ == "optimize_in_process":
            # Handed to the solve worker by reference: a wrapper does not pickle,
            # and the coordinator then falls back and, past WORKER_FALLBACK_CAP,
            # stops solving. Counted where it is handed over, delivered as it is;
            # its 2x is the seam inside it (optimizer.py's `optimize`).
            count()
            return fn

        if inspect.iscoroutinefunction(fn):
            async def run(*a, **k):
                count()
                for _ in range(many - 1):
                    await fn(*a, **k)
                return await fn(*a, **k)
            return run

        def run(*a, **k):
            count()
            for _ in range(many - 1):
                fn(*a, **k)
            return fn(*a, **k)
        return run

    import builtins
    builtins._seam_twice = twice
    by_path: dict = {}
    for s in spec["seams"]:
        by_path.setdefault(os.path.realpath(os.path.join(ROOT, s["path"])), []).append(s)
    plain = importlib.machinery.SourceFileLoader.get_code

    def get_code(self, fullname):
        mine = by_path.get(os.path.realpath(self.path))
        if mine is None:
            return plain(self, fullname)
        tree = ast.parse(Path(self.path).read_text())
        for s in mine:
            rw = seam_2x._Rewrite(s["name"], s["line"], s["seam"])
            tree = rw.visit(tree)
            if rw.done != 1:
                raise SystemExit(f"{s['seam']}: {rw.done} references")
        return compile(ast.fix_missing_locations(tree), self.path, "exec")

    importlib.machinery.SourceFileLoader.get_code = get_code
    with contextlib.redirect_stdout(io.StringIO()):
        import stress
        import replay
        import tracemalloc
        tracemalloc.start = tracemalloc.stop = lambda *a, **k: None
        tracemalloc.get_traced_memory = lambda: (0, 0)
        fixture = Path(ROOT) / "tests" / "replay" / spec["house"]
        with stress.SolverWork() as work:
            out = replay.run_fixture(fixture, None)
    print("WORKER " + json.dumps({"hits": HITS, "evals": work.evaluations,
                                  "simulate": work.simulate_steps, "cycles": out["cycles"]}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--factor", type=int, default=2)
    ap.add_argument("--hits-only", action="store_true")
    ap.add_argument("--double", default="", help="|-separated substrings of the seams to double")
    args = ap.parse_args()
    if args.worker:
        return worker(json.loads(args.worker))
    every = seam_2x.seams()
    houses = sorted(p.name for p in (Path(ROOT) / "tests" / "replay").glob("*.json"))
    zone = {h: json.loads((Path(ROOT) / "tests" / "replay" / h).read_text()).get("time_zone", "UTC")
            for h in houses}

    def run(jobs):
        out, live, jobs = {}, [], list(jobs)
        with tempfile.TemporaryDirectory() as tmp:
            while jobs or live:
                while jobs and len(live) < args.workers:
                    key, spec = jobs.pop(0)
                    log = open(os.path.join(tmp, f"{len(jobs)}.log"), "w+")
                    live.append((key, log, subprocess.Popen(
                        [sys.executable, os.path.abspath(__file__), "--worker", json.dumps(spec)],
                        stdout=log, stderr=subprocess.STDOUT,
                        env={**os.environ, "PYTHONPATH": "tests/hastub", "HASTUB_TZ": zone[spec["house"]]})))
                time.sleep(0.1)
                for item in list(live):
                    key, log, proc = item
                    if proc.poll() is None:
                        continue
                    live.remove(item)
                    log.seek(0)
                    text = log.read()
                    line = next((x for x in text.splitlines() if x.startswith("WORKER ")), None)
                    out[key] = json.loads(line[7:]) if line else {"error": text[-900:]}
        return out

    def spec(house, doubled):
        return {"house": house, "seams": every, "doubled": doubled, "factor": args.factor}

    base = run([((h, None), spec(h, [])) for h in houses])
    for h in houses:
        b = base[h, None]
        if "error" in b:
            raise SystemExit(b["error"])
        print(f"RESULT base[{h}] cycles={b['cycles']} evals={b['evals']} simulate={b['simulate']}", flush=True)
        print(f"RESULT hits[{h}] " + json.dumps(b["hits"], sort_keys=True), flush=True)
    arms = [] if args.hits_only else [
        ((h, s["seam"]), spec(h, [s["seam"]])) for h in houses for s in every
        if base[h, None]["hits"].get(s["seam"]) and "optimize_in_process <-" not in s["seam"]
        and (not args.double or any(d in s["seam"] for d in args.double.split("|")))]
    got = run(arms)
    for s in every:
        cells = []
        for h in houses:
            b, g = base[h, None], got.get((h, s["seam"]))
            n = b["hits"].get(s["seam"], 0)
            if g is None:
                cells.append(f"{h[:9]}:hits={n}")
            elif "error" in g:
                cells.append(f"{h[:9]}:hits={n} ERROR {g['error'][-200:]!r}")
            else:
                cells.append(f"{h[:9]}:hits={n} work={g['simulate'] / b['simulate']:.3f} "
                             f"evals={g['evals'] / b['evals']:.3f}")
        print(f"RESULT seam[{s['seam']}] " + "  ".join(cells), flush=True)
    never = sum(all(not base[h, None]["hits"].get(s["seam"]) for h in houses) for s in every)
    print(f"RESULT seams_never_run_by_replays={never} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
