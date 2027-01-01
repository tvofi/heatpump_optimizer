#!/usr/bin/env python3
"""D14-s2 M2/M3: execute every recorded detector/barrier command of the
detector|barriered classes, one cell per command.
Metric: exit status and last lines of each command at the baseline.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/run_barriers.py OUTDIR [WORKERS] [CELL...]
Expected: one `RESULT <cell> rc=<n>` line per cell; finished cells in OUTDIR/results.jsonl are skipped.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
Exit statuses are contention-immune except stress/browser timings (provisional).
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, shlex, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
out = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3; only = set(sys.argv[3:])
os.makedirs(out, exist_ok=True)
py = shlex.quote(sys.executable)
rat = json.load(open("dev/audit/config/class_ratchet.json"))["classes"]
cells = {}
for c in sorted(rat):
    cells["ratchet:" + c] = f"{py} tests/class_ratchet.py {c}"
    cells["selftest:" + c] = f"{py} tests/class_ratchet.py --self-test {c}"
for t in ("entities features features_cycle features_model features_inputs features_surface finite_boundary "
          "optimality doc_claims ha_contract structure arch_score_head delivery_status dst_checks stress").split():
    cells["test:" + t] = ("HASTUB_TZ=Europe/Stockholm " if t == "dst_checks" else "") + f"{py} tests/{t}.py"
cells.update({
 "node:field_coverage": "node tools/policy/field_coverage.mjs",
 "node:field_census": "node tools/policy/field_coverage.mjs --only census",
 "node:agreement": "node tools/policy/agreement.mjs",
 "node:agreement_with_readers": f"{py} -I tools/policy/agreement_py.py --out {shlex.quote(out)}/agreement.json && node tools/policy/agreement.mjs --py-json {shlex.quote(out)}/agreement.json",
 "node:card_with_plan": f"export HPO_PLANDATA=$(mktemp -d)/plan.json && {py} tests/plan_view.py && node tests/card.mjs",
 "node:card_browser_with_plan": f"export HPO_PLANDATA=$(mktemp -d)/plan.json && {py} tests/plan_view.py && node tests/card_browser.mjs",
 "I1:scope_changed": f"{py} tests/mutation_table.py --scope changed --base HEAD~1",
 "tool:selftest_scope": f"{py} -I tools/ci/selftest_scope.py check",
 "tool:shell_hazard": f"{py} tools/audit/seat/shell_hazard.py --check",
 "tool:sav_census": f"PYTHONPATH=tests/hastub:tests:custom_components {py} dev/audit/harnesses/r10_rca_sav_estimate.py census",
 "tool:n_staleness_recorded": f"PYTHONPATH=tests/hastub:custom_components {py} tools/audit/classes/n_staleness.py",
 "tool:n_step_grid_card": f"{py} tools/audit/classes/n_step_grid.py",
 "tool:relay_lag_st": f"{py} -I dev/audit/rca/relay_handoff_lag.py --self-test",
 "st:check_scopes": f"{py} -I tools/audit/check_scopes.py --self-test",
 "st:merge_train": f"{py} tools/audit/seat/merge_train.py --self-test",
 "st:topic_grammar": f"{py} tools/audit/seat/topic_grammar.py --self-test",
 "st:roster_sync": f"{py} tools/audit/seat/roster_sync.py --self-test",
 "st:roster_edit": f"{py} tools/audit/seat/roster_edit.py --self-test",
 "st:budget_raise_gate": f"{py} tools/policy/budget_raise_gate.py --self-test",
 "st:pulse": f"{py} tools/audit/seat/pulse.py --self-test",
 "st:record_row": f"{py} tools/audit/seat/record_row.py --self-test",
 "st:moved_paths": f"{py} tools/audit/seat/moved_paths.py --self-test",
 "st:shell_hazard": f"{py} tools/audit/seat/shell_hazard.py --self-test",
 "st:selftest_scope": f"{py} tools/ci/selftest_scope.py --self-test",
 "st:selftest_absorb": f"{py} tools/audit/seat/selftest_absorb.py --self-test",
 "st:livehead": f"{py} dev/audit/harnesses/livehead_cancels.py --self-test",
 "st:flush_dispatch": f"{py} -I dev/audit/harnesses/r10_rca_flush_dispatch.py --self-test",
 "st:prepr": "bash tools/pr/prepr.sh --self-test",
 "st:body_push": "bash tools/audit/seat/body_push.sh --self-test",
})
if only: cells = {k: v for k, v in cells.items() if k in only}
res = os.path.join(out, "results.jsonl")
done = {json.loads(l)["cell"] for l in open(res)} if os.path.exists(res) else set()
lock = threading.Lock()
def run(kv):
    k, cmd = kv; log = os.path.join(out, k.replace(":", "_") + ".log"); t = time.time()
    with open(log, "w") as f:
        rc = subprocess.run(["bash", "-c", cmd], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode
    s = round(time.time() - t, 1)
    with lock:
        open(res, "a").write(json.dumps({"cell": k, "rc": rc, "s": s, "cmd": cmd}) + "\n")
        print(f"RESULT {k} rc={rc} wall={s}s(provisional) load1={os.getloadavg()[0]:.2f}", flush=True)
with ThreadPoolExecutor(workers) as ex: list(ex.map(run, [kv for kv in cells.items() if kv[0] not in done]))
