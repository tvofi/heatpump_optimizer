#!/usr/bin/env python3
"""D14.M3: do the barriers that live inside the test suites refuse a one-line re-introduction?
Metric: planted class defects (one production edit each, on a tree copy) whose named suite prints a
FAIL line matching the class's check; `blind` counts those that stay green.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR [ARM...]
Hooks: the production function each arm edits, through the suite's own check. Null control: the same
suites on the unplanted baseline (run_barriers.py cells, rc 0). Perturbation: the plants themselves.
Baseline 9b111749abb5; 4-core Linux cloud box. Counts, contention-immune. Finished arms are skipped.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
P = "custom_components/heatpump_optimizer/"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); only = sys.argv[2:]
def force(f, fn, line):  # `line` becomes fn's first statement
    def go(t):
        p = t/f; s = p.read_text(); L = s.split("\n")
        n = next(x for x in ast.walk(ast.parse(s)) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == fn)
        b = n.body[1] if ast.get_docstring(n) and len(n.body) > 1 else n.body[0]
        L.insert(b.lineno - 1, " " * b.col_offset + line); p.write_text("\n".join(L))
    return go
def sub(f, a, b):
    def go(t):
        p = t/f; s = p.read_text(); assert s.count(a) == 1, (f, a, s.count(a)); p.write_text(s.replace(a, b))
    return go
def new(src): return lambda t: (t/P/"zz_planted.py").write_text(src)
ENT = '''import logging
from bisect import bisect_right

_LOGGER = logging.getLogger(__name__)


def _stop():
    return True


def arm(entry):
    entry.async_on_unload(_stop)


def poll(starts, now):
    _LOGGER.warning("planted: still failing")
    return bisect_right(starts, now) - 1


def read(coordinator):
    return coordinator.data.get("zz_never_produced", 0.0)
'''
# arm -> (suite, plants, {class: regex of the FAIL line that names it}, env)
ARMS = {
 "entities": ("entities", [new(ENT)], {"N-unload-return": "R11-HOTFIX-10416 class barrier", "N-log-flood": "R10 N-log-flood barrier",
              "N-no-expiry": "R10 N-no-expiry barrier", "P6": r"P6|payload key|producer|zz_never_produced"}),
 "p1": ("finite_boundary", [force(P+"store.py", "_poisoned", "return False")], {"P1": "."}),
 "instant": ("finite_boundary", [force(P+"store.py", "_bound_leaf", "return value")], {"N-future-instant": "."}),
 "unit": ("features_inputs", [sub(P+"inputs.py", "return value * per_kwh / 100.0", "return value * per_kwh")], {"N-missing-unit-scale": "N-missing-unit-scale"}),
 "p3": ("features_cycle", [force(P+"thermal_model.py", "simulate_step", "_a = max(self.params.slab_thermal_mass, 0.5)"), force(P+"thermal_model.py", "compute_cop", "_b = max(self.params.slab_thermal_mass, 0.1)")], {"P3": "."}),
 "structure": ("structure", [new("def planted(a):\n" + "".join(f"    if a == {i}:\n        a += {i}\n" for i in range(400)) + "    return a\n")], {"N-structure-blind": "."}),
 "p11": ("ha_contract", [force("tests/hastub/homeassistant/util/dt.py", "parse_datetime", "return None")], {"P11": "."}),
 "staleness": ("features", [sub(P+"dhw_schedule.py", "return utc_elapsed_seconds(min(opens), now) / 3600.0 if opens else None",
        "return (min(opens).astimezone(zone).replace(tzinfo=None) - now.replace(tzinfo=None)).total_seconds() / 3600.0 if opens else None"), sub(P+"const.py", "    ), math.inf),\n    # Room humidity", "    ), 361.0),\n    # Room humidity")], {"N-staleness": r"on-change|quiet|polling", "P7": "real hours across a DST change"}),
}
res = out/"plants.jsonl"; done = {json.loads(l)["arm"] for l in open(res)} if res.exists() else set()
def run(a):
    suite, plants, want = ARMS[a]
    with tempfile.TemporaryDirectory(prefix="d14s2-pl-") as t:
        t = Path(t); subprocess.run(f"git archive HEAD | tar x -C {t} && cd {t} && git init -q && git add -A -f && git -c user.name=x -c user.email=x@x commit -qm copy", shell=True, check=True)
        for p in plants: p(t)
        env = {**os.environ, "PYTHONPATH": f"{t}/tests:{t}/tests/hastub"}
        if suite == "dst_checks": env["HASTUB_TZ"] = "Europe/Stockholm"
        p = subprocess.run([sys.executable, f"tests/{suite}.py"], cwd=t, env=env, capture_output=True, text=True)
    (out/f"{a}.log").write_text(p.stdout + p.stderr)
    fails = [l for l in (p.stdout + p.stderr).splitlines() if re.search(r"FAIL", l)]
    return {"arm": a, "suite": suite, "rc": p.returncode, "fails": len(fails), "seen": {c: next((l.strip()[:170] for l in fails if re.search(r, l)), None) for c, r in want.items()}}
todo = [a for a in ARMS if a not in done and (not only or a in only)]
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(run, todo):
        open(res, "a").write(json.dumps(r) + "\n"); print("ARM", json.dumps(r), flush=True)
rows = [json.loads(l) for l in open(res)]
seen = {c: v for r in rows for c, v in r["seen"].items()}
print(f"RESULT planted={len(seen)} classes\nRESULT refused={sum(v is not None for v in seen.values())} classes\nRESULT blind={sorted(c for c, v in seen.items() if v is None)}")
