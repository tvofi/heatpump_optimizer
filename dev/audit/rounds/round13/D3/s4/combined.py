"""All surviving mutants written into one tree, and the whole closure run once over it.

metric: failing checks over the green baseline with every listed mutant applied together; 0 means every one of them survives that script
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/combined.py KEYS.txt OUTDIR [--jobs 4] [--scripts a,b] [--null]
expected: RESULT failing=0 scripts when nothing notices; --null applies nothing (the control)
     Mutants that share a source line go to further rounds (one mutant per line and tree). stress.py is left to the quiet window.
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, json, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]; import mutation_table as mt, trees as trees_
REF = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
HEAVY = "features entities features_plan env_drift features_model doc_claims boost_drift_replay features_actuation optimality finite_boundary cycle_lane class_ratchet features_dhw backtest features_surface config_flow_steps structure features_inputs edge setup_check guard_pins validate manual_plan block_duty assistant features_cycle deployment_shape debug_collect boost_duration wood_advisor solar_alignment open_meteo harness_headers card".split()
inv = {m["key"]: m for m in json.load(open(os.path.expanduser("~/s4work/inv.json")))}
keys = [k for k in open(sys.argv[1]).read().split("\n") if k]; out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
scripts = sys.argv[sys.argv.index("--scripts") + 1].split(",") if "--scripts" in sys.argv else HEAVY
rounds = collections.defaultdict(list); seen = collections.Counter()
for k in keys: at = (inv[k]["file"], inv[k]["line"]); rounds[seen[at]].append(k); seen[at] += 1
if "--null" in sys.argv: rounds = {0: []}
def run(tree, s, n):
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "HPO_PLANDATA": str(tree.parent / "plan.json"), "GOLDEN_REF": REF}
    cmds = [[sys.executable, "tests/plan_view.py"], ["node", "tests/card.mjs"], ["node", "tests/card_drift.mjs", REF]] if s == "card" else [[sys.executable, f"tests/{s}.py", *(["--all", REF] if s == "env_drift" else [])]]
    rc, text, t0 = 0, "", time.time()
    for c in cmds:
        r = subprocess.run(c, cwd=tree, env=env, capture_output=True, text=True, timeout=6000); rc = rc or r.returncode; text += r.stdout + r.stderr
    (out / f"{n}-{s}.out").write_text(text); fails = [l.strip()[:300] for l in text.splitlines() if l.lstrip().startswith("FAIL") or "DRIFT:" in l or l.startswith("Traceback")]
    print(f"round {n} {s} rc={rc} wall={time.time() - t0:.0f} {fails[:3] if rc else ''}", flush=True); return rc
work = Path(tempfile.mkdtemp(prefix="s4comb-")); bad = 0
for n, ks in rounds.items():
    tree = trees_.add(work / f"r{n}"); by = collections.defaultdict(list); [by[inv[k]["file"]].append(inv[k]) for k in ks]
    for f, ms in by.items():
        ls = (tree / f).read_text().splitlines(True)
        for m in ms: ls[m["line"] - 1] = m["new"] + "\n"
        (tree / f).write_text("".join(ls)); compile("".join(ls), f, "exec")
    print(f"round {n}: {len(ks)} mutants in {len(by)} files", flush=True)
    with ThreadPoolExecutor(jobs) as ex: bad += sum(rc != 0 for rc in ex.map(lambda s: run(tree, s, n), scripts))
    trees_.drop(tree)
print(f"RESULT failing={bad} scripts\nRESULT mutants={len(keys)} in {len(rounds)} trees\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.00")
