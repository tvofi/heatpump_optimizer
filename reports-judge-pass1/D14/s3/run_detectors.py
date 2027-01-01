"""D14-s3 M3: runs every ledger detector/barrier command, one cell each.
Metric: exit code and last output lines per class detector command at the baseline.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/run_detectors.py [jobs] [only,...]
Results: $TMPDIR-independent, detectors.results.jsonl beside this file; finished cells are skipped.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 cores. Exit codes are counts, not timings."""
import os, sys, json, time, subprocess, pathlib, threading
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent
R = H.parents[5]
OUT = H / "detectors.results.jsonl"
LOGS = H / "logs"; LOGS.mkdir(exist_ok=True)
PY = sys.executable
C = {}
for p in sorted((R / "tools/audit/classes").glob("*.py")):
    if p.stem not in ("pkg_types", "ratchet"):
        C["cls:" + p.stem] = [PY, str(p.relative_to(R))] + (["--no-card"] if p.stem == "n_step_grid" else [])
T = lambda f, *a: [PY, "tests/" + f, *a]
C.update({
 "replay": T("replay.py"), "class_ratchet": T("class_ratchet.py"),
 "finite_boundary": T("finite_boundary.py"), "ha_contract": T("ha_contract.py"),
 "dst_checks": T("dst_checks.py"), "doc_claims": T("doc_claims.py"),
 "structure": T("structure.py"), "arch_score_head": T("arch_score_head.py"),
 "features": T("features.py"), "features_inputs": T("features_inputs.py"),
 "features_cycle": T("features_cycle.py"), "features_surface": T("features_surface.py"),
 "optimality": T("optimality.py"), "entities": T("entities.py"),
 "card_mjs": ["sh", "-c", f"HPO_PLANDATA=$(mktemp -d)/p.json; export HPO_PLANDATA; {PY} tests/plan_view.py >/dev/null && node tests/card.mjs"],
 "card_browser": ["sh", "-c", f"HPO_PLANDATA=$(mktemp -d)/p.json; export HPO_PLANDATA; {PY} tests/plan_view.py >/dev/null && NODE_PATH=$(npm root -g) node tests/card_browser.mjs"],
 "field_coverage": ["node", "tools/policy/field_coverage.mjs"],
 "agreement": ["sh", "-c", f"J=$(mktemp); {PY} -I tools/policy/agreement_py.py --out $J; node tools/policy/agreement.mjs --py-json $J"],
 "shell_hazard": [PY, "tools/audit/seat/shell_hazard.py", "--check"],
 "merge_train_st": [PY, "tools/audit/seat/merge_train.py", "--self-test"],
 "roster_sync_st": [PY, "tools/audit/seat/roster_sync.py", "--self-test"],
 "roster_edit_st": [PY, "tools/audit/seat/roster_edit.py", "--self-test"],
 "topic_grammar_st": [PY, "tools/audit/seat/topic_grammar.py", "--self-test"],
 "selftest_scope_st": [PY, "-I", "tools/ci/selftest_scope.py", "--self-test"],
 "selftest_absorb_st": [PY, "-I", "tools/audit/seat/selftest_absorb.py", "--self-test"],
 "raise_gate_st": [PY, "-I", "tools/policy/budget_raise_gate.py", "--self-test"],
 "body_push_st": ["bash", "tools/audit/seat/body_push.sh", "--self-test"],
 "mutation": T("mutation_table.py", "--scope", "full", "--max", "4", "--seed", "13", "--jobs", "2", "--budget-minutes", "12"),
 "stress": T("stress.py"),
 "check_scopes_st": [PY, "-I", "tools/audit/check_scopes.py", "--self-test", "--repo", "."],
 "record_row_st": [PY, "tools/audit/seat/record_row.py", "--self-test"],
 "pulse_st": [PY, "tools/audit/seat/pulse.py", "--self-test"],
 "relay_lag_st": [PY, "-I", "dev/audit/rca/relay_handoff_lag.py", "--self-test"],
 "unmetered_census": ["env", "PYTHONPATH=tests/hastub:tests:custom_components", PY, "dev/audit/harnesses/r10_rca_sav_estimate.py", "census"],
 "staleness_pp": ["env", "PYTHONPATH=tests/hastub:custom_components", PY, "tools/audit/classes/n_staleness.py"],
 "class_ratchet_st": T("class_ratchet.py", "--self-test"),
})
ENV = {"dst_checks": {"HASTUB_TZ": "Europe/Stockholm"}}
lock = threading.Lock()

def run(n):
    e = dict(os.environ, PYTHONPATH="tests/hastub", **ENV.get(n, {}))
    for v in "OMP OPENBLAS MKL".split(): e[v + "_NUM_THREADS"] = "1"
    t = time.time(); log = LOGS / (n.replace(":", "_") + ".log")
    with open(log, "w") as f:
        rc = subprocess.call(C[n], cwd=R, env=e, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
    tail = log.read_text(errors="replace").strip().splitlines()[-3:]
    row = dict(cell=n, rc=rc, wall_s=round(time.time() - t, 1), tail=[x[:300] for x in tail])
    with lock:
        with open(OUT, "a") as f: f.write(json.dumps(row) + "\n")
        print(f"RESULT {n}_rc={rc} exit wall={row['wall_s']} load1={os.getloadavg()[0]:.2f}", flush=True)

if __name__ == "__main__":
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else list(C)
    done = {json.loads(l)["cell"] for l in OUT.read_text().splitlines()} if OUT.exists() else set()
    slow = ["replay", "entities", "features", "optimality", "class_ratchet_st", "check_scopes_st"]
    todo = [n for n in slow if n in only and n not in done] + [n for n in only if n not in done and n not in slow]
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(run, todo))
    print("ALL-CELLS-DONE", len(todo), flush=True)
