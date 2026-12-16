# Review packet #4154
head: fbb072e352af0fa013bda790479442d7f0c33a2f
base: 2757ee47d54e79e8b9331f173d71af73cc610562

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=151168343720 success
arch-score / arch-score id=151168091233 success
budget-raise-gate / budget-raise-gate id=151168091220 failure
cancel-superseded id=151171007974 queued
codeql / Analyze (actions) id=151168091176 success
codeql / Analyze (javascript-typescript) id=151168091147 success
codeql / Analyze (python) id=151168091178 success
governance / env-matrix id=151168091205 success
governance / instrument-self-tests id=151168091204 in_progress
governance / policy-docs id=151168091351 success
governance / record id=151168092834 skipped
governance / wave-script id=151168091154 success
hassfest / hassfest id=151168091068 success
kernel-points id=151168092705 skipped
prelude id=151171008186 queued
tests / arch-instrument id=151168458324 success
tests / briefs id=151168091171 success
tests / browser id=151168458376 in_progress
tests / closure-scope id=151168091141 success
tests / closures id=151168458370 in_progress
tests / coverage id=151168458354 in_progress
tests / fast (3.14, 1/4) id=151168458448 in_progress
tests / fast (3.14, 2/4) id=151168458372 success
tests / fast (3.14, 3/4) id=151168458365 in_progress
tests / fast (3.14, 4/4) id=151168458460 in_progress
tests / mutation id=151168091201 in_progress
tests / nightly-ha (floor) id=151168458339 success
tests / nightly-ha (stable) id=151168458328 success
tests / nightly-status id=151168091292 success
tests / replay id=151168458379 in_progress
tests / typing id=151168458358 in_progress
validate / validate-hacs id=151168091099 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4154's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 151168091204: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 5cca246d: dismissed:implemented in this head
NOTE body item 1af37daf: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item 296550d7: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item b9616ad9: R11-D12-tank-ambient-entity: R11-D12-tank-ambient-entity resolved on origin/handoff/audit-r11-roster
NOTE body item 536b58e1: dismissed:earlier rounds' evidence records stay as written
NOTE body item b6d89fc2: dismissed:brief wording; CI's closures job is the detector
NOTE body item b1ff0397: dismissed:brief wording; CI's closures job is the detector
NOTE body item ba512b3e: dismissed:brief wording; CI's closures job is the detector
NOTE body item a25bd220: dismissed:resolved by this merge
NOTE body item 4e9e8110: dismissed:brief wording; CI's closures job is the detector
NOTE body item 305527aa: dismissed:the fire prompt's pin is the later instruction
NOTE body item 44b8a2e1: dismissed:harness limit, not a repository defect
NOTE body item b2848267: dismissed:the code went straight to the handoff ref
CARRY-AUDIT: 13 finding item(s): 13 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/env_drift.py --all
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff origin/main
             `tests/closure.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         python3 tests/closure.py no-copies
             `tests/closure.py` is in the tree at this head
  ok         python3 tools/audit/seat/merge_train.py classify 2eabef2f35 --pr 4154
             `tools/audit/seat/merge_train.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md
             `tools/pr/prepr.sh` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs --pr-body BODY.md
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tools/audit/carry_audit.py check --body BODY.md
             `tools/audit/carry_audit.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         python3 tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         python3 tests/closure.py check
             `tests/closure.py` is in the tree at this head
  ok         python3 tools/audit/seat/merge_train.py classify 6f6b93e72d --pr 4154
             `tools/audit/seat/merge_train.py` is in the tree at this head
  ok         python3 tests/golden.py --only config_flow
             `tests/golden.py` is in the tree at this head
  unverified git diff c330432a 52eb3aa4ad -- tests/golden/config_flow.json
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         GATE_SCOPE=auto ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         GOLDEN_MODE=strict python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         GOLDEN_MODE=strict GOLDEN_REF=origin/main python3 tests/golden.py --only winter_single_no_dhw
             `tests/golden.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python python3 tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head

FIGURES: 30 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
deleted file mode 100644
index a2adff6e64..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._model_corrections GUARD_OFF 6028069f",
-  "killed_by": "tests/features.py",
-  "old": "        if inlet is None:",
-  "reason": "Recorded by hand for R9-EG-B1 (#1736) on the branch worktree, 2026-10-04, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS; green on CI). The drive is mutation_table's own pool, mutant application, driver invocation and kill rule, run with the red baseline kept: a kill is a failing-check count the unmutated baseline does not already have, here against 1913f0dd736cb66b800b5eabfa6973a917459d83: GUARD_OFF (`if False:`) took tests/features.py from rc=1 failed=2 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
new file mode 100644
index 0000000000..9fbd147202
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP caacc57e",
+  "killed_by": "tests/features_model.py",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return heat - q_house - ua_tank * (0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
similarity index 76%
rename from tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
rename to tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
index 2a79c7c170..29e7475981 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL c52b53d0",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL caacc57e",
   "killed_by": "tests/guard_pins.py",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
new file mode 100644
index 0000000000..b68bf08627
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.buffer_room_temp RETURN_DEL 75572884",
+  "killed_by": "tests/features_model.py",
+  "old": "        return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
deleted file mode 100644
index 2e41077496..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP c52b53d0",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
-  "reason": "Equivalent on every input production can reach, re-anchored at R11-D12-tank-ambient, which replaced the fixed 20 \u00b0C room with ThermalParameters.tank_room_temp. `net` is only evaluated at `hi`, `lo` and bisection midpoints between them, and `lo = max(20.0, cop_flow_reference_temp)`; cop_flow_reference_temp is a dataclass default of 35.0 that no option, service or loader sets (`git grep -n cop_flow_reference_temp custom_components` names only its declaration and two readers), and the options flow bounds tank_room_temperature to -10..35 \u00b0C (a NumberSelector, max 35). So `temp >= 35 >= tank_room_temp` at every call and `max(0.0, x)` is `x`. The clamp binds only on a tank below its room, which needs cop_flow_reference_temp below the room, a value no install can set. The F1.10 measurement this record carried before (#1808: 20736 inputs, 0 ceilings differing) was taken against the fixed 20 \u00b0C room and is superseded by the bound above.",
-  "verdict": "equivalent"
-}


## Review scope: delta (later round over the reviewed head cef803483c87fc496c55b28583b65e78b37eca28)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at cef803483c87fc496c55b28583b65e78b37eca28
Fix review: merge cef803483c87fc496c55b28583b65e78b37eca28

bus-nonce: 8be245faeabc2f4f4a687a3c3ae9e711
pending-ci: tests / closures, tests / coverage, tests / mutation

## Scope

Round: a later round over the reviewed head c9c2ead7ee7421dc4ba15ed8860350117b99c1b6 (merge verdict), scoped to the delta (fix-review.md step 12; packet `## Review scope: delta`). `review_carry.py` reads FRESH-REVIEW because 505c2227 is a hand-resolved merge of origin/main 5c7dbfa9 (v10.4.5 stamp). The delta is 505c2227 (resolution), 6f6b93e7 (structure re-record) and cef80348 (update_pr merge; its tree equals 6f6b93e7's, abb9f060). The branch's own diff, compared file by file on +/- lines between `git diff 2c6ade6f...c9c2ead7` and `git diff 5c7dbfa9...cef80348`, differs in exactly three files: tests/golden/claimed_drift.txt, tests/golden/config_flow.json, tests/structure_budgets.json (ev/branch_diff_compare.txt). The file set is unchanged (32 files) and no production (custom_components/) line of the branch's diff moved, so nothing widens. The previous verdict's one finding (a dismissed proof-line note) needs no resolution.

## Raise (restated for the orchestrator, mandate 6893738184)

- class_excess_loc: main 5c7dbfa9 recorded and measured 16804, head measured and recorded 16805 (+1). The +1 is ThermalParameters 947 -> 953 LOC (the branch's `buffer_room_temp` property, 39 -> 40 methods) net of HeatPumpOptimizerCoordinator 7522 -> 7517 (ev/structure_main_5c7dbfa9.txt vs ev/structure_head.txt).
- module_excess_loc: main 21524, head 21539 (+15), the same +15 the prior rounds reviewed.
- max_class_loc: main 7522, head 7517 (-5, a lowering).
- Every other row equals main's record; `python3 tests/structure.py` at the head prints `ok` on all three rows at equality, rc=0. The ledger driver's sum (16802) was below the merged-tree measurement; 6f6b93e7 re-recorded to the measurement, not past it.
- `python3 tools/audit/archscore/score.py --diff 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3` at the head: `Architecture score: dS +0.0012 IMPROVES` (coord_footprint 2488 -> 2486), matching the body's line (ev/archscore.txt).

## Evidence

- Conflict resolution 505c2227 (ev/remerge_505c2227.diff): the claim driver printed `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` (main's stamp deleted its config_flow line, the branch rewrote it); the resolution is main's file plus one line. `diff <(git show 5c7dbfa97d:tests/golden/claimed_drift.txt) tests/golden/claimed_drift.txt` at the head prints only the added config_flow line; `claims-for: 10.4.5` equals VERSION 10.4.5. structure_budgets.json and closures.json: `LEDGER-MERGE: resolved` by the driver.
- Golden: `PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` at the head: `ALL 1 GOLDEN SCENARIOS UNCHANGED`, exit=0 (ev/golden_config_flow.txt). Null control: with main 5c7dbfa9's config_flow.json in place, `DIFF config_flow`, `1 of 1 GOLDEN SCENARIOS CHANGED`, exit=1 (ev/golden_null_control.txt); restored.
- Option counts re-derived (ev/find_setting_options.txt), parsing both fixtures' find_setting `setting` select: plain 214 -> 215, seeded 241 -> 242; added only `building/buffer_room_temp_entity` in each, nothing removed, existing order kept. Equals the claim's restated figures.
- `python3 tests/env_drift.py --all` at the head: `CLAIMED config_flow: 5 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56 committed fixture(s)`, exit=0 (ev/env_drift_all.txt).
- vacuous_probe (round note R11-RCA-MUTATION-VACUOUS), base 5c7dbfa9, live body: `VACUOUS-PROBE: PASS -- 9 changed production file(s); rule A 0, B 0, C 0 (15 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- Targeted mutant (reviewer-built): thermal_model.py:814 `ThermalParameters.buffer_room_temp` reduced to `return self.tank_room_temp` (probe ignored): tests/features_model.py 9 of 197 FAILED, including the 144-row D12 matrix check; baseline 197 PASSED (ev/mutant_baseline.txt, ev/mutant_buffer_room_temp.txt); restored.
- VERSION, manifest version, RELEASE_NOTES.md: `git diff 5c7dbfa97d...cef80348` over those paths is empty (ev/version_check.txt).
- Merge with main: `git merge-tree --write-tree origin/main cef80348` exit=0 at origin/main 31acef60 (ev/merge_tree.txt).
- PR head read back by REST: cef803483c87fc496c55b28583b65e78b37eca28.
- CI: `merge_train.py classify cef80348 --pr 4154` polled from 10:53 to 11:26 UTC, every read `WAIT cef803483c87fc496c55b28583b65e78b37eca28 pending: gate red: none` (ev/classify.txt). Live check runs at 11:26 UTC (ev/check_runs.txt): tests / closures, tests / coverage, tests / mutation in progress; tests / fast (3.14) shards, tests / typing, tests / browser, tests / closure-scope, arch-score, governance / env-matrix, policy-docs, validate-hacs, hassfest and the rest success; budget-raise-gate red (the raise approval, which follows this verdict); tests / replay red, outside the `merge_train.py owed-reds` set (ev/owed_reds.txt), so neither answered nor a block. Heavy runs (gate, mutation table) cited from CI, not re-run.

## Findings

- Note: figure-stale: the body's `## Raise justification` says main's recorded max_class_loc is 7517 and "every other row equals main's"; main 5c7dbfa9 records and measures 7522, so the branch lowers it by 5. Body paperwork; the budget file itself equals the merged-tree measurement. Carry: dismissed: body figure only; the recorded budget is correct and lower than main's

## Delta diff: git diff cef803483c87fc496c55b28583b65e78b37eca28 fbb072e352af0fa013bda790479442d7f0c33a2f
diff --git a/.github/workflows/codeql.yml b/.github/workflows/codeql.yml
index 8ec0181363..95230f1316 100644
--- a/.github/workflows/codeql.yml
+++ b/.github/workflows/codeql.yml
@@ -236,7 +236,7 @@ jobs:
 
       - name: Upload the stand-in under this leg's category
         if: steps.standin.outputs.ok == 'true'
-        uses: github/codeql-action/upload-sarif@915412ff23e8b7659517e607487dbeae018f2934 # v4
+        uses: github/codeql-action/upload-sarif@819595899d1cfe1cc8699600736abce75d59edb3 # v4
         with:
           sarif_file: ${{ runner.temp }}/stand-in.sarif
           category: "/language:${{ matrix.language }}"
@@ -245,7 +245,7 @@ jobs:
       # is compiled, so no build step runs between init and analyze.
       - name: Initialize CodeQL
         if: steps.standin.outputs.ok != 'true'
-        uses: github/codeql-action/init@915412ff23e8b7659517e607487dbeae018f2934 # v4
+        uses: github/codeql-action/init@819595899d1cfe1cc8699600736abce75d59edb3 # v4
         with:
           languages: ${{ matrix.language }}
           queries: security-extended
@@ -259,7 +259,7 @@ jobs:
 
       - name: Perform CodeQL Analysis
         if: steps.standin.outputs.ok != 'true'
-        uses: github/codeql-action/analyze@915412ff23e8b7659517e607487dbeae018f2934 # v4
+        uses: github/codeql-action/analyze@819595899d1cfe1cc8699600736abce75d59edb3 # v4
         with:
           category: "/language:${{ matrix.language }}"
 
diff --git a/.github/workflows/governance.yml b/.github/workflows/governance.yml
index 973411f4d7..3d35fd4ba8 100644
--- a/.github/workflows/governance.yml
+++ b/.github/workflows/governance.yml
@@ -80,7 +80,7 @@ jobs:
           fetch-depth: 0
           fetch-tags: true
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
@@ -351,7 +351,7 @@ jobs:
           fetch-depth: 0
           fetch-tags: true
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
@@ -1845,7 +1845,7 @@ jobs:
           fetch-depth: 0
           fetch-tags: true
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         if: env.MACHINERY_IDLE != 'true'
         with:
           node-version: "22"
@@ -1958,7 +1958,7 @@ jobs:
         with:
           fetch-depth: 0
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
@@ -2006,7 +2006,10 @@ jobs:
             'tools/audit/seat/ci_priority.py' \
             'tools/audit/seat/ci_rerun.py' \
             'tools/audit/seat/head_ready.py' \
+            'tools/audit/seat/churn_guard.py' \
+            'tools/audit/seat/churn_guard_selftest.py' \
             'tools/audit/seat/merge_train.py' \
+            'tools/audit/seat/review_carry.py' \
             'tools/audit/seat/queue_pre_flight.py' \
             'tools/audit/seat/ref_privacy.py' \
             'tools/audit/seat/record_row.py' \
@@ -2155,7 +2158,7 @@ jobs:
           fetch-depth: 0
           fetch-tags: true
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
diff --git a/.github/workflows/pages.yml b/.github/workflows/pages.yml
index 90dd992ce1..e0a621b738 100644
--- a/.github/workflows/pages.yml
+++ b/.github/workflows/pages.yml
@@ -121,7 +121,7 @@ jobs:
           git -c advice.detachedHead=false checkout --quiet "$tag"
           echo "docs from $tag"
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
diff --git a/.github/workflows/pr-contract.yml b/.github/workflows/pr-contract.yml
index 6cf630b494..ac94efb3d5 100644
--- a/.github/workflows/pr-contract.yml
+++ b/.github/workflows/pr-contract.yml
@@ -74,7 +74,7 @@ jobs:
         with:
           fetch-depth: 0
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
diff --git a/.github/workflows/tests.yml b/.github/workflows/tests.yml
index c115f2a0c2..986992ff12 100644
--- a/.github/workflows/tests.yml
+++ b/.github/workflows/tests.yml
@@ -278,7 +278,7 @@ jobs:
           cache: pip
           cache-dependency-path: tests/requirements-*.txt
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         if: needs.closure-scope.outputs.fast_skip != 'skip'
         with:
           node-version: "22"
@@ -638,7 +638,7 @@ jobs:
           cache: pip
           cache-dependency-path: tests/requirements-*.txt
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         if: env.STAND_DOWN != 'true'
         with:
           node-version: "22"
@@ -721,7 +721,7 @@ jobs:
           fetch-depth: 0
           fetch-tags: true
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         with:
           node-version: "22"
 
@@ -1732,7 +1732,7 @@ jobs:
           python3 tests/coverage_ratchet.py \
             --coverage "$RUNNER_TEMP/coverage/coverage.json"
 
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         if: ${{ !cancelled() && steps.changed.outputs.governance == 'true' }}
         with:
           node-version: "22"
@@ -2195,7 +2195,7 @@ jobs:
       # node, the pinned dependencies, nor strace. On any diff the gate can
       # scope -- full or scoped -- every one of these steps runs exactly as it
       # did before the fast lane existed.
-      - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
         if: env.DOCS_ONLY_FAST != 'true' && env.MACHINERY_IDLE != 'true'
         with:
           node-version: "22"
diff --git a/custom_components/heatpump_optimizer/accuracy.py b/custom_components/heatpump_optimizer/accuracy.py
index 65d8392ba2..aac08848ac 100644
--- a/custom_components/heatpump_optimizer/accuracy.py
+++ b/custom_components/heatpump_optimizer/accuracy.py
@@ -826,6 +826,11 @@ COP_REFUSED_UNALIGNED = "unaligned_meters"
 #: A thermal power entity is configured and read no heat this interval
 #: (unavailable, or negative): the plan's inference does not stand in for it.
 COP_REFUSED_NO_HEAT = "no_heat_reading"
+#: A COP sensor is configured (#4002) and gave no usable reading for the
+#: interval, or the counter span: neither the heat nor the inference stands in.
+COP_REFUSED_NO_COP = "no_cop_reading"
+#: The user turned the COP learner off (``CONF_COP_LEARNING_ENABLED``, #4002).
+COP_REFUSED_LEARNING_OFF = "cop_learning_off"
 
 #: How far the metered draw may depart from the plan's ask, as a share of the
 #: ask, before the interval is judged on ``draw_range.follows_ask``'s evidence
@@ -862,18 +867,24 @@ COP_HEAT_METERED = "heat_metered"
 COP_ESTIMATED = "estimated_inputs"
 COP_NOT_MEASURABLE = "not_measurable"
 COP_NO_ELECTRIC = "no_electric_meter"
+#: A COP sensor answers (#4002): a meter's ratio, or one marked an estimate.
+COP_SENSOR = "sensor"
+COP_SENSOR_ESTIMATE = "sensor_estimate"
 
 
-def cop_observability(*, electric: bool, measured_heat: bool, estimated: bool) -> str:
+def cop_observability(*, electric: bool, measured_heat: bool, estimated: bool, sensor: bool = False) -> str:
     """This install's COP observability: one of the ``COP_*`` states above.
 
     ``electric``: an electrical figure the COP divides by (the power entity,
     or the electric counter a heat counter's span reads); ``measured_heat``:
     ``probe_install(...).measured_heat``, the heat counter or the thermal power
-    entity; ``estimated``: either side is a vendor's estimate.
+    entity. ``estimated``: the COP evidence is a vendor's estimate.
+    ``sensor``: a COP sensor answers for it alone.
     """
     if not electric:
         return COP_NO_ELECTRIC
+    if sensor:
+        return COP_SENSOR_ESTIMATE if estimated else COP_SENSOR
     if not measured_heat:
         return COP_NOT_MEASURABLE
     return COP_ESTIMATED if estimated else COP_HEAT_METERED
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index f3e0dda304..ce23551fc5 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -147,7 +147,12 @@ from .const import (
     CONF_SLAB_THERMAL_MASS,
     CONF_SLAB_HEAT_TRANSFER,
     CONF_HEAT_PUMP_COP_NOMINAL,
+    CONF_COP_ENTITY,
+    CONF_COP_LEARNING_ENABLED,
     CONF_COP_MAP,
+    CONF_COP_SEES_DHW,
+    CONF_COP_SOURCE,
+    DEFAULT_COP_LEARNING_ENABLED,
     CONF_COP_MAP_INCLUDES_DEFROST,
     DEFAULT_COP_MAP,
     DEFAULT_COP_MAP_INCLUDES_DEFROST,
@@ -508,7 +513,7 @@ from . import (
 from .wood_fuel import wood_furnace_on
 from .entry_config import placed
 from . import cop_law
-from .flow_meter import house_meter_page, house_meter_refusal, house_probe_suggestions, needs_probes
+from .flow_meter import cop_entity_needs_power, house_meter_page, house_meter_refusal, house_probe_suggestions, needs_probes
 from .thermal_model import (
     ThermalParameters,
     dhw_enabled_from_config,
@@ -1685,6 +1690,9 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities_metering", CONF_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
     _F("entities_metering", CONF_HEAT_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
     _F("entities_metering", CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW, selector.BooleanSelector(), group="meters"),
+    _F("entities_metering", CONF_COP_ENTITY, _STORED, _entity_of('sensor'), group="meters"),  # #4002: the COP evidence alone
+    _F("entities_metering", CONF_COP_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), when=lambda c: bool(c.get(CONF_COP_ENTITY)), group="meters"),
+    _F("entities_metering", CONF_COP_SEES_DHW, _Computed(lambda cur, hass: cur.get(CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW)), selector.BooleanSelector(), when=lambda c: bool(c.get(CONF_COP_ENTITY)), group="meters"),
     _F("entities_metering", CONF_HOUSE_POWER_ENTITY, _STORED, _entity_of('sensor', 'power'), group="meters"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_ENTITY, _STORED, _entity_of('number'), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_SENSOR, _STORED, _entity_of('sensor', 'frequency'), group="compressor"),
@@ -1839,6 +1847,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("thermal_model", CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, _SUGGESTED, _number(0, MAX_HEAT_PUMP_COP_PARTLOAD_DERATE, 0.01)),
     _F("thermal_model", CONF_COP_MAP, _Suggested(DEFAULT_COP_MAP), _multiline_text()),
     _F("thermal_model", CONF_COP_MAP_INCLUDES_DEFROST, _Suggested(DEFAULT_COP_MAP_INCLUDES_DEFROST), selector.BooleanSelector()),
+    _F("thermal_model", CONF_COP_LEARNING_ENABLED, _Suggested(DEFAULT_COP_LEARNING_ENABLED), selector.BooleanSelector()),
     # -- thermal_model_zones
     _F("thermal_model_zones", CONF_TWO_ZONE_MODE, _Suggested(TWO_ZONE_MODE_AUTO), _select(list(TWO_ZONE_MODES), 'two_zone_mode'), group="mode"),
     _F("thermal_model_zones", CONF_UPPER_FLOOR_THERMAL_MASS, _SUGGESTED, _number(*RANGE_ZONE_THERMAL_MASS, 0.5, 'kWh/°C'), group="zones"),
@@ -3497,7 +3506,7 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             if check is not None:
                 errors = await check(cleaned, current)
             errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current) or house_meter_refusal(
-                cleaned, current)
+                cleaned, current) or cop_entity_needs_power(cleaned, current)
             if not errors:
                 return await self._save_or_menu(
                     house_meter_page(finish(cleaned, merged) if finish is not None else cleaned, current)
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 0734cf1124..b5a674f484 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1367,6 +1367,14 @@ ESTIMATE_ID_MARK: Final = "estimat"
 #: never assumed: off, a hot-water interval records no measured COP.
 CONF_HEAT_METER_SEES_DHW: Final = "heat_meter_sees_dhw"
 DEFAULT_HEAT_METER_SEES_DHW: Final = False
+#: An instantaneous COP sensor (#4002), the COP evidence alone (``flow_meter.read_cop``), with a
+#: source and a hot-water flag of its own (``thermal_model.probe_install``). Off, the learner below
+#: takes no evidence and the plan prices the law in force at the configured ``cop_scale``.
+CONF_COP_ENTITY: Final = "heat_pump_cop_entity"
+CONF_COP_SOURCE: Final = "heat_pump_cop_source"
+CONF_COP_SEES_DHW: Final = "heat_pump_cop_sees_dhw"
+CONF_COP_LEARNING_ENABLED: Final = "cop_learning_enabled"
+DEFAULT_COP_LEARNING_ENABLED: Final = True
 CONF_FREQ_CONTROL_MODE: Final = "freq_control_mode"
 #: The two frequency-control stages. Anything unrecognised in config reads
 #: as observe. Here rather than in ``freq_control`` because ``entry_config``
@@ -1916,6 +1924,7 @@ INPUT_MAX_AGE_MINUTES.update(dict.fromkeys(  # the house circuit's three, on the
     (CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), 30.0))
 # A thermal meter is read with the electrical one it is divided by.
 INPUT_MAX_AGE_MINUTES[CONF_THERMAL_POWER_ENTITY] = 30.0
+INPUT_MAX_AGE_MINUTES[CONF_COP_ENTITY] = 30.0  # a COP reading is that ratio, at the same instant
 
 # Humidity drives the mold floor: a frozen sensor would hold a raised floor
 # forever, so it gets the reader's indoor-scale limit.
@@ -1945,6 +1954,7 @@ INPUT_ON_CHANGE_MAX_AGE_MINUTES: Final = {
     **dict.fromkeys((CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), math.inf),
     # Heat holds 0 kW while the pump idles, as electricity does.
     CONF_THERMAL_POWER_ENTITY: math.inf,
+    CONF_COP_ENTITY: math.inf,  # a helper's ratio holds while its two inputs do
     # The room probe's own humidity channel: the room's quiet-store bound.
     CONF_INDOOR_HUMIDITY_ENTITY: QUIET_STORE_MAX_AGE_MINUTES,
 }
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 289cf7e2ec..ae768cb31c 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -140,6 +140,7 @@ from .const import (
     SOLAR_SOURCE_OPEN_METEO,
     CONF_POWER_ENTITY,
     CONF_THERMAL_POWER_ENTITY,
+    CONF_COP_ENTITY,
     CONF_ENERGY_ENTITY,
     CONF_HEAT_ENERGY_ENTITY,
     CONF_HOUSE_POWER_ENTITY,
@@ -258,7 +259,9 @@ from .accuracy import (
     COP_REFUSED_DISTORTED,
     COP_REFUSED_FROST_BAND,
     COP_REFUSED_FROZEN,
+    COP_REFUSED_LEARNING_OFF,
     COP_REFUSED_MODELLED,
+    COP_REFUSED_NO_COP,
     COP_REFUSED_NO_HEAT,
     COP_REFUSED_NO_POWER,
     COP_REFUSED_OBSERVED,
@@ -344,7 +347,7 @@ from .freq_control import (
     resolve_reading,
 )
 from .flow_lift import FlowCurveBias, curve_supply_temp
-from .flow_meter import cop_evidence, observe_water, replay_freeze, space_reference_cop
+from .flow_meter import cop_evidence, cop_scale_step, learns_cop, observe_water, replay_freeze, space_reference_cop
 from .power_guard import GuardState, has_lever, project_window_mean
 from .snapshots import BIAS_TRIP_DAYS, SnapshotRing
 from .learner_progress import HELD_BY, Freeze, FreezeRecord, LearnerInputs, log_skip, learner_progress, snapshot_rates
@@ -1216,7 +1219,8 @@ async def _async_learn_heat_span(coord: Any, clean: dict[str, bool]) -> None:
 
     Which learners it reaches, and on what, is :func:`heat_energy.close_span`'s:
     the space share replays from the span's opening state, and the COP folds
-    on the two counters' deltas, judged on the span's duty.
+    on the two counters' deltas, judged on the span's duty. A COP sensor's
+    readings fold as the span's mean (``FlowCurveBias.observe_cop``, #4002).
     """
     ctx = _ctx_of(coord)
     meter = heat_energy.meter_of(coord)
@@ -1239,7 +1243,7 @@ async def _async_learn_heat_span(coord: Any, clean: dict[str, bool]) -> None:
         await coord._async_learn_house_heat_loss(close.interval, close.space_kw)
     if close.cop:
         # With no power entity there is no per-cycle draw, so the span judges the floor.
-        coord._measured_cop.refusal = close.refusal or (None if coord._measured_power is not None else MeasuredCop.judge_floor(close.asked_kw, close.elec_kw, ctx._thermal_params, coord._accuracy.draw)) or coord._fold_cop_evidence(close.asked_kw, close.elec_kw, close.heat_kw, coord._cop_reference_curve(close.reference))
+        coord._measured_cop.refusal = close.refusal or (None if coord._measured_power is not None else MeasuredCop.judge_floor(close.asked_kw, close.elec_kw, ctx._thermal_params, coord._accuracy.draw)) or coord._fold_cop_evidence(close.asked_kw, close.elec_kw, close.heat_kw, coord._cop_reference_curve(close.reference), observed_cop=coord._flow_bias.span_cop)
 
 
 def _watch_lift(coord: Any, dhw_curve: bool) -> tuple[float, bool | str] | None:
@@ -3368,7 +3372,7 @@ def machine_evidence(baseline: Mapping[Any, Any], frozen_refusals: int) -> dict[
     and the intervals a learner freeze refused since start.
     """
     bands = [
-        {"outdoor_c": 3 * band, "hot_water": curve is True, "samples": int(entry[1])}
+        {"outdoor_c": 3 * band, "hot_water": cop_law.hot_water_curve(curve), "samples": int(entry[1])}
         for (band, curve), entry in baseline.items()
         if np.isfinite(entry[1])
     ]
@@ -4643,12 +4647,13 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
     def _load_scalar_learners(self, stored: Mapping[str, Any]) -> None:
         """The four scalar learners and their sample counts: the store loader's and the snapshot restore's one parser
-        (a COP scale learned on another law than the one in force is not loaded: ``cop_law.scale_key``)."""
+        (a COP scale learned on another law than the one in force is not loaded: ``cop_law.scale_key``, nor one turned off)."""
         n = [_stored_learner(stored, key, samples, apply) for key, samples, apply in (
             ("buffer_cooling_rate", "buffer_cooling_samples", self._apply_buffer_cooling_rate),
             ("house_heat_loss_scale", "house_heat_loss_samples", self._apply_house_heat_loss_scale),
             ("lower_floor_loss_ratio", "lower_floor_loss_samples", self._apply_lower_floor_loss_ratio),
-            (cop_law.scale_key(stored, getattr(self, "_ctx", self)._thermal_params.cop_map, _COP_STORE_KEY),
+            (learns_cop(getattr(self, "_ctx", self)._config)
+             and cop_law.scale_key(stored, getattr(self, "_ctx", self)._thermal_params.cop_map, _COP_STORE_KEY) or None,
              "cop_samples", self._apply_cop_scale))]
         cur = (self._buffer_cooling_samples, self._house_heat_loss_samples, self._lower_floor_loss_samples, self._cop_samples)
         (self._buffer_cooling_samples, self._house_heat_loss_samples, self._lower_floor_loss_samples,
@@ -5278,13 +5283,14 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         #1067: without a measured heat the space reference is the COP the
         plan priced: the commanded inference already carries a harder lift in
         the draw, and lifting the reference too counts it twice. A measured
-        heat is judged at the supply it ran at (``flow_meter.space_reference_cop``).
+        heat, or a COP sensor's reading, is judged at the supply it ran at (``flow_meter.space_reference_cop``).
         """
         ctx = getattr(self, "_ctx", self)
         outdoor = ctx._current_state.outdoor_temperature
         bias = self._flow_bias
         heat_kw, a = span or (bias.heat_output_kw, heat_energy.meter_of(self).attribution(self._commanded_split()))
-        space_ref = (space_reference_cop(self._thermal_model, outdoor, heat_kw, bias.last_supply_c), False, None)
+        space_ref = (space_reference_cop(self._thermal_model, outdoor, heat_kw is not None or bias.cop_reading is not None,
+                                         bias.last_supply_c), False, None)
         if not self._pump_signals.mode_observed:
             return space_ref
         duty = heat_energy.cop_duty(a, self._COP_CURVE_SHARE)
@@ -5295,8 +5301,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             return self._thermal_model.compute_cop_dhw(outdoor, tank), True, tank
         return None, False, None
     def _learn_measured_cop(self, draw: draw_range.DrawRange | None = None) -> None:
-        """Fold this interval into the COP learner (``draw``: the running-draw evidence)."""
-        self._measured_cop.refusal = self._fold_measured_cop(draw)
+        """Fold this interval into the COP learner (``draw``: the running-draw evidence), unless it is turned
+        off: then no cycle leaves a counter span clean for it either, so no span folds (#4002)."""
+        self._measured_cop.refusal = (self._fold_measured_cop(draw) if learns_cop(getattr(self, "_ctx", self)._config)
+                                      else COP_REFUSED_LEARNING_OFF)
     def _fold_measured_cop(self, draw: draw_range.DrawRange | None) -> str | None:
         """Compare measured electrical input with modelled thermal output.
 
@@ -5314,13 +5322,14 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # counters' deltas, so a counter is exempt here; its floor is judged there.
         if self._measured_power is None and not heat_energy.meter_of(self).counter:
             return COP_REFUSED_NO_POWER
-        heat_kw = self._flow_bias.heat_output_kw  # read first: an open window moves no measured heat
-        if self._learning_frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, sample=learning_freeze.space_heat(heat_kw is not None or heat_energy.meter_of(self).counter), evidence=_space_evidence(self, self._commanded_split())):
+        bias = self._flow_bias  # read first: an open window moves no measured heat
+        heat_kw, cop, observed = bias.heat_output_kw, bias.cop_reading, bias.observed
+        if self._learning_frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_COP_ENTITY, sample=learning_freeze.space_heat(observed or heat_energy.meter_of(self).counter), evidence=_space_evidence(self, self._commanded_split())):
             self._measured_cop.frozen_refusals += 1  # machine_evidence's tally
             return COP_REFUSED_FROZEN
 
         commanded = self._commanded_power()
-        params, measured_heat, priced = ctx._thermal_params, probe_install(ctx._config).measured_heat, self._cop_scale
+        params, measured_heat, priced = ctx._thermal_params, probe_install(ctx._config).reads_cop, self._cop_scale
         # Past the freeze gate (a frozen cycle moves no scale), two things happen. First the held intervals
         # ``MeasuredCop.release`` lets out. Then the scale its heat-ask probe owes this cycle (``owed_scale``;
         # owner ruling D4). An experiment's cycle reads as no interval: its row is never admitted.
@@ -5355,15 +5364,18 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # deadlocks past it), a draw off the ask on draw_range's evidence; heat skips both.
         row = CopInterval(commanded, cast(float, self._measured_power), self._cop_reference_curve(), priced, dt_util.now())
         ewma = self._measured_cop.walk_ratio(row.ratio)
-        if heat_kw is None and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):
+        if not observed and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):
             return refusal
-        return self._fold_cop_evidence(commanded, row.drawn_kw, heat_kw, row.reference)
+        return self._fold_cop_evidence(commanded, row.drawn_kw, heat_kw, row.reference, observed_cop=cop)
 
     def _fold_cop_evidence(
         self, commanded: float, electrical_kw: float, heat_kw: float | None,
         reference: tuple[float | None, bool, float | None], read_scale: float | None = None,
+        *, observed_cop: float | None = None,
     ) -> str | None:
-        """The COP fold's tail on one interval's evidence: a cycle's, a counter span's, or a held one's read at ``read_scale``."""
+        """The COP fold's tail on one interval's evidence: a cycle's, a counter span's, or a held one's read at ``read_scale``;
+        ``observed_cop``, a COP sensor's figure for it, which answers alone where one is configured (#4002)."""
+        install = probe_install(_ctx_of(self)._config)
         modelled_cop, cop_curve_dhw, cop_dhw_temp = reference
         if modelled_cop is None:
             # A genuinely blended interval: one ratio cannot be attributed to
@@ -5372,30 +5384,20 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             return COP_REFUSED_BLENDED
         if modelled_cop <= 0.1:
             return COP_REFUSED_MODELLED
-        if (measured := probe_install(_ctx_of(self)._config).cop_sample(heat_kw, bool(cop_curve_dhw))) is None:
-            return COP_REFUSED_NO_HEAT
+        if (measured := install.cop_sample(observed_cop if install.cop_sensor else heat_kw, bool(cop_curve_dhw))) is None:
+            return COP_REFUSED_NO_COP if install.cop_sensor else COP_REFUSED_NO_HEAT
 
         # ``cop_scale`` multiplies the *nameplate* curve and ``modelled_cop``
         # already carries it, so the target is the current scale times the
         # observed correction; the correction alone makes 1.0 the only fixed
         # point. ``cop_evidence`` owns both inferences.
         observed_cop, target_scale = cop_evidence(
-            modelled_cop, commanded, electrical_kw, heat_kw, self._cop_scale if read_scale is None else read_scale
+            modelled_cop, commanded, electrical_kw, heat_kw, self._cop_scale if read_scale is None else read_scale, observed_cop
         )
         if not np.isfinite(observed_cop) or observed_cop <= 0.1:
             return COP_REFUSED_OBSERVED
 
-        alpha = COP_LEARNING_ALPHA
-        new_scale = (1.0 - alpha) * self._cop_scale + alpha * target_scale
-        max_step = self._cop_scale * COP_LEARNING_MAX_STEP
-        new_scale = float(
-            np.clip(
-                new_scale,
-                self._cop_scale - max_step,
-                self._cop_scale + max_step,
-            )
-        )
-        self._apply_cop_scale(new_scale)
+        self._apply_cop_scale(cop_scale_step(self._cop_scale, target_scale, COP_LEARNING_ALPHA, COP_LEARNING_MAX_STEP))
         self._cop_samples += 1
         _LOGGER.debug(
             "Learned COP: commanded %.2f kW drew %.2f kW, implying COP %.2f "
@@ -5408,7 +5410,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # low duty, feeds the health watch; an inference or estimate trains the scale alone.
         if measured:
             self._measured_cop.record(observed_cop, cop_curve_dhw, cop_dhw_temp, dt_util.now())
-            self._observe_cop_health(float(observed_cop), cop_curve_dhw)
+            self._observe_cop_health(float(observed_cop), cop_curve_dhw, install.cop_sensor)
         # #17 (gated): and the capacity envelope, for the same reason.
         self._fold_capacity_envelope(float(observed_cop), heat_kw)
         return None
@@ -6636,7 +6638,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # The pump's own water (#1067; ``flow_meter.observe_water``), after the
         # mode read its run state reads. Written every cycle INCLUDING the
         # unreadable case: ``observe_temps`` clears what it is not given.
-        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
+        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals,
+                      heat_energy.meter_of(self), self._measured_power, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
         self._check_pump_mode_expired()
         # The arbiter's own gate, wired here: the coordinator owns both
         # sides of the seam, so setpoint_check needs no import-time hook
@@ -7775,7 +7778,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             "pump_max_power": getattr(self._optimization_result, "solve_band", None) or None,
             "cop_observability": cop_observability(
                 electric=install.cop_electric(), measured_heat=install.measured_heat,
-                estimated=install.heat_estimated or install.power_estimated,
+                estimated=install.cop_estimated, sensor=install.cop_sensor,
             ),
             "defrost_derate": self._defrost.factor(
                 ctx._current_state.outdoor_temperature, self._current_humidity()
@@ -9169,7 +9172,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._internal_gains_profile, ctx._thermal_params, previous_time, residual, dt_h
         )
     def _observe_cop_health(
-        self, observed_cop: float, dhw_curve: bool = False
+        self, observed_cop: float, dhw_curve: bool = False, sensor: bool = False
     ) -> None:
         """#12: the weeks-scale compressor-health watch.
 
@@ -9194,7 +9197,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         lift, curve = judged
         observed_cop = observed_cop / lift
         outdoor = float(getattr(self, "_ctx", self)._current_state.outdoor_temperature)
-        bucket = (int(np.floor(outdoor / 3.0)), curve)
+        # A COP sensor's samples keep baselines of their own (#4002): never a heat meter's.
+        bucket = (int(np.floor(outdoor / 3.0)), cop_law.sensor_curve(curve, sensor))
         entry = self._cop_baseline.get(bucket)
         if entry is None:
             self._cop_baseline[bucket] = [float(observed_cop), 1]
diff --git a/custom_components/heatpump_optimizer/cop_law.py b/custom_components/heatpump_optimizer/cop_law.py
index 8b4c223807..18cf1dd3d0 100644
--- a/custom_components/heatpump_optimizer/cop_law.py
+++ b/custom_components/heatpump_optimizer/cop_law.py
@@ -285,8 +285,23 @@ def scale_key(stored: Any, cop_map: CopMap | None, key: str) -> str | None:
 #: suffix. "4" is a pre-v5.3.0 space-curve bucket and is kept as one; "4:dhw"
 #: is the hot-water curve's own baseline. "4:lift" is the space baseline
 #: normalised by the nameplate lift (#1067) and "4:maplift" by a map's own
-#: ratio (#4002), so no baseline mixes two normalisations.
-_BASELINE_CURVES: dict[str, bool | str] = {"": False, "dhw": True, "lift": "lift", "maplift": "maplift"}
+#: ratio (#4002), so no baseline mixes two normalisations. A COP sensor's
+#: samples keep their own of each (:func:`sensor_curve`), so none mixes a
+#: heat meter's ratio with the sensor's either.
+_BASELINE_CURVES: dict[str, bool | str] = {
+    "": False, "dhw": True, "lift": "lift", "maplift": "maplift",
+    "sensor": "sensor", "sensor:dhw": "sensor:dhw", "sensor:lift": "sensor:lift", "sensor:maplift": "sensor:maplift"}
+
+
+def sensor_curve(curve: bool | str, sensor: bool) -> bool | str:
+    """The baseline curve a sample on ``curve`` is kept under: ``curve`` itself, or a COP ``sensor``'s own."""
+    tag = "dhw" if curve is True else curve or ""
+    return curve if not sensor else f"sensor:{tag}" if tag else "sensor"
+
+
+def hot_water_curve(curve: bool | str) -> bool:
+    """Whether a baseline curve is a hot-water one, a heat meter's or a COP sensor's."""
+    return curve is True or curve == "sensor:dhw"
 
 
 def lift_curve(cop_map: CopMap | None) -> str:
diff --git a/custom_components/heatpump_optimizer/dhw_planner.py b/custom_components/heatpump_optimizer/dhw_planner.py
index 26b3e81ca7..ee10751e18 100644
--- a/custom_components/heatpump_optimizer/dhw_planner.py
+++ b/custom_components/heatpump_optimizer/dhw_planner.py
@@ -145,6 +145,28 @@ def _within_ceiling(requirement: Any, max_temp: Any) -> tuple[np.ndarray, np.nda
     return np.minimum(np.asarray(requirement, dtype=float), ceiling), ceiling
 
 
+def shortfall_price(prices: np.ndarray) -> float:
+    """One kelvin of hot water short for one step, in ``prices``' currency: the cost LP's slack price."""
+    return 1000.0 * (float(np.max(np.abs(prices))) + 1.0)
+
+
+def hot_water_gaps(requirement: Any, temps: Any) -> np.ndarray:
+    """How far the tank sits under each step's requirement, K: ``temps`` one longer leads with the
+    initial tank temperature, which is not a planned one and is dropped."""
+    req, planned = np.asarray(requirement, dtype=float), np.asarray(temps, dtype=float)
+    planned = planned[1:] if planned.size > req.size else planned
+    steps = min(planned.size, req.size)
+    return req[:steps] - planned[:steps]
+
+
+def hot_water_breach_cost(requirement: Any, temps: Any, prices: np.ndarray) -> float:
+    """A walk's hot-water shortfall at ``shortfall_price``: each step short by more than
+    ``SHORTFALL_K`` pays its gap, K, as the cost LP's slack does; zero where every step holds."""
+    gaps = hot_water_gaps(requirement, temps)
+    short = gaps[gaps > SHORTFALL_K]
+    return shortfall_price(prices) * float(np.sum(short)) if short.size else 0.0
+
+
 def _forced_off_with(
     forced_off: np.ndarray | None, off_steps: Any, n_steps: int
 ) -> np.ndarray:
@@ -1445,12 +1467,9 @@ class DhwPlanner:
         for _ in range(2):
             energy_max = np.maximum(cop * heat_per_cop_kw(params, p_dhw_max) * dt, 1e-9)
             # Shortfall slack keeps the program feasible when the requirement
-            # simply cannot be met (cold start, undersized pump); it is priced
-            # far above any real electricity cost so it is only ever used as a
-            # last resort.
-            shortfall_price = 1000.0 * (float(np.max(np.abs(prices))) + 1.0)
+            # simply cannot be met (cold start, undersized pump).
             objective = np.concatenate(
-                [prices / cop, np.full(n_steps, shortfall_price)]
+                [prices / cop, np.full(n_steps, shortfall_price(prices))]
                 + ([premium * dt] if premium is not None else [])
             )
 
diff --git a/custom_components/heatpump_optimizer/flow_lift.py b/custom_components/heatpump_optimizer/flow_lift.py
index 98cc4c8c9d..57090e9f9a 100644
--- a/custom_components/heatpump_optimizer/flow_lift.py
+++ b/custom_components/heatpump_optimizer/flow_lift.py
@@ -31,7 +31,7 @@ Kept free of Home Assistant imports so it can be unit-tested directly, like
 """
 from __future__ import annotations
 
-from dataclasses import dataclass
+from dataclasses import dataclass, field
 from typing import Any
 
 import numpy as np
@@ -148,6 +148,14 @@ class FlowCurveBias:
     #: This cycle's thermal output in kW read off the flow meter, or
     #: ``None`` (#2016). Set by ``observe_temps``; not persisted.
     heat_output_kw: float | None = None
+    #: This cycle's COP sensor reading (#4002), or ``None``. Not persisted.
+    cop_reading: float | None = None
+    #: The counter span that closed this cycle: its sensor readings'
+    #: electric-weighted mean, or ``None`` (:meth:`observe_cop`). Not persisted.
+    span_cop: float | None = None
+    #: The open span's sensor COP x electricity and electricity, kWh. Not
+    #: persisted: a restart drops a partial span.
+    _span: tuple[float, float] = field(default=(0.0, 0.0), repr=False)
     #: This cycle's house-circuit heat in kW (``flow_meter.read_house_heat_kw``),
     #: or ``None``; the interval replay's emitter node. Not persisted.
     house_heat_kw: float | None = None
@@ -175,6 +183,26 @@ class FlowCurveBias:
         self.heat_output_kw = heat_output_kw
         self.house_heat_kw = house_heat_kw
 
+    @property
+    def observed(self) -> bool:
+        """This cycle read an observed figure: a heat output or a COP reading."""
+        return self.heat_output_kw is not None or self.cop_reading is not None
+
+    def observe_cop(self, cop: float | None, elec_kwh: float | None, turned: bool = False) -> None:
+        """Record this cycle's COP reading and weigh it into the open span by the
+        cycle's electricity (``None`` off a counter span, or unknown).
+
+        ``turned``: the span turned at this cycle's read, so this reading was
+        its last. Its figure, the sensor's heat over the span's electricity,
+        is :attr:`span_cop` for this cycle, and the next span starts empty,
+        whatever its learners make of it (closed, refused or frozen).
+        """
+        self.cop_reading, (weighted, elec) = cop, self._span
+        if cop is not None and elec_kwh is not None and elec_kwh > 0.0:
+            weighted, elec = weighted + cop * elec_kwh, elec + elec_kwh
+        self.span_cop = (weighted / elec if elec > 0.0 else None) if turned else None
+        self._span = (0.0, 0.0) if turned else (weighted, elec)
+
     def observe(self, measured_supply: float, curve_supply: float) -> None:
         """Fold one (measured, curve) pair into the bias."""
         if not np.isfinite(measured_supply) or not np.isfinite(curve_supply):
diff --git a/custom_components/heatpump_optimizer/flow_meter.py b/custom_components/heatpump_optimizer/flow_meter.py
index d1c75d3f59..daad68b1f3 100644
--- a/custom_components/heatpump_optimizer/flow_meter.py
+++ b/custom_components/heatpump_optimizer/flow_meter.py
@@ -12,6 +12,10 @@ inference (``probe_install``'s ``flow_heat``), whatever electrical signal the
 install has. The meter sits in the heat-pump loop, on the probes' water. An
 install with none of the keys reads exactly what it read before.
 
+A COP sensor (#4002, Markus8510) is the COP evidence alone where configured
+(:func:`read_cop`): it moves the COP scale and the health watch, and the heat
+above keeps every other use.
+
 Kept free of Home Assistant imports so it can be unit-tested directly, like
 ``flow_lift``.
 """
@@ -20,6 +24,8 @@ from __future__ import annotations
 import logging
 from typing import Any
 
+import numpy as np
+
 from . import const, mixing_valve
 from .flow_lift import read_water_temps
 from .heat_energy import SPACE, observed_duty
@@ -38,6 +44,10 @@ RUN_METERED = "metered"
 RUN_STOPPED = "stopped"
 RUN_UNSEEN = "unseen"
 
+#: The COP readings :func:`read_cop` takes as evidence, inclusive. An idle
+#: pump's 0 and a start-up spike are outside it: no measurement of a run.
+COP_READING_RANGE = (0.5, 10.0)
+
 
 def metered_run(running: bool | None, duty: str | None, sees_dhw: bool) -> str | None:
     """What the flow meter's water carries of the compressor's heat this cycle.
@@ -77,6 +87,36 @@ def needs_probes(page: Any, current: Any) -> dict[str, str]:
     return {}
 
 
+def cop_entity_needs_power(page: Any, current: Any) -> dict[str, str]:
+    """The options flow's refusal of a COP sensor with no electrical figure to weigh it by.
+
+    Neither a power entity nor a heat counter leaves the COP learner no
+    running interval to fold the reading on. Judged, like :func:`needs_probes`,
+    only on a save that changes one of the three keys.
+    """
+    saved = {**current, **page}
+    keys = (const.CONF_COP_ENTITY, const.CONF_POWER_ENTITY, const.CONF_HEAT_ENERGY_ENTITY)
+    changed = any(k in page and page[k] != current.get(k) for k in keys)
+    if changed and saved.get(keys[0]) and not any(map(saved.get, keys[1:])):
+        return {"base": "cop_entity_needs_power"}
+    return {}
+
+
+def learns_cop(config: Any) -> bool:
+    """Whether the COP learner takes evidence at all (``CONF_COP_LEARNING_ENABLED``, #4002)."""
+    return bool((config or {}).get(const.CONF_COP_LEARNING_ENABLED, const.DEFAULT_COP_LEARNING_ENABLED))
+
+
+def read_cop(reader: Any, config: Any) -> float | None:
+    """This cycle's COP sensor reading, or ``None``: unset, unreadable or
+    outside :data:`COP_READING_RANGE`. An unset slot is not read."""
+    if not (config or {}).get(const.CONF_COP_ENTITY):
+        return None
+    got = reader.read(const.CONF_COP_ENTITY)
+    low, high = COP_READING_RANGE
+    return got.value if got.ok and low <= got.value <= high else None
+
+
 def thermal_output_kw(
     flow_kg_s: float | None,
     supply_c: float | None,
@@ -257,28 +297,38 @@ def cop_evidence(
     electrical_kw: float,
     heat_kw: float | None,
     cop_scale: float,
+    observed_cop: float | None = None,
 ) -> tuple[float, float]:
     """``(observed COP, cop_scale target)`` for one interval.
 
-    With ``heat_kw`` measured the COP is observed outright, heat over
-    electricity, and the target is the current scale times its ratio to
-    ``modelled_cop``. Without it the delivered heat is assumed to be what the
+    A COP sensor's ``observed_cop`` is the observed COP. Otherwise, with
+    ``heat_kw`` measured the COP is observed outright, heat over
+    electricity. Either way the target is the current scale times its ratio to
+    ``modelled_cop``. Without both the delivered heat is assumed to be what the
     plan intended, ``commanded_kw`` at ``modelled_cop``, which is the
     v4.0.5 inference and its float order, kept bit for bit.
     """
-    if heat_kw is None:
-        observed = modelled_cop * commanded_kw / electrical_kw
-        return observed, cop_scale * commanded_kw / electrical_kw
-    observed = heat_kw / electrical_kw
-    return observed, cop_scale * observed / modelled_cop
+    if observed_cop is None:
+        if heat_kw is None:
+            observed = modelled_cop * commanded_kw / electrical_kw
+            return observed, cop_scale * commanded_kw / electrical_kw
+        observed_cop = heat_kw / electrical_kw
+    return observed_cop, cop_scale * observed_cop / modelled_cop
+
+
+def cop_scale_step(cop_scale: float, target_scale: float, alpha: float, max_step: float) -> float:
+    """One EWMA step of ``cop_scale`` toward ``cop_evidence``'s target at ``alpha``, clipped to ``max_step`` of the scale."""
+    step = cop_scale * max_step
+    return float(np.clip((1.0 - alpha) * cop_scale + alpha * target_scale, cop_scale - step, cop_scale + step))
 
 
 def space_reference_cop(
-    model: Any, outdoor_c: float, heat_kw: float | None, supply_c: float | None
+    model: Any, outdoor_c: float, observed: bool, supply_c: float | None
 ) -> float:
     """The space COP an interval's evidence is judged against.
 
-    A measured COP (``heat_kw``) carries the lift of the supply the machine
+    ``observed`` is a measured heat or a COP sensor's reading. A measured
+    COP carries the lift of the supply the machine
     ran at, so it is judged at that supply: the one COP law at a known water
     temperature, which :meth:`~.thermal_model.ThermalModel.compute_cop_dhw`
     is. The scale then learns what is left once lift is accounted for, and no
@@ -287,21 +337,24 @@ def space_reference_cop(
     before: the commanded inference already carries the lift in the draw
     (``_cop_reference_curve``'s #1067 note).
     """
-    if heat_kw is None or supply_c is None:
+    if not observed or supply_c is None:
         return float(model.compute_cop(outdoor_c))
     return float(model.compute_cop_dhw(outdoor_c, supply_c))
 
 
 def observe_water(
     bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None,
-    cooling: bool = False,
+    meter: Any = None, power_kw: float | None = None, cooling: bool = False,
 ) -> None:
-    """Fold this cycle's supply temperature, heat output and house-circuit heat
-    into the flow-bias holder.
+    """Fold this cycle's supply temperature, heat output, house-circuit heat and COP reading into the flow-bias holder.
 
     ``running`` is the compressor's settled class and ``signals`` this cycle's
-    ``pump_signals`` read, whose duty :func:`metered_run` reads; ``cooling``
-    the pump's cooling mode, which :func:`read_house_heat_kw` refuses.
+    ``pump_signals`` read, whose duty :func:`metered_run` reads; ``cooling`` the
+    pump's cooling mode, which :func:`read_house_heat_kw` refuses. On a heat
+    counter's ``meter`` the COP reading is weighed into the open span by the
+    cycle's electricity (``HeatEnergyMeter.cycle_elec_kwh`` of ``power_kw``,
+    the power entity's reading); never the commanded kW, the inference a
+    COP sensor replaces.
     """
     temps = read_water_temps(reader)
     duty = None if signals is None else observed_duty(signals.mode.key, signals.mode_live)
@@ -310,3 +363,6 @@ def observe_water(
         temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run),
         house_heat_kw=read_house_heat_kw(reader, config, cooling),
     )
+    counter = meter is not None and meter.counter
+    bias.observe_cop(read_cop(reader, config), meter.cycle_elec_kwh(power_kw) if counter else None,
+                     counter and meter.span_turned)
diff --git a/custom_components/heatpump_optimizer/heat_energy.py b/custom_components/heatpump_optimizer/heat_energy.py
index 18b17f424a..586b3da4d9 100644
--- a/custom_components/heatpump_optimizer/heat_energy.py
+++ b/custom_components/heatpump_optimizer/heat_energy.py
@@ -90,9 +90,12 @@ class CounterDelta:
     last: float | None = None
     last_at: datetime | None = None
     quantum: float | None = None
+    #: This cycle's step from the read before it, kWh; ``None`` unread, first or backwards.
+    step: float | None = None
 
     def observe(self, kwh: float | None, at: datetime) -> None:
         """Fold one read; ``None`` (unread this cycle) leaves the counter as it was."""
+        self.step = None if kwh is None or self.last is None or kwh < self.last else kwh - self.last
         if kwh is None:
             return
         if self.last is not None and kwh > self.last:
@@ -514,6 +517,19 @@ class HeatEnergyMeter:
         return HeatStep(kwh * self.booked_dhw_share(plan_split), kwh * dhw_share(a) if a.observed else kwh,
                         hours, self.heat.quantum)
 
+    @property
+    def span_turned(self) -> bool:
+        """A span (re)opened at this cycle's read: the one before it, if any, closed or was refused."""
+        return self._opened
+
+    def cycle_elec_kwh(self, power_kw: float | None) -> float | None:
+        """This cycle's electricity, kWh: the power reading over the cycle's
+        window, else the electric counter's step; ``None`` with neither."""
+        prev, now = self.cycle
+        if power_kw is not None and prev is not None and now is not None:
+            return power_kw * _hours(now, prev)
+        return self.elec.step
+
     def unplanned_charge(self, plan_split: tuple[float, float]) -> bool:
         """This cycle's interval, on ``plan_split``, was a charge the plan never asked for."""
         prev, now = self.tank_c
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 84dab89951..0028aa5bd8 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -64,7 +64,7 @@ from .const import (
 )
 from .batchmath import row_sums
 from .dhw_charges import ChargeRuns
-from .dhw_planner import DhwPlanner
+from .dhw_planner import DhwPlanner, hot_water_breach_cost, hot_water_gaps
 from .drift import utc_step_starts
 from .entry_config import EntryConfig
 from .manual_plan import _pin_is_free
@@ -214,8 +214,8 @@ def _charge_runs(opt: HeatPumpOptimizer, running: bool) -> ChargeRuns | None:
 #: (:func:`_descent_pair`): without the start term, and without the
 #: duty-switch term as well.
 _RELAXED, _UNPRICED = "relaxed", "unpriced"
-#: A stage call's descent arms beside ``_UNPRICED`` (:func:`_relaxed_plans`).
-_BOTH, _OPERAND = "both", "operand"
+#: A stage call's descent arms beside ``_UNPRICED`` (:func:`_relaxed_plans`), and the undescended all-off arm.
+_BOTH, _OPERAND, _OFF = "both", "operand", "off"
 
 
 def _first_solve_branches(opt: HeatPumpOptimizer, space_pins: Any, dhw_pins: Any, repairs_caps: bool) -> bool:
@@ -466,7 +466,7 @@ def _avoid_priced_switches(
     Where the block sits is combinatorial, so it is taken by candidate and
     score, as ``_co_optimize`` takes its own: hot water is banned from the
     steps whose heating would make the switch, and the plan is adopted only
-    if it scores lower on the same objective, keeps off every banned step a
+    if it ranks lower (``_hot_water_better``), keeps off every banned step a
     manual pin does not force on, and holds its own requirement wherever the
     incumbent holds its. A refused candidate leaves the incumbent's
     requirement and availability in place. Not on a combi store, whose
@@ -477,10 +477,7 @@ def _avoid_priced_switches(
     if stops is None or not opt.config.start_price > 0 or opt.model.params.dhw_store.combi:
         return incumbent
     floor = _duty_floor(opt)
-    shipped, tank = _realize_joint(
-        opt.config.clamp_planned_levels, space, dhw,
-        opt.model.params.min_electrical_power, p_max,
-    )
+    shipped, tank, _ = _walk_inputs(opt, space, dhw, p_max)
     kept_avail, kept_requirement = opt._space_avail, opt._dhw_requirement
     if kept_requirement is None or not duty_legs.switch_weight(shipped, tank, stops, p_max, floor, _leg_rule(opt)) > 0:
         return incumbent
@@ -515,9 +512,10 @@ def _avoid_priced_switches(
             not np.any(plan.schedule[ban & ~forced_on] > 0)
             and first_short(plan.schedule, requirement, unheld)[1] is None
         ):
-            base = float(objective(space, dhw, None, kept_avail))
+            kept = float(objective(space, dhw, None, kept_avail)), space, dhw, kept_requirement
             candidate_space, candidate_status, score = solve_space(plan.schedule, space)
-            if score < base - 1e-9:
+            if _hot_water_better(opt, h, plan.draw_rates, kept,
+                                 (score, candidate_space, plan.schedule, requirement)):
                 opt._dhw_requirement = requirement
                 return candidate_space, plan.schedule, candidate_status
     except Exception as err:  # noqa: BLE001 - a candidate is optional: the incumbent stands
@@ -2146,36 +2144,97 @@ def _arm_state(opt: HeatPumpOptimizer, state: tuple[Any, ...] | None = None) ->
 
 
 def _lowest_arm(opt: HeatPumpOptimizer, through: Callable[[str, list[Any] | None], Any], branch: bool) -> Any:
-    """The both arm ``through`` every stage call and, on a ``branch``, the lower of it
-    and each arm alone, ties to the both arm (today's solve), its ``_arm_state``
-    restored (R11-SEAM-solver-coopt): published, at most each arm's alone."""
+    """Runs the all-off arm, outside the ``first`` cache, then the both arm ``through`` every stage call and, on
+    a ``branch``, each arm alone. The lowest ships, its ``_arm_state`` restored; ties go to a descended arm, among
+    them to the both arm, and a withdrawn all-off arm is not ranked (R11-SEAM-solver-coopt, D0-s3-02)."""
     entry, first = _arm_state(opt), list[Any]() if branch else None
+    off = through(_OFF, None)
+    _arm_state(opt, entry)
     shipped = through(_BOTH, first)
     for arm in (_OPERAND, _UNPRICED) if first else ():
         _arm_state(opt, entry)
         shipped = _better_objective(shipped, through(arm, first))
+    shipped = shipped if off is None or _off_breaches_hot_water(off, shipped) else _better_objective(shipped, off)
     _arm_state(opt, shipped.kept)
     return shipped
 
 
+def _hot_water_better(opt: HeatPumpOptimizer, h: _Horizon, draw_rates: Any, incumbent: tuple[Any, ...], candidate: tuple[Any, ...]) -> bool:
+    """Whether ``candidate`` ranks below ``incumbent``, each ``(score, space, hot water, requirement)``, on
+    ``_better_objective``'s sum: the score plus the priced shortfall of its realized plan's tank walk."""
+    def total(score: float, space: Any, dhw: Any, requirement: Any) -> float:
+        p = opt.model.params
+        space, dhw = _realize_joint(opt.config.clamp_planned_levels, space, dhw, p.min_electrical_power, p.max_electrical_power)
+        tank = opt.model.simulate_trajectory_with_dhw(
+            initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw, dt_hours=h.dt,
+            weather=WeatherSeries.from_horizon(h), step_hours=h.step_hours, dhw_draw_rates=draw_rates,
+            valve_targets=h.valve_targets)[4]
+        return score + hot_water_breach_cost(requirement, tank, h.prices) * opt.config.price_weight
+    return total(*candidate) < total(*incumbent) - 1e-9
+
+
+def _walk_inputs(opt: HeatPumpOptimizer, space: np.ndarray, dhw: np.ndarray, p_max: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
+    """W(S, D): the levels :func:`_realize_joint` ships and the space heat the walk receives through the
+    vector the adopted solve scored with, never a rebuilt one (:func:`_shipped_and_received`)."""
+    space, dhw = _realize_joint(opt.config.clamp_planned_levels, space, dhw, opt.model.params.min_electrical_power, p_max)
+    return space, dhw, _shipped_and_received(opt, space, dhw, opt._space_avail)[2]
+
+
+def _dhw_shortfall_k(requirement: Any, trajectory: Any) -> float:
+    """The worst shortfall, K, of a DHW trajectory under its per-step requirement; 0.0 where it never falls
+    under or either is absent. As the space trajectory, index 0 is the initial tank, not a planned one."""
+    return 0.0 if requirement is None or trajectory is None else float(np.max(hot_water_gaps(requirement, trajectory), initial=0.0))
+
+
+_OFF_DHW_SHORTFALL_K = 0.05  #: the combi flux-exchange check's bound on a shipped plan's hot-water shortfall
+
+
+def _off_breaches_hot_water(off: SimpleNamespace, descended: SimpleNamespace) -> bool:
+    """Whether the all-off arm ``off`` is withdrawn on hot water: its published DHW walk falls more than
+    ``_OFF_DHW_SHORTFALL_K`` under its own requirement and the ``descended`` arm's stays within it. Where both
+    fall under, the objective ranks them (orchestrator ruling 2026-12-12 14:02Z)."""
+    return bool(off.dhw_shortfall_k > _OFF_DHW_SHORTFALL_K >= descended.dhw_shortfall_k)
+
+_SELF_PRICED_ROUNDS = 3  #: rounds the all-off arm's hot water gets to price itself at its own walk
+
+
+def _published_walk(
+    opt: HeatPumpOptimizer, h: _Horizon, planner: DhwPlanner, space_of: Callable[..., Any], objective: Callable[..., float],
+    p_max: float, plan: tuple[np.ndarray, np.ndarray, str], arm: str, wood: np.ndarray | None,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, str] | None:
+    """An arm's published (space, dhw, heat, status): past the priced-switch candidate, at W. The all-off arm on
+    a coil (an entry ``wood`` forecast) builds at the coil read of its last walk inputs and re-scopes until W
+    repeats, so the build it ships, its own last, is priced at the pair it publishes. If W does not repeat within
+    the rounds it returns ``None``: the arm is withdrawn, never ranked (D0-s3-02)."""
+    space, dhw, status = plan
+    if arm != _OFF or wood is None:
+        space, dhw, status = _avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)
+        return (*_walk_inputs(opt, space, dhw, p_max), status)
+    walked = _walk_inputs(opt, space, dhw, p_max)
+    for _ in range(_SELF_PRICED_ROUNDS):
+        built, requirement = _dhw_build(
+            planner, h, p_max, space_demand=space, wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]))
+        space, status, _ = space_of(built.schedule, None)
+        prior, walked = walked, _walk_inputs(opt, space, built.schedule, p_max)
+        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
+            opt._dhw_requirement = requirement
+            return (*walked, status)
+    return None
+
+
 def _better_objective(left: Any, right: Any) -> Any:
-    """The plan with the lower finite ``objective_value``; ties keep ``left``."""
-    lo = float(left.objective_value)
-    ro = float(right.objective_value)
+    """The plan with the lower finite ``objective_value`` plus ``dhw_breach_cost``; ties keep ``left``."""
+    lo = float(left.objective_value) + left.dhw_breach_cost
+    ro = float(right.objective_value) + right.dhw_breach_cost
     if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):
         return right
     return left
 
 
-
 def _lower_bound_start(bounds: list[tuple[float, float]]) -> np.ndarray:
-    """The all-off start: every step at its lower bound (D0-s3-02).
-
-    Zero where a step is free, a forced-on pin's running floor where one
-    holds. Every other start buys energy, so without this one a day whose
-    optimum is to buy none -- negative prices on a storage plant, a house
-    the wood tank already carries -- is reached only if a descent finds it.
-    """
+    """The all-off plan, every step at its lower bound: zero where free, a forced-on pin's floor where one
+    holds (D0-s3-02). Every other start buys energy, so a day whose optimum buys none (negative prices
+    on a storage plant, a house the wood tank carries) is reached only if a descent finds it."""
     return np.array([low for low, _ in bounds], dtype=float)
 
 
@@ -2681,6 +2740,9 @@ class OptimizationResult:
     # each descent arm's alone on a solve ``_first_solve_branches`` admits (the
     # hold candidate keeps it); elsewhere, each stage call's lower descent.
     objective_value: float = float("nan")
+    # The walk's hot-water shortfall, money (``hot_water_breach_cost``): ranked beside
+    # ``objective_value`` by ``_better_objective``, never in it; zero off a hot-water solve.
+    dhw_breach_cost: float = 0.0
     # Two-zone trajectories
     upper_temp_trajectory: list[float] = field(default_factory=list)
     lower_temp_trajectory: list[float] = field(default_factory=list)
@@ -4096,7 +4158,6 @@ class HeatPumpOptimizer:
         diverge; what is specific to hot water arrives through the optional
         arguments.
         """
-        import time
 
         room_temps, slab_temps, upper_temps, lower_temps = trajectories
         total_power = (
@@ -4131,7 +4192,7 @@ class HeatPumpOptimizer:
             fuel_cost=fuel_cost,
             optimal_setpoints=self._power_to_setpoints(space_power, room_temps[:-1]),
             status=status,
-            solve_time_ms=(time.monotonic() - h.t_start) * 1000,
+            solve_time_ms=(_time_mod.monotonic() - h.t_start) * 1000,
             displace_schedule=self._power_to_displace_schedule(
                 space_power, h.outdoor_temps, h.forecast
             ),
@@ -4206,13 +4267,11 @@ class HeatPumpOptimizer:
         into dearer ones. Now that the space profile is known, that contention
         can be priced and the tank re-planned around it.
 
-        The second plan is adopted **only if it scores better on the same
-        objective**, so this pass can never make the plan worse — which is what
-        makes a single extra iteration safe rather than something that needs to
-        run to convergence. The wood-tank coil (#400) re-plans here against
-        the solved space heating's wood trajectory; no compressor pin required.
-        A combi store re-plans against the solved space side's net flux into
-        it (``combi_space_net_kw``, R10-COMBI-TANK), the flux exchange.
+        The second plan is adopted **only if it ranks better** (``_hot_water_better``), so this pass
+        can never make the plan worse, which makes a single extra iteration safe rather than something
+        to run to convergence. The wood-tank coil (#400) re-plans here against the solved space heating's
+        wood trajectory; no compressor pin required. A combi store re-plans against the solved space
+        side's net flux into it (``combi_space_net_kw``, R10-COMBI-TANK), the flux exchange.
         """
         try:
             headroom = duty_legs.space_headroom(
@@ -4235,6 +4294,7 @@ class HeatPumpOptimizer:
             if not bool(np.any(pinned)) and not coil_replan:
                 return space_power, dhw_power, status
 
+            kept_avail, kept_requirement = self._space_avail, self._dhw_requirement
             replanned_plan, self._dhw_requirement = _dhw_build(
                 planner, h, p_max,
                 space_demand=np.where(pinned, p_max, space_power),
@@ -4244,13 +4304,11 @@ class HeatPumpOptimizer:
             if np.allclose(replanned, dhw_power, atol=1e-4):
                 return space_power, dhw_power, status
 
-            kept_avail = self._space_avail
-            candidate_space, candidate_status, score = solve_space(
-                replanned, space_power
-            )
-            if score < best_score - 1e-9:
+            candidate_space, candidate_status, score = solve_space(replanned, space_power)
+            if _hot_water_better(self, h, draw_rates, (best_score, space_power, dhw_power, kept_requirement),
+                                 (score, candidate_space, replanned, self._dhw_requirement)):
                 return candidate_space, replanned, candidate_status
-            self._space_avail = kept_avail
+            self._space_avail, self._dhw_requirement = kept_avail, kept_requirement
         except Exception as err:  # pragma: no cover - defensive
             _LOGGER.debug("DHW/space co-optimization pass skipped: %s", err)
             # The plan returned is the pre-exchange one, so no exchange round's
@@ -4576,9 +4634,8 @@ class HeatPumpOptimizer:
         declining to run. Both default to False, which is byte-for-byte the
         previous behaviour.
         """
-        import time
 
-        t_start = time.monotonic()
+        t_start = _time_mod.monotonic()
         initial_state, start_time = inputs.state, inputs.start_time
         series, limits = inputs.forecast, inputs.limits
         prices, outdoor_temps = series.prices, series.outdoor_temps
@@ -4833,15 +4890,12 @@ class HeatPumpOptimizer:
         # to: lower the curve to the comfort floor between charging and the
         # price peak and the tank holds its heat for when it is worth most.
         #
-        # The schedule is a derived candidate, not a rule: it is guessed from
-        # the structure of the solved plan, re-solved in full, and adopted
-        # only if it beats the fixed target on the same objective -- exactly
-        # `_co_optimize`'s discipline, and what makes a heuristic safe here.
-        # At flat prices no candidate is even proposed, which is the null
-        # control. Gated on smart_write (no other mode can actuate it), on
-        # the tank being a real store, and away from manual pins -- the
-        # pin-safety loop above has already finished, and a hand-pinned day
-        # is not the day to get clever with the valve.
+        # The schedule is a derived candidate, not a rule: guessed from the solved plan's structure,
+        # re-solved in full, and adopted only if it ranks below the fixed target (``_better_objective``),
+        # which makes a heuristic safe here. At flat prices no candidate is proposed: the null control.
+        # Gated on smart_write (no other mode can actuate it), on the tank being a real store, and away
+        # from manual pins: the pin-safety loop above has finished, and a hand-pinned day is not the day
+        # to get clever with the valve.
         if (
             self.model.params.mixing_valve_mode == mixing_valve.MODE_SMART_WRITE
             and self.model.params.buffer_is_store
@@ -4853,19 +4907,12 @@ class HeatPumpOptimizer:
                 np.asarray(result.power_schedule), prices, temp_min_bounds
             )
             if schedule is not None:
-                fixed_objective = result.objective_value
                 valve_targets = schedule
                 candidate = _solve()
-                if (
-                    np.isfinite(candidate.objective_value)
-                    and candidate.objective_value < fixed_objective - 1e-9
-                ):
+                if _better_objective(result, candidate) is candidate:
+                    _LOGGER.debug("Valve hold schedule adopted: objective %.3f -> %.3f",
+                                  result.objective_value, candidate.objective_value)
                     result = candidate
-                    _LOGGER.debug(
-                        "Valve hold schedule adopted: objective %.3f -> %.3f",
-                        fixed_objective,
-                        candidate.objective_value,
-                    )
                 else:
                     valve_targets = None
 
@@ -5108,22 +5155,8 @@ class HeatPumpOptimizer:
             # without it a hot-water block leaves no number anywhere saying
             # how badly the tank fell short, and "the tank went cold and the
             # plan never said so" is the same failure the space figure exists
-            # to prevent. Worst shortfall against the tank's own per-step
-            # requirement, in °C; zero when the tank coasted through anyway.
-            requirement = self._dhw_requirement
-            dhw_trajectory = result.dhw_temp_trajectory
-            shortfall = 0.0
-            if requirement is not None and dhw_trajectory:
-                req = np.asarray(requirement, dtype=float)
-                planned = np.asarray(dhw_trajectory, dtype=float)
-                # Same convention as the space trajectory: index 0 is the
-                # initial tank temperature, not a planned one.
-                planned = planned[1:] if planned.size > req.size else planned
-                steps = min(planned.size, req.size)
-                if steps > 0:
-                    shortfall = float(
-                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))
-                    )
+            # to prevent (``_dhw_shortfall_k``).
+            shortfall = _dhw_shortfall_k(self._dhw_requirement, result.dhw_temp_trajectory)
             result.predictive_info["dhw_floor_breach_c"] = round(shortfall, 3)
 
         _publish_quiet_actions(result, quiet_actions, n_steps)
@@ -5146,22 +5179,20 @@ class HeatPumpOptimizer:
         one, the both arm's, gives ``arm``'s plan and that result, no descent.
         """
         dt, prices = h.dt, h.prices
-        guess = init_base if warm_start is None else warm_start
+        guess = init_base if warm_start is None or arm == _OFF else warm_start
         rescope = partial(
             _space_scope, self, h, dhw_plan=dhw_plan, p_max=p_max,
             objective=objective, objective_batch=objective_batch)
         headroom, scope = rescope(guess)
         bounds, objective, objective_batch, _ = scope
+        if arm == _OFF:  # the all-off arm stands undescended at its scope's own objective (D0-s3-02)
+            return (off := _lower_bound_start(bounds)), "optimal", float(objective(off, dhw_plan))
         guess = np.minimum(np.clip(guess, 0.0, p_max), headroom)
         guess = self._seed_pinned_guess(guess, bounds)
-        # A warm start is a genuinely good lead, so keep it first; the
-        # extra structural candidates only matter on the initial solve.
-        # The low-energy seed rides along for the same R1-D0-01 reason as
-        # in the space-only path: without it every candidate anchors to
-        # the same total energy and arbitrage days refine into one basin.
-        starts = [guess]
-        if h.extra_starts:
-            starts = list(h.extra_starts) + starts
+        # A warm start is a good lead, so it goes first; the structural candidates matter only on the initial solve.
+        # The low-energy seed rides along as in the space-only path (R1-D0-01): without it every
+        # candidate anchors to one total energy and arbitrage days refine into one basin.
+        starts = [*(h.extra_starts or ()), guess]
         if warm_start is None:
             energy = float(np.sum(np.minimum(init_base, headroom)) * dt)
             starts.append(
@@ -5181,7 +5212,6 @@ class HeatPumpOptimizer:
                     headroom,
                 )
             )
-            starts.append(_lower_bound_start(bounds))
         descent = _descent_pair(self, objective, objective_batch)[0]
         try:
             if first:
@@ -5666,7 +5696,6 @@ class HeatPumpOptimizer:
 
     def _optimize_space_only(self, h: _Horizon) -> OptimizationResult:
         """Optimize space heating only (no DHW)."""
-        import time
 
         # Unpacked rather than accessed through ``h`` throughout: the body is
         # dense numpy, and ``h.prices * h.dt`` forty times over reads far worse
@@ -5692,13 +5721,9 @@ class HeatPumpOptimizer:
             self._solve_objectives(h)
         )
 
-        # Initial guess: smart initialization considering forecasts
-        initial_power = p_max * _price_guess_weights(prices)
-
-        # Apply predictive adjustments to initial guess
-        for i in range(n_steps):
-            # Reduce power before solar periods
-            initial_power[i] *= anticipatory_weights[i]
+        # Initial guess: price-weighted, with the anticipatory weights reducing
+        # power before solar periods.
+        initial_power = p_max * _price_guess_weights(prices) * anticipatory_weights
 
         initial_power = np.clip(initial_power, p_min, p_max)
         # A heat pump can be off. min_electrical_power is the lowest it can
@@ -5755,9 +5780,7 @@ class HeatPumpOptimizer:
                 self._floor_l1_scale = 1.0
             return cands[:first] + [moved] + cands[first:]
 
-        if h.extra_starts:
-            starts = list(h.extra_starts) + starts
-
+        starts = [*(h.extra_starts or ()), *starts]
         try:
             result = _multi_start_minimize(
                 descent, starts, bounds, maxiter=200,
@@ -5808,7 +5831,7 @@ class HeatPumpOptimizer:
         fuel_cost = _planned_fuel_sek(h)
         savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
-        t_elapsed = (time.monotonic() - t_start) * 1000
+        t_elapsed = (_time_mod.monotonic() - t_start) * 1000
         _LOGGER.info(
             "Optimization completed in %.0fms: cost=%.2f, baseline=%.2f, "
             "savings=%.1f%%, solar_reduction=%.2f, wind_factor=%.2f",
@@ -5910,7 +5933,6 @@ class HeatPumpOptimizer:
         The heat pump can allocate power to space OR DHW, with total
         constrained by max capacity.
         """
-        import time
         # See ``_optimize_space_only`` for why the context is unpacked.
         initial_state, prices, dt, n_steps = (
             h.initial_state, h.prices, h.dt, h.n_steps
@@ -5940,8 +5962,8 @@ class HeatPumpOptimizer:
         # the only reason to run the pump is to be ready for the *next* window
         # — and the energy-cost term then decides *when* that happens.
         self._combi_dhw_fraction = None  # until this solve's flux exchange settles one
-        dhw_plan, self._dhw_requirement = _dhw_build(
-            planner, h, p_max, wood_temps=planner._dhw_coil_wood_forecast(h))
+        entry_wood = planner._dhw_coil_wood_forecast(h)
+        dhw_plan, self._dhw_requirement = _dhw_build(planner, h, p_max, wood_temps=entry_wood)
 
         dhw_floor_temps = dhw_plan.floor_temps
         dhw_ready_temps = dhw_plan.ready_temps
@@ -5975,10 +5997,7 @@ class HeatPumpOptimizer:
         )
 
         # Initial guess: space heating inversely proportional to price.
-        init_base = p_max * 0.6 * _price_guess_weights(prices)
-        for i in range(n_steps):
-            init_base[i] *= anticipatory_weights[i]
-        init_base = np.clip(init_base, p_min * 0.5, p_max * 0.8)
+        init_base = np.clip(p_max * 0.6 * _price_guess_weights(prices) * anticipatory_weights, p_min * 0.5, p_max * 0.8)
 
         def solve_space(
             dhw_plan: np.ndarray, warm_start: np.ndarray | None,
@@ -6002,9 +6021,9 @@ class HeatPumpOptimizer:
         # stage below. Timing only: yield the GIL for a moment so the event
         # loop schedules pending work before the heaviest part of the solve
         # begins (see _multi_start_minimize). No effect on any result.
-        time.sleep(0.002)
+        _time_mod.sleep(0.002)
 
-        def arm_through(arm: str, first: list[Any] | None) -> SimpleNamespace:
+        def arm_through(arm: str, first: list[Any] | None) -> SimpleNamespace | None:
             """One descent arm through every stage call, the hot-water re-plans and the published walk."""
             space_of = partial(solve_space, arm=arm)
             space, status, best_score = space_of(optimal_dhw, None, first=first)
@@ -6012,28 +6031,27 @@ class HeatPumpOptimizer:
                 h, space_power=space, dhw_power=optimal_dhw, status=status, best_score=best_score,
                 solve_space=space_of, p_max=p_max, planner=planner, draw_rates=dhw_draw_rates,
             )
-            space, dhw, status = _avoid_priced_switches(
-                self, h, planner, space_of, objective, p_max, (space, dhw, status))
-            space, dhw = _realize_joint(self.config.clamp_planned_levels, space, dhw, p_min, p_max)
-            # Received through the vector the adopted solve scored with, never a
-            # rebuilt one; the schedule and the achieved objective keep the level.
-            heat = _shipped_and_received(self, space, dhw, self._space_avail)[2]
+            if (published := _published_walk(
+                    self, h, planner, space_of, objective, p_max, (space, dhw, status), arm, entry_wood)) is None:
+                return None
+            space, dhw, heat, status = published
             end: list[ThermalState] = []
             walk = self.model.simulate_trajectory_with_dhw(
                 initial_state=initial_state, space_power_schedule=heat, dhw_power_schedule=dhw,
                 weather=WeatherSeries.from_horizon(h), step_hours=step_hours, dt_hours=dt,
                 dhw_draw_rates=dhw_draw_rates, valve_targets=h.valve_targets, end_state=end,
             )
-            # The achieved objective, for candidate comparison across valve
-            # schedules and descent arms; in combi, at the published walk's flux.
+            # The achieved objective, ranking valve schedules and descent arms (combi: at the published
+            # walk's flux); the walk's priced hot-water shortfall ranks beside it (_better_objective).
             return SimpleNamespace(
                 space=space, dhw=dhw, status=status, heat=heat, walk=walk, end=end,
-                kept=_arm_state(self), objective_value=float(objective(
+                kept=_arm_state(self), dhw_shortfall_k=_dhw_shortfall_k(self._dhw_requirement, walk[4]),
+                objective_value=float(objective(
                     space, dhw,
                     combi_dhw_net_series(self.model, walk[5], dhw, dhw_draw_rates, outdoor_temps, h.humidity)
                     if self.model.params.dhw_store.combi else None,
                     self._space_avail,
-                )))
+                )), dhw_breach_cost=hot_water_breach_cost(self._dhw_requirement, walk[4], prices) * self.config.price_weight)
 
         shipped = _lowest_arm(self, arm_through, h.branch_descents)
         optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
@@ -6073,7 +6091,7 @@ class HeatPumpOptimizer:
         fuel_cost = _planned_fuel_sek(h)
         savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
-        t_elapsed = (time.monotonic() - t_start) * 1000
+        t_elapsed = (_time_mod.monotonic() - t_start) * 1000
 
         dhw_active_steps = int(np.sum(optimal_dhw > 0.1))
         _LOGGER.info(
@@ -6147,6 +6165,7 @@ class HeatPumpOptimizer:
             },
         )
         result.dhw_cop = heat_price.dhw_cops(planner, h.outdoor_temps, h.humidity, dhw_temps, self._combi_dhw_fraction)
+        result.dhw_breach_cost = shipped.dhw_breach_cost
         return result
 
     def _settlement_caps(
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index c1714782de..ad1c5534ff 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "Heat pump COP loss at max power",
           "heat_pump_cop_map": "Heat pump performance map (COP)",
           "heat_pump_cop_map_includes_defrost": "The map's values include defrost",
+          "cop_learning_enabled": "Learn the COP correction from measurements",
           "after_save": "After saving"
         },
         "data_description": {
@@ -1214,6 +1215,7 @@
           "heat_pump_cop_partload_derate": "Share of efficiency lost running at max power rather than min power, as a fraction (0.1 = 10 %). Larger heat flows need larger temperature differences across the heat exchangers. 0 leaves power out of the COP; typical air-to-water units lose 0.05 to 0.15. A heat meter is not needed. Keep it below band / (band + max power), band being max minus min power, or heat would fall as power rises.",
           "heat_pump_cop_map": "Optional. Replaces the nominal COP curve with your heat pump's own figures. First line: outdoor temperatures in °C. Then one line per supply temperature: the supply °C, then the COP at each outdoor temperature. Separate with spaces, tabs or semicolons. Empty uses the nominal COP. Changing the map restarts the learned COP correction.",
           "heat_pump_cop_map_includes_defrost": "On when the figures already carry defrost losses, as EN 14511 tables and measured figures do; then the learned defrost loss is not applied on top. Off for a steady-state table.",
+          "cop_learning_enabled": "On by default: the COP the plan uses is corrected by a factor learned from the power meter, a heat meter or a COP sensor. Off, nothing is learned and the plan uses your map or the nominal COP at the configured COP scale; turning it back on starts the learning again.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Heat pump power meter: meter or estimate",
               "heat_pump_thermal_power_source": "Heat pump thermal power meter: meter or estimate",
               "heat_meter_sees_dhw": "Heat reading (meter or flow sensor) covers hot water",
+              "heat_pump_cop_entity": "Heat pump COP sensor (optional)",
+              "heat_pump_cop_source": "Heat pump COP sensor: meter or estimate",
+              "heat_pump_cop_sees_dhw": "COP sensor covers hot water",
               "house_power_entity": "Whole-house power meter (optional)"
             },
             "data_description": {
@@ -1386,6 +1391,9 @@
               "heat_pump_power_source": "Whether the power meter is a real meter or a figure the pump or its integration estimates, such as an \"Estimated Power Draw\" sensor. Every learner trains on either; only metered heat over metered power is shown and graded as a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
               "heat_pump_thermal_power_source": "Whether the thermal power meter is a real heat meter or a figure the pump or its integration estimates, such as an \"Estimated Heating Output\" sensor. An estimate trains the learners but never makes a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
               "heat_meter_sees_dhw": "Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, hot-water runs record no measured COP.",
+              "heat_pump_cop_entity": "A sensor carrying the heat pump's instantaneous COP, such as a helper dividing a heat meter's reading by a power meter's. It must be the COP right now, not a daily or cumulative figure. Set, it is the only source the learned COP correction and the health watch read, ahead of any heat meter; readings outside 0.5 to 10 are ignored. Needs the heat pump power meter or a heat energy meter.",
+              "heat_pump_cop_source": "Whether the COP sensor is computed from real meters or is the pump's own estimate. An estimate still trains the COP correction but is not graded as a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
+              "heat_pump_cop_sees_dhw": "Turn on only if the COP sensor's figure also covers hot-water runs. Off, hot-water runs record no measured COP. Unset, it follows the heat reading's hot-water setting.",
               "house_power_entity": "Total consumption at the meter. A capacity tariff is billed on the whole house, not on the heat pump alone, so without this the peak the optimizer avoids is only part of the real one."
             }
           },
@@ -1780,6 +1788,7 @@
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame would apply for a whole step, longer than typed. For hot water by a set time, start the frame on the quarter hour at or before it.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
       "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
+      "cop_entity_needs_power": "A COP sensor needs the heat pump power meter or a heat energy meter to weigh its readings. Set one, or clear the COP sensor.",
       "house_flow_meter_needs_probes": "A house circuit flow sensor needs both house supply and return temperature sensors, on the same water. Set them, or clear the house flow sensor.",
       "house_flow_meter_direct_slab": "A house circuit flow sensor cannot be used where the floor takes tank water past the valve: only the radiators' water would pass it. Clear the house flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index eab24b60d1..6e7bed49fa 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -1332,10 +1332,12 @@ class InstallCapability:
     entity, a heat counter (fold e) or ``flow_heat``: the flow meter with both
     water probes and neither of those (``flow_meter``). ``heat_counter`` is the heat counter
     alone and ``electric_counter`` the electric counter its span divides by.
-    ``heat_estimated`` and ``power_estimated``: the heat and the electrical
-    figure a COP divides are a vendor's model, not a meter; ``heat_sees_dhw``:
-    the heat reading covers the hot-water circuit (``cop_measured``).
-    (a), (c), (d) and (e) all read this probe.
+    ``heat_sees_dhw``: the heat reading covers the hot-water circuit.
+    ``cop_sensor``: a COP entity (#4002), the COP evidence alone where set.
+    ``cop_estimated``: that evidence is a vendor's model, not a meter (the
+    sensor's source, else the heat's or the power's); ``cop_sees_dhw``: it
+    covers the hot-water circuit (the sensor's own flag, else
+    ``heat_sees_dhw``). (a), (c), (d) and (e) all read this probe.
     """
 
     writes: frozenset[str]
@@ -1345,33 +1347,39 @@ class InstallCapability:
     flow_heat: bool = False
     heat_counter: bool = False
     electric_counter: bool = False
-    heat_estimated: bool = False
-    power_estimated: bool = False
     heat_sees_dhw: bool = False
     on_off: bool = False
+    cop_sensor: bool = False
+    cop_estimated: bool = False
+    cop_sees_dhw: bool = False
 
     def cop_electric(self) -> bool:
         """An electrical figure a COP divides by: a heat counter's span reads
         the electric counter, every other reading the power entity (#2262)."""
         return self.electric_counter if self.heat_counter else self.measured_power
 
+    @property
+    def reads_cop(self) -> bool:
+        """The COP is read, off a heat reading or a COP sensor, never inferred from the plan's ask."""
+        return self.measured_heat or self.cop_sensor
+
     def cop_measured(self, dhw: bool) -> bool:
         """Heat over electricity on this install is a measured COP.
 
         Both sides metered, neither a vendor's model: estimated heat over
         estimated power is the vendor's own fitted COP, and either one alone is
-        the model on that side. A hot-water interval also needs a heat reading
-        declared to see that circuit. The interval's own heat reading is the
-        caller's to check: this is what the install can measure at all.
+        the model on that side; a COP sensor's ratio is its own. A hot-water
+        interval also needs evidence declared to see that circuit. The
+        interval's own reading is the caller's to check: this is what the
+        install can measure at all.
         """
-        return (
-            self.measured_heat
-            and self.cop_electric()
-            and not (self.heat_estimated or self.power_estimated)
-            and (self.heat_sees_dhw or not dhw)
+        return bool(
+            (self.cop_sensor or self.measured_heat and self.cop_electric())
+            and not self.cop_estimated
+            and (self.cop_sees_dhw or not dhw)
         )
 
-    def cop_sample(self, heat_kw: float | None, dhw: bool) -> bool | None:
+    def cop_sample(self, reading: float | None, dhw: bool) -> bool | None:
         """Whether one folded interval is a measured COP (R10-HOTFIX-COP-UNMEASURED).
 
         ``True`` for an interval's heat reading where this install measures
@@ -1381,10 +1389,11 @@ class InstallCapability:
         estimated power should be good enough and better than nothing though
         so retain that"). ``None`` -- refuse -- for a configured thermal power
         that read no heat, unavailable or negative: a missing input, never an
-        inference.
+        inference. ``reading`` is the heat, or a COP sensor's COP where one is
+        configured, which a missing reading refuses alike.
         """
-        if heat_kw is None:
-            return None if self.measured_heat and not self.heat_counter else False
+        if reading is None:
+            return None if self.cop_sensor or (self.measured_heat and not self.heat_counter) else False
         return self.cop_measured(dhw)
 
     def can_duty_cycle(self) -> bool:
@@ -1448,6 +1457,8 @@ def probe_install(config: Any) -> InstallCapability:
     freq_entity = bool(cfg.get(const.CONF_COMPRESSOR_FREQ_ENTITY))
     metered = bool(cfg.get(const.CONF_HEAT_ENERGY_ENTITY) or cfg.get(const.CONF_THERMAL_POWER_ENTITY))
     flow_heat = not metered and all(cfg.get(key) for key in FLOW_HEAT_KEYS)
+    heat_sees_dhw = bool(cfg.get(const.CONF_HEAT_METER_SEES_DHW, const.DEFAULT_HEAT_METER_SEES_DHW))
+    cop_entity = cfg.get(const.CONF_COP_ENTITY)
     return InstallCapability(
         writes=frozenset(filter(None, (
             "switch" if cfg.get(const.CONF_HEAT_PUMP_SWITCH_ENTITY) else None,
@@ -1468,15 +1479,16 @@ def probe_install(config: Any) -> InstallCapability:
         flow_heat=flow_heat,
         heat_counter=bool(cfg.get(const.CONF_HEAT_ENERGY_ENTITY)),
         electric_counter=bool(cfg.get(const.CONF_ENERGY_ENTITY)),
-        # A counter outranks the entity on its side, and is read as metered.
-        heat_estimated=not cfg.get(const.CONF_HEAT_ENERGY_ENTITY) and _estimated(
-            cfg.get(const.CONF_THERMAL_POWER_SOURCE, const.DEFAULT_METER_SOURCE),
-            cfg.get(const.CONF_THERMAL_POWER_ENTITY)),
-        power_estimated=not cfg.get(const.CONF_HEAT_ENERGY_ENTITY) and _estimated(
-            cfg.get(const.CONF_POWER_SOURCE, const.DEFAULT_METER_SOURCE),
-            cfg.get(const.CONF_POWER_ENTITY)),
-        heat_sees_dhw=bool(cfg.get(const.CONF_HEAT_METER_SEES_DHW, const.DEFAULT_HEAT_METER_SEES_DHW)),
+        heat_sees_dhw=heat_sees_dhw,
         on_off=declared_modulation(cfg) is False,
+        cop_sensor=bool(cop_entity),
+        # A COP sensor answers alone; else a counter outranks the entity on its side, and is read as metered.
+        cop_estimated=_estimated(cfg.get(const.CONF_COP_SOURCE, const.DEFAULT_METER_SOURCE), cop_entity) if cop_entity else (
+            not cfg.get(const.CONF_HEAT_ENERGY_ENTITY) and (
+                _estimated(cfg.get(const.CONF_THERMAL_POWER_SOURCE, const.DEFAULT_METER_SOURCE),
+                           cfg.get(const.CONF_THERMAL_POWER_ENTITY))
+                or _estimated(cfg.get(const.CONF_POWER_SOURCE, const.DEFAULT_METER_SOURCE), cfg.get(const.CONF_POWER_ENTITY)))),
+        cop_sees_dhw=bool(cfg.get(const.CONF_COP_SEES_DHW, heat_sees_dhw)) if cop_entity else heat_sees_dhw,
     )
 
 
diff --git a/custom_components/heatpump_optimizer/translations/da.json b/custom_components/heatpump_optimizer/translations/da.json
index 36277315f6..cdf7380c95 100644
--- a/custom_components/heatpump_optimizer/translations/da.json
+++ b/custom_components/heatpump_optimizer/translations/da.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "Varmepumpens tab af COP ved maks. effekt",
           "heat_pump_cop_map": "Varmepumpens ydelseskort (COP)",
           "heat_pump_cop_map_includes_defrost": "Kortets værdier inkluderer afrimning",
+          "cop_learning_enabled": "Lær COP-korrektionen fra målinger",
           "after_save": "Efter gem"
         },
         "data_description": {
@@ -1214,6 +1215,7 @@
           "heat_pump_cop_partload_derate": "Den andel af effektiviteten, der tabes ved at køre på maks. effekt frem for min. effekt, som en brøkdel (0,1 = 10 %). Større varmestrømme kræver større temperaturforskelle over varmevekslerne. 0 lader effekten ude af COP; typiske luft/vand-enheder taber 0,05 til 0,15. En varmemåler er ikke nødvendig. Hold den under bånd / (bånd + maks. effekt), hvor bånd er maks. minus min. effekt, ellers ville varmen falde, når effekten stiger.",
           "heat_pump_cop_map": "Valgfrit. Erstatter den nominelle COP-kurve med din varmepumpes egne tal. Første linje: udetemperaturer i °C. Derefter én linje pr. fremløbstemperatur: fremløbs-°C, derefter COP ved hver udetemperatur. Adskil med mellemrum, tabulatorer eller semikolon. Tomt bruger den nominelle COP. Hvis kortet ændres, genstartes den indlærte COP-korrektion.",
           "heat_pump_cop_map_includes_defrost": "Til, når tallene allerede indeholder afrimningstab, som EN 14511-tabeller og målte tal gør; så anvendes det indlærte afrimningstab ikke oven i. Fra for en tabel i stationær tilstand.",
+          "cop_learning_enabled": "Slået til som standard: den COP, planen bruger, korrigeres med en faktor lært fra effektmåleren, en varmemåler eller en COP-sensor. Slået fra læres intet, og planen bruger dit kort eller den nominelle COP ved den konfigurerede COP-skala; slås den til igen, begynder læringen forfra.",
           "after_save": "Gem skriver straks igennem; dette vælger, hvor dialogen går hen bagefter."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Effektmåler for varmepumpen: måler eller estimat",
               "heat_pump_thermal_power_source": "Termisk effektmåler for varmepumpen: måler eller estimat",
               "heat_meter_sees_dhw": "Varmemåling (måler eller flowsensor) omfatter varmt vand",
+              "heat_pump_cop_entity": "COP-sensor for varmepumpen (valgfri)",
+              "heat_pump_cop_source": "COP-sensor for varmepumpen: måler eller estimat",
+              "heat_pump_cop_sees_dhw": "COP-sensoren dækker varmt vand",
               "house_power_entity": "Effektmåler for hele huset (valgfri)"
             },
             "data_description": {
@@ -1386,6 +1391,9 @@
               "heat_pump_power_source": "Om effektmåleren er en rigtig måler eller et tal, som pumpen eller dens integration estimerer, f.eks. en \"Estimated Power Draw\"-sensor. Alle lærende træner på begge; kun målt varme over målt effekt vises og bedømmes som en målt COP. Auto læser en entitet, hvis id indeholder \"estimat\", som et estimat.",
               "heat_pump_thermal_power_source": "Om den termiske effektmåler er en rigtig varmemåler eller et tal, som pumpen eller dens integration estimerer, f.eks. en \"Estimated Heating Output\"-sensor. Et estimat træner de lærende, men giver aldrig en målt COP. Auto læser en entitet, hvis id indeholder \"estimat\", som et estimat.",
               "heat_meter_sees_dhw": "Slå kun til, hvis varmemålingen også måler den varme, der sendes til varmtvandsbeholderen: varmeenergimåleren, ellers den termiske effektmåler, ellers vandflowsensoren, placeret foran omskifterventilen. Slået fra registrerer kørsler med varmt vand ingen målt COP.",
+              "heat_pump_cop_entity": "En sensor med varmepumpens øjeblikkelige COP, f.eks. en hjælper, der dividerer en varmemålers aflæsning med en effektmålers. Det skal være COP lige nu, ikke et dagligt eller akkumuleret tal. Sat er den den eneste kilde, som den lærte COP-korrektion og helbredsovervågningen læser, foran enhver varmemåler; aflæsninger uden for 0,5 til 10 ignoreres. Kræver varmepumpens effektmåler eller en varmeenergimåler.",
+              "heat_pump_cop_source": "Om COP-sensoren beregnes ud fra rigtige målere eller er pumpens eget estimat. Et estimat træner stadig COP-korrektionen, men vurderes ikke som en målt COP. Auto læser en entitet, hvis id indeholder \"estimat\", som et estimat.",
+              "heat_pump_cop_sees_dhw": "Slå kun til, hvis COP-sensorens tal også dækker kørsler med varmt vand. Slået fra registrerer kørsler med varmt vand ingen målt COP. Ikke sat følger den varmeaflæsningens indstilling for varmt vand.",
               "house_power_entity": "Samlet forbrug ved måleren. En effekttarif afregnes på hele huset, ikke på varmepumpen alene, så uden denne er den spids, optimeringen undgår, kun en del af den virkelige."
             }
           },
@@ -1780,6 +1788,7 @@
       "dhw_window_too_short": "Et tidsrum for varmt vand er kortere end {min_window_minutes} minutter. Planen laves i trin på {min_window_minutes} minutter, så et kortere tidsrum ville gælde et helt trin, længere end angivet. Skal vandet være varmt til et bestemt tidspunkt, så start tidsrummet på kvarteret ved eller før det.",
       "freq_control_needs_number": "Styr skriver frekvensen gennem en number-entitet. Vælg en, eller behold tilstanden på observer: en frekvenssensor alene kan kun observeres.",
       "flow_meter_needs_probes": "En vandflowsensor kræver både varmepumpens sensor for fremløbstemperatur og for returtemperatur, på det samme vand. Sæt dem på varmepumpesiden, eller ryd flowsensoren.",
+      "cop_entity_needs_power": "En COP-sensor kræver varmepumpens effektmåler eller en varmeenergimåler for at vægte sine aflæsninger. Sæt en, eller ryd COP-sensoren.",
       "house_flow_meter_needs_probes": "En flowsensor for huskredsen kræver både huskredsens sensor for fremløbstemperatur og for returtemperatur, på det samme vand. Sæt dem, eller ryd flowsensoren for huskredsen.",
       "house_flow_meter_direct_slab": "En flowsensor for huskredsen kan ikke bruges, hvor gulvet tager tankvand forbi ventilen: kun radiatorernes vand ville passere den. Ryd flowsensoren for huskredsen.",
       "silent_mode_window_too_short": "Et tidsrum for lydsvag tilstand er kortere end {min_window_minutes} minutter. Planen laves i trin på {min_window_minutes} minutter, så et kortere tidsrum kan falde mellem to trin og aldrig træde i kraft.",
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 493dd55fd8..b7e5978433 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "COP-Verlust der Wärmepumpe bei maximaler Leistung",
           "heat_pump_cop_map": "Leistungskennfeld der Wärmepumpe (COP)",
           "heat_pump_cop_map_includes_defrost": "Die Werte des Kennfelds enthalten das Abtauen",
+          "cop_learning_enabled": "COP-Korrektur aus Messungen lernen",
           "after_save": "Nach dem Speichern"
         },
         "data_description": {
@@ -1214,6 +1215,7 @@
           "heat_pump_cop_partload_derate": "Anteil der Effizienz, der beim Betrieb mit maximaler statt minimaler Leistung verloren geht, als Bruchteil (0,1 = 10 %). Größere Wärmeströme erfordern größere Temperaturdifferenzen an den Wärmetauschern. 0 lässt die Leistung aus dem COP heraus; typische Luft-Wasser-Geräte verlieren 0,05 bis 0,15. Ein Wärmemengenzähler ist nicht nötig. Halte den Wert unter Spanne / (Spanne + maximale Leistung), wobei die Spanne maximale minus minimale Leistung ist, sonst würde die Wärme bei steigender Leistung sinken.",
           "heat_pump_cop_map": "Optional. Ersetzt die Kurve der Nenn-COP durch die eigenen Werte Ihrer Wärmepumpe. Erste Zeile: Außentemperaturen in °C. Danach eine Zeile je Vorlauftemperatur: die Vorlauftemperatur in °C, dann der COP bei jeder Außentemperatur. Trennen Sie mit Leerzeichen, Tabulatoren oder Semikolons. Leer verwendet die Nenn-COP. Eine Änderung des Kennfelds startet die gelernte COP-Korrektur neu.",
           "heat_pump_cop_map_includes_defrost": "Ein, wenn die Werte die Abtauverluste bereits enthalten, wie Tabellen nach EN 14511 und gemessene Werte; dann wird der gelernte Abtauverlust nicht zusätzlich angewendet. Aus für eine Tabelle im stationären Betrieb.",
+          "cop_learning_enabled": "Standardmäßig ein: Die COP, mit der der Plan rechnet, wird um einen Faktor korrigiert, der aus dem Leistungsmesser, einem Wärmezähler oder einem COP-Sensor gelernt wird. Aus wird nichts gelernt und der Plan verwendet Ihr Kennfeld oder die Nenn-COP mit der eingestellten COP-Skala; erneut eingeschaltet beginnt das Lernen von vorn.",
           "after_save": "Das Speichern wirkt sofort; hier wählst du, wohin der Dialog als Nächstes führt."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Leistungsmesser der Wärmepumpe: Messung oder Schätzung",
               "heat_pump_thermal_power_source": "Thermischer Leistungsmesser der Wärmepumpe: Messung oder Schätzung",
               "heat_meter_sees_dhw": "Der Wärmewert (Zähler oder Durchflusssensor) schließt Warmwasser ein",
+              "heat_pump_cop_entity": "COP-Sensor der Wärmepumpe (optional)",
+              "heat_pump_cop_source": "COP-Sensor der Wärmepumpe: Messung oder Schätzung",
+              "heat_pump_cop_sees_dhw": "Der COP-Sensor schließt Warmwasser ein",
               "house_power_entity": "Leistungsmesser des ganzen Hauses (optional)"
             },
             "data_description": {
@@ -1386,6 +1391,9 @@
               "heat_pump_power_source": "Ob der Leistungsmesser ein echter Zähler ist oder ein Wert, den die Pumpe oder ihre Integration schätzt, etwa ein Sensor „Estimated Power Draw“. Alles Lernen trainiert mit beiden; nur gemessene Wärme über gemessener Leistung wird als gemessene COP angezeigt und bewertet. Auto liest eine Entität, deren ID „estimat“ enthält, als Schätzung.",
               "heat_pump_thermal_power_source": "Ob der thermische Leistungsmesser ein echter Wärmemengenzähler ist oder ein Wert, den die Pumpe oder ihre Integration schätzt, etwa ein Sensor „Estimated Heating Output“. Eine Schätzung trainiert das Lernen, ergibt aber nie eine gemessene COP. Auto liest eine Entität, deren ID „estimat“ enthält, als Schätzung.",
               "heat_meter_sees_dhw": "Nur einschalten, wenn der Wärmewert auch die Wärme für den Warmwasserspeicher erfasst: der Wärmemengenzähler, sonst der thermische Leistungsmesser, sonst der Wasserdurchflusssensor, vor dem Umschaltventil eingebaut. Ausgeschaltet erhalten Warmwasserläufe keine gemessene COP.",
+              "heat_pump_cop_entity": "Ein Sensor mit der momentanen COP der Wärmepumpe, etwa ein Helfer, der den Wert eines Wärmemengenzählers durch den eines Leistungsmessers teilt. Er muss die COP in diesem Moment liefern, keinen Tages- oder kumulierten Wert. Gesetzt ist er die einzige Quelle, die die gelernte COP-Korrektur und die Zustandsüberwachung lesen, vor jedem Wärmezähler; Werte außerhalb von 0,5 bis 10 werden ignoriert. Benötigt den Leistungsmesser der Wärmepumpe oder einen Wärmemengenzähler.",
+              "heat_pump_cop_source": "Ob der COP-Sensor aus echten Zählern berechnet wird oder die eigene Schätzung der Pumpe ist. Eine Schätzung trainiert die COP-Korrektur trotzdem, wird aber nicht als gemessene COP bewertet. Auto liest eine Entität, deren ID „estimat“ enthält, als Schätzung.",
+              "heat_pump_cop_sees_dhw": "Nur einschalten, wenn der Wert des COP-Sensors auch Warmwasserläufe abdeckt. Ausgeschaltet erhalten Warmwasserläufe keine gemessene COP. Nicht gesetzt folgt er der Warmwassereinstellung des Wärmewerts.",
               "house_power_entity": "Gesamtverbrauch am Zähler. Ein Leistungstarif wird auf das ganze Haus berechnet, nicht nur auf die Wärmepumpe; ohne dies ist die Spitze, die der Optimierer vermeidet, nur ein Teil der echten."
             }
           },
@@ -1780,6 +1788,7 @@
       "dhw_window_too_short": "Ein Warmwasser-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher würde ein kürzeres Fenster einen ganzen Schritt gelten, länger als eingegeben. Für Warmwasser zu einer festen Uhrzeit das Fenster zur Viertelstunde zu oder vor ihr beginnen lassen.",
       "freq_control_needs_number": "Steuern schreibt die Frequenz über eine Number-Entität. Wähle eine aus oder belasse den Modus auf Beobachten: Ein Frequenzsensor allein kann nur beobachtet werden.",
       "flow_meter_needs_probes": "Ein Wasserdurchflusssensor braucht beide Vor- und Rücklauftemperaturfühler der Wärmepumpe am selben Wasser. Lege sie auf der Wärmepumpen-Seite fest oder entferne den Durchflusssensor.",
+      "cop_entity_needs_power": "Ein COP-Sensor braucht den Leistungsmesser der Wärmepumpe oder einen Wärmemengenzähler, um seine Werte zu gewichten. Lege einen fest oder entferne den COP-Sensor.",
       "house_flow_meter_needs_probes": "Ein Durchflusssensor des Hauskreises braucht beide Vor- und Rücklauftemperaturfühler des Hauskreises am selben Wasser. Lege sie fest oder entferne den Durchflusssensor des Hauskreises.",
       "house_flow_meter_direct_slab": "Ein Durchflusssensor des Hauskreises ist nicht nutzbar, wenn der Fußboden Speicherwasser am Ventil vorbei erhält: nur das Wasser der Heizkörper flösse hindurch. Entferne den Durchflusssensor des Hauskreises.",
       "silent_mode_window_too_short": "Ein Flüstermodus-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index c1714782de..ad1c5534ff 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "Heat pump COP loss at max power",
           "heat_pump_cop_map": "Heat pump performance map (COP)",
           "heat_pump_cop_map_includes_defrost": "The map's values include defrost",
+          "cop_learning_enabled": "Learn the COP correction from measurements",
           "after_save": "After saving"
         },
         "data_description": {
@@ -1214,6 +1215,7 @@
           "heat_pump_cop_partload_derate": "Share of efficiency lost running at max power rather than min power, as a fraction (0.1 = 10 %). Larger heat flows need larger temperature differences across the heat exchangers. 0 leaves power out of the COP; typical air-to-water units lose 0.05 to 0.15. A heat meter is not needed. Keep it below band / (band + max power), band being max minus min power, or heat would fall as power rises.",
           "heat_pump_cop_map": "Optional. Replaces the nominal COP curve with your heat pump's own figures. First line: outdoor temperatures in °C. Then one line per supply temperature: the supply °C, then the COP at each outdoor temperature. Separate with spaces, tabs or semicolons. Empty uses the nominal COP. Changing the map restarts the learned COP correction.",
           "heat_pump_cop_map_includes_defrost": "On when the figures already carry defrost losses, as EN 14511 tables and measured figures do; then the learned defrost loss is not applied on top. Off for a steady-state table.",
+          "cop_learning_enabled": "On by default: the COP the plan uses is corrected by a factor learned from the power meter, a heat meter or a COP sensor. Off, nothing is learned and the plan uses your map or the nominal COP at the configured COP scale; turning it back on starts the learning again.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Heat pump power meter: meter or estimate",
               "heat_pump_thermal_power_source": "Heat pump thermal power meter: meter or estimate",
               "heat_meter_sees_dhw": "Heat reading (meter or flow sensor) covers hot water",
+              "heat_pump_cop_entity": "Heat pump COP sensor (optional)",
+              "heat_pump_cop_source": "Heat pump COP sensor: meter or estimate",
+              "heat_pump_cop_sees_dhw": "COP sensor covers hot water",
               "house_power_entity": "Whole-house power meter (optional)"
             },
             "data_description": {
@@ -1386,6 +1391,9 @@
               "heat_pump_power_source": "Whether the power meter is a real meter or a figure the pump or its integration estimates, such as an \"Estimated Power Draw\" sensor. Every learner trains on either; only metered heat over metered power is shown and graded as a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
               "heat_pump_thermal_power_source": "Whether the thermal power meter is a real heat meter or a figure the pump or its integration estimates, such as an \"Estimated Heating Output\" sensor. An estimate trains the learners but never makes a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
               "heat_meter_sees_dhw": "Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, hot-water runs record no measured COP.",
+              "heat_pump_cop_entity": "A sensor carrying the heat pump's instantaneous COP, such as a helper dividing a heat meter's reading by a power meter's. It must be the COP right now, not a daily or cumulative figure. Set, it is the only source the learned COP correction and the health watch read, ahead of any heat meter; readings outside 0.5 to 10 are ignored. Needs the heat pump power meter or a heat energy meter.",
+              "heat_pump_cop_source": "Whether the COP sensor is computed from real meters or is the pump's own estimate. An estimate still trains the COP correction but is not graded as a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
+              "heat_pump_cop_sees_dhw": "Turn on only if the COP sensor's figure also covers hot-water runs. Off, hot-water runs record no measured COP. Unset, it follows the heat reading's hot-water setting.",
               "house_power_entity": "Total consumption at the meter. A capacity tariff is billed on the whole house, not on the heat pump alone, so without this the peak the optimizer avoids is only part of the real one."
             }
           },
@@ -1780,6 +1788,7 @@
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame would apply for a whole step, longer than typed. For hot water by a set time, start the frame on the quarter hour at or before it.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
       "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
+      "cop_entity_needs_power": "A COP sensor needs the heat pump power meter or a heat energy meter to weigh its readings. Set one, or clear the COP sensor.",
       "house_flow_meter_needs_probes": "A house circuit flow sensor needs both house supply and return temperature sensors, on the same water. Set them, or clear the house flow sensor.",
       "house_flow_meter_direct_slab": "A house circuit flow sensor cannot be used where the floor takes tank water past the valve: only the radiators' water would pass it. Clear the house flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
diff --git a/custom_components/heatpump_optimizer/translations/fi.json b/custom_components/heatpump_optimizer/translations/fi.json
index 2848fa01d5..e79ef85ae9 100644
--- a/custom_components/heatpump_optimizer/translations/fi.json
+++ b/custom_components/heatpump_optimizer/translations/fi.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "Lämpöpumpun COP-menetys enimmäisteholla",
           "heat_pump_cop_map": "Lämpöpumpun suorituskykykartta (COP)",
           "heat_pump_cop_map_includes_defrost": "Kartan arvot sisältävät sulatuksen",
+          "cop_learning_enabled": "Opi COP-korjaus mittauksista",
           "after_save": "Tallennuksen jälkeen"
         },
         "data_description": {
@@ -1212,8 +1213,9 @@
           "heat_pump_min_power": "Pienin sähköteho, jolla pumppu voi toimia ilman jatkuvaa päälle- ja poiskytkeytymistä.",
           "compressor_modulation": "Voiko kompressori käydä yllä olevan vähimmäistehon alla. Päälle/pois: jokainen suunniteltu askel on joko pois tai vähimmäis- ja enimmäistehon välillä, ja lämmin vesi ja tilalämmitys jakavat saman kompressorin. Modulointi: vähimmäistehon alapuolinen taso suunnitellaan keskiarvona, jonka pumppu saavuttaa käymällä osan askeleesta. Automaattinen päättää yhdistetyistä entiteeteistä: virtakytkin sekä asetusarvo ilman taajuusentiteettiä lasketaan päälle/pois-tyypiksi, kaikki muu moduloivaksi.",
           "heat_pump_cop_partload_derate": "Osuus hyötysuhteesta, joka menetetään käytettäessä enimmäistehoa vähimmäistehon sijaan, osuutena (0,1 = 10 %). Suuremmat lämpövirrat vaativat suurempia lämpötilaeroja lämmönsiirtimissä. 0 jättää tehon COP:n ulkopuolelle; tyypilliset ilma-vesiyksiköt menettävät 0,05–0,15. Lämpömittaria ei tarvita. Pidä se alle arvon alue / (alue + enimmäisteho), jossa alue on enimmäis- miinus vähimmäisteho, tai lämpö putoaisi tehon noustessa.",
-          "heat_pump_cop_map": "Valinnainen. Korvaa nimellis-COP-käyrän lämpöpumppusi omilla luvuilla. Ensimmäinen rivi: ulkolämpötilat °C:na. Sitten yksi rivi kutakin menoveden lämpötilaa kohti: menoveden °C, sitten COP kullakin ulkolämpötilalla. Erota välilyönneillä, sarkaimilla tai puolipisteillä. Tyhjänä käytetään nimellis-COP:ta. Kartan muuttaminen nollaa opitun COP-korjauksen.",
+          "heat_pump_cop_map": "Valinnainen. Korvaa nimellis-COP-käyrän lämpöpumppusi omilla luvuilla. Ensimmäinen rivi: ulkolämpötilat °C:na. Sitten yksi rivi kutakin menoveden lämpötilaa kohti: menoveden °C, sitten COP kullakin ulkolämpötilalla. Erota välilyönneillä, sarkaimilla tai puolipisteillä. Tyhjänä käytetään nimellis-COP:ia. Kartan muuttaminen nollaa opitun COP-korjauksen.",
           "heat_pump_cop_map_includes_defrost": "Päällä, kun luvut sisältävät jo sulatushäviöt, kuten EN 14511 -taulukot ja mitatut luvut; silloin opittua sulatushäviötä ei sovelleta niiden päälle. Pois vakaan tilan taulukolle.",
+          "cop_learning_enabled": "Oletuksena päällä: suunnitelman käyttämää COP:ia korjataan kertoimella, joka opitaan tehomittarista, lämpömittarista tai COP-anturista. Pois päältä mitään ei opita, ja suunnitelma käyttää karttaasi tai nimellistä COP:ia määritetyllä COP-skaalalla; kun se kytketään takaisin päälle, oppiminen alkaa alusta.",
           "after_save": "Tallennus kirjoitetaan heti; tämä valitsee, minne dialogi siirtyy seuraavaksi."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Lämpöpumpun tehomittari: mittari vai arvio",
               "heat_pump_thermal_power_source": "Lämpöpumpun lämpötehomittari: mittari vai arvio",
               "heat_meter_sees_dhw": "Lämpölukema (mittari tai virtausanturi) kattaa lämpimän veden",
+              "heat_pump_cop_entity": "Lämpöpumpun COP-anturi (valinnainen)",
+              "heat_pump_cop_source": "Lämpöpumpun COP-anturi: mittari vai arvio",
+              "heat_pump_cop_sees_dhw": "COP-anturi kattaa käyttöveden",
               "house_power_entity": "Koko talon tehomittari (valinnainen)"
             },
             "data_description": {
@@ -1384,8 +1389,11 @@
               "heat_pump_power_entity": "Todellinen sähkönotto. Ilman sitä integraatio tietää vain sen, mitä se pumpulta pyysi. Sen kanssa hyötysuhde tulee mitattavaksi, ennustetuille kustannuksille saadaan todellinen vastine, johon verrata, ja puukattila voidaan tunnistaa luotettavasti. Watit ja kilowatit toimivat molemmat.",
               "heat_pump_thermal_power_entity": "Lämpöpumpun tuottama lämpö lämpömittarista, watteina tai kilowatteina. Tehomittarin kanssa se tekee hyötysuhteesta havainnon eikä päättelyn, ja talon lämpöhäviön oppija ja kapasiteettikäyrä lukevat todella tuotetun lämmön. Kun asetettu, sitä käytetään vesivirtausanturin sijaan.",
               "heat_pump_power_source": "Onko tehomittari todellinen mittari vai luku, jonka pumppu tai sen integraatio arvioi, kuten \"Estimated Power Draw\" -anturi. Jokainen oppija kouluttautuu kummallakin; vain mitattu lämpö mitatun tehon yli näytetään ja arvioidaan mitattuna COP:na. Auto lukee entiteetin, jonka tunnus sisältää \"estimat\", arviona.",
-              "heat_pump_thermal_power_source": "Onko lämpötehomittari todellinen lämpömittari vai luku, jonka pumppu tai sen integraatio arvioi, kuten \"Estimated Heating Output\" -anturi. Arvio kouluttaa oppijoita mutta ei koskaan tee mitattua COP:ta. Auto lukee entiteetin, jonka tunnus sisältää \"estimat\", arviona.",
-              "heat_meter_sees_dhw": "Ota käyttöön vain, jos lämpölukema mittaa myös käyttövesivaraajaan lähetetyn lämmön: lämpöenergiamittari, muuten lämpötehomittari, muuten vesivirtausanturi, sijoitettuna kääntöventtiilin eteen. Pois päältä lämpimän veden ajot eivät tallenna mitattua COP:ta.",
+              "heat_pump_thermal_power_source": "Onko lämpötehomittari todellinen lämpömittari vai luku, jonka pumppu tai sen integraatio arvioi, kuten \"Estimated Heating Output\" -anturi. Arvio kouluttaa oppijoita mutta ei koskaan tee mitattua COP:ia. Auto lukee entiteetin, jonka tunnus sisältää \"estimat\", arviona.",
+              "heat_meter_sees_dhw": "Ota käyttöön vain, jos lämpölukema mittaa myös käyttövesivaraajaan lähetetyn lämmön: lämpöenergiamittari, muuten lämpötehomittari, muuten vesivirtausanturi, sijoitettuna kääntöventtiilin eteen. Pois päältä lämpimän veden ajot eivät tallenna mitattua COP:ia.",
+              "heat_pump_cop_entity": "Anturi, joka kertoo lämpöpumpun hetkellisen COP:n, esimerkiksi apuri, joka jakaa lämpömittarin lukeman tehomittarin lukemalla. Sen on oltava COP juuri nyt, ei päivittäinen tai kertynyt luku. Asetettuna se on ainoa lähde, jota opittu COP-korjaus ja kunnonvalvonta lukevat, ennen mitään lämpömittaria; välin 0,5–10 ulkopuoliset lukemat ohitetaan. Vaatii lämpöpumpun tehomittarin tai lämpöenergiamittarin.",
+              "heat_pump_cop_source": "Lasketaanko COP-anturin arvo todellisista mittareista vai onko se pumpun oma arvio. Arvio opettaa yhä COP-korjausta, mutta sitä ei arvioida mitattuna COP:na. Automaattinen tulkitsee arvioksi entiteetin, jonka tunnus sisältää \"estimat\".",
+              "heat_pump_cop_sees_dhw": "Kytke päälle vain, jos COP-anturin luku kattaa myös käyttövesiajot. Pois päältä käyttövesiajot eivät kirjaa mitattua COP:ia. Asettamattomana se noudattaa lämpölukeman käyttövesiasetusta.",
               "house_power_entity": "Kokonaiskulutus mittarilla. Tehotariffi laskutetaan koko talosta, ei pelkästä lämpöpumpusta, joten ilman tätä optimoijan välttämä huippu on vain osa todellisesta."
             }
           },
@@ -1780,6 +1788,7 @@
       "dhw_window_too_short": "Lämpimän veden aikajakso on lyhyempi kuin {min_window_minutes} minuuttia. Suunnitelma tehdään {min_window_minutes} minuutin askelin, joten lyhyempi jakso olisi voimassa koko askeleen, pidempään kuin annettu. Jos lämmintä vettä tarvitaan tiettyyn aikaan, aloita jakso sitä edeltävältä tai samalta varttitunnilta.",
       "freq_control_needs_number": "Ohjaus kirjoittaa taajuuden numeroentiteetin kautta. Valitse sellainen tai pidä tila arvossa Tarkkaile: pelkkää taajuusanturia voi vain tarkkailla.",
       "flow_meter_needs_probes": "Vesivirtausanturi tarvitsee sekä lämpöpumpun menoveden että paluuveden lämpötila-anturit samalle vedelle. Aseta ne lämpöpumppusivulla tai tyhjennä virtausanturi.",
+      "cop_entity_needs_power": "COP-anturi tarvitsee lämpöpumpun tehomittarin tai lämpöenergiamittarin lukemiensa painottamiseen. Aseta jompikumpi tai tyhjennä COP-anturi.",
       "house_flow_meter_needs_probes": "Talon lämmityspiirin virtausanturi tarvitsee sekä talon lämmityspiirin menoveden että paluuveden lämpötila-anturit samalle vedelle. Aseta ne tai tyhjennä talon lämmityspiirin virtausanturi.",
       "house_flow_meter_direct_slab": "Talon lämmityspiirin virtausanturia ei voi käyttää, kun lattia ottaa varaajan vettä venttiilin ohi: vain patterien vesi kulkisi sen läpi. Tyhjennä talon lämmityspiirin virtausanturi.",
       "silent_mode_window_too_short": "Äänettömän tilan aikajakso on lyhyempi kuin {min_window_minutes} minuuttia. Suunnitelma tehdään {min_window_minutes} minuutin askelin, joten lyhyempi jakso voi jäädä kahden askeleen väliin eikä koskaan tulla voimaan.",
diff --git a/custom_components/heatpump_optimizer/translations/nb.json b/custom_components/heatpump_optimizer/translations/nb.json
index aeeb538c66..502cd04bff 100644
--- a/custom_components/heatpump_optimizer/translations/nb.json
+++ b/custom_components/heatpump_optimizer/translations/nb.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "Tap i varmepumpens COP ved maks effekt",
           "heat_pump_cop_map": "Ytelseskart for varmepumpen (COP)",
           "heat_pump_cop_map_includes_defrost": "Kartets verdier inkluderer avriming",
+          "cop_learning_enabled": "Lær COP-korreksjonen fra målinger",
           "after_save": "Etter lagring"
         },
         "data_description": {
@@ -1214,6 +1215,7 @@
           "heat_pump_cop_partload_derate": "Andelen effektivitet som går tapt ved å kjøre på maks effekt i stedet for minste effekt, som en brøk (0,1 = 10 %). Større varmestrømmer krever større temperaturforskjeller over varmevekslerne. 0 holder effekt utenfor COP-en; typiske luft-til-vann-enheter taper 0,05 til 0,15. En varmemåler trengs ikke. Hold den under bånd / (bånd + maks effekt), der bånd er maks minus minste effekt, ellers ville varmen falle når effekten stiger.",
           "heat_pump_cop_map": "Valgfritt. Erstatter den nominelle COP-kurven med varmepumpens egne tall. Første linje: utetemperaturer i °C. Deretter én linje per turtemperatur: turtemperaturen i °C, så COP ved hver utetemperatur. Skill med mellomrom, tabulatorer eller semikolon. Tomt bruker nominell COP. Endring av kartet starter den lærte COP-korreksjonen på nytt.",
           "heat_pump_cop_map_includes_defrost": "På når tallene allerede inneholder avrimingstap, slik EN 14511-tabeller og målte tall gjør; da brukes ikke det lærte avrimingstapet i tillegg. Av for en tabell for stasjonær drift.",
+          "cop_learning_enabled": "På som standard: COP-en planen bruker, korrigeres med en faktor lært fra effektmåleren, en varmemåler eller en COP-sensor. Av læres ingenting, og planen bruker kartet ditt eller nominell COP ved den konfigurerte COP-skalaen; slås den på igjen, starter læringen på nytt.",
           "after_save": "Lagring skrives umiddelbart; dette velger hvor dialogen går videre."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Effektmåler for varmepumpen: måler eller anslag",
               "heat_pump_thermal_power_source": "Termisk effektmåler for varmepumpen: måler eller anslag",
               "heat_meter_sees_dhw": "Varmeavlesningen (måler eller strømningssensor) dekker varmtvann",
+              "heat_pump_cop_entity": "COP-sensor for varmepumpen (valgfri)",
+              "heat_pump_cop_source": "COP-sensor for varmepumpen: måler eller estimat",
+              "heat_pump_cop_sees_dhw": "COP-sensoren dekker varmtvann",
               "house_power_entity": "Effektmåler for hele huset (valgfritt)"
             },
             "data_description": {
@@ -1386,6 +1391,9 @@
               "heat_pump_power_source": "Om effektmåleren er en ekte måler eller et tall pumpen eller dens integrasjon anslår, for eksempel en \"Estimated Power Draw\"-sensor. Alle lærere trener på begge; bare målt varme over målt effekt vises og vurderes som en målt COP. Auto leser en entitet hvis id inneholder \"estimat\" som et anslag.",
               "heat_pump_thermal_power_source": "Om den termiske effektmåleren er en ekte varmemåler eller et tall pumpen eller dens integrasjon anslår, for eksempel en \"Estimated Heating Output\"-sensor. Et anslag trener lærerne, men gir aldri en målt COP. Auto leser en entitet hvis id inneholder \"estimat\" som et anslag.",
               "heat_meter_sees_dhw": "Slå på bare hvis varmeavlesningen også måler varmen som sendes til varmtvannstanken: varmeenergimåleren, ellers den termiske effektmåleren, ellers vannstrømsensoren, plassert foran omkoblingsventilen. Av registrerer varmtvannskjøringer ingen målt COP.",
+              "heat_pump_cop_entity": "En sensor med varmepumpens øyeblikkelige COP, for eksempel en hjelper som deler en varmemålers avlesning på en effektmålers. Det må være COP akkurat nå, ikke et daglig eller akkumulert tall. Når den er satt, er den den eneste kilden den lærte COP-korreksjonen og helseovervåkingen leser, foran enhver varmemåler; avlesninger utenfor 0,5 til 10 ignoreres. Krever varmepumpens effektmåler eller en varmeenergimåler.",
+              "heat_pump_cop_source": "Om COP-sensoren beregnes fra ekte målere eller er pumpens eget estimat. Et estimat trener fortsatt COP-korreksjonen, men vurderes ikke som en målt COP. Auto leser en entitet hvis id inneholder \"estimat\", som et estimat.",
+              "heat_pump_cop_sees_dhw": "Slå på bare hvis COP-sensorens tall også dekker varmtvannskjøringer. Av registrerer varmtvannskjøringer ingen målt COP. Ikke satt følger den varmeavlesningens varmtvannsinnstilling.",
               "house_power_entity": "Totalt forbruk ved måleren. En kapasitetstariff faktureres for hele huset, ikke for varmepumpen alene, så uten dette er toppen optimalisereren unngår bare en del av den virkelige."
             }
           },
@@ -1780,6 +1788,7 @@
       "dhw_window_too_short": "Et varmtvannstidsrom er kortere enn {min_window_minutes} minutter. Planen lages i trinn på {min_window_minutes} minutter, så et kortere tidsrom ville gjelde et helt trinn, lenger enn angitt. For varmtvann til et bestemt tidspunkt, start tidsrommet på kvarteret ved eller før det.",
       "freq_control_needs_number": "Styr skriver frekvensen gjennom en number-entitet. Velg en, eller la modusen stå på observer: en frekvenssensor alene kan bare observeres.",
       "flow_meter_needs_probes": "En vannstrømsensor trenger begge varmepumpens sensorer for tur- og returtemperatur, på samme vann. Sett dem på varmepumpesiden, eller fjern vannstrømsensoren.",
+      "cop_entity_needs_power": "En COP-sensor trenger varmepumpens effektmåler eller en varmeenergimåler for å vekte avlesningene sine. Sett en, eller tøm COP-sensoren.",
       "house_flow_meter_needs_probes": "En vannstrømsensor for huskretsen trenger både huskretsens sensor for tur- og returtemperatur, på samme vann. Sett dem, eller fjern vannstrømsensoren for huskretsen.",
       "house_flow_meter_direct_slab": "En vannstrømsensor for huskretsen kan ikke brukes der gulvet tar tankvann forbi ventilen: bare radiatorenes vann ville passere den. Fjern vannstrømsensoren for huskretsen.",
       "silent_mode_window_too_short": "Et tidsrom for stille modus er kortere enn {min_window_minutes} minutter. Planen lages i trinn på {min_window_minutes} minutter, så et kortere tidsrom kan falle mellom to trinn og aldri tre i kraft.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 7a6d27df1b..5b2dfeffe0 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -1200,6 +1200,7 @@
           "heat_pump_cop_partload_derate": "Värmepumpens COP-förlust vid maxeffekt",
           "heat_pump_cop_map": "Värmepumpens prestandakarta (COP)",
           "heat_pump_cop_map_includes_defrost": "Kartans värden inkluderar avfrostning",
+          "cop_learning_enabled": "Lär COP-korrigeringen från mätningar",
           "after_save": "Efter sparande"
         },
         "data_description": {
@@ -1214,6 +1215,7 @@
           "heat_pump_cop_partload_derate": "Andel av verkningsgraden som går förlorad vid maxeffekt jämfört med mineffekt, som bråkdel (0,1 = 10 %). Större värmeflöden kräver större temperaturskillnad över värmeväxlarna. 0 låter effekten vara utan inverkan på COP; vanliga luft/vatten-pumpar förlorar 0,05 till 0,15. Ingen värmemätare behövs. Håll den under band / (band + maxeffekt), där bandet är max- minus mineffekt, annars sjunker värmen när effekten stiger.",
           "heat_pump_cop_map": "Valfritt. Ersätter kurvan för nominell COP med din värmepumps egna värden. Första raden: utetemperaturer i °C. Sedan en rad per framledningstemperatur: framledningstemperaturen i °C, sedan COP vid varje utetemperatur. Separera med mellanslag, tabbar eller semikolon. Tomt använder nominell COP. En ändrad karta startar om den inlärda COP-korrigeringen.",
           "heat_pump_cop_map_includes_defrost": "På när värdena redan innehåller avfrostningsförluster, som tabeller enligt EN 14511 och uppmätta värden gör; då läggs den inlärda avfrostningsförlusten inte till ovanpå. Av för en tabell vid stationär drift.",
+          "cop_learning_enabled": "På som standard: den COP planen använder korrigeras med en faktor som lärs från effektmätaren, en värmemätare eller en COP-givare. Av lärs ingenting och planen använder din karta eller nominell COP vid den inställda COP-skalan; slås den på igen börjar inlärningen om.",
           "after_save": "Sparandet slår igenom direkt; detta val avgör vart dialogen går näst."
         }
       },
@@ -1376,6 +1378,9 @@
               "heat_pump_power_source": "Värmepumpens effektmätare: mätare eller uppskattning",
               "heat_pump_thermal_power_source": "Värmepumpens värmeeffektmätare: mätare eller uppskattning",
               "heat_meter_sees_dhw": "Värmeavläsningen (mätare eller flödesgivare) omfattar varmvatten",
+              "heat_pump_cop_entity": "Värmepumpens COP-givare (valfri)",
+              "heat_pump_cop_source": "Värmepumpens COP-givare: mätare eller uppskattning",
+              "heat_pump_cop_sees_dhw": "COP-givaren omfattar varmvatten",
               "house_power_entity": "Effektmätare för hela huset (valfritt)"
             },
             "data_description": {
@@ -1386,6 +1391,9 @@
               "heat_pump_power_source": "Om effektmätaren är en verklig mätare eller ett värde som pumpen eller dess integration uppskattar, till exempel en sensor för \"Estimated Power Draw\". All inlärning tränar på båda; bara uppmätt värme genom uppmätt effekt visas och betygsätts som uppmätt COP. Auto läser en entitet vars id innehåller \"estimat\" som en uppskattning.",
               "heat_pump_thermal_power_source": "Om värmeeffektmätaren är en verklig värmemätare eller ett värde som pumpen eller dess integration uppskattar, till exempel en sensor för \"Estimated Heating Output\". En uppskattning tränar inlärningen men ger aldrig en uppmätt COP. Auto läser en entitet vars id innehåller \"estimat\" som en uppskattning.",
               "heat_meter_sees_dhw": "Slå på bara om värmeavläsningen även mäter värmen till varmvattenberedaren: värmemängdsmätaren, annars värmeeffektmätaren, annars flödesgivaren, placerad före växelventilen. Avstängd ger varmvattenkörningar ingen uppmätt COP.",
+              "heat_pump_cop_entity": "En givare med värmepumpens momentana COP, till exempel en hjälpare som delar en värmemätares avläsning med en effektmätares. Den måste vara COP just nu, inte ett dygns- eller ackumulerat värde. Angiven är den den enda källa som den inlärda COP-korrigeringen och hälsobevakningen läser, före varje värmemätare; avläsningar utanför 0,5 till 10 ignoreras. Kräver värmepumpens effektmätare eller en värmemängdsmätare.",
+              "heat_pump_cop_source": "Om COP-givaren beräknas från verkliga mätare eller är pumpens egen uppskattning. En uppskattning tränar ändå COP-korrigeringen men bedöms inte som uppmätt COP. Auto läser en entitet vars id innehåller \"estimat\" som en uppskattning.",
+              "heat_pump_cop_sees_dhw": "Slå på bara om COP-givarens värde även omfattar varmvattenkörningar. Avstängd ger varmvattenkörningar ingen uppmätt COP. Ej angiven följer den värmeavläsningens varmvatteninställning.",
               "house_power_entity": "Total förbrukning vid mätaren. Effekttariff debiteras på hela huset, inte bara på värmepumpen, så utan denna är den topp optimeraren undviker bara en del av den verkliga."
             }
           },
@@ -1778,6 +1786,7 @@
       "dhw_window_too_short": "En varmvattenperiod är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så en kortare period skulle gälla ett helt steg, längre än angivet. För varmvatten till en viss tid, börja perioden på kvarten vid eller före den.",
       "freq_control_needs_number": "Styrning skriver frekvensen via en number-entitet. Välj en, eller behåll läget observera: en frekvenssensor ensam kan bara observeras.",
       "flow_meter_needs_probes": "En flödesgivare behöver både värmepumpens framlednings- och returgivare, på samma vatten. Ange dem på värmepumpssidan, eller töm flödesgivaren.",
+      "cop_entity_needs_power": "En COP-givare behöver värmepumpens effektmätare eller en värmemängdsmätare för att väga sina avläsningar. Ange en, eller töm COP-givaren.",
       "house_flow_meter_needs_probes": "En flödesgivare för huskretsen behöver både huskretsens framlednings- och returgivare, på samma vatten. Ange dem, eller töm flödesgivaren för huskretsen.",
       "house_flow_meter_direct_slab": "En flödesgivare för huskretsen kan inte användas där golvet tar tankvatten förbi ventilen: bara radiatorernas vatten skulle passera den. Töm flödesgivaren för huskretsen.",
       "silent_mode_window_too_short": "Ett tidsfönster för tyst läge är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så ett kortare fönster kan hamna mellan två steg och aldrig få effekt.",
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 8698169f6d..2a3d28276e 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -104,6 +104,7 @@ const STRINGS = {
     "health.input_heat_pump_backup_heater_entity": "Space backup heater",
     "health.input_heat_pump_duty_entity": "Duty under way",
     "health.input_heat_pump_capacity_limited_entity": "Capacity limited (night mode)",
+    "health.input_heat_pump_cop_entity": "Heat pump COP sensor",
     "health.input_heat_pump_defrost_entity": "Defrosting",
     "health.input_heat_pump_dhw_booster_entity": "Hot water tank booster",
     "health.input_heat_pump_energy_entity": "Heat pump energy meter",
@@ -204,6 +205,10 @@ const STRINGS = {
     "health.cop_reason_not_measurable": "COP cannot be measured on this install: it has no heat reading, and without one the efficiency shown is the model's own. A heat energy meter or a thermal power meter covering the heating circuit, hot water included, would measure it.",
     "health.cop_reason_estimated_inputs": "COP cannot be measured on this install: its power or heat reading is the pump's own estimate, so heat over power is the vendor model's COP. A real heat meter and power meter, the hot-water circuit included, would measure it.",
     "health.cop_reason_no_heat_reading": "The heat meter gave no usable reading in the interval.",
+    "health.cop_reason_sensor": "Measured by the COP sensor.",
+    "health.cop_reason_sensor_estimate": "COP cannot be measured on this install: the COP sensor is marked as the pump's own estimate. It still trains the efficiency correction. A COP computed from a real heat meter and power meter would measure it.",
+    "health.cop_reason_no_cop_reading": "The COP sensor gave no usable reading in the interval.",
+    "health.cop_reason_cop_learning_off": "Learning the COP correction is turned off in the options.",
     "health.cop_reason_awaiting_draw_evidence": "Waiting to see whether the power draw follows the plan.",
     "health.cop_reason_no_electric_meter": "Needs a power or energy meter on the heat pump.",
     "health.cop_reason_no_measured_power": "Waiting for a power reading from the heat pump.",
@@ -1059,6 +1064,7 @@ const STRINGS = {
     "health.input_heat_pump_backup_heater_entity": "Elpatron för värme",
     "health.input_heat_pump_duty_entity": "Pågående drift",
     "health.input_heat_pump_capacity_limited_entity": "Begränsad effekt (nattläge)",
+    "health.input_heat_pump_cop_entity": "Värmepumpens COP-givare",
     "health.input_heat_pump_defrost_entity": "Avfrostning",
     "health.input_heat_pump_dhw_booster_entity": "Elpatron i varmvattenberedaren",
     "health.input_heat_pump_energy_entity": "Energimätare för värmepumpen",
@@ -1159,6 +1165,10 @@ const STRINGS = {
     "health.cop_reason_not_measurable": "COP går inte att mäta i den här installationen: den saknar värmeavläsning, och utan en sådan är verkningsgraden modellens egen. En värmemängdsmätare eller värmeeffektmätare som omfattar värmekretsen, varmvattnet inräknat, skulle mäta den.",
     "health.cop_reason_estimated_inputs": "COP går inte att mäta i den här installationen: dess effekt- eller värmeavläsning är pumpens egen uppskattning, så värme genom effekt är tillverkarmodellens COP. En verklig värmemätare och effektmätare, varmvattenkretsen inräknad, skulle mäta den.",
     "health.cop_reason_no_heat_reading": "Värmemätaren gav ingen användbar avläsning under intervallet.",
+    "health.cop_reason_sensor": "Mätt med COP-givaren.",
+    "health.cop_reason_sensor_estimate": "COP går inte att mäta i den här installationen: COP-givaren är markerad som pumpens egen uppskattning. Den tränar ändå verkningsgradskorrigeringen. En COP beräknad från en verklig värmemätare och effektmätare skulle mäta den.",
+    "health.cop_reason_no_cop_reading": "COP-givaren gav ingen användbar avläsning under intervallet.",
+    "health.cop_reason_cop_learning_off": "Inlärningen av COP-korrigeringen är avstängd i inställningarna.",
     "health.cop_reason_awaiting_draw_evidence": "Väntar på att se om effektuttaget följer planen.",
     "health.cop_reason_no_electric_meter": "Behöver en effekt- eller energimätare på värmepumpen.",
     "health.cop_reason_no_measured_power": "Väntar på en effektavläsning från värmepumpen.",
@@ -1962,6 +1972,7 @@ const STRINGS = {
     "health.input_heat_pump_backup_heater_entity": "Zuheizer für Raumheizung",
     "health.input_heat_pump_duty_entity": "Laufender Betrieb",
     "health.input_heat_pump_capacity_limited_entity": "Leistung begrenzt (Nachtmodus)",
+    "health.input_heat_pump_cop_entity": "COP-Sensor der Wärmepumpe",
     "health.input_heat_pump_defrost_entity": "Abtauen",
     "health.input_heat_pump_dhw_booster_entity": "Heizstab im Warmwasserspeicher",
     "health.input_heat_pump_energy_entity": "Energiezähler der Wärmepumpe",
@@ -2059,6 +2070,10 @@ const STRINGS = {
     "health.cop_reason_not_measurable": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen: Es gibt keinen Wärmewert, und ohne ihn ist die angezeigte Effizienz die des Modells. Ein Wärmemengenzähler oder ein Wärmeleistungszähler am Heizkreis, Warmwasser eingeschlossen, würde sie messen.",
     "health.cop_reason_estimated_inputs": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen: Der Leistungs- oder Wärmewert ist die eigene Schätzung der Wärmepumpe, Wärme geteilt durch Leistung ist also die COP des Herstellermodells. Ein echter Wärmemengenzähler und Leistungszähler, Warmwasserkreis eingeschlossen, würde sie messen.",
     "health.cop_reason_no_heat_reading": "Der Wärmemengenzähler lieferte im Intervall keinen brauchbaren Wert.",
+    "health.cop_reason_sensor": "Vom COP-Sensor gemessen.",
+    "health.cop_reason_sensor_estimate": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen: Der COP-Sensor ist als eigene Schätzung der Wärmepumpe markiert. Er trainiert die Effizienzkorrektur trotzdem. Eine COP aus einem echten Wärmemengenzähler und Leistungszähler würde sie messen.",
+    "health.cop_reason_no_cop_reading": "Der COP-Sensor lieferte im Intervall keinen brauchbaren Wert.",
+    "health.cop_reason_cop_learning_off": "Das Lernen der COP-Korrektur ist in den Optionen ausgeschaltet.",
     "health.cop_reason_awaiting_draw_evidence": "Wartet darauf, ob die Leistungsaufnahme dem Plan folgt.",
     "health.cop_reason_no_electric_meter": "Benötigt einen Leistungs- oder Energiezähler an der Wärmepumpe.",
     "health.cop_reason_no_measured_power": "Wartet auf einen Leistungswert der Wärmepumpe.",
@@ -2679,6 +2694,7 @@ const STRINGS = {
     "health.input_heat_pump_backup_heater_entity": "Tilalämmityksen lisälämmitin",
     "health.input_heat_pump_duty_entity": "Käynnissä oleva toiminto",
     "health.input_heat_pump_capacity_limited_entity": "Kapasiteetti rajoitettu (yötila)",
+    "health.input_heat_pump_cop_entity": "Lämpöpumpun COP-anturi",
     "health.input_heat_pump_defrost_entity": "Sulatus",
     "health.input_heat_pump_dhw_booster_entity": "Käyttövesivaraajan tehostin",
     "health.input_heat_pump_energy_entity": "Lämpöpumpun energiamittari",
@@ -2776,6 +2792,10 @@ const STRINGS = {
     "health.cop_reason_not_measurable": "COP:ia ei voi mitata tässä asennuksessa: lämpölukemaa ei ole, ja ilman sitä näytetty hyötysuhde on mallin oma. Lämpöenergiamittari tai lämpötehomittari, joka kattaa lämmityspiirin käyttövesi mukaan lukien, mittaisi sen.",
     "health.cop_reason_estimated_inputs": "COP:ia ei voi mitata tässä asennuksessa: teho- tai lämpölukema on pumpun oma arvio, joten lämpö jaettuna teholla on valmistajan mallin COP. Todellinen lämpömittari ja tehomittari käyttövesipiiri mukaan lukien mittaisivat sen.",
     "health.cop_reason_no_heat_reading": "Lämpömittari ei antanut käyttökelpoista lukemaa jaksolla.",
+    "health.cop_reason_sensor": "Mitattu COP-anturilla.",
+    "health.cop_reason_sensor_estimate": "COP:ia ei voi mitata tässä asennuksessa: COP-anturi on merkitty pumpun omaksi arvioksi. Se opettaa silti hyötysuhteen korjausta. Todellisesta lämpömittarista ja tehomittarista laskettu COP mittaisi sen.",
+    "health.cop_reason_no_cop_reading": "COP-anturi ei antanut käyttökelpoista lukemaa jaksolla.",
+    "health.cop_reason_cop_learning_off": "COP-korjauksen oppiminen on kytketty pois asetuksista.",
     "health.cop_reason_awaiting_draw_evidence": "Odotetaan, seuraako tehonotto suunnitelmaa.",
     "health.cop_reason_no_electric_meter": "Tarvitaan teho- tai energiamittari lämpöpumppuun.",
     "health.cop_reason_no_measured_power": "Odotetaan teholukemaa lämpöpumpulta.",
@@ -3387,6 +3407,7 @@ const STRINGS = {
     "health.input_heat_pump_backup_heater_entity": "Tilleggsvarme for rom",
     "health.input_heat_pump_duty_entity": "Pågående drift",
     "health.input_heat_pump_capacity_limited_entity": "Kapasitetsbegrenset (nattmodus)",
+    "health.input_heat_pump_cop_entity": "COP-sensor for varmepumpen",
     "health.input_heat_pump_defrost_entity": "Avriming",
     "health.input_heat_pump_dhw_booster_entity": "Booster for varmtvannsbereder",
     "health.input_heat_pump_energy_entity": "Energimåler for varmepumpen",
@@ -3484,6 +3505,10 @@ const STRINGS = {
     "health.cop_reason_not_measurable": "COP kan ikke måles i denne installasjonen: den har ingen varmeavlesning, og uten en slik er virkningsgraden modellens egen. En varmemengdemåler eller varmeeffektmåler som dekker varmekretsen, varmtvann inkludert, ville målt den.",
     "health.cop_reason_estimated_inputs": "COP kan ikke måles i denne installasjonen: effekt- eller varmeavlesningen er pumpens egen anslåtte verdi, så varme delt på effekt er produsentmodellens COP. En ekte varmemåler og effektmåler, varmtvannskretsen inkludert, ville målt den.",
     "health.cop_reason_no_heat_reading": "Varmemåleren ga ingen brukbar avlesning i intervallet.",
+    "health.cop_reason_sensor": "Målt med COP-sensoren.",
+    "health.cop_reason_sensor_estimate": "COP kan ikke måles i denne installasjonen: COP-sensoren er merket som pumpens egen anslåtte verdi. Den trener likevel virkningsgradskorreksjonen. En COP beregnet fra en ekte varmemåler og effektmåler ville målt den.",
+    "health.cop_reason_no_cop_reading": "COP-sensoren ga ingen brukbar avlesning i intervallet.",
+    "health.cop_reason_cop_learning_off": "Læring av COP-korreksjonen er slått av i innstillingene.",
     "health.cop_reason_awaiting_draw_evidence": "Venter på å se om effektuttaket følger planen.",
     "health.cop_reason_no_electric_meter": "Trenger en effekt- eller energimåler på varmepumpen.",
     "health.cop_reason_no_measured_power": "Venter på en effektavlesning fra varmepumpen.",
@@ -4095,6 +4120,7 @@ const STRINGS = {
     "health.input_heat_pump_backup_heater_entity": "Reservevarme til rumopvarmning",
     "health.input_heat_pump_duty_entity": "Igangværende drift",
     "health.input_heat_pump_capacity_limited_entity": "Begrænset effekt (nattilstand)",
+    "health.input_heat_pump_cop_entity": "COP-sensor for varmepumpen",
     "health.input_heat_pump_defrost_entity": "Afrimning",
     "health.input_heat_pump_dhw_booster_entity": "Elpatron i varmtvandsbeholderen",
     "health.input_heat_pump_energy_entity": "Energimåler for varmepumpen",
@@ -4192,6 +4218,10 @@ const STRINGS = {
     "health.cop_reason_not_measurable": "COP kan ikke måles på denne installation: den har ingen varmeaflæsning, og uden en er den viste effektivitet modellens egen. En varmeenergimåler eller en varmeeffektmåler, der dækker varmekredsen inklusive varmt brugsvand, ville kunne måle den.",
     "health.cop_reason_estimated_inputs": "COP kan ikke måles på denne installation: dens effekt- eller varmeaflæsning er pumpens eget estimat, så varme i forhold til effekt er producentmodellens COP. En ægte varmemåler og effektmåler, inklusive kredsen til varmt brugsvand, ville kunne måle den.",
     "health.cop_reason_no_heat_reading": "Varmemåleren gav ingen brugbar aflæsning i intervallet.",
+    "health.cop_reason_sensor": "Målt med COP-sensoren.",
+    "health.cop_reason_sensor_estimate": "COP kan ikke måles på denne installation: COP-sensoren er markeret som pumpens eget estimat. Den træner stadig effektivitetskorrektionen. En COP beregnet ud fra en ægte varmemåler og effektmåler ville kunne måle den.",
+    "health.cop_reason_no_cop_reading": "COP-sensoren gav ingen brugbar aflæsning i intervallet.",
+    "health.cop_reason_cop_learning_off": "Læring af COP-korrektionen er slået fra i indstillingerne.",
     "health.cop_reason_awaiting_draw_evidence": "Venter på at se, om effektforbruget følger planen.",
     "health.cop_reason_no_electric_meter": "Kræver en effekt- eller energimåler på varmepumpen.",
     "health.cop_reason_no_measured_power": "Venter på en effektaflæsning fra varmepumpen.",
@@ -13566,11 +13596,11 @@ function copState(cop) {
   const words = (code) => (STRINGS.en[`health.cop_reason_${code}`] !== undefined ? L(`health.cop_reason_${code}`) : null);
   const scale = readNumber(c.scale);
   if (c.alarm) return { value: L("health.model_cop_low"), reason: L("health.model_cop_alarm"), tone: "warn", watched: true };
-  if (obs === "not_measurable" || obs === "no_electric_meter" || obs === "estimated_inputs") {
+  if (obs === "not_measurable" || obs === "no_electric_meter" || obs === "estimated_inputs" || obs === "sensor_estimate") {
     return { value: "—", reason: words(obs), tone: "ok", watched: false };
   }
   if (readNumber(c.watched_buckets) > 0 && scale !== null) {
-    const source = obs === "heat_metered" ? words(obs) : "";
+    const source = obs === "heat_metered" || obs === "sensor" ? words(obs) : "";
     return { value: L("health.model_cop_normal", { v: scale.toFixed(2) }),
       reason: [L("health.model_cop_fine"), source].filter(Boolean).join(" "), tone: "ok", watched: true };
   }
diff --git a/dev/audit/config/supported_installs.json b/dev/audit/config/supported_installs.json
index 5d10cd5a85..d0ae5b14fe 100644
--- a/dev/audit/config/supported_installs.json
+++ b/dev/audit/config/supported_installs.json
@@ -93,6 +93,8 @@
     "day_overrides_enabled": "an option toggle on the hot-water page (per-day windows), not an install axis",
     "_single_zone": "the inverse of two_zone_from_config, which the two-zone row reads",
     "_heat_curve_persistent": "a kind of the curve entity (stored parameter) the curve row already gates; the kind changes write limits, not availability",
-    "<lambda> no_cooling_circuit": "the cooling-circuit field's gate is an unnamed lambda on the mode entity; cooling holds the space writers at run time (the pump's mode reading cooling), which no install key decides, so no row can cite it"
+    "<lambda> no_cooling_circuit": "the cooling-circuit field's gate is an unnamed lambda on the mode entity; cooling holds the space writers at run time (the pump's mode reading cooling), which no install key decides, so no row can cite it",
+    "<lambda> heat_pump_cop_sees_dhw": "the COP sensor's hot-water coverage, revealed only once a COP sensor is set: it decides which runs the sensor's reading grades, not which features the install has; no other COP evidence source (power meter, heat meter) is an install row either",
+    "<lambda> heat_pump_cop_source": "the COP sensor's meter-or-estimate source, revealed only once a COP sensor is set: it decides whether a reading is graded as measured, not which features the install has; no other COP evidence source (power meter, heat meter) is an install row either"
   }
 }
diff --git a/dev/audit/harnesses/r11_cop_source.py b/dev/audit/harnesses/r11_cop_source.py
new file mode 100644
index 0000000000..f4fecda6b8
--- /dev/null
+++ b/dev/audit/harnesses/r11_cop_source.py
@@ -0,0 +1,118 @@
+#!/usr/bin/env python3
+"""Measure R11-OUTSIDE-COP-SOURCE part 2 at any checkout: what a COP sensor teaches the COP scale (#4002).
+
+    python3 -I dev/audit/harnesses/r11_cop_source.py <repo root at the SHA to measure>
+
+Outside request #4002 by Markus8510. The approved design's harness
+(design/r11-outside-cop-source, "Evidence plan"), after
+``r10_rca_cop_unmeasured.py``: it builds the real coordinator against the
+tests' Home Assistant stub, from the checkout named on the command line, and
+drives ``_fold_cop_evidence`` (the COP fold's tail every cycle and counter
+span ends in) once per install, at 8 degC outdoor on the space curve, with
+2 kW asked and 2 kW drawn, from a scale of 1.0:
+
+- ``null``: a power meter alone. The inference folds the plan's ask: the
+  scale holds at 1.0, and nothing is graded.
+- ``sensor_meter``: a COP sensor reading 1.2 x the modelled COP. Where the
+  sensor is read, the scale rises toward 1.2 and the sample is graded.
+- ``sensor_estimate``: the same sensor marked an estimate. The scale rises
+  alike; nothing is graded.
+- ``sensor_dead``: a thermal power meter reading 1.1 x the modelled COP and a
+  COP sensor with no reading. Where the sensor answers alone the interval is
+  refused and the scale holds.
+- ``thermal_meter``: the thermal power meter alone, at 0.8 x: the heat folds
+  as before, the scale falls, graded.
+- ``counter_sensor``: a heat-counter span whose counter reads 3.0 and whose
+  sensor read 3.0, 4.0 and 5.0 over cycles of 1, 1 and 2 kWh. Where the span's
+  electric-weighted sensor mean is folded it is 4.25 (an unweighted mean 4.0,
+  the last reading 5.0); else the counter's 3.0.
+
+A tree without the sensor folds every arm without it: the sensor arms read as
+their heat or inference. Each install prints its refusal, the scale after the
+fold, the COP the fold observed and whether the health watch graded it, then
+``RESULT`` with ``<install>=<scale>/<graded|withheld|refused:code>``. It
+measures and does not judge: exit 0, or 3 when a module loaded from outside
+the named root.
+"""
+from __future__ import annotations
+
+import inspect
+import os
+import sys
+
+
+def main(root: str) -> int:
+    root = os.path.abspath(root)
+    os.chdir(root)
+    sys.path[:0] = [os.path.join(root, p) for p in ("tests/hastub", "custom_components", "tests")]
+    import harness  # noqa: PLC0415
+    from harness import FakeEntry, FakeHass, FakeState  # noqa: PLC0415
+    from heatpump_optimizer import flow_lift  # noqa: PLC0415
+    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: PLC0415
+
+    for mod in (harness, flow_lift, sys.modules["heatpump_optimizer.coordinator"]):
+        loaded = os.path.realpath(mod.__file__)
+        if os.path.commonpath([loaded, os.path.realpath(root)]) != os.path.realpath(root):
+            print(f"REFUSED {mod.__name__} loaded from {loaded}, outside {root}")
+            return 3
+
+    base_cfg = {
+        "tibber_token": "x", "weather_entity": "weather.home",
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+        "heat_pump_max_power": 14.0, "heat_pump_min_power": 1.0,
+        "heat_pump_power_entity": "sensor.hp_power",
+    }
+    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("8.0", unit="°C")}
+    sensor_param = "observed_cop" in inspect.signature(HeatPumpOptimizerCoordinator._fold_cop_evidence).parameters
+    print(f"tree reads a COP sensor: {sensor_param}")
+
+    def fold(cfg, heat_ratio=None, cop_ratio=None, cop=None):
+        """One space interval; ratios are to the modelled COP, ``cop`` an absolute sensor figure."""
+        c = HeatPumpOptimizerCoordinator(FakeHass(dict(states)), FakeEntry(data=dict(base_cfg, **cfg)))
+        c._current_state.outdoor_temperature = 8.0
+        model = c._thermal_model.compute_cop(8.0)
+        heat = None if heat_ratio is None else heat_ratio * model * 2.0
+        observed = cop if cop_ratio is None else cop_ratio * model
+        kw = {"observed_cop": observed} if sensor_param else {}
+        refusal = c._fold_cop_evidence(2.0, 2.0, heat, (model, False, None), **kw)
+        graded = "graded" if c._cop_baseline else "withheld"
+        verdict = f"{c._cop_scale:.6f}/" + (f"refused:{refusal}" if refusal else graded)
+        print(f"  model {model:.6f}; refusal {refusal!r}; scale {c._cop_scale!r}; samples {c._cop_samples}; "
+              f"baseline {dict(c._cop_baseline)}; measured cop {c._measured_cop.cop!r}")
+        return verdict
+
+    cop = {"heat_pump_cop_entity": "sensor.cop"}
+    thermal = {"heat_pump_thermal_power_entity": "sensor.heat_kw"}
+    verdicts = {}
+    for name, cfg, kw in (
+        ("null", {}, {}),
+        ("sensor_meter", cop, {"cop_ratio": 1.2}),
+        ("sensor_estimate", {**cop, "heat_pump_cop_source": "estimate"}, {"cop_ratio": 1.2}),
+        ("sensor_dead", {**thermal, **cop}, {"heat_ratio": 1.1}),
+        ("thermal_meter", thermal, {"heat_ratio": 0.8}),
+    ):
+        print(f"{name}:")
+        verdicts[name] = fold(cfg, **kw)
+
+    bias = flow_lift.FlowCurveBias()
+    span = None
+    if hasattr(bias, "observe_cop"):
+        for reading, kwh, turned in ((3.0, 1.0, False), (4.0, 1.0, False), (5.0, 2.0, True)):
+            bias.observe_cop(reading, kwh, turned)
+        span = bias.span_cop
+    print(f"counter_sensor: the span's sensor figure {span!r} (unweighted 4.0, last 5.0)")
+    counter = {"heat_pump_heat_energy_entity": "sensor.he", "heat_pump_energy_entity": "sensor.e", **cop}
+    c = HeatPumpOptimizerCoordinator(FakeHass(dict(states)), FakeEntry(data=dict(base_cfg, **counter)))
+    model = c._thermal_model.compute_cop(8.0)
+    print(f"  the counter's own COP 3.0 is {3.0 / model:.6f} x the modelled {model:.6f}")
+    verdicts["counter_sensor"] = fold(counter, heat_ratio=3.0 / model, cop=span)
+
+    print("RESULT " + " ".join(f"{k}={v}" for k, v in verdicts.items()))
+    return 0
+
+
+if __name__ == "__main__":
+    if len(sys.argv) != 2:
+        print(__doc__)
+        sys.exit(2)
+    sys.exit(main(sys.argv[1]))
diff --git a/dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py b/dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py
new file mode 100644
index 0000000000..25de61565f
--- /dev/null
+++ b/dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py
@@ -0,0 +1,284 @@
+#!/usr/bin/env python3
+"""R11-D0-COMBI-DHW-BREACH-PRICE: which descent arm ships, and how far under its hot-water requirement.
+
+WHY IT EXISTS. #4183's combi house at 0 degC (tests/features_plan.py's ``_SA_ROWS`` combi store row,
+clamped levels, no approach) solves twice on main: at the fixed valve target and at the smart-write valve
+hold schedule (``optimize``'s hold candidate). Both rank on ``objective_value``, and the hold candidate,
+18.874 K under its hot-water requirement, shipped over the fixed one, 14.988 K under, on electricity
+alone. This harness drives that house and its D12 siblings, every descent arm forced
+(``h.branch_descents``), and prints per row each solve's arms (``_lowest_arm`` calls) with their ranking
+score (``objective_value`` plus ``dhw_breach_cost`` where the arm carries it, as ``_better_objective``
+adds them) and their published walk's worst hot-water shortfall, then the plan the result publishes.
+
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py [--unpriced]
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py candidates
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py hold
+
+``section`` runs tests/features_plan.py's header (everything before its first ``R.section``) and then its
+R11-D0-COMBI-DHW-BREACH-PRICE section alone, exiting with that section's ``R.close``: the killing check of
+the fix's mutation proof, a minute where the whole script takes many.
+
+Run from a tree's root: the modules come from that tree, so the same file run from a ``git worktree``
+at another commit measures that commit. ``--unpriced`` makes ``optimizer.hot_water_breach_cost`` return
+0.0 (the null control; a tree without it is unchanged): rows where no arm's walk falls more than 0.05 K
+under its requirement print the same ``shipped`` digest priced and unpriced, and at the merge base.
+
+``candidates`` drives ``_co_optimize``'s re-planned hot-water candidate on the separate-store rows
+(``CANDIDATE_ROWS``) and prints, per row, the decision production made beside the priced one; its own
+docstring states the line. ``hold`` drives ``optimize``'s smart-write valve hold candidate on every store
+kind (``HOLD_ROWS``), priced and with the price zeroed.
+``section`` also holds the killing check of ``_avoid_priced_switches``' ranking.
+
+Per row: ``solve <i> arm <score> short_k <K>`` per arm each ``_lowest_arm`` call ran, then ``shipped
+<sha256[:16] of the space and hot-water schedules' tobytes()> solve <i> short_k <K> predicted_cost
+<cost>``: ``solve`` the call whose returned walk the result publishes.
+"""
+from __future__ import annotations
+
+import dataclasses
+import hashlib
+import sys
+from datetime import datetime, timezone
+
+import numpy as np
+
+import heatpump_optimizer.optimizer as om
+from profiles import solve_inputs
+
+_MOD = {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
+_COMBI = {"dhw_combi_tank_enabled": True, "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
+          "mixing_valve_mode": "smart_write", "dhw_enabled": True, "dhw_tank_volume": 200.0}
+#: name, plant, outdoor degC: the D12 rows the arm ranking reaches (a hot-water solve), and the space-only null.
+ROWS = (
+    ("combi store, 504 l buffer", {**_COMBI, "buffer_tank_volume": 504.0}, 0.0),
+    ("combi store, 504 l buffer, mild", {**_COMBI, "buffer_tank_volume": 504.0}, 9.0),
+    ("combi enabled, no buffer", {**_COMBI, "buffer_tank_volume": 0.0}, 0.0),
+    ("separate store, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}, 0.0),
+    ("separate store, 750 l buffer behind a valve",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, 0.0),
+    ("separate store, two zones, buffer behind a valve",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "two_zone_enabled": True, "buffer_tank_volume": 750.0,
+      "mixing_valve_mode": "manual"}, 0.0),
+    ("space only, no hot water", {"dhw_enabled": False}, 0.0),
+)
+
+
+def _short(requirement, temps) -> float:
+    req = np.asarray(requirement, dtype=float)
+    return float(np.max(req - np.asarray(temps, dtype=float)[1 : req.size + 1]))
+
+
+def solve(plant: dict, out_c: float) -> tuple[list[list[tuple[float, float]]], object, list[tuple[np.ndarray, float]]]:
+    opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
+                               om.OptimizationConfig(clamp_planned_levels=True))
+    n, real_lo, real_owd, arms, shipped = opt.config.n_steps, om._lowest_arm, opt._optimize_with_dhw, [], []
+
+    def lowest(o, through, branch):
+        arms.append([])
+
+        def seen(arm, first):
+            got = through(arm, first)
+            arms[-1].append((float(got.objective_value) + getattr(got, "dhw_breach_cost", 0.0), _short(got.kept[1], got.walk[4])))
+            return got
+        got = real_lo(o, seen, branch)
+        shipped.append((np.asarray(got.walk[4], dtype=float), _short(got.kept[1], got.walk[4])))
+        return got
+
+    opt._optimize_with_dhw = lambda h, planner: real_owd(dataclasses.replace(h, branch_descents=True), planner)
+    state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
+    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                          outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
+    om._lowest_arm = lowest
+    try:
+        res = opt.optimize(inputs=inputs)
+    finally:
+        om._lowest_arm = real_lo
+    return arms, res, shipped
+
+
+_SECTION = 'R.section("R11-D0-COMBI-DHW-BREACH-PRICE'
+
+
+def section() -> None:
+    path = "tests/features_plan.py"
+    src = open(path, encoding="utf-8").read()
+    head = src[: src.index("\nR.section(") + 1]
+    body = src[src.index(_SECTION): src.rindex("sys.exit(R.close(")]
+    # The two module aliases the section borrows from earlier sections of the script.
+    pre = "from unittest import mock as _sa_mk\nimport dataclasses as _sa_dc\n"
+    sys.path[:0] = ["tests", "custom_components"]
+    code = head + pre + body + 'sys.exit(R.close("BREACH PRICE SECTION CHECKS"))\n'
+    exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})
+
+
+_WOOD = {"two_zone_enabled": True, "buffer_tank_volume": 200.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0,
+         "wood_tank_configured": True, "wood_tank_volume": 500.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
+         "dhw_wood_coil_enabled": True, "topology_layout_override": "two_tank_4way"}
+#: The separate-store plants ``candidates`` drives: the fix review's ``coopt_probe.py`` rows (verdict/4254), then a
+#: wood-tank coil (``dhw_coil_active``, wood at 60 degC), whose re-plan reads the space plan's wood trajectory.
+CANDIDATE_ROWS = (
+    ("separate store, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}),
+    ("separate store, 750 l buffer behind a valve",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
+    ("separate store, two zones, buffer behind a valve",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "two_zone_enabled": True, "buffer_tank_volume": 750.0,
+      "mixing_valve_mode": "manual"}),
+    ("separate store, small 120 l tank", {"dhw_enabled": True, "dhw_tank_volume": 120.0}),
+    ("separate store, weak 1.5 kW pump",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "max_electrical_power": 1.5, "min_electrical_power": 0.4}),
+    ("wood coil, two-tank 4-way", _WOOD),
+    ("wood coil, two-tank 4-way, 120 l tank", {**_WOOD, "dhw_tank_volume": 120.0}),
+)
+
+
+def candidates() -> None:
+    """Per separate-store row, 0 and -10 degC, levels clamped and not: what ``_co_optimize`` did with its
+    re-planned hot-water candidate (``adopted`` reads the plan it returned) beside each side's score and the
+    priced shortfall of its tank walk at the raw powers (``hot_water_breach_cost`` x ``price_weight``, the
+    harness's own walk, the same for both sides). ``priced`` is the decision that sum makes; ``AGREES`` or
+    ``DIFFERS`` compares it with what production did."""
+    from heatpump_optimizer.dhw_planner import hot_water_breach_cost
+    real = om.HeatPumpOptimizer._co_optimize
+    log: list[str] = []
+
+    def breach(self, h, space, dhw, req, rates):
+        walk = self.model.simulate_trajectory_with_dhw(
+            initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw,
+            weather=om.WeatherSeries.from_horizon(h), step_hours=h.step_hours, dt_hours=h.dt,
+            dhw_draw_rates=rates, valve_targets=h.valve_targets)
+        return hot_water_breach_cost(req, walk[4], h.prices) * self.config.price_weight
+
+    def spied(self, h, **kw):
+        seen, req_in = {}, np.array(self._dhw_requirement, dtype=float)
+
+        def spy(*a, **k):
+            out = kw["solve_space"](*a, **k)
+            seen["cand"], seen["req"] = (np.asarray(a[0], dtype=float), out), np.array(self._dhw_requirement, dtype=float)
+            return out
+        got = real(self, h, **{**kw, "solve_space": spy})
+        if "cand" not in seen:
+            log.append("  co_optimize: no scored candidate")
+            return got
+        replanned, (cand_space, _status, score) = seen["cand"]
+        rates = kw["draw_rates"]
+        b_in = breach(self, h, np.asarray(kw["space_power"], dtype=float), np.asarray(kw["dhw_power"], dtype=float),
+                      req_in, rates)
+        b_c = breach(self, h, np.asarray(cand_space, dtype=float), replanned, seen["req"], rates)
+        adopted = bool(np.array_equal(np.asarray(got[1], dtype=float), replanned))
+        priced = score + b_c < kw["best_score"] + b_in - 1e-9
+        log.append(f"  incumbent {kw['best_score']:.4f} breach {b_in:.4f} | candidate {score:.4f} breach {b_c:.4f}"
+                   f" | adopted {adopted} priced {priced} {'AGREES' if adopted == priced else 'DIFFERS'}")
+        return got
+
+    om.HeatPumpOptimizer._co_optimize = spied
+    for out_c in (0.0, -10.0):
+        for name, plant in CANDIDATE_ROWS:
+            for clamp in (True, False):
+                opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
+                                           om.OptimizationConfig(clamp_planned_levels=clamp))
+                n = opt.config.n_steps
+                state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c,
+                                        wood_tank_temperature=60.0 if plant.get("wood_tank_configured") else None)
+                log.clear()
+                opt.optimize(inputs=solve_inputs(
+                    initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                    outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
+                print(f"{name} at {out_c:g} degC clamp={clamp}")
+                print("\n".join(log) or "  co_optimize: not called")
+
+
+_SW_STORE = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_write"}
+#: The smart-write rows ``hold`` drives: a buffer that is a store (``buffer_is_store``) draws ``optimize``'s
+#: valve hold candidate; a 35 l buffer is none, and a space-only solve carries no hot-water breach.
+HOLD_ROWS = (
+    ("separate store, 750 l buffer, smart_write", _SW_STORE),
+    ("separate store, two zones, 750 l buffer, smart_write", {**_SW_STORE, "two_zone_enabled": True}),
+    ("separate store, small 120 l tank, 750 l buffer, smart_write", {**_SW_STORE, "dhw_tank_volume": 120.0}),
+    ("separate store, weak 1.5 kW pump, 750 l buffer, smart_write",
+     {**_SW_STORE, "max_electrical_power": 1.5, "min_electrical_power": 0.4}),
+    ("combi store, 504 l buffer, smart_write", {**_COMBI, "buffer_tank_volume": 504.0}),
+    ("space only, 750 l buffer, smart_write", {**_SW_STORE, "dhw_enabled": False}),
+    ("separate store, 35 l buffer (not a store), smart_write", {**_SW_STORE, "buffer_tank_volume": 35.0}),
+)
+
+
+def hold() -> None:
+    """Per ``HOLD_ROWS`` row at 0 and -10 degC, levels clamped: whether ``optimize`` drew its valve hold
+    candidate, each side of that ranking (``_better_objective``'s first call on two ``OptimizationResult``
+    after ``_derive_hold_schedule`` proposed one) as objective and ``dhw_breach_cost``, the side it took, and
+    whether the published schedules are byte-identical with ``hot_water_breach_cost`` returning 0.0."""
+    real_better, real_derive = om._better_objective, om.HeatPumpOptimizer._derive_hold_schedule
+
+    def run(plant, out_c, priced):
+        seen: dict = {}
+
+        def derive(self, *a, **k):
+            got = real_derive(self, *a, **k)
+            seen["proposed"] = got is not None
+            return got
+
+        def better(left, right):
+            got = real_better(left, right)
+            if seen.get("proposed") and "hold" not in seen and isinstance(left, om.OptimizationResult) \
+                    and isinstance(right, om.OptimizationResult):
+                seen["hold"] = (left.objective_value, left.dhw_breach_cost, right.objective_value,
+                                right.dhw_breach_cost, "hold" if got is right else "fixed")
+            return got
+        opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
+                                   om.OptimizationConfig(clamp_planned_levels=True))
+        n = opt.config.n_steps
+        state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
+        saved = om.hot_water_breach_cost
+        om._better_objective, om.HeatPumpOptimizer._derive_hold_schedule = better, derive
+        om.hot_water_breach_cost = saved if priced else (lambda *a: 0.0)
+        try:
+            res = opt.optimize(inputs=solve_inputs(
+                initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
+        finally:
+            om._better_objective, om.HeatPumpOptimizer._derive_hold_schedule = real_better, real_derive
+            om.hot_water_breach_cost = saved
+        dhw = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None else [], dtype=float)
+        return seen, np.asarray(res.power_schedule, dtype=float).tobytes() + dhw.tobytes()
+
+    for out_c in (0.0, -10.0):
+        for name, plant in HOLD_ROWS:
+            seen, blob = run(plant, out_c, True)
+            _, blob0 = run(plant, out_c, False)
+            if "hold" in seen:
+                fo, fb, ho, hb, took = seen["hold"]
+                ranked = f"fixed {fo:.4f} breach {fb:.4f} | hold {ho:.4f} breach {hb:.4f} | took {took}"
+            else:
+                ranked = f"hold candidate proposed {seen.get('proposed', False)}, not ranked"
+            print(f"{name} at {out_c:g} degC: {ranked} | priced==unpriced {blob == blob0}")
+
+
+def main(argv: list[str]) -> None:
+    if argv[:1] == ["section"]:
+        section()
+        return
+    if argv[:1] == ["candidates"]:
+        candidates()
+        return
+    if argv[:1] == ["hold"]:
+        hold()
+        return
+    if "--unpriced" in argv and hasattr(om, "hot_water_breach_cost"):
+        om.hot_water_breach_cost = lambda *a: 0.0
+    for name, plant, out_c in ROWS:
+        arms, res, walks = solve(plant, out_c)
+        print(f"{name} at {out_c:g} degC")
+        for i, call in enumerate(arms):
+            for score, gap in call:
+                print(f"  solve {i} arm {score:.4f} short_k {gap:.3f}")
+        dhw = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None else [], dtype=float)
+        blob = np.asarray(res.power_schedule, dtype=float).tobytes() + dhw.tobytes()
+        tank = np.asarray(res.dhw_temp_trajectory if res.dhw_temp_trajectory is not None else [], dtype=float)
+        hit = [i for i, (w, _) in enumerate(walks) if w.shape == tank.shape and np.array_equal(w, tank)]
+        which = f"solve {hit[-1]} short_k {walks[hit[-1]][1]:.3f}" if hit else "solve n/a short_k n/a"
+        print(f"  shipped {hashlib.sha256(blob).hexdigest()[:16]} {which} predicted_cost {float(res.predicted_cost):.4f}")
+
+
+if __name__ == "__main__":
+    main(sys.argv[1:])
diff --git a/dev/audit/harnesses/r11_nightly_cold_rank_p2.py b/dev/audit/harnesses/r11_nightly_cold_rank_p2.py
new file mode 100644
index 0000000000..4a00a38298
--- /dev/null
+++ b/dev/audit/harnesses/r11_nightly_cold_rank_p2.py
@@ -0,0 +1,163 @@
+"""R11-NIGHTLY-COLD-RANK P2 (#4183): the all-off arm's coil-absent cells, and how often the arm withdraws.
+
+    PYTHONPATH=tests/hastub:tests:custom_components \\
+        python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py digest
+    PYTHONPATH=tests/hastub:tests:custom_components \\
+        python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py withdrawals -- <script> [args...]
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py combi
+
+Run from a tree's root; the modules come from that tree's ``custom_components``, so the same file run
+from a ``git worktree`` at another commit measures that commit.
+
+  digest       one line per D12 cell the design keeps byte-identical: the tests/golden.py
+               ``wood_coil`` scenario with the P1 fade-8 kW external heat (tests/features_model.py),
+               its top wood probe stale (``wood_tank_temperature`` None) with and without a bottom
+               probe, priced stops (stop probability (1, 0), 501 s off, cycling cost 0.3); and the
+               same house with the coil off, unclamped and clamped. Each prints the sha256 of the
+               shipped space and hot-water schedules' ``tobytes()``, the status and the achieved
+               objective's ``repr``: equal lines at two commits are byte-identical plans.
+  withdrawals  runs ``<script>`` as ``__main__`` with ``optimizer._published_walk`` counted: the
+               solves whose all-off arm took the coil path, and the ones that withdrew it (``None``).
+               Prints ``withdrawals <withdrawn> of <coil cycles> (<all-off arms>)``, then ``hot-water
+               withdrawals <n> of <all-off arms>``: the arms ``optimizer._off_breaches_hot_water`` withdrew
+               (``n/a`` on a tree without it).
+  section      runs tests/features_plan.py's header (everything before its first ``R.section``) and
+               then its all-off arm section alone (T1-T7, the scope row, the pure rows), exiting with
+               that section's ``R.close``: the killing check of the section's mutation proof.
+  combi        the combi-off-ship ruling's figures: tests/features_plan.py's ``_SA_ROWS`` combi store
+               house (clamped levels, no approach) solved at 0 degC. Prints each arm ``_lowest_arm`` ran
+               with its achieved objective (``withdrawn`` for ``None``) and its published walk's worst hot-water
+               shortfall under its own requirement (K, above zero a breach), then the shipped plan's
+               ``predicted_cost``, its room minimum and its space energy. A tree without the all-off
+               arm prints the descended arms only.
+"""
+from __future__ import annotations
+
+import hashlib
+import runpy
+import sys
+
+import numpy as np
+
+import heatpump_optimizer.optimizer as om
+from golden import START, SCENARIOS, make
+from profiles import solve_inputs
+
+_PRICED = {"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0), "duty_switch_off_seconds": (501.0, 0.0)}
+
+
+def _solve(config=None, state=None, opt=None):
+    sc = dict(SCENARIOS["wood_coil"])
+    sc["config_overrides"] = {**sc["config_overrides"], **(config or {})}
+    sc["state_overrides"] = {**sc["state_overrides"], **(state or {})}
+    b = make(**sc, opt_overrides=opt)
+    ext = np.zeros(len(b["prices"]))
+    ext[:96] = 8.0 * (1.0 - np.arange(min(96, ext.size)) / 96.0)
+    return b["optimizer"].optimize(inputs=solve_inputs(
+        initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
+        precipitation=b["rain"], solar_radiation=b["solar"], start_time=START, external_heat_kw=ext))
+
+
+def digest() -> None:
+    cells = (
+        ("coil, top probe stale, no bottom", {}, {"wood_tank_temperature": None}, _PRICED),
+        ("coil, top probe stale, bottom", {"wood_tank_bottom_entity": "sensor.wood_bottom"},
+         {"wood_tank_temperature": None}, _PRICED),
+        ("no coil, unclamped", {"dhw_wood_coil_enabled": False}, {}, None),
+        ("no coil, clamped", {"dhw_wood_coil_enabled": False}, {}, {"clamp_planned_levels": True}),
+    )
+    for name, config, state, opt in cells:
+        res = _solve(config, state, opt)
+        blob = np.asarray(res.power_schedule, float).tobytes() + np.asarray(res.dhw_power_schedule, float).tobytes()
+        print(f"{name:34s} {hashlib.sha256(blob).hexdigest()[:16]} {res.status} {float(res.objective_value)!r}")
+
+
+_SECTION = 'R.section("The all-off arm prices its hot water at its own walk'
+
+
+def section() -> None:
+    path = "tests/features_plan.py"
+    src = open(path, encoding="utf-8").read()
+    head = src[: src.index("\nR.section(") + 1]
+    body = src[src.index(_SECTION): src.rindex("sys.exit(R.close(")]
+    sys.path[:0] = ["tests", "custom_components"]
+    code = head + body + 'sys.exit(R.close("ALL-OFF ARM SECTION CHECKS"))\n'
+    exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})
+
+
+def combi() -> None:
+    from datetime import datetime, timezone
+
+    tp = om.ThermalParameters(
+        min_electrical_power=0.53, max_electrical_power=3.0, dhw_combi_tank_enabled=True, combi_dhw_effectiveness=0.85,
+        combi_potable_volume_l=40.0, buffer_tank_volume=504.0, mixing_valve_mode="smart_write", dhw_enabled=True,
+        dhw_tank_volume=200.0)
+    opt = om.HeatPumpOptimizer(om.ThermalModel(tp), om.OptimizationConfig(clamp_planned_levels=True))
+    n, real, arms = opt.config.n_steps, om._lowest_arm, []
+
+    def lowest(o, through, branch):
+        def seen(arm, first):
+            got = through(arm, first)
+            gap = None if got is None else float(np.max(np.asarray(got.kept[1]) - np.asarray(got.walk[4])[1:len(got.kept[1]) + 1]))
+            arms.append((arm, None if got is None else float(got.objective_value), gap))
+            return got
+        return real(o, seen, branch)
+
+    state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
+    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                          outdoor_temps=np.full(n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
+    om._lowest_arm = lowest
+    try:
+        res = opt.optimize(inputs=inputs)
+    finally:
+        om._lowest_arm = real
+    for arm, value, gap in arms:
+        print(f"arm {arm:8s} {'withdrawn' if value is None else f'{value:.2f} dhw_shortfall_k {gap:.3f}'}")
+    print(f"predicted_cost {float(res.predicted_cost):.2f} room_min {float(np.min(res.room_temp_trajectory)):.3f} "
+          f"space_kwh {float(np.sum(res.power_schedule)) * 0.25:.3f}")
+
+
+def withdrawals(argv: list[str]) -> None:
+    real, seen = om._published_walk, {"off": 0, "coil": 0, "withdrawn": 0, "hot_water": 0}
+    real_breach = getattr(om, "_off_breaches_hot_water", None)
+
+    def breach(*a):
+        out = real_breach(*a)
+        seen["hot_water"] += bool(out)
+        return out
+
+    def counted(*a):
+        out = real(*a)
+        if a[7] == om._OFF:
+            seen["off"] += 1
+            seen["coil"] += a[8] is not None
+            seen["withdrawn"] += out is None
+        return out
+
+    om._published_walk, sys.argv = counted, argv
+    if real_breach is not None:
+        om._off_breaches_hot_water = breach
+    try:
+        runpy.run_path(argv[0], run_name="__main__")
+    except SystemExit:
+        pass
+    finally:
+        om._published_walk = real
+        if real_breach is not None:
+            om._off_breaches_hot_water = real_breach
+        print(f"withdrawals {seen['withdrawn']} of {seen['coil']} ({seen['off']} all-off arms)")
+        print(f"hot-water withdrawals {seen['hot_water'] if real_breach else 'n/a'} of {seen['off']} all-off arms")
+
+
+if __name__ == "__main__":
+    if sys.argv[1:2] == ["section"]:
+        section()
+    elif sys.argv[1:2] == ["combi"]:
+        combi()
+    elif sys.argv[1:2] == ["digest"]:
+        digest()
+    elif sys.argv[1:3] == ["withdrawals", "--"] and len(sys.argv) > 3:
+        withdrawals(sys.argv[3:])
+    else:
+        sys.exit(__doc__)
diff --git a/dev/audit/rounds/round11/D0/fix-combi-dhw-breach-price/kernels_section.txt b/dev/audit/rounds/round11/D0/fix-combi-dhw-breach-price/kernels_section.txt
new file mode 100644
index 0000000000..b39e164111
--- /dev/null
+++ b/dev/audit/rounds/round11/D0/fix-combi-dhw-breach-price/kernels_section.txt
@@ -0,0 +1,90 @@
+
+=== Feature modules: the plan seam ===
+
+-- R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall
+  ok   the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K
+  ok   the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank
+  ok   dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held
+  ok   combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further under it ships)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer, smart-write valve)
+  ok   the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not
+  ok   _better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds
+  ok   the result carries its walk's priced hot-water shortfall: positive on the breaching combi plan, 0.0 where every step holds and off a hot-water solve
+  ok   _co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall: a cheaper plan that breaches is refused, a dearer one that holds is adopted, a refusal keeps the entry requirement (null: unpriced, both reverse)
+  ok   _hot_water_better walks the realized plan and weighs the breach at price_weight: refused at 2.0, adopted at 1.0 (null)
+  ok   a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)
+  ok   separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)
+
+ALL 15 BREACH PRICE SECTION CHECKS PASSED
+cloud-setup kernels: SkylakeX exit 0
+
+=== Feature modules: the plan seam ===
+
+-- R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall
+  ok   the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K
+  ok   the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank
+  ok   dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held
+  ok   combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further under it ships)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer, smart-write valve)
+  ok   the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not
+  ok   _better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds
+  ok   the result carries its walk's priced hot-water shortfall: positive on the breaching combi plan, 0.0 where every step holds and off a hot-water solve
+  ok   _co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall: a cheaper plan that breaches is refused, a dearer one that holds is adopted, a refusal keeps the entry requirement (null: unpriced, both reverse)
+  ok   _hot_water_better walks the realized plan and weighs the breach at price_weight: refused at 2.0, adopted at 1.0 (null)
+  ok   a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)
+  ok   separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)
+
+ALL 15 BREACH PRICE SECTION CHECKS PASSED
+cloud-setup kernels: Haswell exit 0
+
+=== Feature modules: the plan seam ===
+
+-- R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall
+  ok   the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K
+  ok   the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank
+  ok   dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held
+  ok   combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further under it ships)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer, smart-write valve)
+  ok   the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not
+  ok   _better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds
+  ok   the result carries its walk's priced hot-water shortfall: positive on the breaching combi plan, 0.0 where every step holds and off a hot-water solve
+  ok   _co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall: a cheaper plan that breaches is refused, a dearer one that holds is adopted, a refusal keeps the entry requirement (null: unpriced, both reverse)
+  ok   _hot_water_better walks the realized plan and weighs the breach at price_weight: refused at 2.0, adopted at 1.0 (null)
+  ok   a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)
+  ok   separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)
+
+ALL 15 BREACH PRICE SECTION CHECKS PASSED
+cloud-setup kernels: Sandybridge exit 0
+
+=== Feature modules: the plan seam ===
+
+-- R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall
+  ok   the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K
+  ok   the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank
+  ok   dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held
+  ok   combi store at 0 C: the published plan is the candidate least under its hot-water requirement (null: unpriced, the hold candidate further under it ships)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer behind a valve)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (combi enabled, no buffer)
+  ok   no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced (separate store, 750 l buffer, smart-write valve)
+  ok   the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not
+  ok   _better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds
+  ok   the result carries its walk's priced hot-water shortfall: positive on the breaching combi plan, 0.0 where every step holds and off a hot-water solve
+  ok   _co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall: a cheaper plan that breaches is refused, a dearer one that holds is adopted, a refusal keeps the entry requirement (null: unpriced, both reverse)
+  ok   _hot_water_better walks the realized plan and weighs the breach at price_weight: refused at 2.0, adopted at 1.0 (null)
+  ok   a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)
+  ok   separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)
+
+ALL 15 BREACH PRICE SECTION CHECKS PASSED
+cloud-setup kernels: Nehalem exit 0
+cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none
+rc=0
diff --git a/dev/programme/delivery/4175.md b/dev/programme/delivery/4175.md
new file mode 100644
index 0000000000..f9e15c254d
--- /dev/null
+++ b/dev/programme/delivery/4175.md
@@ -0,0 +1 @@
+- [#4175](https://github.com/tvofi/heatpump_optimizer/pull/4175) — **open**, R11-OUTSIDE-COP-SOURCE-P2: an observed-COP sensor, and a switch that turns the COP learner off (R11-OUTSIDE-COP-SOURCE-P2)
diff --git a/dev/programme/delivery/4183.md b/dev/programme/delivery/4183.md
new file mode 100644
index 0000000000..251eb5fecb
--- /dev/null
+++ b/dev/programme/delivery/4183.md
@@ -0,0 +1 @@
+- [#4183](https://github.com/tvofi/heatpump_optimizer/pull/4183) — **open**, nightly: the DHW solve ranks the all-off plan in its commit stage, repairing the slow lane's replay cycle_cost red (hotfix)
diff --git a/dev/programme/delivery/4254.md b/dev/programme/delivery/4254.md
new file mode 100644
index 0000000000..4017fdc99c
--- /dev/null
+++ b/dev/programme/delivery/4254.md
@@ -0,0 +1 @@
+- [#4254](https://github.com/tvofi/heatpump_optimizer/pull/4254) — **open**, Price the hot water a hot-water solve leaves short of its requirement (R11-D0-COMBI-DHW-BREACH-PRICE)
diff --git a/dev/programme/delivery/4259.md b/dev/programme/delivery/4259.md
new file mode 100644
index 0000000000..1b91bb2229
--- /dev/null
+++ b/dev/programme/delivery/4259.md
@@ -0,0 +1 @@
+- [#4259](https://github.com/tvofi/heatpump_optimizer/pull/4259) — **open**, # R11-HOTFIX-CODEQL-REDOS-74: bare-template rule without a nested quantifier (R11-HOTFIX-CODEQL-REDOS-74)
diff --git a/dev/programme/delivery/4261.md b/dev/programme/delivery/4261.md
new file mode 100644
index 0000000000..6e81ec56c5
--- /dev/null
+++ b/dev/programme/delivery/4261.md
@@ -0,0 +1 @@
+- [#4261](https://github.com/tvofi/heatpump_optimizer/pull/4261) — **open**, Train order: within a tier, the PRs whose merge stales the fewest others land first (R11-TRAIN-THROUGHPUT-P2)
diff --git a/dev/programme/delivery/4277.md b/dev/programme/delivery/4277.md
new file mode 100644
index 0000000000..cbea1135fb
--- /dev/null
+++ b/dev/programme/delivery/4277.md
@@ -0,0 +1 @@
+- [#4277](https://github.com/tvofi/heatpump_optimizer/pull/4277) — **open**, prepr --self-test: the 6d fixture's origin/main re-records structure budgets at its own tree (body_push zz-lint) (-)
diff --git a/dev/programme/delivery/4278.md b/dev/programme/delivery/4278.md
new file mode 100644
index 0000000000..a871ceb6f2
--- /dev/null
+++ b/dev/programme/delivery/4278.md
@@ -0,0 +1 @@
+- [#4278](https://github.com/tvofi/heatpump_optimizer/pull/4278) — **open**, build(deps): bump the actions group with 4 updates, with the setup-node pin in tests/entities.py (supersedes #4274) (-)
diff --git a/docs/configuration.md b/docs/configuration.md
index 8853bdf871..0d4c8c8c45 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -662,6 +662,9 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | Heat pump energy meter | none | an `energy` sensor | A cumulative kWh meter of the pump's electricity: the electricity side of the efficiency measured with the heat energy meter, and the `energy_meter` attribute of the Measured Power sensor. On its own it changes no plan. |
 | Heat pump heat energy meter | none | an `energy` sensor in Wh, kWh or MWh | A cumulative kWh meter of the heat the pump delivers. It is read over each span of about an hour, so short compressor runs count, and when set it is used instead of the thermal power meter and the water flow sensor. With the energy meter on the same read instants, efficiency is measured as heat over electricity for the span; the house heat-loss learner replays the heat that was delivered. A span whose counter went backwards (a meter reset), jumped past the pump's nameplate, or whose counter resolution is too coarse for the heat expected in it is not learned from. A meter that also counts hot water is split by the operating mode entity, by the time the pump spent in each mode; without that entity, or in a combined mode, the split falls back to the plan's, and an hour that heated the tank is not read as space heating. |
 | Heat reading (meter or flow sensor) covers hot water (`heat_meter_sees_dhw`) | off | on or off | Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, a hot-water interval records no measured COP. A measured COP, and the heat pump grade, need metered heat over metered power; without a heat reading at all the Health tab says COP cannot be measured on this install. |
+| Heat pump COP sensor (`heat_pump_cop_entity`) | empty (off) | any sensor | A sensor carrying the pump's instantaneous COP, such as a helper dividing a heat meter by a power meter. It must be the COP right now, not a daily or cumulative figure. See [COP sensor](#cop-sensor) below. |
+| Heat pump COP sensor: meter or estimate (`heat_pump_cop_source`) | auto | auto, meter or estimate | Shown with a COP sensor set. Whether its figure comes from real meters or is the pump's own estimate; an estimate still trains the COP correction but is not graded as a measured COP. |
+| COP sensor covers hot water (`heat_pump_cop_sees_dhw`) | the heat reading's setting | on or off | Shown with a COP sensor set. Turn on only if its figure also covers hot-water runs; off, a hot-water interval records no measured COP. |
 | Whole-house power meter | none | a `power` sensor | A capacity tariff is billed on the whole house, so without this the peak being avoided is only part of the real one. |
 | Compressor frequency entity | none | a `number` entity | Typically from Modbus or ESPHome. With it the optimizer learns a kW-per-Hz map and recommends a frequency. |
 | Actual frequency sensor | none | a `frequency` sensor | Many number entities are setpoint registers that echo the last written value. Read from an echo, the watchdog can never see divergence. Leave empty only if the number entity genuinely tracks the machine. Without a number entity, this sensor alone is enough to observe. |
@@ -1255,6 +1258,7 @@ the per-floor numbers live on **Two-zone model**.
 | Heat pump COP loss at max power | the setup value | 0–0.5 | The share of efficiency lost at max power rather than min power. See [the setup screen](#thermal-model--optimization) for the limit the page enforces. |
 | Heat pump performance map (COP) | empty (off) | 2–16 outdoor × 2–16 supply points | Your heat pump's own COP figures, which replace the nominal COP curve. See [Performance map](#performance-map) below. |
 | The map's values include defrost | on | on/off | On when the figures already carry defrost losses; then the learned defrost loss is not applied on top of the map. |
+| Learn the COP correction from measurements | on | on/off | Off: nothing is learned, and the plan prices the map, or the nominal COP, at the configured COP scale. Turning it back on starts the correction again from the configured value. |
 
 **Changing a derived value turns the derivation off.** These fields are what
 *Building type and emitters* works out from the questionnaire. If that switch
@@ -1325,6 +1329,32 @@ value with no samples; it then re-learns from your meter as it did at
 install. While a map is in force, diagnostics show `cop_basis: map`
 beside the learned correction.
 
+#### COP sensor
+
+A COP sensor is an alternative to letting the optimizer work out the COP from
+its meters, for when you already have a better figure, such as a helper that
+divides a calibrated heat meter's reading by a power meter's. Set it on the
+*Power and solar sensors* page. It needs the heat pump power meter or a heat
+energy meter beside it, which the page checks.
+
+- **It answers alone.** With a COP sensor set, the learned COP correction and
+  the COP health watch read the sensor, ahead of any heat meter, thermal power
+  meter or water flow sensor. Those keep every other use (the heat-loss
+  learners, the capacity envelope). An interval where the sensor gives no
+  reading, or one outside 0.5 to 10 (an idle pump's 0, a start-up spike), is
+  skipped and never filled in from another source.
+- **With a heat energy meter**, the correction is learned once per meter span,
+  from the sensor's readings over the span weighted by the electricity of each
+  cycle: the power meter's reading over the cycle, else the energy meter's
+  step. That is the sensor's own heat over the span's electricity.
+- **It must be instantaneous.** A daily or cumulative COP lags the intervals
+  it is compared with and teaches the correction the wrong thing.
+- **Turning off learning.** *Learn the COP correction from measurements* on
+  the thermal model page stops the correction altogether, for example when a
+  measured performance map is the better figure. The plan then prices the map,
+  or the nominal COP, at the configured COP scale, and the Health tab says the
+  learning is off.
+
 ### Two-zone model
 
 | Setting | Default | Range | What it means |
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index 3b3c50ecb3..2255377cb2 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -107,15 +107,22 @@ more expensive hours in the validation scenarios.
 
 **Several starting points, not one.** A single gradient run can stop at a
 locally optimal schedule that a different starting guess beats — that is what
-the two-zone model showed. So each space solve scores five candidate profiles
-cheaply (a warm start or the naive guess, two price-ranked profiles at
+the two-zone model showed. So each space solve scores five candidate
+profiles cheaply (a warm start or the naive guess, two price-ranked profiles at
 different total energy, a flat half-headroom guess, and the all-off plan with
-every step at its lower bound), refines every one of them with L-BFGS-B, and
-keeps whichever refinement scores best. The all-off candidate is there because
-every other one buys energy: on a day whose cheapest plan buys none, such as
-negative prices on a storage plant, a descent from the others can stop short
-of it. Each candidate costs one full solve on the hardware Home Assistant runs
-on, so the set stays this small.
+every step at its lower bound), refines each with L-BFGS-B, and keeps
+whichever result scores best. Beside a hot-water plan the all-off plan is not
+a candidate but a whole plan of its own: it is never refined, goes through the
+same hot-water re-plans, and ships only where its published simulation scores
+it lower. With a wood-tank coil its hot water is then planned again at the
+coil's reading of the very simulation that publishes it, round after round
+until that simulation repeats; if it has not settled within three rounds the
+all-off plan is dropped for that cycle and a refined plan ships. Either way the
+hot water is priced against the plan that ships. The all-off plan is
+there because every other one buys energy: on a day whose cheapest plan buys
+none, such as negative prices on a storage plant, a descent from the others
+can stop short of it. Each refined candidate costs one full solve on the
+hardware Home Assistant runs on, so the set stays this small.
 
 ---
 
diff --git a/tests/closure.py b/tests/closure.py
index b19bd233a9..bcabdc50ad 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -746,6 +746,13 @@ INERT_EXCEPT = (
     # INERT, this file joins the recorded closure, so a carry-rule edit selects
     # tests/entities.py.
     "tools/audit/seat/review_carry.py",
+    # R11-TRAIN-THROUGHPUT-P2 (#4261): tests/entities.py opens churn_guard.py and
+    # its self-test, measured beside the blast rank that reads `parse_verdict` and
+    # `standing` (CI's closures job 150924306758 at 8ba549d5: UNDER-SCOPED on both,
+    # closures-autofix skip-merge-failed, INERT and read). Same route as
+    # review_carry.py: tools/audit/seat/ stays INERT, these join the recorded closure.
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     # R9-RO-6: the device-fixture scripts moved under tools/devices/, which is
     # INERT. tests/entities.py and tests/features.py import them, so an edit
     # selects those scripts. Left inside the prefix they would be declared
diff --git a/tests/closures.json b/tests/closures.json
index 6088f16d31..1f2e2a3ce0 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2680,6 +2680,8 @@
    "tools/audit/round4/D11/governance_cost.py",
    "tools/audit/seat/bare_array.py",
    "tools/audit/seat/beat_jobs.py",
+   "tools/audit/seat/churn_guard.py",
+   "tools/audit/seat/churn_guard_selftest.py",
    "tools/audit/seat/ci_pause.py",
    "tools/audit/seat/ci_priority.py",
    "tools/audit/seat/ci_rerun.py",
@@ -6575,7 +6577,9 @@
    "dev/audit/harnesses/r11_comments_ratchet_mutants.py",
    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
    "dev/audit/harnesses/r11_cop_map.py",
+   "dev/audit/harnesses/r11_cop_source.py",
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
+   "dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py",
    "dev/audit/harnesses/r11_d0_solver_basins.py",
    "dev/audit/harnesses/r11_d12_idle_floor.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
@@ -6600,6 +6604,7 @@
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
+   "dev/audit/harnesses/r11_nightly_cold_rank_p2.py",
    "dev/audit/harnesses/r11_nightly_gate_block.py",
    "dev/audit/harnesses/r11_nightly_gate_replay.py",
    "dev/audit/harnesses/r11_no_indoor_learners.py",
@@ -7994,7 +7999,7 @@
   },
   "tests/card_drift.mjs": {
    "rc": 0,
-   "seconds": 5.0
+   "seconds": 4.3
   },
   "tests/config_flow_steps.py": {
    "rc": 0,
@@ -8025,7 +8030,7 @@
    "seconds": 67.5
   },
   "tests/entities.py": {
-   "rc": 0,
+   "rc": 1,
    "seconds": 2481.5
   },
   "tests/env_drift.py": {
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 97a91bccc7..302c94b654 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -4431,6 +4431,30 @@ async def residual_statement_branches():
         f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
     )
     await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
+    # R11-OUTSIDE-COP-SOURCE part 2 (#4002, Markus8510): a COP sensor with
+    # neither a power meter nor a heat counter is refused
+    # (``flow_meter.cop_entity_needs_power``); saved beside a power meter it saves.
+    _cop_save = {const.CONF_COP_ENTITY: "sensor.cop", **SAVE_CLOSE}
+    refused_flow, refused_entry, _ = fresh_options()
+    await refused_flow.async_step_entities_metering(None)
+    refused = await submit(refused_flow, "entities_metering", _cop_save)
+    refused_options = dict(refused_entry.options)
+    flow, _, _ = fresh_options()
+    await flow.async_step_entities_metering(None)
+    saved = await submit(flow, "entities_metering", {const.CONF_POWER_ENTITY: "sensor.hp_power", **_cop_save})
+    check(
+        "opt_entities_metering",
+        "error",
+        "a COP sensor without a power meter or a heat counter is refused and saves nothing; "
+        "saved beside a power meter it saves (null control)",
+        shows(refused, "entities_metering")
+        and (refused.get("errors") or {}).get("base") == "cop_entity_needs_power"
+        and const.CONF_COP_ENTITY not in refused_options
+        and saved.get("type") == "create_entry"
+        and (saved.get("data") or {}).get(const.CONF_COP_ENTITY) == "sensor.cop",
+        f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
+    )
+    await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
     # R11-OWNER-FLOW-METER-HEAT-P2 (f): behind a valve the house probes pre-fill
     # from the valve outlet and the floor return; the browser posts the pre-fill
     # back untouched, and without a house flow sensor neither is stored.
@@ -4764,14 +4788,15 @@ REGISTRY_SEED = {
     const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set",
 }
 #: The render check's seed: a power switch also reveals the frost hold's two
-#: rows, a mode select the no-cooling-circuit row, and an ECL110 command topic
-#: the curve learner's row. Kept apart, as the clearable roster needs both
-#: pickers offered undefaulted.
+#: rows, a mode select the no-cooling-circuit row, an ECL110 command topic
+#: the curve learner's row, and a COP sensor its source and hot-water rows.
+#: Kept apart, as the clearable roster needs the pickers offered undefaulted.
 REGISTRY_RENDER_SEED = {
     **REGISTRY_SEED,
     const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
     const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
     const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
+    const.CONF_COP_ENTITY: "sensor.cop",
 }
 
 
@@ -9464,6 +9489,7 @@ _PREDICATE_PAIRS = {
     "curve sink": ({const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve_displace"},
                    {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: None, const.CONF_ECL110_DISPLACE_SET_TOPIC: "",
                     const.CONF_ECL110_COMMAND_TOPIC: ""}),
+    "COP sensor": ({const.CONF_COP_ENTITY: "sensor.hp_cop"}, {const.CONF_COP_ENTITY: None}),
     "guard lever": ({const.CONF_DHW_ENABLED: True},
                     {const.CONF_DHW_ENABLED: False, const.CONF_HEAT_CURVE_DISPLACE_ENTITY: None,
                      const.CONF_ECL110_DISPLACE_SET_TOPIC: "", const.CONF_ECL110_COMMAND_TOPIC: ""}),
diff --git a/tests/entities.py b/tests/entities.py
index 79644c2e87..5113890ea4 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -27249,6 +27249,47 @@ R.check(
     "fixture, so one claim-file entry carries it); a thirteenth name in "
     "the constant breaks this set equality and is an unruled widening",
 )
+# The #4183 set (orchestrator ruling (a), mandate 6893738184, pending owner
+# confirmation) is code-declared: `_may_drift` carries it with no claim-file
+# line. Leaves are the red job's printed figures (run 48285807490, job
+# 148244150213, SkylakeX kernel); coord_minimal is the null control, and a
+# judged key still fails on the exempted name.
+_rc4183_base = {"lower_temp_trajectory": [19.155866, 19.057738, 18.581655],
+                "power_schedule": [1.267173], "predicted_cost": 49.544821,
+                "prices": [0.1]}
+_rc4183_moved = {"lower_temp_trajectory": [19.155867, 19.057739, 18.581656],
+                 "power_schedule": [1.267176], "predicted_cost": 49.544822,
+                 "prices": [0.1]}
+
+
+def _rc4183_unclaimed(name, moved):
+    """Unclaimed drifts judge_drift counts for one fixture, this tree's may-drift."""
+    import contextlib
+    import io
+    with contextlib.redirect_stdout(io.StringIO()):
+        return _env_drift.judge_drift(
+            {name: moved}, {name: _rc4183_base}, {},
+            _env_drift._may_drift("."), "ref")[0]
+
+
+R.check(
+    "may-drift carries the #4183 code-declared mover, with no claim-file line",
+    set(_env_drift.RUNNER_CONDITIONAL_4183) == {"confidence_margins"}
+    and "confidence_margins" in _env_drift._may_drift(".")
+    and "confidence_margins" in _env_drift._may_drift(tempfile.gettempdir())
+    and "confidence_margins" not in Path(_env_drift.CLAIM_FILE).read_text()
+    and "confidence_margins" not in Path(_env_drift.CARD_CLAIM_FILE).read_text()
+    and _rc4183_unclaimed("confidence_margins", _rc4183_moved) == 0
+    and _rc4183_unclaimed("coord_minimal", _rc4183_moved) == 1
+    and _rc4183_unclaimed(
+        "confidence_margins", dict(_rc4183_moved, prices=[0.2])) == 1
+    and (_env_drift.may_drift_error(
+        _env_drift._may_drift("."), {"confidence_margins": ["r"]}) or "")
+    .startswith("CLAIMED AND MAY-DRIFT"),
+    "a second name in the constant is an unruled widening; the red job's "
+    "plan leaves pass only on the named fixture, a judged key still fails, "
+    "and a claim naming it is refused",
+)
 R.check(
     "and refuses every fixture whose floats DO travel",
     (_env_drift.may_drift_error({"away_setback": "r"}, {}) or "")
@@ -33235,7 +33276,7 @@ steps:
       python3 tests/coverage_ratchet.py \
         --coverage "$RUNNER_TEMP/coverage/coverage.json"
 
-  - uses: actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 # v7.1.0
+  - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
     if: ${{ !cancelled() && steps.changed.outputs.governance == 'true' }}
     with:
       node-version: "22"
diff --git a/tests/env_drift.py b/tests/env_drift.py
index c7ce788036..dadad004fa 100644
--- a/tests/env_drift.py
+++ b/tests/env_drift.py
@@ -212,11 +212,30 @@ RUNNER_CONDITIONAL_1207 = (
     "valve_storage",
 )
 
+#: The #4183 mover (orchestrator ruling (a) under mandate 6893738184,
+#: pending owner confirmation). Unlike the two sets above it carries no
+#: claim-file line: `_may_drift` adds it from this constant, so both claim
+#: files stay byte-identical and no stamp can suspend or expire it. Its
+#: drift is plan leaves at the 1e-6 print scale (lower_temp_trajectory,
+#: power_schedule, predicted_cost) under the SkylakeX OpenBLAS kernel
+#: only. Under Haswell, Sandybridge and Nehalem it is byte-identical, so
+#: the runner's BLAS, not the diff, decides which runner sees it move.
+#: MAY_DRIFT_JUDGED_KEYS still fail on it, and `may_drift_error`
+#: refuses a claim naming it. Remove when drift lanes are pinned to one
+#: BLAS kernel, or if the owner does not confirm the ruling.
+RUNNER_CONDITIONAL_4183 = {
+    "confidence_margins": (
+        "#4183 runner-conditional (SkylakeX kernel), mandate 6893738184, "
+        "pending owner confirmation"
+    ),
+}
+
 #: Every name a may-drift entry may carry: the gate's own five, plus the
-#: owner-sanctioned #1208 movers and the #1207 directive's set. Nothing
-#: else, ever, without a ruling.
+#: owner-sanctioned #1208 movers, the #1207 directive's set and the #4183
+#: code-declared set. Nothing else, ever, without a ruling.
 MAY_DRIFT_ALLOWED = (
     SENSITIVE + RUNNER_CONDITIONAL_1208 + RUNNER_CONDITIONAL_1207
+    + tuple(RUNNER_CONDITIONAL_4183)
 )
 
 CLAIM_FILE = os.path.join("tests", "golden", "claimed_drift.txt")
@@ -1448,7 +1467,8 @@ def _may_drift(repo: str) -> dict[str, str]:
     claim about one release's diff, and it does not expire with VERSION.
     """
     path = os.path.join(repo, CLAIM_FILE)
-    out: dict[str, str] = {}
+    # The code-declared set needs no claim-file line (see its constant).
+    out: dict[str, str] = dict(RUNNER_CONDITIONAL_4183)
     if not os.path.exists(path):
         return out
     for line in open(path):
@@ -1491,7 +1511,8 @@ def may_drift_error(
             "{stray} as may-drift, but that category exists only for the\n"
             "fixtures this gate declares non-reproducible across BLAS\n"
             "builds ({sensitive}) plus the owner-sanctioned #1208 movers\n"
-            "({ruled}) and the #1207 directive's set ({ruled1207}).\n"
+            "({ruled}), the #1207 directive's set ({ruled1207}) and the\n"
+            "#4183 code-declared set ({ruled4183}).\n"
             "Everywhere else a moved fixture is this branch's doing and is\n"
             "judged per release -- claim it with a reason, or find out why\n"
             "it moved. Widening this category would let a real regression\n"
@@ -1502,6 +1523,7 @@ def may_drift_error(
             sensitive=", ".join(SENSITIVE),
             ruled=", ".join(RUNNER_CONDITIONAL_1208),
             ruled1207=", ".join(RUNNER_CONDITIONAL_1207),
+            ruled4183=", ".join(RUNNER_CONDITIONAL_4183),
         )
     both = sorted(set(may_drift) & set(claims))
     if both:
diff --git a/tests/features.py b/tests/features.py
index 919d44dd51..00f1cd45c6 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -8989,7 +8989,7 @@ class _CopGate:
     def _learning_frozen(self, *entities, **_kw):
         return None
 
-    def _observe_cop_health(self, observed_cop, dhw_curve=False):
+    def _observe_cop_health(self, observed_cop, dhw_curve=False, sensor=False):
         # T4a's health watch is exercised on the real coordinator; this
         # stub only gates the frost-band split. It takes the curve flag
         # because the watch now keeps a baseline per curve — a stub that
@@ -38704,9 +38704,7 @@ _ss_prices = np.array([1.0, 2.0, 3.0])
 _ss_init = np.array([3.0, 3.0, 3.0])
 _ss_obj = lambda x, dhw=None: float(np.sum(x))
 _ss_batch = lambda M, dhw=None: np.sum(M, axis=1)
-_ss_h = _SsNS(
-    power_caps=None, power_caps_extra=None, space_pins=None, extra_starts=None,
-)
+_ss_h = _SsNS(power_caps=None, power_caps_extra=None, space_pins=None, extra_starts=None)
 
 
 class _SsRes:
@@ -38725,7 +38723,7 @@ def _ss_stub(objective, starts, bounds, args=(), **kw):
     return _SsRes(np.array([9.0, 9.0, 9.0]))
 
 
-def _ss_run(dhw, warm=None, h=None, stub=_ss_stub):
+def _ss_run(dhw, warm=None, h=None, stub=_ss_stub, obj=_ss_obj):
     _ss_calls.clear()
     _ss_mod._multi_start_minimize = stub
     try:
@@ -38733,13 +38731,13 @@ def _ss_run(dhw, warm=None, h=None, stub=_ss_stub):
             np.asarray(dhw, dtype=float),
             None if warm is None else np.asarray(warm, dtype=float),
             _SsNS(**vars(h if h is not None else _ss_h), dt=_ss_dt, prices=_ss_prices),
-            _ss_pmax, _ss_init, _ss_obj, _ss_batch,
+            _ss_pmax, _ss_init, obj, _ss_batch,
         )
     finally:
         _ss_mod._multi_start_minimize = _ss_real
 
 
-_ss_zero, _ss_zero_st, _ss_zero_sc = _ss_run([0.0, 0.0, 0.0])
+_ss_zero, _ss_zero_st, _ss_zero_sc = _ss_run([0.0, 0.0, 0.0], warm=_ss_init)
 R.check(
     "without DHW the clip is the compressor ceiling, not the solver's 9 kW",
     list(_ss_zero) == [6.0, 6.0, 6.0] and _ss_zero_sc == 18.0,
@@ -38747,7 +38745,7 @@ R.check(
     f"was dropped; a score other than 18.0 priced the unclipped vector",
 )
 
-_ss_dhw, _, _ = _ss_run([2.0, 0.0, 2.0])
+_ss_dhw, _, _ = _ss_run([2.0, 0.0, 2.0], warm=_ss_init)
 R.check(
     "a DHW block eats the compressor; space cannot keep p_max there",
     list(_ss_dhw) == [4.0, 6.0, 4.0],
@@ -38760,7 +38758,7 @@ _ss_space_cap, _, _ = _ss_run(
     h=_SsNS(
         power_caps=np.array([3.0, 3.0, 3.0]),
         power_caps_extra=None, space_pins=None, extra_starts=None,
-    ),
+    ), warm=_ss_init,
 )
 R.check(
     "power_caps bound space alone and do not also subtract the DHW block",
@@ -38775,7 +38773,7 @@ _ss_extra, _, _ = _ss_run(
         power_caps=None,
         power_caps_extra=np.array([5.0, 5.0, 5.0]),
         space_pins=None, extra_starts=None,
-    ),
+    ), warm=_ss_init,
 )
 R.check(
     "power_caps_extra is a total cap, so the DHW block is subtracted twice",
@@ -38784,7 +38782,7 @@ R.check(
     f"it as a space-only ceiling",
 )
 
-_ss_none_extra, _, _ = _ss_run([2.0, 0.0, 2.0])
+_ss_none_extra, _, _ = _ss_run([2.0, 0.0, 2.0], warm=_ss_init)
 R.check(
     "the extra-cap arm is silent when power_caps_extra is None",
     list(_ss_none_extra) == [4.0, 6.0, 4.0],
@@ -38802,15 +38800,13 @@ R.check(
 )
 
 _ss_cold, _, _ = _ss_run([0.0, 0.0, 0.0])
+_ss_cold_starts, _ss_warm = _ss_calls[0]["starts"] if _ss_calls else [], _ss_run([0.0, 0.0, 0.0], warm=_ss_init)[0]
 R.check(
-    "the first solve (no warm start) adds the three structural seeds and "
-    "the all-off start (D0-s3-02)",
-    len(_ss_calls) == 1 and len(_ss_calls[0]["starts"]) == 5
-    and list(_ss_calls[0]["starts"][-1])
-    == [low for low, _ in _ss_calls[0]["bounds"]],
-    f"nstarts={len(_ss_calls[0]['starts']) if _ss_calls else 0} — 1 means "
-    f"the warm-start gate was inverted and the D0-01 seeds never ran; 4 "
-    f"means the all-off start was dropped",
+    "the first solve (no warm start) adds the three structural seeds and neither descends nor ranks the all-off plan, "
+    "which _lowest_arm runs as an arm of its own (D0-s3-02)",
+    len(_ss_cold_starts) == 4 and list(_ss_cold) == [6.0] * 3 == list(_ss_warm) and not any(
+        list(s) == [lo for lo, _ in _ss_calls[0]["bounds"]] for s in _ss_cold_starts),
+    f"nstarts={len(_ss_cold_starts)} cold {list(_ss_cold)} warm {list(_ss_warm)}; 1: gate inverted, 5: all-off descended",
 )
 
 _ss_pin_h = _SsNS(
@@ -98969,7 +98965,7 @@ _DSP_E_STARTS = {
 
 
 def _dsp_e_solve(seen, start):
-    args = seen.solves[0]
+    args = next(a for a in seen.solves if a[7:8] != (_dsp_om._OFF,))  # a descended arm's solve, not the all-off arm's
     power, status, score = seen.opt._solve_space(_dsp_e_tank, start, *args[2:])
     return power, status, score, float(args[5](start, _dsp_e_tank))
 
@@ -99702,7 +99698,7 @@ _dsp_marked = np.full(96, 0.5)
 _dsp_real_commit = _dsp_om._commit_runs
 _dsp_om._commit_runs = lambda _opt, _h, scope, relaxed, *_rest: (relaxed[0], (*scope[:3], _dsp_marked))
 try:
-    _dsp_e.opt._solve_space(*_dsp_e.solves[0])
+    _dsp_e.opt._solve_space(*next(a for a in _dsp_e.solves if a[7:8] != (_dsp_om._OFF,)))
 finally:
     _dsp_om._commit_runs = _dsp_real_commit
 R.check(
@@ -104124,13 +104120,16 @@ def _sv_starts(dhw, share=None):
 _sv_space = _sv_starts(False)
 _sv_space_commits = list(_sv_commits)
 _sv_dhw = _sv_starts(True)
-R.check(
-    "the first multi-start of each solve path starts one run at the lower "
-    "bound, the all-off plan (D0-s3-02)",
-    bool(_sv_space) and bool(_sv_dhw)
-    and all(any(np.array_equal(s, lb) for s in starts)
-            for starts, lb in (_sv_space[0], _sv_dhw[0])),
-    f"{len(_sv_space)} space-only and {len(_sv_dhw)} DHW multi-starts",
+_sv_dhw_commits = list(_sv_commits)
+R.check(
+    "the space-only solve's first multi-start starts one run at the all-off "
+    "plan; the DHW path's descends from none, and its commit stage is handed "
+    "one plan per descent, the all-off plan folded in, never appended (D0-s3-02)",
+    bool(_sv_space) and bool(_sv_dhw) and bool(_sv_dhw_commits)
+    and any(np.array_equal(s, _sv_space[0][1]) for s in _sv_space[0][0])
+    and not any(np.array_equal(s, _sv_dhw[0][1]) for s in _sv_dhw[0][0])
+    and len(_sv_dhw_commits[0][0]) == 1,
+    f"{len(_sv_space)} space-only, {len(_sv_dhw)} DHW multi-starts, {len(_sv_dhw_commits)} commit stages",
 )
 R.check(
     "the space-only solve commits the all-off plan beside the descent's run, "
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 876ae079c6..9c1a400924 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106244,
+ "lines": 106242,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index c69f8d7706..181fc3392d 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -899,6 +899,9 @@ class _InBias:
     def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None):
         self.seen = (supply, heat_output_kw)
 
+    def observe_cop(self, cop, elec_kwh, turned=False):
+        self.cop = (cop, elec_kwh, turned)
+
 
 def _in_obs(flow, running, mode_key, live=True, sees=False):
     extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
@@ -1082,7 +1085,6 @@ R.check(
 )
 
 
-
 import asyncio  # noqa: E402
 from types import SimpleNamespace  # noqa: E402
 
@@ -1108,6 +1110,457 @@ def _rc_owner(params):
     return {"params": lambda: box[0], "publish": lambda **fields: box.__setitem__(0, replace(box[0], **fields))}
 
 
+R.section("a COP sensor answers alone for COP evidence, and the COP learner can be turned off (R11-OUTSIDE-COP-SOURCE part 2, #4002)")
+
+# R11-OUTSIDE-COP-SOURCE part 2 (outside request #4002 by Markus8510): a COP
+# sensor the user chooses (``flow_meter.read_cop``) is the COP evidence alone
+# where configured, read once per cycle; on a heat-counter install its readings
+# fold once per span as their electric-weighted mean. The switch
+# ``cop_learning_enabled`` (Markus8510's comment on #4002) stops the learner.
+# Null control throughout: an install without the keys folds as before (the
+# heat-metered and inference arms below, and the unchanged checks above).
+import asyncio  # noqa: E402
+
+from heatpump_optimizer import coordinator as _cs_cm  # noqa: E402
+from heatpump_optimizer.flow_lift import FlowCurveBias as _CsBias  # noqa: E402
+from heatpump_optimizer.thermal_model import InstallCapability as _CsCap, probe_install as _cs_probe  # noqa: E402
+
+_CS_COP = _in_const.CONF_COP_ENTITY
+_CS_POWER = {_in_const.CONF_POWER_ENTITY: "sensor.hp_power"}
+_CS_SENSOR = {**_CS_POWER, _CS_COP: "sensor.cop"}
+_CS_BOUNDS = (_cs_cm.HOUSE_LOSS_MIN_SAMPLE_HOURS, _cs_cm.HOUSE_LOSS_MAX_SAMPLE_HOURS)
+
+
+class _CsReader:
+    """A reader holding one COP reading and no other slot; records each key asked."""
+
+    def __init__(self, cop):
+        self.cop, self.asked = cop, []
+
+    def read(self, key):
+        self.asked.append(key)
+        value = self.cop if key == _CS_COP else None
+        return _InNs(ok=value is not None, value=value)
+
+
+_cs_cfg = {_CS_COP: "sensor.cop"}
+_cs_reads = {v: _in.read_cop(_CsReader(v), _cs_cfg) for v in (0.49, 0.5, 3.4, 10.0, 10.01)}
+_cs_unset = _CsReader(3.4)
+R.check(
+    "read_cop takes a reading inside 0.5..10 inclusive and none just outside; an unset slot is not read",
+    _cs_reads == {0.49: None, 0.5: 0.5, 3.4: 3.4, 10.0: 10.0, 10.01: None}
+    and _in.read_cop(_cs_unset, {}) is None and _cs_unset.asked == []
+    and _in.read_cop(_CsReader(None), _cs_cfg) is None,
+    f"{_cs_reads} asked {_cs_unset.asked}",
+)
+_cs_real = _InReader(FakeHass({"sensor.cop": FakeState("3.4", last_updated=minutes_ago(1, _IN_NOW))}),
+                     _cs_cfg, now=lambda: _IN_NOW)
+_cs_dead = _InReader(FakeHass({"sensor.cop": FakeState("3.4", last_updated=minutes_ago(600, _IN_NOW),
+                                                       last_reported=minutes_ago(45, _IN_NOW))}),
+                     _cs_cfg, now=lambda: _IN_NOW)
+_cs_idle = _InReader(FakeHass({"sensor.cop": FakeState("0", last_updated=minutes_ago(1, _IN_NOW))}),
+                     _cs_cfg, now=lambda: _IN_NOW)
+R.check(
+    "through the input reader a unitless COP state reads as itself; one re-reported and then silent "
+    "past 30 min, and an idle 0, are no reading",
+    _in.read_cop(_cs_real, _cs_cfg) == 3.4 and _in.read_cop(_cs_dead, _cs_cfg) is None
+    and _in.read_cop(_cs_idle, _cs_cfg) is None,
+    f"{_in.read_cop(_cs_real, _cs_cfg)!r} {_in.read_cop(_cs_dead, _cs_cfg)!r}",
+)
+
+
+def _cs_p(**cfg):
+    return _cs_probe({**_CS_SENSOR, **cfg})
+
+
+R.check(
+    "probe_install: a COP sensor's ratio is measured unless marked an estimate, whatever the power "
+    "meter's class; its hot-water flag is its own and falls back to the heat reading's",
+    _cs_p().cop_measured(False) and not _cs_p().cop_measured(True)
+    and not _cs_p(heat_pump_cop_source="estimate").cop_measured(False)
+    and not _cs_probe({**_CS_POWER, _CS_COP: "sensor.pump_estimated_cop"}).cop_measured(False)
+    and _cs_probe({"heat_pump_power_entity": "sensor.pump_estimated_power_draw", _CS_COP: "sensor.cop"}).cop_measured(False)
+    and _cs_p(heat_meter_sees_dhw=True).cop_measured(True)
+    and not _cs_p(heat_meter_sees_dhw=True, heat_pump_cop_sees_dhw=False).cop_measured(True)
+    and _cs_p(heat_pump_cop_sees_dhw=True).cop_measured(True) and not _cs_p(heat_pump_cop_sees_dhw=True).heat_sees_dhw
+    and not _cs_probe(_CS_POWER).cop_sensor and not _cs_probe({_CS_COP: ""}).cop_sensor,
+)
+_cs_bare = _CsCap(frozenset(), True, False)
+_cs_health = _t2_coord(**_CS_SENSOR)
+_cs_health._current_state.outdoor_temperature = 8.0
+_cs_health._observe_cop_health(3.0, sensor=True)
+R.check(
+    "a capability built without the probe claims no COP sensor, no estimate and no hot-water cover; a "
+    "sensor's health sample on the default curve keys the sensor's space baseline",
+    (_cs_bare.cop_sensor, _cs_bare.cop_estimated, _cs_bare.cop_sees_dhw) == (False, False, False)
+    and list(_cs_health._cop_baseline) == [(2, "sensor")],
+    f"{_cs_bare} {dict(_cs_health._cop_baseline)}",
+)
+R.check(
+    "the options flow refuses a COP sensor with neither a power meter nor a heat counter, judged only "
+    "on a save that touches one of the three keys",
+    _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, {}) == {"base": "cop_entity_needs_power"}
+    and _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, _CS_POWER) == {}
+    and _in.cop_entity_needs_power({_CS_COP: "sensor.cop"}, {"heat_pump_heat_energy_entity": "sensor.he"}) == {}
+    and _in.cop_entity_needs_power({"heat_pump_cop_sees_dhw": True}, {_CS_COP: "sensor.cop"}) == {}
+    and _in.cop_entity_needs_power({_in_const.CONF_POWER_ENTITY: None}, _CS_SENSOR) == {"base": "cop_entity_needs_power"},
+)
+
+
+def _cs_fold(ratio, heat=None, dhw=False, **cfg):
+    """One interval through the fold's tail, the sensor reading ``ratio`` x the modelled COP (``None``: no reading).
+
+    ``heat`` is a measured heat in units of the modelled COP x the 2 kW drawn.
+    ``(refusal, scale before, scale after, samples, baseline, measured COP)``.
+    """
+    c = _t2_coord(**cfg)
+    c._current_state.outdoor_temperature = 8.0
+    model = c._thermal_model.compute_cop_dhw(8.0, 48.0) if dhw else c._thermal_model.compute_cop(8.0)
+    before = c._cop_scale
+    refusal = c._fold_cop_evidence(2.0, 2.0, None if heat is None else heat * model * 2.0, (model, dhw, 48.0 if dhw else None),
+                                   observed_cop=None if ratio is None else ratio * model)
+    return refusal, before, c._cop_scale, c._cop_samples, dict(c._cop_baseline), c._measured_cop.cop
+
+
+_cs_up, _cs_null = _cs_fold(1.2, **_CS_SENSOR), _cs_fold(1.0, **_CS_SENSOR)
+_CS_THERMAL = {**_CS_POWER, _in_const.CONF_THERMAL_POWER_ENTITY: "sensor.heat"}
+_cs_rank = _cs_fold(1.2, heat=0.8, **_CS_THERMAL, **{_CS_COP: "sensor.cop"})
+_cs_heat = _cs_fold(None, heat=0.8, **_CS_THERMAL)
+R.check(
+    "a sensor reading 1.2 x the modelled COP targets 1.2 x the scale, and one reading the model leaves it "
+    "(null control); over a heat meter reading 0.8 x the sensor answers, while the meter alone lowers it",
+    abs(_in.cop_evidence(2.5, 2.0, 2.0, None, 1.0, 1.2 * 2.5)[1] - 1.2) < 1e-12
+    and _in.cop_evidence(2.5, 2.0, 2.0, 4.0, 1.0, 3.0) == (3.0, 1.0 * 3.0 / 2.5)
+    and _cs_up[0] is None and _cs_up[2] > _cs_up[1] and _cs_up[3] == 1
+    and _cs_null[0] is None and abs(_cs_null[2] - _cs_null[1]) < 1e-12 and _cs_null[3] == 1
+    and _cs_rank[0] is None and _cs_rank[2] == _cs_up[2]
+    and _cs_heat[0] is None and _cs_heat[2] < _cs_heat[1],
+    f"up {_cs_up[:4]} null {_cs_null[:4]} rank {_cs_rank[:4]} heat {_cs_heat[:4]}",
+)
+_CS_FLOW = {**_CS_POWER, _in_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
+            _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret"}
+_CS_MAP = {"heat_pump_cop_map": "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"}
+_cs_flow_rank = _cs_fold(1.2, heat=0.8, **_CS_FLOW, **{_CS_COP: "sensor.cop"})
+_cs_map_up, _cs_map_null = _cs_fold(1.2, **_CS_SENSOR, **_CS_MAP), _cs_fold(1.0, **_CS_SENSOR, **_CS_MAP)
+R.check(
+    "over flow-meter heat the sensor answers as over a thermal meter; under a performance map it trains "
+    "the map's scale alike, and a reading equal to the map's COP leaves it (null)",
+    _cs_flow_rank[0] is None and _cs_flow_rank[2] == _cs_up[2]
+    and _cs_map_up[0] is None and _cs_map_up[2] == _cs_up[2]
+    and _cs_map_null[0] is None and abs(_cs_map_null[2] - _cs_map_null[1]) < 1e-12,
+    f"flow {_cs_flow_rank[:4]} map {_cs_map_up[:4]} null {_cs_map_null[:4]}",
+)
+# A sensor's COP carries the lift of the supply the machine ran at, as a heat
+# reading's does, so the space reference is the law at that supply; without a
+# reading (null) it is the plan's own price.
+_cs_ref = _t2_coord(**_CS_SENSOR)
+_cs_ref._current_state.outdoor_temperature = 8.0
+_cs_ref._flow_bias.last_supply_c = 45.0
+_cs_ref_null = _cs_ref._cop_reference_curve()[0]
+_cs_ref._flow_bias.cop_reading = 3.0
+_cs_ref_read = _cs_ref._cop_reference_curve()[0]
+R.check(
+    "a COP sensor's reading is judged at the supply it ran at, as a heat reading is; with no reading the "
+    "reference is the plan's price (null)",
+    _cs_ref_read == _cs_ref._thermal_model.compute_cop_dhw(8.0, 45.0) != _cs_ref_null
+    and _cs_ref_null == _cs_ref._thermal_model.compute_cop(8.0)
+    and _in.space_reference_cop(_cs_ref._thermal_model, 8.0, True, 45.0) == _cs_ref_read
+    and _in.space_reference_cop(_cs_ref._thermal_model, 8.0, False, 45.0) == _cs_ref_null,
+    f"read {_cs_ref_read!r} null {_cs_ref_null!r}",
+)
+_cs_dead_fold = _cs_fold(None, heat=1.1, **_CS_THERMAL, **{_CS_COP: "sensor.cop"})
+_cs_infer = _cs_fold(None, **_CS_POWER)
+R.check(
+    "a configured sensor with no reading refuses no_cop_reading with a heat reading present, never "
+    "falling back to the heat or the inference; with no sensor the inference still folds (null)",
+    _cs_dead_fold[0] == "no_cop_reading" == _in_acc.COP_REFUSED_NO_COP
+    and _cs_dead_fold[2] == _cs_dead_fold[1] and _cs_dead_fold[3] == 0
+    and _cs_infer[0] is None and _cs_infer[3] == 1,
+    f"dead {_cs_dead_fold[:4]} inference {_cs_infer[:4]}",
+)
+_cs_est = _cs_fold(1.2, **_CS_SENSOR, heat_pump_cop_source="estimate")
+R.check(
+    "an estimate-class sensor trains the scale but records no measured COP and no health-watch sample; "
+    "a meter-class one records both, under the sensor's own baseline, apart from a heat meter's",
+    _cs_est[0] is None and _cs_est[2] == _cs_up[2] and _cs_est[3] == 1 and _cs_est[4] == {} and _cs_est[5] is None
+    and list(_cs_up[4]) == [(2, "sensor")] and _cs_up[5] is not None
+    and list(_cs_fold(None, heat=1.2, **_CS_THERMAL)[4]) == [(2, False)],
+    f"estimate {_cs_est} meter {_cs_up[4]} {_cs_up[5]}",
+)
+_cs_bands = {(b["outdoor_c"], b["hot_water"]) for b in _cs_cm.machine_evidence(
+    {(2, "sensor:dhw"): [3.0, 6], (1, "sensor"): [3.0, 6], (0, True): [3.0, 6], (-1, False): [3.0, 6]}, 0)["bands"]}
+R.check(
+    "the grade's evidence reads a COP sensor's hot-water baseline as hot water and its space one as space, "
+    "as it reads a heat meter's",
+    _cs_bands == {(6, True), (3, False), (0, True), (-3, False)}, f"{sorted(_cs_bands)}",
+)
+_cs_dhw = {f: _cs_fold(1.0, dhw=True, **_CS_SENSOR, **cfg)[4] for f, cfg in (
+    ("own on", {"heat_pump_cop_sees_dhw": True}), ("falls back", {"heat_meter_sees_dhw": True}),
+    ("own off", {"heat_meter_sees_dhw": True, "heat_pump_cop_sees_dhw": False}), ("unset", {}))}
+R.check(
+    "a hot-water interval records the sensor's hot-water baseline only where its own flag, or the heat "
+    "reading's it falls back to, says it sees that circuit",
+    {k: list(v) for k, v in _cs_dhw.items()} == {
+        "own on": [(2, "sensor:dhw")], "falls back": [(2, "sensor:dhw")], "own off": [], "unset": []},
+    f"{_cs_dhw}",
+)
+_cs_obs = {k: _t2_coord(**cfg)._learning_view()["cop_observability"] for k, cfg in (
+    ("sensor", _CS_SENSOR), ("sensor estimate", {**_CS_SENSOR, "heat_pump_cop_source": "estimate"}),
+    ("sensor, no electric figure", {_CS_COP: "sensor.cop"}), ("power alone", _CS_POWER), ("thermal power", _CS_THERMAL))}
+R.check(
+    "the published observability names a COP sensor, metered or an estimate; without an electric figure "
+    "it still needs a meter; an install without one reads as before (null control)",
+    _cs_obs == {"sensor": "sensor", "sensor estimate": "sensor_estimate", "sensor, no electric figure": "no_electric_meter",
+                "power alone": "not_measurable", "thermal power": "heat_metered"},
+    f"{_cs_obs}",
+)
+_cs_off = _t2_coord(**_CS_SENSOR, cop_learning_enabled=False)
+_cs_nopower = _t2_coord()
+_cs_on, _cs_onoff = _t2_coord(**_CS_SENSOR), _t2_coord(**_CS_SENSOR, cop_learning_enabled=False)
+_cs_map_off = _t2_coord(**_CS_SENSOR, **_CS_MAP, cop_learning_enabled=False)
+
+
+def _cs_learn(c):
+    c._learn_measured_cop(None)
+    return c._measured_cop.refusal
+
+
+_cs_on._load_scalar_learners({"cop_scale": 1.3, "cop_samples": 40})
+_cs_onoff._load_scalar_learners({"cop_scale": 1.3, "cop_samples": 40})
+R.check(
+    "the COP learner turned off refuses every interval, before the power check, and loads no learned "
+    "scale: the plan prices the configured one; on, the stored scale loads (null)",
+    _cs_learn(_cs_off) == "cop_learning_off" == _in_acc.COP_REFUSED_LEARNING_OFF
+    and _cs_learn(_cs_nopower) == "no_measured_power"
+    and (_cs_on._cop_scale, _cs_on._cop_samples) == (1.3, 40)
+    and (_cs_onoff._cop_scale, _cs_onoff._cop_samples) == (_cs_onoff._config.cop_scale, 0)
+    and _cs_onoff._thermal_params.cop_scale == _cs_onoff._config.cop_scale
+    and _cs_learn(_cs_map_off) == "cop_learning_off" and _cs_map_off._thermal_params.cop_map is not None
+    and _cs_map_off._thermal_params.cop_scale == _cs_map_off._config.cop_scale,
+    f"loads on {(_cs_on._cop_scale, _cs_on._cop_samples)} off {(_cs_onoff._cop_scale, _cs_onoff._cop_samples)}",
+)
+
+# The fold before the tail: on a COP-sensor install no interval is judged on
+# draw tracking and the ask probe never runs, read or not (InstallCapability.reads_cop,
+# FlowCurveBias.observed). The null is the same one-probe-short install without the
+# sensor, whose 672 flat cycles probe and latch draw_off_ask (the check above).
+_CS_N2 = dict(_in_n2_null, **{_CS_COP: "sensor.cop"})
+_cs_dead_run = _in_cop_end(_in_cop(_CS_N2))
+_cs_live_c = _in_cop(_CS_N2, pairs=[])
+_cs_live_c._flow_bias.cop_reading = 3.0
+_cs_live_run = _in_cop_end(_in_cop(_cs_live_c, pairs=_in_flat[:40]))
+R.check(
+    "a COP-sensor install never judges draw tracking or probes the ask: 672 flat cycles off the ask with "
+    "a dead sensor refuse no_cop_reading at the configured scale, the probe idle; with a reading each "
+    "cycle folds it; without the sensor the same cycles probe and latch draw_off_ask (null)",
+    _cs_dead_run == (1.0, _in_acc.ASK_PENDING, "no_cop_reading", None, False)
+    and _cs_live_c._cop_samples == 40 and _cs_live_run[2] is None and _cs_live_run[0] != 1.0
+    and _in_cop_runs["one probe"][1:3] == (_in_acc.ASK_IGNORED, _in_acc.COP_REFUSED_OFF_ASK),
+    f"dead {_cs_dead_run} live {_cs_live_run} samples {_cs_live_c._cop_samples}",
+)
+# n6: a held interval released later folds at its own scale and never takes the
+# cycle's sensor reading: the tail reads none itself.
+_cs_held = _t2_coord(**_CS_SENSOR)
+_cs_held._flow_bias.cop_reading = 3.0
+_cs_held_model = _cs_held._thermal_model.compute_cop(8.0)
+R.check(
+    "a released held interval on a COP-sensor install never folds the cycle's reading: it refuses no_cop_reading",
+    _cs_held._fold_cop_evidence(2.0, 2.0, None, (_cs_held_model, False, None), 1.0) == "no_cop_reading"
+    and _cs_held._cop_samples == 0,
+)
+
+
+def _cs_unusable(state):
+    """One interval whose COP sensor state ``state`` (``None``: no reading) is read through the InputReader
+    into the fold. Returns ``(refusal, frozen tally, freeze reason, steps run)``, the steps the held-interval
+    release and the probe's owed scale, spied: a frozen cycle runs neither."""
+    reader = _InReader(FakeHass({"sensor.cop": state} if state else {}), _CS_SENSOR, now=lambda: _IN_NOW)
+    c = _t2_coord(**_CS_SENSOR)
+    c._current_state.outdoor_temperature = 8.0
+    c._current_action, c._measured_power = {"power": 2.0}, 2.0
+    _in.observe_water(c._flow_bias, reader, c.effective_config, None, None, heat_energy.meter_of(c), 2.0)
+    c._input_health, steps, mc = reader.health, [], c._measured_cop
+    release, owed = mc.release, mc.owed_scale
+    mc.release = lambda *a, **k: steps.append("release") or release(*a, **k)
+    mc.owed_scale = lambda *a, **k: steps.append("probe") or owed(*a, **k)
+    refusal = c._fold_measured_cop(None)
+    return refusal, mc.frozen_refusals, c._learning_frozen(_CS_COP), steps
+
+
+# An unavailable, stale or missing COP sensor is an unusable input: the shared learning freeze
+# refuses the cycle (CONF_COP_ENTITY among the fold's keys) before any held interval is
+# released or the probe steps. A reading that reads but is out of 0.5..10 (an idle 0)
+# is no freeze: it refuses no_cop_reading in the tail.
+_cs_unus = {k: _cs_unusable(s) for k, s in (
+    ("unavailable", FakeState("unavailable", last_updated=minutes_ago(1, _IN_NOW))), ("missing", None),
+    ("stale", FakeState("3.4", last_updated=minutes_ago(600, _IN_NOW), last_reported=minutes_ago(45, _IN_NOW))),
+    ("idle 0", FakeState("0", last_updated=minutes_ago(1, _IN_NOW))),
+    ("live", FakeState("3.4", last_updated=minutes_ago(1, _IN_NOW))))}
+R.check(
+    "an unavailable, stale or missing COP sensor read through the input reader freezes the COP fold on its own key "
+    "(learners_frozen, the reason naming heat_pump_cop_entity, the frozen tally counted) and runs no held "
+    "release nor probe step; an idle 0 refuses no_cop_reading unfrozen, and a live reading folds (null)",
+    all(_cs_unus[k][0] == _in_acc.COP_REFUSED_FROZEN and _cs_unus[k][1] == 1 and _cs_unus[k][3] == []
+        and (_cs_unus[k][2] or "").endswith(":" + _CS_COP) for k in ("unavailable", "stale", "missing"))
+    and _cs_unus["stale"][2] == "stale:" + _CS_COP
+    and _cs_unus["idle 0"][:3] == ("no_cop_reading", 0, None) and _cs_unus["idle 0"][3] == ["release", "probe"]
+    and _cs_unus["live"][:3] == (None, 0, None) and _cs_unus["live"][3] == ["release", "probe"],
+    f"{_cs_unus}",
+)
+
+# The span's figure: readings 3, 4, 5 at 1, 1, 2 kWh read 4.25, where an
+# unweighted mean reads 4.0 and the last reading 5.0 (the design's null 5).
+_cs_b = _CsBias()
+_cs_open = []
+for _cs_cop, _cs_kwh in ((3.0, 1.0), (4.0, 1.0), (5.0, 2.0), (9.0, None), (9.0, 0.0)):
+    _cs_b.observe_cop(_cs_cop, _cs_kwh)
+    _cs_open.append(_cs_b.span_cop)
+_cs_b.observe_cop(None, 3.0, turned=True)
+_cs_span = _cs_b.span_cop
+_cs_b.observe_cop(6.0, 1.0, turned=True)
+R.check(
+    "the span's sensor COP is the electric-weighted mean, read only at its turn; a reading without "
+    "electricity weighs nothing; the next span starts empty, and the persisted flow bias carries none of it",
+    _cs_span == 4.25 and _cs_open == [None] * 5 and _cs_b.span_cop == 6.0 and _CsBias().span_cop is None
+    and _cs_b.as_dict() == {"bias_k": 0.0, "samples": 0},
+    f"{_cs_span!r} open {_cs_open} next {_cs_b.span_cop!r}",
+)
+_cs_m = heat_energy.HeatEnergyMeter()
+for _cs_h, _cs_e in ((0.0, 100.0), (0.5, 100.8), (1.0, 100.5)):
+    _cs_m.observe_counters(_IN_NOW + timedelta(hours=_cs_h), 10.0 + _cs_h, _cs_e, configured=True,
+                           cadence_h=0.5, bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
+    if _cs_h == 0.5:
+        _cs_cyc = (_cs_m.cycle_elec_kwh(3.0), _cs_m.cycle_elec_kwh(None))
+_cs_still = heat_energy.HeatEnergyMeter()
+for _cs_h in (0.0, 0.5):
+    _cs_still.observe_counters(_IN_NOW + timedelta(hours=_cs_h), 10.0, 100.0, configured=True,
+                               cadence_h=0.5, bounds_h=_CS_BOUNDS, max_heat_kw=30.0)
+R.check(
+    "a cycle's electricity is the power reading over the cycle, else the electric counter's step (0 kWh "
+    "for a counter that held); a counter running backwards, or no figure at all, is none",
+    _cs_cyc[0] == 1.5 and abs(_cs_cyc[1] - 0.8) < 1e-9 and _cs_m.cycle_elec_kwh(None) is None
+    and _cs_still.cycle_elec_kwh(None) == 0.0
+    and heat_energy.HeatEnergyMeter().cycle_elec_kwh(2.0) is None,
+    f"{_cs_cyc} backwards {_cs_m.cycle_elec_kwh(None)!r} held {_cs_still.cycle_elec_kwh(None)!r}",
+)
+
+
+def _cs_counter(cycles, power=True, energy=True, first=None, **cfg):
+    """Counter spans with a COP sensor through ``observe_water`` and the span close, as a cycle runs them.
+
+    ``cycles``: ``(COP reading, kW drawn)`` per cycle, from the opening read; a
+    span closes every second cycle after it. ``first``: ``"frozen"`` makes the
+    first span an unplanned charge, ``"refused"`` resets its heat counter.
+    Returns the coordinator and each cycle's ``(refusal, measured COP)``.
+    """
+    c = _t2_coord(**(_CS_POWER if power else {}), **({"heat_pump_energy_entity": "sensor.e"} if energy else {}),
+                  heat_pump_heat_energy_entity="sensor.he", heat_pump_cop_entity="sensor.cop", **cfg)
+    c._current_state.outdoor_temperature = 8.0
+    c._current_action = {"power": 2.0}
+    m, heat, elec, out = heat_energy.meter_of(c), 100.0, 50.0, []
+    for i, (cop, kw) in enumerate(cycles):
+        at = _IN_NOW + timedelta(hours=0.5 * i)
+        heat += 3.0 * kw * 0.5  # the counter's own heat: the sensor answers for the COP
+        elec += kw * 0.5
+        if first == "refused" and i == 2:
+            heat -= 50.0
+        m.observe_counters(at, heat, elec if energy else None, configured=True, cadence_h=0.5,
+                           bounds_h=_CS_BOUNDS, max_heat_kw=60.0)
+        m.tank_c = (m.tank_c[1], 40.0 + (10.0 if first == "frozen" and i == 2 else 0.0))
+        c._measured_power = kw if power else None
+        _in.observe_water(c._flow_bias, _CsReader(cop), c.effective_config, None, None, m, c._measured_power)
+        c._last_house_sample, c._last_house_sample_time = replace(c._current_state), at
+        c._learn_measured_cop()
+        asyncio.run(_cs_cm._async_learn_heat_span(c, {"cop": c._measured_cop.refusal == _in_acc.COP_REFUSED_SPAN_OPEN}))
+        out.append((c._measured_cop.refusal, c._measured_cop.cop))
+    return c, out
+
+
+# The opening read's reading is before the span; then 3.0 at 2 kW and 5.0 at
+# 6 kW: (3 x 1 + 5 x 3) / 4 = 4.5 (unweighted 4.0, last 5.0).
+_CS_ONE = [(7.0, 2.0), (3.0, 2.0), (5.0, 6.0)]
+_cs_w = {k: _cs_counter(_CS_ONE, **kw)[1][-1] for k, kw in (("power", {}), ("counter only", {"power": False}))}
+_cs_dead_span = _cs_counter([(None, 2.0)] * 3)[1][-1]
+R.check(
+    "a counter span folds the sensor's electric-weighted mean once, at its close, weighed by the power "
+    "reading or, without one, the electric counter's step; a span with no reading refuses no_cop_reading",
+    _cs_w == {"power": (None, 4.5), "counter only": (None, 4.5)}
+    and _cs_dead_span[0] == "no_cop_reading",
+    f"{_cs_w} dead {_cs_dead_span}",
+)
+# A first span frozen (an unplanned charge) or refused (its counter reset) still
+# takes its readings, 9.0 each, so the next span reads its own 3.0 alone.
+_CS_TWO = [(7.0, 2.0), (9.0, 2.0), (9.0, 2.0), (3.0, 2.0), (3.0, 2.0)]
+_cs_next = {k: _cs_counter(_CS_TWO, first=k)[1] for k in ("frozen", "refused", None)}
+_cs_span_off = _cs_counter(_CS_TWO, cop_learning_enabled=False)
+R.check(
+    "with the COP learner off no counter span folds: every cycle and every span close reads cop_learning_off",
+    _cs_span_off[1] == [("cop_learning_off", None)] * 5 and _cs_span_off[0]._cop_samples == 0,
+    f"{_cs_span_off[1]}",
+)
+R.check(
+    "a span frozen or refused at its close still drops its readings, so the next span folds its own alone",
+    _cs_next["frozen"][2][0] == "learners_frozen" and _cs_next["frozen"][4] == (None, 3.0)
+    and _cs_next["refused"][2][0] == "counter_reset" and _cs_next["refused"][4] == (None, 3.0)
+    and _cs_next[None][2] == (None, 9.0) and _cs_next[None][4] == (None, 3.0),
+    f"{_cs_next}",
+)
+
+# The same spans through the coordinator's own cycle read (``_update_current_state``,
+# its one ``observe_water`` call), the entities on the fake bus: the meter and the
+# power reading reach the flow bias only through that call's arguments (review
+# 9c643e3b7685, M2). D12 rows: a power meter without an electric counter weighs by
+# the power reading, a counter without a power meter by its step; null control, no
+# COP sensor publishes no span figure.
+_CS_T0 = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)
+
+
+def _cs_cycle_read(cycles, power=True, energy=True, sensor=True):
+    """Each cycle's ``(span COP, span turned)`` from ``_update_current_state`` at 30-minute steps."""
+    c = _t2_coord(**(_CS_POWER if power else {}), **({"heat_pump_energy_entity": "sensor.e"} if energy else {}),
+                  heat_pump_heat_energy_entity="sensor.he", **({_CS_COP: "sensor.cop"} if sensor else {}))
+    heat, elec, out = 100.0, 50.0, []
+    try:
+        for i, (cop, kw) in enumerate(cycles):
+            at = _CS_T0 + timedelta(minutes=30 * i)
+            _wp_dt.freeze(at)
+            heat, elec = heat + 3.0 * kw * 0.5, elec + kw * 0.5
+            for ent, val, unit in (("sensor.hp_power", kw, "kW"), ("sensor.he", heat, "kWh"),
+                                   ("sensor.e", elec, "kWh"), ("sensor.cop", cop, None)):
+                c.hass.states.set(ent, FakeState(f"{val}", last_updated=at, unit=unit))
+            asyncio.run(c._update_current_state())
+            out.append((c._flow_bias.span_cop, heat_energy.meter_of(c).span_turned))
+    finally:
+        _wp_dt.freeze(None)
+    return out
+
+
+_cs_read = {k: _cs_cycle_read(_CS_ONE, **kw) for k, kw in (
+    ("power", {"energy": False}), ("counter only", {"power": False}), ("both", {}),
+    ("neither", {"power": False, "energy": False}), ("no sensor", {"sensor": False}))}
+R.check(
+    "the coordinator's cycle read weighs the sensor's readings into the counter span through observe_water: "
+    "its close publishes 4.5 by the power reading, by the electric counter, or by both; with neither "
+    "no cycle has electricity and the span publishes none; null control, no COP sensor publishes none (review "
+    "9c643e3b7685, M2)",
+    _cs_read["power"] == _cs_read["counter only"] == _cs_read["both"] == [(None, True), (None, False), (4.5, True)]
+    and _cs_read["neither"] == _cs_read["no sensor"] == [(None, True), (None, False), (None, True)],
+    f"{_cs_read}",
+)
+
+# The scale's EWMA step (``flow_meter.cop_scale_step``, the COP fold's tail): the clip is a share of the
+# scale, so at scale 2 one sample moves it 0.1 either way; the in-band step is the plain EWMA (null).
+from heatpump_optimizer.flow_meter import cop_scale_step as _cs_step  # noqa: E402
+
+_cs_steps = (_cs_step(2.0, 4.0, 0.1, 0.05), _cs_step(2.0, 0.0, 0.1, 0.05), _cs_step(2.0, 2.5, 0.1, 0.05))
+R.check(
+    "the COP scale's step is clipped to max_step times the scale, not max_step itself: at scale 2 a "
+    "far target moves it to 2.1 or 1.9; null control, a target in band takes the plain EWMA step to 2.05",
+    all(abs(got - want) < 1e-12 for got, want in zip(_cs_steps, (2.1, 1.9, 2.05))),
+    f"{_cs_steps}",
+)
+
+
 R.section("#3769 R11-RECUT-dhw-charge-heat: a charge the plan never flagged, read by its metered heat")
 
 # D2-s3-08's unflagged arm. The readings and the plan's flag are the same for a
diff --git a/tests/features_model.py b/tests/features_model.py
index f4433f6b94..08fc348f0c 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -2333,130 +2333,38 @@ R.section("The DHW planner prices the coil at the published plan's wood (R11-NIG
 # at zero space power is not filtered out: these checks exist to catch it.
 import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
 import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
-from golden import make as _wf_mk, START as _WF_START, SCENARIOS as _WF_SC  # noqa: E402
 from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402
-from profiles import solve_inputs  # noqa: E402
-
-_WF_ADOPT_ATOL = 1e-4  # _co_optimize's adoption tolerance, the replan vs the entry schedule
-_WF_WOOD_CAP_K = 0.05
-_WF_DRAW_CAP_KW = 2e-4
-
-
-def _wf_window(calls, start, end):
-    """The credited draws of one build: the one _dhw_planner_draws call made
-    between its start and end, else None (no call, or several)."""
-    inside = calls[start:end]
-    return inside[0] if len(inside) == 1 else None
-
-
-def _wf_one(found, what):
-    """The single member of ``found`` (by identity), or the refusal naming it."""
-    uniq = list({id(x): x for x in found}.values())
-    if len(uniq) != 1:
-        return None, f"{len(uniq)} {what} (ran on nothing / ambiguous)"
-    return uniq[0], None
-
-
-def _wf_pair(builds, joints, walks, shipped):
-    """(P, walk, B, Q, refusal): the build that priced the published plan."""
-    walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")
-    if why:
-        return None, None, None, None, why
-    dhw_in, why = _wf_one([d for d, out in joints if out[1] is shipped.dhw], "published joint inputs")
-    if why:
-        return None, walk, None, None, why
-    b, why = _wf_one([x for x in builds if x.schedule is dhw_in], "published builds")
-    if why:
-        return None, walk, None, None, why
-    q = [x for x in builds if x.requirement is shipped.kept[1]]
-    q = q[0] if len(q) == 1 else None
-    p = b
-    if (q is not None and np.shape(q.schedule) == np.shape(b.schedule)
-            and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):
-        p = q
-    return p, walk, b, q, None
-
-
-def _wf_verdict(builds, joints, walks, shipped, n):
-    """(wood ok, draws ok, detail) of the two checks over one solve's records."""
-    p, walk, b, q, why = _wf_pair(builds, joints, walks, shipped)
-    if why:
-        return False, False, why
-    wood = None if p.wood is None else np.asarray(p.wood, dtype=float)
-    read = np.asarray(walk.read, dtype=float)
-    m = min(wood.size, read.size) if wood is not None else 0
-    gap = float(np.max(np.abs(wood[:m] - read[:m]))) if m else float("nan")
-    applied = np.asarray(walk.applied, dtype=float)
-    cred = None if p.credited is None else np.asarray(p.credited, dtype=float)
-    dm = min(cred.size, applied.size) if cred is not None else 0
-    dgap = float(np.max(np.abs(cred[:dm] - applied[:dm]))) if dm else float("nan")
-    site = f"P={p.site} B={b.site} Q={q.site if q is not None else None}"
-    return (
-        m > 1 and gap <= _WF_WOOD_CAP_K,
-        dm > 1 and applied.size == n and dgap <= _WF_DRAW_CAP_KW,
-        f"max |priced - published coil read| {gap:.4f} K over {m} steps; "
-        f"max |credited - applied| {dgap:.6f} kW over {dm} steps ({applied.size} coil calls); {site}",
-    )
-
-
-# The live solve: the tests/golden.py wood_coil scenario with a fading external
-# heat, every record spied where production makes it.
-_wf_real_sim = _wf_tm.ThermalModel.simulate_trajectory_with_dhw
-_wf_real_red = _wf_tm.dhw_coil_draw_reduction
-_wf_real_pd = _WfPlanner._dhw_planner_draws
-_wf_real_build = _WfPlanner._build_dhw_requirements
-_wf_real_joint = _wf_mod._realize_joint
-_wf_real_lowest = _wf_mod._lowest_arm
-_wf_applied: list = []
-_wf_pd: list = []
-_wf_builds: list = []
-_wf_joints: list = []
-_wf_walks: list = []
-_wf_shipped: list = []
-
-
-def _wf_sim_spy(self, *a, **k):
-    if k.get("coil_wood_read") is None:
-        n = len(k["space_power_schedule"] if "space_power_schedule" in k else a[1])
-        k["coil_wood_read"] = np.full(n, np.nan)
-    _wf_applied.clear()
-    out = _wf_real_sim(self, *a, **k)
-    _wf_walks.append(SimpleNamespace(out=out, read=k["coil_wood_read"], applied=list(_wf_applied)))
-    return out
-
-
-def _wf_red_spy(*a, **k):
-    out = _wf_real_red(*a, **k)
-    _wf_applied.append(out[0])
-    return out
-
-
-def _wf_pd_spy(self, raw, wood):
-    out = _wf_real_pd(self, raw, wood)
-    _wf_pd.append(np.array(out, dtype=float, copy=True))
-    return out
-
-
-def _wf_build_spy(self, *a, **k):
-    start = len(_wf_pd)
-    out = _wf_real_build(self, *a, **k)
-    caller = sys._getframe(2).f_code.co_name  # _dhw_build's caller: the build site
-    _wf_builds.append(SimpleNamespace(
-        schedule=out[0].schedule, requirement=out[1], wood=k.get("wood_temps"),
-        credited=_wf_window(_wf_pd, start, len(_wf_pd)), site=caller))
-    return out
-
-
-def _wf_joint_spy(*a, **k):
-    out = _wf_real_joint(*a, **k)
-    _wf_joints.append((k["dhw"] if "dhw" in k else a[2], out))
-    return out
-
-
-def _wf_lowest_spy(*a, **k):
-    out = _wf_real_lowest(*a, **k)
-    _wf_shipped.append(out)
-    return out
+from plants import (  # noqa: E402
+    _wf_mk,
+    _WF_START,
+    _WF_SC,
+    solve_inputs,
+    _WF_ADOPT_ATOL,
+    _WF_WOOD_CAP_K,
+    _WF_DRAW_CAP_KW,
+    _wf_window,
+    _wf_one,
+    _wf_pair,
+    _wf_verdict,
+    _wf_real_sim,
+    _wf_real_red,
+    _wf_real_pd,
+    _wf_real_build,
+    _wf_real_joint,
+    _wf_real_lowest,
+    _wf_applied,
+    _wf_pd,
+    _wf_builds,
+    _wf_joints,
+    _wf_walks,
+    _wf_shipped,
+    _wf_sim_spy,
+    _wf_red_spy,
+    _wf_pd_spy,
+    _wf_build_spy,
+    _wf_joint_spy,
+    _wf_lowest_spy,
+)
 
 
 _wf_b = _wf_mk(**_WF_SC["wood_coil"])
diff --git a/tests/features_plan.py b/tests/features_plan.py
index f231f431f6..584c073b57 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -2867,7 +2867,7 @@ for _sa_name, _sa_p, _sa_kw in _SA_ROWS:
         f"plan ({_sa_name})",
         _sa_ra is not None and _sa_s1.published is not None and _sa_s0.published is not None
         and np.allclose(_sa_s1.published, _sa_walked(_sa_s1, _sa_ra, _sa_pm))
-        and not np.allclose(_sa_s1.published, _sa_walked(_sa_s1, None, _sa_pm))
+        and (not np.any(_sa_s1.space) or not np.allclose(_sa_s1.published, _sa_walked(_sa_s1, None, _sa_pm)))
         and np.allclose(_sa_s0.published, _sa_walked(_sa_s0, None, _sa_pm))
         and float(np.max(_sa_s1.published)) <= _sa_pm + 1e-9
         and (all(_sa_s1.arms + _sa_s0.arms) if _sa_kw.get("branch") else not any(_sa_s1.arms + _sa_s0.arms))
@@ -2875,6 +2875,19 @@ for _sa_name, _sa_p, _sa_kw in _SA_ROWS:
         f"published {None if _sa_s1.published is None else np.round(_sa_s1.published[:8], 3)} shipped "
         f"{np.round(_sa_s1.space[:8], 3)} arms {_sa_s1.arms}",
     )
+# On the combi store's row the all-off arm scores lower than every descended arm, and its walk falls short of
+# its hot-water requirement. Priced beside the score (R11-D0-COMBI-DHW-BREACH-PRICE), that shortfall ranks a
+# descended arm first, so every row draws (D0-s3-02, D12). Null: unpriced, the all-off lower bound ships there.
+_sa_off_rows = sorted(name for name, (*_, s1, s0) in _sa_plants.items() if not np.any(s1.space))
+_sa_cb = _sa_plants["combi hot-water store"]
+with _sa_mk.patch.object(_sa_om, "hot_water_breach_cost", lambda *_a: 0.0):
+    _sa_cb_unpriced = _sa_solve(_sa_cb[3], _sa_cb[0])
+R.check(
+    "every row draws once the all-off arm's hot-water shortfall is priced; null: unpriced, the all-off plan ships on "
+    "the combi store's row at its lower bound (D0-s3-02)",
+    _sa_off_rows == [] and not np.any(_sa_cb_unpriced.space),
+    f"priced {_sa_off_rows}; unpriced combi draw {np.round(_sa_cb_unpriced.space[:8], 3)}",
+)
 
 # Unengaged (no start price, levels unclamped) the multi-start descends on the
 # true objective and its batch twin, both on the received draw: the batch is the
@@ -3525,6 +3538,13 @@ import heatpump_optimizer.optimizer as _sco_om  # noqa: E402
 
 _SCO_PAIR, _SCO_OFF, _SCO_STEPS = (1.0, 0.0), (501.0, 0.0), np.arange(96)
 _sco_real_plans, _sco_real_better = _sco_om._relaxed_plans, _sco_om._better_objective
+
+
+def _sco_rank(got):
+    """The score an arm ranks on (``_better_objective``): the objective plus the priced hot-water shortfall."""
+    return float(got.objective_value) + getattr(got, "dhw_breach_cost", 0.0)
+
+
 _sco_real_owd = _sco_om.HeatPumpOptimizer._optimize_with_dhw
 _sco_real_caps = _sco_om.HeatPumpOptimizer._build_space_power_caps
 
@@ -3561,7 +3581,7 @@ def _sco_arm(arm, caps=None):
         return res, {"operand": relaxed[:1], "unpriced": relaxed[-1:]}.get(arm, relaxed)
 
     def better(left, right):
-        scored.append(float(right.objective_value))
+        scored.append(_sco_rank(right))
         return _sco_real_better(left, right)
 
     _sco_om._relaxed_plans, _sco_om._better_objective = plans, better
@@ -3578,7 +3598,7 @@ def _sco_same(a, b):
 
 
 _sco = {arm: _sco_arm(arm) for arm in ("both", "operand", "unpriced")}
-_sco_of = {arm: float(got[0][1].objective_value) for arm, got in _sco.items()}
+_sco_of = {arm: _sco_rank(got[0][1]) for arm, got in _sco.items()}
 _sco_win = min(("operand", "unpriced"), key=_sco_of.get)
 R.check(
     "a first solve with a stop priced publishes at most each descent arm run alone "
@@ -3591,7 +3611,7 @@ R.check(
     "the branched solve scores the operand and the unpriced arm exactly as each runs alone, "
     "descends once from the first call's starts, one descent and its result per single-arm stage call, "
     "and ships the winning arm's availability and hot-water requirement (R11-SEAM-solver-coopt)",
-    _sco_scored == [_sco_of["operand"], _sco_of["unpriced"]]
+    _sco_scored[:2] == [_sco_of["operand"], _sco_of["unpriced"]] and len(_sco_scored) == 3  # then the all-off arm
     and sum(n > 2 for n, *_ in _sco_calls) == 1
     and all(plans == (2 if arm == "both" else 1) and res for _, arm, plans, res in _sco_calls)
     and {arm for _, arm, *_ in _sco_calls} == {"both", "operand", "unpriced"}
@@ -3617,7 +3637,10 @@ def _sco_lo_through(arm, first):
     _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = f"avail {arm}", f"requirement {arm}"
     _sco_lo_opt._combi_dhw_fraction = f"fraction {arm}"
     kept = getattr(_sco_om, "_arm_state", lambda o: (o._space_avail, o._dhw_requirement))(_sco_lo_opt)
-    return SimpleNamespace(objective_value={"both": 3.0, "operand": 1.0, "unpriced": 2.0}[arm], arm=arm, kept=kept)
+    return SimpleNamespace(objective_value=_sco_lo_scores[arm], dhw_breach_cost=0.0, arm=arm, kept=kept, dhw_shortfall_k=0.0)
+
+
+_sco_lo_scores = {"off": 4.0, "both": 3.0, "operand": 1.0, "unpriced": 2.0}
 
 
 _sco_lo = getattr(_sco_om, "_lowest_arm", None)
@@ -3633,13 +3656,29 @@ R.check(
     "fraction, the lowest ships with its own, and an unbranched solve runs the both arm alone "
     "(R11-SEAM-solver-coopt, R11-SEAM-combi-split)",
     _sco_lo is not None
-    and [a for a, *_ in _sco_lo_entries] == ["both", "operand", "unpriced"]
+    and [a for a, *_ in _sco_lo_entries] == ["off", "both", "operand", "unpriced"]
     and all(entry[1:] == ("entry avail", "entry requirement", "entry fraction") for entry in _sco_lo_entries)
     and _sco_lo_branched.arm == "operand"
     and _sco_lo_state == ("avail operand", "requirement operand", "fraction operand")
-    and [a for a, *_ in _sco_lo_seen] == ["both"] and _sco_lo_plain.arm == "both",
+    and [a for a, *_ in _sco_lo_seen] == ["off", "both"] and _sco_lo_plain.arm == "both",
     f"{_sco_lo_entries} {_sco_lo_state} {_sco_lo_seen}",
 )
+# The all-off arm (D0-s3-02) runs first, outside the both arm's ``first`` cache,
+# and ships only where it scores lower than every descended arm by the 1e-9 tie
+# margin: on a tie the descended plan ships, with its own state restored.
+_sco_lo_off = []
+for _sco_lo_scores["off"] in (0.5, 1.0, 1.0 - 2e-9):
+    _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = "entry avail", "entry requirement"
+    _sco_lo_seen.clear()
+    _sco_lo_off.append((_sco_lo(_sco_lo_opt, _sco_lo_through, True).arm, _sco_lo_opt._space_avail,
+                        _sco_lo(_sco_lo_opt, _sco_lo_through, False).arm))
+_sco_lo_scores["off"] = 4.0
+R.check(
+    "the all-off arm ships, with its own state, only where it scores lower than every descended arm by more "
+    "than the 1e-9 tie margin; a tie ships the descended plan (D0-s3-02)",
+    _sco_lo_off == [("off", "avail off", "off"), ("operand", "avail operand", "off"), ("off", "avail off", "off")],
+    f"{_sco_lo_off}",
+)
 # The same on a combi store's solve. The flux exchange inside ``_co_optimize``
 # sets the fraction, so each arm leaves its own; the published fraction and the
 # baseline it prices must be the shipped arm's. No combi store branches in
@@ -3746,7 +3785,7 @@ try:
     _sco_capped = {arm: _sco_arm(arm, _sco_caps(False))[0][1] for arm in ("both", "operand", "unpriced")}
 finally:
     _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_real_owd
-_sco_capped_of = {arm: float(got.objective_value) for arm, got in _sco_capped.items()}
+_sco_capped_of = {arm: _sco_rank(got) for arm, got in _sco_capped.items()}
 R.check(
     "a first solve under a space-power cap that does not throttle still branches over the "
     "descent arms and publishes at most each arm run alone (R11-SEAM-solver-coopt; Bankaifan, "
@@ -6156,4 +6195,715 @@ R.check(
     f"{_smb_bound_out}",
 )
 
+R.section("R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall")
+
+from datetime import timezone as _bp_tz  # noqa: E402
+from heatpump_optimizer import dhw_planner as _bp_dp  # noqa: E402
+import logging as _bp_logging  # noqa: E402
+
+# The price is the cost LP's slack: each step more than SHORTFALL_K under the requirement pays its gap, K,
+# at 1000 x (max |price| + 1); a step exactly SHORTFALL_K short pays nothing. Index 0 is the initial tank.
+_bp_p = np.array([0.1, -0.4, 0.3, 0.2, 0.1])
+_bp_req = np.array([50.0, 50.0, 50.0, 50.0, 0.05])
+R.check(
+    "the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K",
+    _bp_dp.shortfall_price(_bp_p) == 1400.0
+    and _bp_dp.hot_water_breach_cost(_bp_req, np.array([99.0, 50.0, 49.96, 49.0, 47.5, 0.0]), _bp_p) == 4900.0
+    and _bp_dp.hot_water_breach_cost(_bp_req, np.array([0.0, 51.0, 50.0, 49.96, 50.0, 0.0]), _bp_p) == 0.0
+    # A trajectory as long as the requirement has no initial entry to drop; a longer one is read on the overlap.
+    and _bp_dp.hot_water_gaps([45.0, 40.0], [40.0, 45.0]).tolist() == [5.0, -5.0]
+    and _bp_dp.hot_water_gaps([45.0, 40.0], [50.0, 44.0, 40.0, 30.0]).tolist() == [1.0, 0.0],
+    f"{_bp_dp.shortfall_price(_bp_p)} "
+    f"{_bp_dp.hot_water_breach_cost(_bp_req, np.array([99.0, 50.0, 49.96, 49.0, 47.5, 0.0]), _bp_p)}",
+)
+
+# The cost LP prices its own slack through the same function. With free slack (the price patched to 0) it
+# buys no hot water for a tank 15 K under a requirement it can reach. At the LP's price it heats the tank.
+from plants import _dhw_ctx as _bp_ctx  # noqa: E402
+
+_bp_opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(dhw_enabled=True)), _dsp_om.OptimizationConfig())
+
+
+def _bp_lp():
+    plan = _bp_dp.DhwPlanner(_bp_opt.model, _bp_opt.config, _bp_opt._pv_surplus, _bp_opt._price_known)._plan_dhw_min_cost(
+        _bp_ctx(prices=np.full(12, 1.0), outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_bp_opt.model.params,
+                c_dhw=0.2, p_dhw_max=3.0), 45.0, np.full(12, 60.0), np.zeros(12), np.full(12, 60.0))
+    return None if plan is None else float(np.sum(plan))
+
+
+_bp_lp1 = _bp_lp()
+with _sa_mk.patch.object(_bp_dp, "shortfall_price", lambda prices: 0.0):
+    _bp_lp0 = _bp_lp()
+R.check(
+    "the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank",
+    _bp_lp1 is not None and _bp_lp1 > 0.0 and _bp_lp0 == 0.0,
+    f"priced {_bp_lp1} free {_bp_lp0}",
+)
+
+
+
+def _bp_report(requirement, trajectory):
+    """``dhw_floor_breach_c`` as ``_publish_breach_reports`` writes it for a blocked hot-water channel."""
+    o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters()),
+                                  _dsp_om.OptimizationConfig(horizon_hours=6, time_step_minutes=60))
+    o._dhw_requirement = np.array(requirement, dtype=float)
+    res = SimpleNamespace(predictive_info={}, sensor_trajectory=lambda _two: [21.0, 21.0, 21.0],
+                          dhw_temp_trajectory=trajectory)
+    o._publish_breach_reports(res, None, True, True, 2, np.array([19.0, 19.0]), None, None)
+    return res.predictive_info.get("dhw_floor_breach_c")
+
+
+# The breach report reads the same gaps: its worst step under the requirement, and 0.0 where every step holds.
+R.check(
+    "dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held",
+    _bp_report([45.0, 40.0], [50.0, 44.6, 40.0]) == 0.4 and _bp_report([45.0, 40.0], [50.0, 46.0, 41.0]) == 0.0,
+    f"{_bp_report([45.0, 40.0], [50.0, 44.6, 40.0])} {_bp_report([45.0, 40.0], [50.0, 46.0, 41.0])}",
+)
+
+def _bp_solve(plant, priced=True):
+    """``plant`` at 0 C, every descent arm forced: per ``_lowest_arm`` call the shipped arm's tank walk and
+    its worst hot-water shortfall, K, and the published tank trajectory; ``priced=False`` zeroes the price."""
+    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(
+        min_electrical_power=0.53, max_electrical_power=3.0, dhw_enabled=True, dhw_tank_volume=200.0, **plant)),
+        _dsp_om.OptimizationConfig(clamp_planned_levels=True))
+    n, real_lo, real_owd, calls = opt.config.n_steps, _dsp_om._lowest_arm, opt._optimize_with_dhw, []
+
+    def lowest(o, through, branch):
+        got = real_lo(o, through, branch)
+        req = np.asarray(got.kept[1], dtype=float)
+        calls.append((np.asarray(got.walk[4], dtype=float), float(np.max(req - got.walk[4][1:req.size + 1]))))
+        return got
+    opt._optimize_with_dhw = lambda h, planner: real_owd(_sa_dc.replace(h, branch_descents=True), planner)
+    state = _dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
+    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                          outdoor_temps=np.full(n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc))
+    with _sa_mk.patch.object(_dsp_om, "_lowest_arm", lowest), \
+            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", _dsp_om.hot_water_breach_cost if priced
+                                else (lambda *a: 0.0)):
+        res = opt.optimize(inputs=inputs)
+    tank = np.asarray(res.dhw_temp_trajectory, dtype=float)
+    return calls, [short for walk, short in calls if np.array_equal(walk, tank)], res
+
+
+# #4183's combi house: the fixed valve target's solve falls 14.988 K under its requirement, the smart-write
+# hold candidate's 18.874 K, and on electricity alone the hold candidate ranked lower and shipped. Priced,
+# the published plan is the one least under it. The fixture must separate the two (a precondition it
+# asserts); null: the price zeroed ships the hold candidate again.
+_bp_combi = {"dhw_combi_tank_enabled": True, "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
+             "buffer_tank_volume": 504.0, "mixing_valve_mode": "smart_write"}
+_bp_c1, _bp_s1, _bp_cr1 = _bp_solve(_bp_combi)
+_bp_c0, _bp_s0, _ = _bp_solve(_bp_combi, priced=False)
+_bp_least = min((short for _, short in _bp_c1), default=None)
+R.check(
+    "combi store at 0 C: the published plan is the candidate least under its hot-water requirement "
+    "(null: unpriced, the hold candidate further under it ships)",
+    len(_bp_c1) >= 2 and max(s for _, s in _bp_c1) - _bp_least > 0.05
+    and len(_bp_s1) == 1 and _bp_s1[0] <= _bp_least + 0.05
+    and len(_bp_s0) == 1 and _bp_s0[0] > _bp_least + 0.05,
+    f"calls {[round(s, 3) for _, s in _bp_c1]} published {_bp_s1} unpriced {_bp_s0}",
+)
+
+# The D12 rows where no candidate's walk falls more than SHORTFALL_K under its requirement. There the
+# price adds 0.0, and the plan is byte-identical priced and unpriced. The rows: a separate store with and
+# without a buffer behind a valve, and a combi flag with no store to carry it. Each row asserts its own
+# precondition, that every candidate holds.
+_bp_held = []
+for _bp_name, _bp_plant in (
+    ("separate store, no buffer", {}),
+    ("separate store, 750 l buffer behind a valve", {"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
+    ("combi enabled, no buffer", {**_bp_combi, "buffer_tank_volume": 0.0}),
+    ("separate store, 750 l buffer, smart-write valve", {"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_write"}),
+):
+    _bp_rc1, _, _bp_r1 = _bp_solve(_bp_plant)
+    _bp_rc0, _, _bp_r0 = _bp_solve(_bp_plant, priced=False)
+    _bp_held.append(_bp_r1.dhw_breach_cost)
+    R.check(
+        f"no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced ({_bp_name})",
+        bool(_bp_rc1) and all(s <= 0.05 for _, s in _bp_rc1)
+        and np.asarray(_bp_r1.power_schedule).tobytes() == np.asarray(_bp_r0.power_schedule).tobytes()
+        and np.asarray(_bp_r1.dhw_power_schedule).tobytes() == np.asarray(_bp_r0.dhw_power_schedule).tobytes()
+        and _bp_r1.objective_value == _bp_r0.objective_value,
+        f"shorts {[round(s, 3) for _, s in _bp_rc1]}",
+    )
+
+# The solve's clock is the module's one time import, ``_time_mod``. A fake clock reads 0 s at the start
+# and 1 s after: both paths publish and log 1000.0 ms. A hot-water solve's first yield is the 0.002 s at
+# the seam between its LP and gradient stages; a space-only solve has no such yield. The 0.002 s is a
+# design choice, timing only.
+class _BpClock:
+    def __init__(self):
+        self.reads, self.slept = 0, []
+
+    def monotonic(self):
+        self.reads += 1
+        return 0.0 if self.reads == 1 else 1.0
+
+    def sleep(self, seconds):
+        self.slept.append(seconds)
+
+
+class _BpLog(_bp_logging.Handler):
+    def __init__(self):
+        super().__init__()
+        self.ms = []
+
+    def emit(self, record):
+        if "completed in" in record.msg:
+            self.ms.append(record.args[0])
+
+
+_bp_clocked = []
+for _bp_hot in (False, True):
+    _bp_o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(dhw_enabled=_bp_hot)),
+                                      _dsp_om.OptimizationConfig())
+    _bp_n, _bp_c, _bp_h = _bp_o.config.n_steps, _BpClock(), _BpLog()
+    _dsp_om._LOGGER.addHandler(_bp_h)
+    _bp_level, _ = _dsp_om._LOGGER.level, _dsp_om._LOGGER.setLevel(_bp_logging.INFO)
+    try:
+        with _sa_mk.patch.object(_dsp_om, "_time_mod", _bp_c):
+            _bp_r = _bp_o.optimize(inputs=solve_inputs(
+                initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0),
+                prices=0.2 + 0.1 * np.sin(np.arange(_bp_n) * 4 * np.pi / _bp_n), outdoor_temps=np.full(_bp_n, 0.0),
+                start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
+    finally:
+        _dsp_om._LOGGER.removeHandler(_bp_h)
+        _dsp_om._LOGGER.setLevel(_bp_level)
+    _bp_clocked.append((_bp_r.solve_time_ms, _bp_h.ms, _bp_c.slept[:1]))
+    _bp_held += [] if _bp_hot else [_bp_r.dhw_breach_cost]
+R.check(
+    "the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water "
+    "solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not",
+    _bp_clocked == [(1000.0, [1000.0], [0]), (1000.0, [1000.0], [0.002])],
+    f"{_bp_clocked}",
+)
+
+# Each side's breach cost counts in the ranking: an incumbent that breaches yields to a dearer plan that
+# holds, and a cheaper challenger that breaches does not displace one that holds.
+_bp_plan = lambda objective, breach: SimpleNamespace(objective_value=objective, dhw_breach_cost=breach)  # noqa: E731
+_bp_short, _bp_holds, _bp_cheap = _bp_plan(1.0, 5.0), _bp_plan(2.0, 0.0), _bp_plan(0.5, 5.0)
+R.check(
+    "_better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a "
+    "dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds",
+    _dsp_om._better_objective(_bp_short, _bp_holds) is _bp_holds
+    and _dsp_om._better_objective(_bp_holds, _bp_cheap) is _bp_holds,
+)
+
+# The result publishes the shipped walk's priced shortfall beside its objective: the combi plan's, which
+# falls 14.988 K under, and 0.0 on each row whose walk holds and on a space-only solve.
+R.check(
+    "the result carries its walk's priced hot-water shortfall: positive on the breaching combi plan, 0.0 where "
+    "every step holds and off a hot-water solve",
+    _bp_cr1.dhw_breach_cost > 0.0 and _bp_held == [0.0, 0.0, 0.0, 0.0, 0.0],
+    f"combi {_bp_cr1.dhw_breach_cost} held {_bp_held}",
+)
+
+
+def _bp_rank(plant, out_c, clamp, priced=True, fixed_gap_k=0.0):
+    """``plant`` at ``out_c``, two lists. Per ``_co_optimize`` call: whether it scored its re-planned hot-water
+    candidate, whether it adopted it (the returned plan is not the incumbent's), and, on a refusal, whether the
+    requirement it entered with stands (``None`` once adopted). Per valve hold ranking: each side's objective
+    and ``dhw_breach_cost``, and the side taken. ``priced=False`` zeroes the price. ``fixed_gap_k`` adds the
+    price of one step that many K beyond SHORTFALL_K to every walk priced before the hold candidate is
+    derived: the fixed target's, whose arms all carry it alike."""
+    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(**{
+        "min_electrical_power": 0.53, "max_electrical_power": 3.0, "dhw_enabled": True, "dhw_tank_volume": 200.0,
+        **plant})), _dsp_om.OptimizationConfig(clamp_planned_levels=clamp))
+    real_co, real_derive, real_better, seen = opt._co_optimize, opt._derive_hold_schedule, _dsp_om._better_objective, {}
+    coopt, holds = [], []
+
+    def co(h, **kw):
+        if kw["solve_space"].keywords.get("arm") == _dsp_om._OFF:  # the all-off arm, run first (#4183), is not ranked here
+            return real_co(h, **kw)
+        scored, entry = [], opt._dhw_requirement
+        got = real_co(h, **{**kw, "solve_space": lambda *a, **k: scored.append(1) or kw["solve_space"](*a, **k)})
+        adopted = got[1] is not kw["dhw_power"]
+        coopt.append((bool(scored), adopted, None if adopted else opt._dhw_requirement is entry))
+        return got
+
+    def derive(*a, **k):
+        got = real_derive(*a, **k)
+        seen["proposed"] = got is not None
+        return got
+
+    def better(left, right):
+        got = real_better(left, right)
+        if seen.get("proposed") and not holds and isinstance(right, _dsp_om.OptimizationResult):
+            holds.append((left.objective_value, left.dhw_breach_cost, right.objective_value, right.dhw_breach_cost,
+                          "hold" if got is right else "fixed"))
+        return got
+    def cost(requirement, tank, prices):
+        planted = 0.0 if seen.get("proposed") is not None else fixed_gap_k * _bp_dp.shortfall_price(prices)
+        return real_cost(requirement, tank, prices) + planted
+    real_cost = _dsp_om.hot_water_breach_cost
+    opt._co_optimize, opt._derive_hold_schedule = co, derive
+    n = opt.config.n_steps
+    with _sa_mk.patch.object(_dsp_om, "_better_objective", better), \
+            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", cost if priced else (lambda *a: 0.0)):
+        opt.optimize(inputs=solve_inputs(
+            initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c),
+            prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n), outdoor_temps=np.full(n, out_c),
+            start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
+    return coopt, holds
+
+
+# _co_optimize's re-planned hot-water plan on a separate store is a second hot-water plan, ranked with its
+# walk's priced shortfall (_hot_water_score). A weak 1.5 kW pump at 0 C, levels free: the candidate scores
+# lower on electricity but its walk falls under the requirement where the incumbent's holds, and it is
+# refused. A 120 l tank at -10 C, levels clamped: the candidate scores higher but holds where the incumbent
+# falls short, and it is adopted. Null: the price zeroed reverses both. Each row asserts it scored a candidate;
+# a refusal leaves the requirement the call entered with.
+_bp_weak = {"max_electrical_power": 1.5, "min_electrical_power": 0.4}
+_bp_co = [(_bp_rank(plant, out_c, clamp)[0][:1], _bp_rank(plant, out_c, clamp, priced=False)[0][:1])
+          for plant, out_c, clamp in ((_bp_weak, 0.0, False), ({"dhw_tank_volume": 120.0}, -10.0, True))]
+R.check(
+    "_co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall: a cheaper plan that "
+    "breaches is refused, a dearer one that holds is adopted, a refusal keeps the entry requirement (null: unpriced, "
+    "both reverse)",
+    _bp_co == [([(True, False, True)], [(True, True, None)]), ([(True, True, None)], [(True, False, True)])],
+    f"{_bp_co}",
+)
+
+# _hot_water_better walks each side's realized plan and weighs its breach at price_weight. A clamped install's
+# 0.2 kW of hot water, under the 0.53 kW floor, walks as its projection. A candidate scoring 1.5 lower whose
+# breach is 1 more is refused at price_weight 2.0. Null: at 1.0 it is adopted.
+def _bp_better(weight):
+    o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(min_electrical_power=0.53)),
+                                  _dsp_om.OptimizationConfig(clamp_planned_levels=True, price_weight=weight))
+    walked, space, dhw = [], np.array([1.0, 1.0, 0.0, 0.0]), np.array([0.2, 2.0, 0.0, 0.0])
+    h = SimpleNamespace(initial_state=None, step_hours=None, dt=1.0, valve_targets=None, prices=None)
+    with _sa_mk.patch.object(_dsp_om.WeatherSeries, "from_horizon", lambda h: None), \
+            _sa_mk.patch.object(_DspTM, "simulate_trajectory_with_dhw",
+                                lambda self, **k: walked.append(k["dhw_power_schedule"]) or (None,) * 8), \
+            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", lambda requirement, tank, prices: requirement):
+        verdict = _dsp_om._hot_water_better(o, h, None, (0.0, space, dhw, 0.0), (-1.5, space, dhw, 1.0))
+    real = _dsp_om._realize_joint(True, space, dhw, 0.53, o.model.params.max_electrical_power)[1]
+    return verdict, len(walked) == 2 and not np.array_equal(real, dhw) and all(np.array_equal(w, real) for w in walked)
+
+
+_bp_w2, _bp_w1 = _bp_better(2.0), _bp_better(1.0)
+R.check(
+    "_hot_water_better walks the realized plan and weighs the breach at price_weight: refused at 2.0, adopted at "
+    "1.0 (null)",
+    _bp_w2 == (False, True) and _bp_w1 == (True, True),
+    f"weight 2.0 {_bp_w2} weight 1.0 {_bp_w1}",
+)
+
+# _avoid_priced_switches (the switch pass) ranks its candidate with the same sum. The horizon and planner are
+# the ones optimize hands the pass on a priced install (hot water to heating stops the compressor); the
+# incumbent heats right after the afternoon charge, so the pass bans that charge and re-plans it. With the
+# planner's shortfall reading zero, a candidate scoring 1.0 lower whose walk falls further under its
+# requirement than the incumbent's is refused. Null: the price zeroed, it is adopted. The fixture asserts the
+# switch it prices, the charge it bans and that the walks differ.
+def _bp_switch_fixture():
+    params = _DspTP(min_electrical_power=1.5, max_electrical_power=5.5, dhw_enabled=True, buffer_tank_volume=750.0)
+    opt = _DspOpt(_DspTM(params), _DspCfg(clamp_planned_levels=False, cycling_cost=0.3))
+    opt.config.duty_switch_stop_probability, opt.config.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
+    real, seen, n = _dsp_om._avoid_priced_switches, [], opt.config.n_steps
+    with _sa_mk.patch.object(_dsp_om, "_avoid_priced_switches", lambda *a: seen.append(a[1:3] + a[5:6]) or real(*a)):
+        opt.optimize(inputs=solve_inputs(
+            initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0),
+            prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n), outdoor_temps=np.full(n, 0.0),
+            start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
+    h, planner, p_max = seen[0]
+    plan, requirement = _dsp_om._dhw_build(planner, h, p_max, wood_temps=planner._dhw_coil_wood_forecast(h))
+    space, dhw = np.zeros(n), np.asarray(plan.schedule, float)
+    space[68:70] = 3.0
+    return opt, h, planner, p_max, (space, dhw, "optimal"), requirement
+
+
+_bp_sw_opt, _bp_sw_h, _bp_sw_planner, _bp_sw_pmax, _bp_sw_incumbent, _bp_sw_req = _bp_switch_fixture()
+_bp_sw_avail = np.ones(_bp_sw_opt.config.n_steps)
+_bp_sw_stops, _bp_sw_floor = _dsp_om._priced_stops(_bp_sw_opt), _dsp_om._duty_floor(_bp_sw_opt)
+_bp_sw_shipped = _dsp_om._realize_joint(False, *_bp_sw_incumbent[:2], 1.5, _bp_sw_pmax)
+_bp_sw_ban = _ds_legs.switch_ban(_bp_sw_shipped[0], _bp_sw_stops, _bp_sw_floor, _dsp_om._leg_rule(_bp_sw_opt))
+
+
+def _bp_switch_run(cost):
+    """One switch pass at a candidate scoring 1.0 lower; what it returned, left behind, and each walk's cost."""
+    _bp_sw_opt._dhw_requirement, _bp_sw_opt._space_avail, walks = _bp_sw_req, _bp_sw_avail, []
+    planner = SimpleNamespace(_build_dhw_requirements=_bp_sw_planner._build_dhw_requirements,
+                              _dhw_coil_wood_forecast=_bp_sw_planner._dhw_coil_wood_forecast,
+                              _dhw_shortfall=lambda *a: (None, np.zeros(_bp_sw_opt.config.n_steps), None))
+    with _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", lambda *a: walks.append(cost(*a)) or walks[-1]):
+        out = _dsp_om._avoid_priced_switches(
+            _bp_sw_opt, _bp_sw_h, planner, lambda dhw, warm: (np.asarray(warm, float) * 0.5, "candidate", -1.0),
+            lambda *a: 0.0, _bp_sw_pmax, _bp_sw_incumbent)
+    return out, _bp_sw_opt._dhw_requirement, _bp_sw_opt._space_avail, walks
+
+
+_bp_sw_priced, _bp_sw_free = _bp_switch_run(_dsp_om.hot_water_breach_cost), _bp_switch_run(lambda *a: 0.0)
+_bp_sw_walks = _bp_sw_priced[3]
+R.check(
+    "a candidate scoring lower whose tank walk breaches further than the incumbent's is refused on its priced "
+    "shortfall, the incumbent's requirement and availability put back (null: unpriced, it is adopted)",
+    _ds_legs.switch_weight(*_bp_sw_shipped, _bp_sw_stops, _bp_sw_pmax, _bp_sw_floor, _dsp_om._leg_rule(_bp_sw_opt)) > 0
+    and _bp_sw_incumbent[1][67] > 0 and _bp_sw_ban[67]
+    and len(_bp_sw_walks) == 2 and _bp_sw_walks[0] > _bp_sw_walks[1] + 1.0
+    and _bp_sw_priced[0] is _bp_sw_incumbent and _bp_sw_priced[1] is _bp_sw_req
+    and _bp_sw_priced[2] is _bp_sw_avail and _bp_sw_free[0] is not _bp_sw_incumbent,
+    f"walk costs {_bp_sw_walks}, free adopted {_bp_sw_free[0] is not _bp_sw_incumbent}",
+)
+
+# D12, the mixing-valve axis on a separate store: a smart-write valve over a 750 l buffer, which is a store,
+# draws optimize's valve hold candidate. A separate store's own walk sits on SHORTFALL_K's edge. At -10 C the
+# fixed target breached 0.11 K beyond it under Haswell and held under SkylakeX. So at -5 C, where both walks
+# hold, the fixed target's walk is charged one step 1 K beyond it. Priced, the dearer hold candidate that holds
+# ships; null: unpriced, the fixed target does.
+_bp_sw = {"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_write"}
+_bp_h1 = _bp_rank(_bp_sw, -5.0, True, fixed_gap_k=1.0)[1]
+_bp_h0 = _bp_rank(_bp_sw, -5.0, True, priced=False, fixed_gap_k=1.0)[1]
+R.check(
+    "separate store under a smart-write valve: the hold candidate ranks with each side's breach cost, the dearer "
+    "hold that holds ships over the fixed target that breaches (null: unpriced, the fixed target ships)",
+    len(_bp_h1) == 1 and _bp_h1[0][1] > 0.0 == _bp_h1[0][3] and _bp_h1[0][2] > _bp_h1[0][0]
+    and _bp_h1[0][4] == "hold" and len(_bp_h0) == 1 and _bp_h0[0][4] == "fixed",
+    f"priced {_bp_h1} unpriced {_bp_h0}",
+)
+
+
+# ===========================================================================
+R.section("The all-off arm prices its hot water at its own walk (R11-NIGHTLY-COLD-RANK P2, #4183)")
+# design/r11-nightly-cold-rank 5c457b70: on a coil the all-off arm (D0-s3-02) ships only its own
+# self-priced loop build, priced at W(S, D) (_walk_inputs), or is withdrawn. Each row is the P1
+# fixture under the spies above; "forced" ranks the all-off arm in (_better_objective returns its
+# right argument, the all-off arm ranked last), the reviewer's forced predicate on #4183.
+from plants import (  # noqa: E402
+    _wf_mod,
+    _wf_tm,
+    _wf_mk,
+    _WF_START,
+    _WF_SC,
+    _WfPlanner,
+    _WF_ADOPT_ATOL,
+    _WF_WOOD_CAP_K,
+    _WF_DRAW_CAP_KW,
+    _wf_window,
+    _wf_one,
+    _wf_pair,
+    _wf_verdict,
+    _wf_real_sim,
+    _wf_real_red,
+    _wf_real_pd,
+    _wf_real_build,
+    _wf_real_joint,
+    _wf_real_lowest,
+    _wf_applied,
+    _wf_pd,
+    _wf_builds,
+    _wf_joints,
+    _wf_walks,
+    _wf_shipped,
+    _wf_sim_spy,
+    _wf_red_spy,
+    _wf_pd_spy,
+    _wf_build_spy,
+    _wf_joint_spy,
+    _wf_lowest_spy,
+)
+from heatpump_optimizer.runs import Approach as _CrApproach  # noqa: E402
+_cr_ext = np.zeros(len(_wf_mk(**_WF_SC["wood_coil"])["prices"]))
+_cr_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _cr_ext.size)) / 96.0)  # P1's fade-8 kW heat, as tests/features_model.py
+_cr_real_avoid, _cr_real_loop = _wf_mod._avoid_priced_switches, _wf_mod._published_walk
+_cr_rec: dict = {}
+
+
+def _cr_avoid_spy(*a, **k):
+    _cr_rec["avoid_arms"].append(sys._getframe(1).f_locals.get("arm"))
+    return _cr_real_avoid(*a, **k)
+
+
+def _cr_loop_spy(*a):
+    out = _cr_real_loop(*a)
+    if a[7] == "off" and a[8] is not None:  # the all-off arm on a coil: its self-pricing loop's result
+        _cr_rec["loops"].append(out)
+    return out
+
+
+def _cr_fc_spy(self, h, *a, **k):
+    _cr_rec.setdefault("hp", (self, h))
+    return _cr_real_fc(self, h, *a, **k)
+
+
+_cr_real_fc = _WfPlanner._dhw_coil_wood_forecast
+
+
+def _cr_scope_spy(*a, **k):
+    caller = sys._getframe(1)
+    if caller.f_code.co_name == "_solve_space" and caller.f_locals.get("arm") == "off":
+        _cr_rec["off_scopes"].append((a[2] is caller.f_locals["init_base"], caller.f_locals["warm_start"] is not None))
+    return _cr_real_scope(*a, **k)
+
+
+_cr_real_scope = _wf_mod._space_scope
+
+
+def _cr_better_spy(left, right):
+    _cr_rec["ranked"].append((left, right))
+    return right if _cr_rec["force"] else _wf_real_better(left, right)
+
+
+_wf_real_better = _wf_mod._better_objective
+
+
+import dataclasses  # noqa: E402
+
+
+def _cr_solve(force=True, opt=None, params=None, state=None, config=None, extra=(), pins=None, approach=None,
+              blocked=False, gate=None):
+    """One wood_coil solve with the P1 fade-8 kW heat, every record spied; the row's verdict and records."""
+    sc = dict(_WF_SC["wood_coil"])
+    sc["config_overrides"] = {**sc["config_overrides"], **(config or {})}
+    sc["state_overrides"] = {**sc["state_overrides"], **(state or {})}
+    b = _wf_mk(**sc, opt_overrides=opt, param_overrides=params)
+    for rows in (_wf_applied, _wf_pd, _wf_builds, _wf_joints, _wf_walks, _wf_shipped):
+        rows.clear()
+    _cr_rec.clear()
+    _cr_rec.update(avoid_arms=[], loops=[], ranked=[], joint_space=[], off_scopes=[], force=force, gate=gate)
+    patches = [
+        (_wf_tm.ThermalModel, "simulate_trajectory_with_dhw", _wf_sim_spy), (_wf_tm, "dhw_coil_draw_reduction", _wf_red_spy),
+        (_WfPlanner, "_dhw_planner_draws", _wf_pd_spy), (_WfPlanner, "_build_dhw_requirements", _wf_build_spy),
+        (_wf_mod, "_realize_joint", _wf_joint_spy), (_wf_mod, "_lowest_arm", _wf_lowest_spy),
+        (_wf_mod, "_avoid_priced_switches", _cr_avoid_spy), (_wf_mod, "_published_walk", _cr_loop_spy),
+        (_wf_mod, "_better_objective", _cr_better_spy), (_WfPlanner, "_dhw_coil_wood_forecast", _cr_fc_spy),
+        (_wf_mod, "_space_scope", _cr_scope_spy), *extra,
+    ]
+    saved = [(o, n, getattr(o, n)) for o, n, _ in patches]
+    try:
+        for o, n, v in patches:
+            setattr(o, n, v)
+        res = b["optimizer"].optimize(inputs=dataclasses.replace(solve_inputs(
+            initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
+            precipitation=b["rain"], solar_radiation=b["solar"], start_time=_WF_START, external_heat_kw=_cr_ext,
+            space_pins=pins, space_blocked=blocked), approach=approach))
+    finally:
+        for o, n, v in saved:
+            setattr(o, n, v)
+    shipped = _wf_shipped[-1]
+    p, walk, _, _, why = _wf_pair(_wf_builds, _wf_joints, _wf_walks, shipped)
+    ok = _wf_verdict(_wf_builds, _wf_joints, _wf_walks, shipped, len(np.asarray(res.dhw_power_schedule)))
+    return SimpleNamespace(res=res, shipped=shipped, p=p, walk=walk, ok=ok, why=why, builds=list(_wf_builds),
+                           joints=list(_wf_joints), store=b["optimizer"].model.params.buffer_is_store, **_cr_rec)
+
+
+def _cr_site(row):
+    return None if row.p is None else row.p.site
+
+
+def _cr_loop_builds(row):
+    return sum(x.site == "_published_walk" for x in row.builds)
+
+
+# T1: forced, the all-off arm ships its loop's last build, both P1 caps hold, and the published DHW floor
+# is that build's requirement (outer-plan-fields). Red at 45822d096a: 0.0622 K / 5.8e-4 kW, P = the entry build.
+# The hot-water gate is held open here (orchestrator ruling 2026-12-12 14:02Z): on this fixture it fires, the
+# row after this one.
+_cr1 = _cr_solve(extra=[(_wf_mod, "_off_breaches_hot_water", lambda off, descended: False)])
+R.check("T1: a forced all-off arm on a coil ships its self-priced build within both P1 caps",
+        _cr1.ok[:2] == (True, True) and _cr_site(_cr1) == "_published_walk"
+        and _cr1.shipped.kept[1] is _cr1.p.requirement and len(_cr1.loops) == 1 and _cr1.loops[0] is not None
+        and _cr1.store,
+        f"{_cr1.ok[2]}; loops {len(_cr1.loops)}; buffer a store {_cr1.store}")
+_cr_ib = {"w": [], "a": [], "base": []}
+_cr_pgw, _cr_aw, _cr_ss = (_wf_mod._price_guess_weights, _wf_mod.HeatPumpOptimizer._anticipatory_weights,
+                           _wf_mod.HeatPumpOptimizer._solve_space)
+
+
+def _cr_ib_spy(store, real):
+    def spy(*args, **kwargs):
+        out = real(*args, **kwargs)
+        _cr_ib[store].append(np.array(out, dtype=float))
+        return out
+    return spy
+
+
+def _cr_ss_spy(self, dhw_plan, warm_start, h, p_max, init_base, *args, **kwargs):
+    shape = _cr_ib["w"][-1] * _cr_ib["a"][-1] if _cr_ib["w"] and _cr_ib["a"] else None
+    _cr_ib["base"].append((np.array(init_base, dtype=float), p_max, self.model.params.min_electrical_power, shape))
+    return _cr_ss(self, dhw_plan, warm_start, h, p_max, init_base, *args, **kwargs)
+
+
+# The all-off arm stands undescended at its initial guess, so the guess band is behaviour, not a solver hint.
+# Every space solve starts inside [0.5 p_min, 0.8 p_max]. At a 2 kW floor the unbanded shape falls under it on
+# this fixture, so the band is exercised rather than met by the inputs alone.
+_cr_solve(params={"min_electrical_power": 2.0},
+          extra=[(_wf_mod, "_price_guess_weights", _cr_ib_spy("w", _cr_pgw)),
+                 (_wf_mod.HeatPumpOptimizer, "_anticipatory_weights", _cr_ib_spy("a", _cr_aw)),
+                 (_wf_mod.HeatPumpOptimizer, "_solve_space", _cr_ss_spy)])
+_cr_ib_base, _cr_ib_pmax, _cr_ib_pmin, _cr_ib_shape = _cr_ib["base"][0] if _cr_ib["base"] else (np.zeros(0), 0, 0, None)
+_cr_ib_raw = np.zeros(0) if _cr_ib_shape is None else _cr_ib_pmax * 0.6 * _cr_ib_shape
+_cr_ib_lo, _cr_ib_hi = 0.5 * _cr_ib_pmin, 0.8 * _cr_ib_pmax
+R.check("every space solve starts inside the guess band [0.5 p_min, 0.8 p_max], which the fixture's shape leaves",
+        len(_cr_ib["base"]) > 0 and _cr_ib_raw.shape == _cr_ib_base.shape
+        and bool(np.any((_cr_ib_raw < _cr_ib_lo) | (_cr_ib_raw > _cr_ib_hi)))
+        and all(bool(np.all((b >= 0.5 * pn - 1e-12) & (b <= 0.8 * pm + 1e-12))) for b, pm, pn, _ in _cr_ib["base"]),
+        f"solves {len(_cr_ib['base'])}; band [{_cr_ib_lo:.3f}, {_cr_ib_hi:.3f}]; "
+        f"raw [{float(np.min(_cr_ib_raw, initial=np.inf)):.3f}, {float(np.max(_cr_ib_raw, initial=-np.inf)):.3f}]")
+
+
+# T1 under the hot-water gate: the all-off arm's walk falls more than 0.05 K under its own requirement and the
+# descended arm's stays within it, so the gate withdraws the converged all-off arm and the descended arm ships.
+def _cr_gate_spy(off, descended):
+    out = _cr_real_gate(off, descended)
+    _cr_rec["gate"].append((off.dhw_shortfall_k, descended.dhw_shortfall_k, out))
+    return out
+
+
+_cr_real_gate = _wf_mod._off_breaches_hot_water
+_cr1g = _cr_solve(extra=[(_wf_mod, "_off_breaches_hot_water", _cr_gate_spy)], gate=[])
+R.check("T1 under the hot-water gate: the converged all-off arm, under its own hot-water requirement beside a "
+        "descended arm within it, is withdrawn and the descended arm ships",
+        [g for *_, g in _cr1g.gate] == [True] and _cr1g.gate[0][1] <= 0.05 < _cr1g.gate[0][0]
+        and len(_cr1g.loops) == 1 and _cr1g.loops[0] is not None and _cr_site(_cr1g) != "_published_walk",
+        f"gate (off K, descended K, withdrawn) {_cr1g.gate}; site {_cr_site(_cr1g)}")
+# T1 on the D12 buffer axis: the same coil house with no buffer volume.
+_cr1nb = _cr_solve(config={"buffer_tank_volume": 0.0})
+R.check("T1 with no buffer volume: the coil's forced all-off arm ships its self-priced build within both P1 caps",
+        _cr1nb.ok[:2] == (True, True) and _cr_site(_cr1nb) == "_published_walk"
+        and len(_cr1nb.loops) == 1 and _cr1nb.loops[0] is not None and not _cr1nb.store,
+        f"{_cr1nb.ok[2]}; loops {len(_cr1nb.loops)}; buffer a store {_cr1nb.store}")
+
+# T2: priced stops and a start price; the all-off arm makes no priced-switch candidate (no :492 build).
+# The hot-water gate is held open as in T1: with the walk's shortfall priced (R11-D0-COMBI-DHW-BREACH-PRICE)
+# the descended arm here adopts a plan that holds its requirement, so the gate withdraws the all-off arm.
+_cr2 = _cr_solve(opt={"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0),
+                      "duty_switch_off_seconds": (501.0, 0.0)},
+                 extra=[(_wf_mod, "_off_breaches_hot_water", lambda off, descended: False)])
+R.check("T2: with priced stops the all-off arm on a coil runs no priced-switch candidate and ships its loop build",
+        _cr2.ok[:2] == (True, True) and _cr_site(_cr2) == "_published_walk"
+        and "off" not in _cr2.avoid_arms and _cr2.avoid_arms,
+        f"{_cr2.ok[2]}; priced-switch arms {_cr2.avoid_arms}")
+
+
+# T3: the loop's build alternates two schedules, so its walk never repeats: the arm is withdrawn, never
+# ranked, and the descended arm ships within P1's caps. The first round's build is the zeroed one. Priced, the
+# all-off arm's _co_optimize adopts the plan the loop then builds, which would repeat at round one.
+def _cr_flip(planner, h, p_max, **k):
+    plan, requirement = _cr_real_build(planner, h, p_max, **k)
+    if sys._getframe(1).f_code.co_name == "_published_walk":
+        _cr_rec["flips"] = _cr_rec.get("flips", 0) + 1
+        plan = dataclasses.replace(plan, schedule=plan.schedule * ((_cr_rec["flips"] + 1) % 2))
+    return plan, requirement
+
+
+_cr_real_build = _wf_mod._dhw_build
+_cr3 = _cr_solve(extra=[(_wf_mod, "_dhw_build", _cr_flip)])
+R.check("T3: a self-pricing loop that does not converge withdraws the all-off arm; the descended arm ships",
+        _cr3.loops == [None] and all(None not in pair for pair in _cr3.ranked)
+        and _cr3.ok[:2] == (True, True) and _cr_site(_cr3) != "_published_walk",
+        f"{_cr3.ok[2]}; loops {_cr3.loops}; ranked {len(_cr3.ranked)}")
+
+# T5: clamped (compressor_modulation=on_off): the walk reads the projected pair, and the loop prices and
+# converges there. The planner books hot water at levels, so D~ = D at p_min 1, 2 and 3 kW. The arm's scope
+# keeps space inside the band too. So W moves the pair through the received heat: here a learned run entry
+# (4 kW for an hour) on a forced-on space run. Non-vacuity: the walk's pair (H, D~) is more than 1e-3 kW
+# from the published _realize_joint call's input (S, D).
+def _cr_joint_spy(*a, **k):
+    out = _wf_joint_spy(*a, **k)
+    _cr_rec["joint_space"].append((a[1], out))
+    return out
+
+
+_cr5_pins = np.full(len(_cr_ext), np.nan)
+_cr5_pins[8:40] = 0.5
+_cr5 = _cr_solve(opt={"clamp_planned_levels": True}, pins=_cr5_pins, extra=[(_wf_mod, "_realize_joint", _cr_joint_spy)],
+                 approach=_CrApproach(np.full(4, 4.0), np.zeros(0), 0.0, 0.25))
+_cr5_in = [(sp, d, out) for (d, out), (sp, _) in zip(_cr5.joints, _cr5.joint_space) if out[1] is _cr5.shipped.dhw]
+_cr5_moved = max((float(np.max(np.abs(np.r_[_cr5.shipped.heat - sp, out[1] - d]))) for sp, d, out in _cr5_in), default=0.0)
+R.check("T5: on a clamped install the all-off arm's build is priced at the realised pair its walk reads",
+        _cr5_moved > 1e-3 and _cr5.ok[:2] == (True, True) and _cr_site(_cr5) == "_published_walk"
+        and _cr5.shipped.kept[1] is _cr5.p.requirement,
+        f"{_cr5.ok[2]}; max |W - (S, D)| {_cr5_moved:.4f} kW over {len(_cr5_in)} published joint(s)")
+
+# T6: the coil configured, its top wood probe stale or missing. external_heat.wood_mean_temperature returns None
+# whatever the bottom reads (external_heat.py:79-94 at merge base dc0facbae7; 47-62 at 7544061f). The two-tank
+# reader in coordinator.py (6586-6599 at dc0facbae7) then sets wood_tank_temperature None: the single-tank
+# abstraction. The arm takes the coil-absent path: no loop, the priced-switch
+# candidate kept, no coil read on the published walk.
+for _cr6_bottom in ({}, {"wood_tank_bottom_entity": "sensor.wood_bottom"}):
+    _cr6 = _cr_solve(state={"wood_tank_temperature": None}, config=_cr6_bottom,
+                     opt={"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0),
+                          "duty_switch_off_seconds": (501.0, 0.0)})
+    R.check(f"T6: a coil with no wood reading ({'bottom probe' if _cr6_bottom else 'no bottom probe'}) "
+            "runs no self-pricing loop and keeps the priced-switch candidate",
+            not _cr6.loops and _cr_loop_builds(_cr6) == 0 and "off" in _cr6.avoid_arms
+            and _cr6.walk is not None and not np.any(np.isfinite(_cr6.walk.read)),
+            f"loops {len(_cr6.loops)}; loop builds {_cr_loop_builds(_cr6)}; priced-switch arms {_cr6.avoid_arms}; "
+            f"applied {len(_cr6.walk.applied) if _cr6.walk is not None else None}")
+
+# T7: the pump's mode reads cool (or DHW), so space is blocked (``space_blocked``, a unit that heats no rooms).
+# The all-off arm still converges at its own walk and, forced, ships within P1's caps. Unforced it ties
+# the descended arm, which ships the entry build at main's own gap: item zero-power-builds, not this arm.
+_cr7 = _cr_solve(force=False, blocked=True)
+_cr7f = _cr_solve(blocked=True)
+R.check("T7: with space blocked by the pump's mode the coil's all-off arm converges and, forced, ships in P1's caps",
+        len(_cr7.loops) == 1 and _cr7.loops[0] is not None and _cr7f.ok[:2] == (True, True)
+        and _cr_site(_cr7f) == "_published_walk" and not np.any(np.asarray(_cr7f.res.power_schedule) > 0),
+        f"forced {_cr7f.ok[2]}; natural {_cr7.ok[2]}")
+
+
+# The all-off arm's scope is taken at the solve's initial guess even where _co_optimize's re-plan hands
+# it a warm start, so the re-plan's score and the arm's first are scored on one availability vector.
+_cr_scopes = [x for row in (_cr1, _cr2, _cr3, _cr5, _cr7, _cr7f) for x in row.off_scopes]
+R.check("the all-off arm scopes every space solve at the initial guess, a re-plan's warm start included",
+        bool(_cr_scopes) and all(at_init for at_init, _ in _cr_scopes) and any(w for _, w in _cr_scopes),
+        f"off-arm scopes (at init_base, warm start handed): {_cr_scopes}")
+
+
+# The coil-present predicate is read once per arm: at T1's and T6's horizons the forecast is None or not
+# alike at no plan, at the entry pair and with every level raised by 0.5 kW.
+def _cr_stable(row):
+    planner, h = row.hp
+    entry = np.asarray(row.builds[0].schedule, dtype=float)
+    pairs = ((None, None), (np.zeros_like(entry), entry), (np.full_like(entry, 0.5), entry + 0.5))
+    return [_cr_real_fc(planner, h, *pair) is None for pair in pairs]
+
+
+R.check("the all-off arm's coil-present predicate is stable over the plans one solve walks",
+        _cr_stable(_cr1) == [False] * 3 and _cr_stable(_cr6) == [True] * 3,
+        f"T1 {_cr_stable(_cr1)}, T6 {_cr_stable(_cr6)}")
+
+
+# The loop over stubs. A build whose schedule follows the wood it is priced at never repeats its walk, and
+# the arm is withdrawn after the design's three rounds, read as a literal so a moved ``_SELF_PRICED_ROUNDS``
+# reads red. A fixed build, unlike the incoming plan, converges in the round after it first appears and
+# ships that round's build, never the incoming plan's requirement.
+def _cr_stub_loop(moves):
+    calls = []
+    opt = SimpleNamespace(_dhw_requirement="incoming")
+    planner = SimpleNamespace(
+        _dhw_coil_wood_forecast=lambda h, heat, dhw: dhw + 1.0,
+        _build_dhw_requirements=lambda h, **k: (
+            calls.append(k) or SimpleNamespace(schedule=k["wood_temps"] if moves else np.ones(4)), f"r{len(calls)}"))
+    h = SimpleNamespace(power_caps_extra=None, dhw_blocked=None, off_steps=None)
+    real_walk = _wf_mod._walk_inputs
+    _wf_mod._walk_inputs = lambda o, space, dhw, p_max: (space, np.asarray(dhw, float), space)
+    try:
+        out = _cr_real_loop(opt, h, planner, lambda d, w: (np.zeros(4), "optimal", 0.0), None, 6.0,
+                            (np.zeros(4), np.zeros(4), "optimal"), "off", np.zeros(4))
+    finally:
+        _wf_mod._walk_inputs = real_walk
+    return out, len(calls), opt._dhw_requirement
+
+
+_cr_mv, _cr_fx = _cr_stub_loop(True), _cr_stub_loop(False)
+R.check("the self-pricing loop withdraws a walk that does not repeat and ships its own converged build",
+        _cr_mv[0] is None and _cr_mv[1] == 3
+        and _cr_fx[0] is not None and _cr_fx[1] == 2 and _cr_fx[2] == "r2",
+        f"moving {_cr_mv[1:]} {_cr_mv[0] is None}; fixed {_cr_fx[1:]}")
+
+# The hot-water gate and the shortfall it reads, on hand-built values. The ruling's bound is 0.05 K: the
+# all-off arm strictly over it, the descended arm at or under it. The walk's initial tank is dropped only when
+# the walk is longer than the requirement. An absent or empty input, or a walk over it, reads 0.0.
+_cr_k = _wf_mod._dhw_shortfall_k
+_cr_gate = [_cr_real_gate(SimpleNamespace(dhw_shortfall_k=o), SimpleNamespace(dhw_shortfall_k=d))
+            for o, d in ((0.06, 0.0), (0.05, 0.0), (0.06, 0.05), (0.06, 0.06), (0.04, 0.0))]
+_cr_short = [_cr_k(None, [40.0]), _cr_k([50.0], None), _cr_k([50.0], []), _cr_k([], [40.0]),
+             _cr_k([50.0, 50.0], [49.0, 50.0]), _cr_k([50.0, 50.0], [40.0, 49.0, 50.5]),
+             _cr_k([50.0, 50.0], [40.0, 49.0, 50.0, 30.0]), _cr_k([50.0, 50.0, 50.0], [49.0, 50.0]),
+             _cr_k([50.0, 50.0], [60.0, 60.0, 60.0])]
+R.check("the hot-water gate withdraws only an all-off arm over 0.05 K beside a descended arm at or under it, "
+        "and the shortfall reads the planned steps alone",
+        _cr_gate == [True, False, True, False, False] and _cr_short == [0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0],
+        f"gate {_cr_gate}; shortfall {_cr_short}")
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index ace596b8d9..980e206a9a 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -3210,7 +3210,13 @@ R.check(
                                     "        h(translation_key='k', translation_placeholders={'w': why})\n"}, _SP_DOCS)
     == ["x.py:6 k:{w}"],
 )
-_SP_ONLY_SLOTS = _sp_re.compile(r"^[\s\W]*(\{\w+\}[\s\W]*)+$")
+_SP_SLOT = _sp_re.compile(r"\{\w+\}")
+
+
+def _sp_only_slots(text):
+    """At least one {name} placeholder, and no word character outside them: one sub and one
+    search, no nested quantifier for catalogue text to backtrack through (CodeQL #74)."""
+    return bool(_SP_SLOT.search(text)) and not _sp_re.search(r"\w", _SP_SLOT.sub("", text))
 
 
 def _sp_bare_templates(docs):
@@ -3218,7 +3224,7 @@ def _sp_bare_templates(docs):
     language marks: English prose spliced whole into them reads in the wrong language."""
     marked = {k for k, _ in _sp_marked(docs)}
     return sorted(f"{n}:{k}" for k, texts in _sp_templates(docs).items() if k not in marked
-                  for n, t in texts.items() if n not in ("strings.json", "en.json") and _SP_ONLY_SLOTS.match(t))
+                  for n, t in texts.items() if n not in ("strings.json", "en.json") and _sp_only_slots(t))
 
 
 R.check(
@@ -3233,6 +3239,31 @@ R.check(
     "de.json:comfort_band_min_above_target" in _sp_bare_templates(_sp_bare),
     f"{_sp_bare_templates(_sp_bare)}",
 )
+# CodeQL #74 (py/redos): the rule reads catalogue text; its cost stays linear in it.
+import time as _sp_time  # noqa: E402
+
+_sp_slow = {}
+for _sp_tail in ("", "x"):
+    _sp_redos = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
+    _sp_redos["de.json"]["exceptions"].setdefault("comfort_band_min_above_target", {})["message"] = (
+        "{{0}}" * 5000 + _sp_tail)
+    _sp_t0 = _sp_time.monotonic()
+    _sp_hit = "de.json:comfort_band_min_above_target" in _sp_bare_templates(_sp_redos)
+    _sp_slow[_sp_tail or "bare"] = (_sp_hit, round(_sp_time.monotonic() - _sp_t0, 3))
+_SP_ONLY_SLOTS_CASES = {"{a}": True, " {{a}}: {b_1}.": True, "": False, " — :": False, "{}": False,
+                        "{a} b": False, "{a{b}}": False, "x{a}": False}
+R.check(
+    "the bare-template predicate needs a {name} placeholder and no word character outside "
+    "every one: blank, punctuation-only, empty-brace, prose-beside and nested-name texts are not bare",
+    {t: _sp_only_slots(t) for t in _SP_ONLY_SLOTS_CASES} == _SP_ONLY_SLOTS_CASES,
+    f"{ {t: _sp_only_slots(t) for t in _SP_ONLY_SLOTS_CASES} }",
+)
+R.check(
+    "the bare-template rule answers 5000 nested placeholders, and the same ending in a word "
+    "character, within 0.2 s each, flagging only the first (CodeQL #74)",
+    _sp_slow["bare"][0] and not _sp_slow["x"][0] and max(t for _, t in _sp_slow.values()) < 0.2,
+    f"{_sp_slow}",
+)
 # Every shipped translation is a seam of the rule, not a literal pair: each one,
 # its comfort_band_contradiction description made bare, is refused by name.
 _SP_TRANSLATED = sorted(set(_SP_DOCS) - {"strings.json", "en.json"})
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 62ce11ce63..a05f611474 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,7 +67,8 @@
 # v10.4.5: find a setting, restart hand-back grace, DHW running signal, two-zone, clamped and peak-guard fixes. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-config_flow # R11-D12-tank-ambient-entity: the heat-storage page's plant_room section gains buffer_room_temp_entity (an optional temperature-sensor EntitySelector, no default), so the seed and the seeded and plain renders each gain one field, and the find_setting page's setting select (main's settings index) gains the option building/buffer_room_temp_entity in both the plain and the seeded render (214 to 215 and 241 to 242 options, measured against main 5c7dbfa97d); every moved leaf (5: the 3 fields "present on one side only", ADDED at this head, and the 2 option lists, one entry added and none removed) belongs to this setting. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture configures the sensor, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
+start_below_band  # #4183 P2 (R11-NIGHTLY-COLD-RANK): the DHW solve runs the all-off plan as an undescended arm of _lowest_arm, ranked last against the descended plan, in place of main's fifth start, which the descent refined. Direction, origin/main dc0facbae7 vs head in one environment (env_drift.py --all): compressor_starts 5 -> 4, deferred_energy_cost -13.581852 -> -13.579716.
+config_flow # R11-D12-tank-ambient-entity: the heat-storage page's plant_room section gains buffer_room_temp_entity (an optional temperature-sensor EntitySelector, no default), so the seed and the seeded and plain renders each gain one field, and the find_setting page's setting select (main's settings index) gains the option building/buffer_room_temp_entity in both the plain and the seeded render (216 to 217 and 245 to 246 options, measured against main 98f4f5e892); every moved leaf (5: the 3 fields "present on one side only", ADDED at this head, and the 2 option lists, one entry added and none removed) belongs to this setting. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture configures the sensor, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index eb2f5bb9d0..593582b0e0 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -1054,6 +1054,7 @@
   "compressor_freq_sensor": "sensor.seed_compressor_freq_sensor",
   "confidence_margins_enabled": true,
   "confirm": true,
+  "cop_learning_enabled": true,
   "curve_learning_enabled": true,
   "debug_collect_enabled": true,
   "dhw_combi_legionella_force": true,
@@ -1085,7 +1086,9 @@
   "heat_meter_sees_dhw": true,
   "heat_pump_backup_heater_entity": "sensor.seed_heat_pump_backup_heater_entity",
   "heat_pump_capacity_limited_entity": "sensor.seed_heat_pump_capacity_limited_entity",
+  "heat_pump_cop_entity": "sensor.seed_heat_pump_cop_entity",
   "heat_pump_cop_map_includes_defrost": true,
+  "heat_pump_cop_sees_dhw": true,
   "heat_pump_defrost_entity": "sensor.seed_heat_pump_defrost_entity",
   "heat_pump_dhw_booster_entity": "sensor.seed_heat_pump_dhw_booster_entity",
   "heat_pump_duty_entity": "sensor.seed_heat_pump_duty_entity",
@@ -2302,6 +2305,30 @@
       "required": "Optional",
       "selector": "BooleanSelector"
      },
+     "heat_pump_cop_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor']}]"
+      },
+      "default": "'sensor.seed_heat_pump_cop_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
+     },
+     "heat_pump_cop_sees_dhw": {
+      "config": null,
+      "default": "True",
+      "required": "Optional",
+      "selector": "BooleanSelector"
+     },
+     "heat_pump_cop_source": {
+      "config": {
+       "mode": "'dropdown'",
+       "options": "['auto', 'meter', 'estimate']",
+       "translation_key": "'meter_source'"
+      },
+      "default": "'auto'",
+      "required": "Optional",
+      "selector": "SelectSelector"
+     },
      "heat_pump_energy_entity": {
       "config": {
        "filter": "[{'domain': ['sensor'], 'device_class': ['energy']}]"
@@ -2589,7 +2616,7 @@
     "config": {
      "custom_value": "True",
      "mode": "'dropdown'",
-     "options": "[{'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_mon', 'label': 'dhw_windows_mon, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_tue', 'label': 'dhw_windows_tue, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_wed', 'label': 'dhw_windows_wed, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_thu', 'label': 'dhw_windows_thu, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_fri', 'label': 'dhw_windows_fri, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sat', 'label': 'dhw_windows_sat, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sun', 'label': 'dhw_windows_sun, Hot water, by_day'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/frost_hold', 'label': 'frost_hold, Sensors and entities, indoor'}, {'value': 'entities/frost_hold_below_c', 'label': 'frost_hold_below_c, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/no_cooling_circuit', 'label': 'no_cooling_circuit, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/valve_outlet_temp_entity', 'label': 'valve_outlet_temp_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_top_entity', 'label': 'wood_tank_top_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_bottom_entity', 'label': 'wood_tank_bottom_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_volume', 'label': 'wood_tank_volume, Heating system and heat storage, wood'}, {'value': 'building/dhw_wood_coil_enabled', 'label': 'dhw_wood_coil_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_detection_enabled', 'label': 'external_heat_detection_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_entity', 'label': 'external_heat_entity, Heating system and heat storage, wood'}, {'value': 'building/external_heat_min_rise', 'label': 'external_heat_min_rise, Heating system and heat storage, wood'}, {'value': 'building/external_heat_decay_minutes', 'label': 'external_heat_decay_minutes, Heating system and heat storage, wood'}, {'value': 'building/wood_type', 'label': 'wood_type, Heating system and heat storage, wood'}, {'value': 'building/wood_packing', 'label': 'wood_packing, Heating system and heat storage, wood'}, {'value': 'building/wood_price_sek_m3', 'label': 'wood_price_sek_m3, Heating system and heat storage, wood'}, {'value': 'building/wood_furnace_efficiency', 'label': 'wood_furnace_efficiency, Heating system and heat storage, wood'}, {'value': 'building/wood_lighting_lead_minutes', 'label': 'wood_lighting_lead_minutes, Heating system and heat storage, wood'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/curve_learning_enabled', 'label': 'curve_learning_enabled, Advanced learning features, model'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_enabled', 'label': 'peak_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_margin_kw', 'label': 'peak_guard_margin_kw, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}]"
+     "options": "[{'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_mon', 'label': 'dhw_windows_mon, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_tue', 'label': 'dhw_windows_tue, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_wed', 'label': 'dhw_windows_wed, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_thu', 'label': 'dhw_windows_thu, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_fri', 'label': 'dhw_windows_fri, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sat', 'label': 'dhw_windows_sat, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sun', 'label': 'dhw_windows_sun, Hot water, by_day'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/frost_hold', 'label': 'frost_hold, Sensors and entities, indoor'}, {'value': 'entities/frost_hold_below_c', 'label': 'frost_hold_below_c, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_entity', 'label': 'heat_pump_cop_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_source', 'label': 'heat_pump_cop_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_sees_dhw', 'label': 'heat_pump_cop_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/no_cooling_circuit', 'label': 'no_cooling_circuit, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/valve_outlet_temp_entity', 'label': 'valve_outlet_temp_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_top_entity', 'label': 'wood_tank_top_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_bottom_entity', 'label': 'wood_tank_bottom_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_volume', 'label': 'wood_tank_volume, Heating system and heat storage, wood'}, {'value': 'building/dhw_wood_coil_enabled', 'label': 'dhw_wood_coil_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_detection_enabled', 'label': 'external_heat_detection_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_entity', 'label': 'external_heat_entity, Heating system and heat storage, wood'}, {'value': 'building/external_heat_min_rise', 'label': 'external_heat_min_rise, Heating system and heat storage, wood'}, {'value': 'building/external_heat_decay_minutes', 'label': 'external_heat_decay_minutes, Heating system and heat storage, wood'}, {'value': 'building/wood_type', 'label': 'wood_type, Heating system and heat storage, wood'}, {'value': 'building/wood_packing', 'label': 'wood_packing, Heating system and heat storage, wood'}, {'value': 'building/wood_price_sek_m3', 'label': 'wood_price_sek_m3, Heating system and heat storage, wood'}, {'value': 'building/wood_furnace_efficiency', 'label': 'wood_furnace_efficiency, Heating system and heat storage, wood'}, {'value': 'building/wood_lighting_lead_minutes', 'label': 'wood_lighting_lead_minutes, Heating system and heat storage, wood'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model/cop_learning_enabled', 'label': 'cop_learning_enabled, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/curve_learning_enabled', 'label': 'curve_learning_enabled, Advanced learning features, model'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_enabled', 'label': 'peak_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_margin_kw', 'label': 'peak_guard_margin_kw, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}]"
     },
     "default": null,
     "required": "Optional",
@@ -3800,6 +3827,12 @@
     "required": "Optional",
     "selector": "SelectSelector"
    },
+   "cop_learning_enabled": {
+    "config": null,
+    "default": "True",
+    "required": "Optional",
+    "selector": "BooleanSelector"
+   },
    "heat_pump_cop_map": {
     "config": {
      "multiline": "True",
@@ -5192,6 +5225,14 @@
      "required": "Optional",
      "selector": "BooleanSelector"
     },
+    "heat_pump_cop_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
+    },
     "heat_pump_energy_entity": {
      "config": {
       "filter": "[{'domain': ['sensor'], 'device_class': ['energy']}]"
@@ -5473,7 +5514,7 @@
    "config": {
     "custom_value": "True",
     "mode": "'dropdown'",
-    "options": "[{'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}]"
+    "options": "[{'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_entity', 'label': 'heat_pump_cop_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model/cop_learning_enabled', 'label': 'cop_learning_enabled, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}]"
    },
    "default": null,
    "required": "Optional",
@@ -6594,6 +6635,12 @@
    "required": "Optional",
    "selector": "SelectSelector"
   },
+  "cop_learning_enabled": {
+   "config": null,
+   "default": "True",
+   "required": "Optional",
+   "selector": "BooleanSelector"
+  },
   "heat_pump_cop_map": {
    "config": {
     "multiline": "True",
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index a26e5d6df2..3d0d7c5426 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -3277,7 +3277,7 @@ def _lrn_cop_scale(electrical_kw):
     c._apply_cop_scale(1.0)
     # An inferred sample (the default config has no heat meter, which would refuse it first).
     with mock.patch.object(coordinator_mod, "probe_install",
-                           lambda cfg: SimpleNamespace(cop_sample=lambda h, d: False)):
+                           lambda cfg: SimpleNamespace(cop_sample=lambda h, d: False, cop_sensor=False)):
         c._fold_cop_evidence(3.0, electrical_kw, None, (3.0, False, None))
     return round(float(c._cop_scale), 6)
 
@@ -3747,15 +3747,20 @@ def _svd_opt(n=4, **params):
 
 
 def _svd_coopt(space0, dhw0, score):
-    """(re-plan asked for, re-plan adopted) from _co_optimize on a 4-step plan, 5 kW ceiling, best score 10."""
+    """(re-plan asked for, re-plan adopted) from _co_optimize on a 4-step plan, 5 kW ceiling, best score 10; each
+    side's tank walk breaches nothing, so ``_hot_water_better`` ranks the scores alone."""
     import heatpump_optimizer.optimizer as om
     built, new = [], np.array([0.0, 1.0, 0.0, 0.0])
     planner = SimpleNamespace(_dhw_coil_wood_forecast=lambda *a: None)
+    h = SimpleNamespace(initial_state=None, step_hours=None, dt=1.0, valve_targets=None, prices=None)
     with mock.patch.object(om.duty_legs, "space_headroom", lambda *a: np.full(4, 5.0)), \
             mock.patch.object(om, "_dhw_build", lambda *a, **k: (
-                built.append(1) or SimpleNamespace(schedule=new), None)):
+                built.append(1) or SimpleNamespace(schedule=new), None)), \
+            mock.patch.object(om.WeatherSeries, "from_horizon", lambda h: None), \
+            mock.patch.object(ThermalModel, "simulate_trajectory_with_dhw", lambda self, **k: (None,) * 8), \
+            mock.patch.object(om, "hot_water_breach_cost", lambda *a: 0.0):
         out = _svd_opt(dhw_enabled=True)._co_optimize(
-            None, space_power=np.array([space0, 1.0, 1.0, 1.0]), dhw_power=np.array([dhw0, 0.0, 0.0, 0.0]),
+            h, space_power=np.array([space0, 1.0, 1.0, 1.0]), dhw_power=np.array([dhw0, 0.0, 0.0, 0.0]),
             status="ok", best_score=10.0, solve_space=lambda r, s: (s, "cand", score), p_max=5.0,
             planner=planner)
     return bool(built), bool(np.array_equal(out[1], new))
@@ -3842,7 +3847,7 @@ def _pin_a4f4c88e():
 def _pin_0a40fc8d():
     """_better_objective: the right plan wins when it is finite and lower, or the left is not finite (0a40fc8d)."""
     from heatpump_optimizer.optimizer import _better_objective
-    lo, hi, bad = (SimpleNamespace(objective_value=v) for v in (1.0, 2.0, float("inf")))
+    lo, hi, bad = (SimpleNamespace(objective_value=v, dhw_breach_cost=0.0) for v in (1.0, 2.0, float("inf")))
     return (_better_objective(hi, lo) is lo and _better_objective(bad, hi) is hi
             and _better_objective(lo, hi) is lo and _better_objective(lo, bad) is lo)
 
@@ -7094,8 +7099,8 @@ def _mpo_5b2af4e0():
 def _mpo_26cd5e23():
     """_better_objective: a right plan exactly 1e-9 lower than the left does not displace it (26cd5e23)."""
     from heatpump_optimizer.optimizer import _better_objective
-    left, right = SimpleNamespace(objective_value=1.0), SimpleNamespace(objective_value=1.0 - 1e-9)
-    clear = SimpleNamespace(objective_value=0.5)
+    left, right = (SimpleNamespace(objective_value=v, dhw_breach_cost=0.0) for v in (1.0, 1.0 - 1e-9))
+    clear = SimpleNamespace(objective_value=0.5, dhw_breach_cost=0.0)
     return _better_objective(left, right) is left and _better_objective(left, clear) is clear
 
 
diff --git a/tests/mutation_ledger/killed_by/accuracy.py/cop_observability.GUARD_OFF.52a93300.json b/tests/mutation_ledger/killed_by/accuracy.py/cop_observability.GUARD_OFF.52a93300.json
new file mode 100644
index 0000000000..ba487931a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/accuracy.py/cop_observability.GUARD_OFF.52a93300.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/accuracy.py:cop_observability GUARD_OFF 52a93300",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if sensor:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.afc1c494.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.afc1c494.json
deleted file mode 100644
index ded6d89fdd..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.afc1c494.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF afc1c494",
-  "killed_by": "tests/features.py",
-  "old": "        if (measured := probe_install(_ctx_of(self)._config).cop_sample(heat_kw, bool(cop_curve_dhw))) is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.e0e52aae.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.e0e52aae.json
new file mode 100644
index 0000000000..ea11dd0c7f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.e0e52aae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF e0e52aae",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if (measured := install.cop_sample(observed_cop if install.cop_sensor else heat_kw, bool(cop_curve_dhw))) is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.BOOLOP.7777381c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.BOOLOP.7777381c.json
new file mode 100644
index 0000000000..38705b90e8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.BOOLOP.7777381c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop BOOLOP 7777381c",
+  "killed_by": "tests/features.py",
+  "old": "        if not observed and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not observed or (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=27."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.BOOLOP.b36d784d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.BOOLOP.b36d784d.json
deleted file mode 100644
index a7b4f364aa..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.BOOLOP.b36d784d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop BOOLOP b36d784d",
-  "killed_by": "tests/features.py",
-  "old": "        if heat_kw is None and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if heat_kw is None or (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=27."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.b36d784d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.7777381c.json
similarity index 55%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.b36d784d.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.7777381c.json
index e966df7872..dd8691be06 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.b36d784d.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.7777381c.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop GUARD_OFF b36d784d",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop GUARD_OFF 7777381c",
   "killed_by": "tests/features.py",
-  "old": "        if heat_kw is None and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):",
+  "old": "        if not observed and (refusal := self._measured_cop.judge_ratio(ewma, row, params, draw, measured_heat)):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.07efdbdf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.efe86c9c.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.07efdbdf.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.efe86c9c.json
index 40d98a1a0e..192ab8d11a 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.07efdbdf.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.efe86c9c.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop GUARD_OFF 07efdbdf",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop GUARD_OFF efe86c9c",
   "killed_by": "tests/features.py",
-  "old": "        if self._learning_frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, sample=learning_freeze.space_heat(heat_kw is not None or heat_energy.meter_of(self).counter), evidence=_space_evidence(self, self._commanded_split())):",
+  "old": "        if self._learning_frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_COP_ENTITY, sample=learning_freeze.space_heat(observed or heat_energy.meter_of(self).counter), evidence=_space_evidence(self, self._commanded_split())):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.RETURN_DEL.6c806196.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.RETURN_DEL.2c088b1e.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.RETURN_DEL.6c806196.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.RETURN_DEL.2c088b1e.json
index 32389d5cb9..9dd73ebae6 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.RETURN_DEL.6c806196.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.RETURN_DEL.2c088b1e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop RETURN_DEL 6c806196",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop RETURN_DEL 2c088b1e",
   "killed_by": "tests/features.py",
-  "old": "        return self._fold_cop_evidence(commanded, row.drawn_kw, heat_kw, row.reference)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=32."
+  "old": "        return self._fold_cop_evidence(commanded, row.drawn_kw, heat_kw, row.reference, observed_cop=cop)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=40."
 }
diff --git a/tests/mutation_ledger/killed_by/cop_law.py/hot_water_curve.RETURN_DEL.1a50a532.json b/tests/mutation_ledger/killed_by/cop_law.py/hot_water_curve.RETURN_DEL.1a50a532.json
new file mode 100644
index 0000000000..78b3c11bbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/cop_law.py/hot_water_curve.RETURN_DEL.1a50a532.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/cop_law.py:hot_water_curve RETURN_DEL 1a50a532",
+  "killed_by": "tests/features.py",
+  "old": "    return curve is True or curve == \"sensor:dhw\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/cop_law.py/sensor_curve.RETURN_DEL.7b29e8b0.json b/tests/mutation_ledger/killed_by/cop_law.py/sensor_curve.RETURN_DEL.7b29e8b0.json
new file mode 100644
index 0000000000..17773f38ea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/cop_law.py/sensor_curve.RETURN_DEL.7b29e8b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/cop_law.py:sensor_curve RETURN_DEL 7b29e8b0",
+  "killed_by": "tests/features.py",
+  "old": "    return curve if not sensor else f\"sensor:{tag}\" if tag else \"sensor\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.CMP_BOUND.1c2bedda.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.CMP_BOUND.1c2bedda.json
new file mode 100644
index 0000000000..d451630177
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.CMP_BOUND.1c2bedda.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_breach_cost CMP_BOUND 1c2bedda",
+  "killed_by": "tests/features_plan.py",
+  "old": "    short = gaps[gaps > SHORTFALL_K]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`short = gaps[gaps >= SHORTFALL_K]`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.RETURN_DEL.190d526d.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.RETURN_DEL.190d526d.json
new file mode 100644
index 0000000000..0eadf6fdea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.RETURN_DEL.190d526d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_breach_cost RETURN_DEL 190d526d",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return shortfall_price(prices) * float(np.sum(short)) if short.size else 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8.json
new file mode 100644
index 0000000000..709e7812bd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_gaps CLAMP_DROP a87bb4d8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    steps = min(planned.size, req.size)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`steps = (planned.size)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CMP_BOUND.ba9f85cb.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CMP_BOUND.ba9f85cb.json
new file mode 100644
index 0000000000..8a6a660708
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CMP_BOUND.ba9f85cb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_gaps CMP_BOUND ba9f85cb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    planned = planned[1:] if planned.size > req.size else planned",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`planned = planned[1:] if planned.size >= req.size else planned`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.RETURN_DEL.c14d1aad.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.RETURN_DEL.c14d1aad.json
new file mode 100644
index 0000000000..5b15ad0549
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.RETURN_DEL.c14d1aad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_gaps RETURN_DEL c14d1aad",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return req[:steps] - planned[:steps]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/shortfall_price.RETURN_DEL.2535b2a6.json b/tests/mutation_ledger/killed_by/dhw_planner.py/shortfall_price.RETURN_DEL.2535b2a6.json
new file mode 100644
index 0000000000..d61639a133
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/shortfall_price.RETURN_DEL.2535b2a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:shortfall_price RETURN_DEL 2535b2a6",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return 1000.0 * (float(np.max(np.abs(prices))) + 1.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.90584173.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.90584173.json
new file mode 100644
index 0000000000..8d9c20efd7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.90584173.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe_cop CMP_BOUND 90584173",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        self.span_cop = (weighted / elec if elec > 0.0 else None) if turned else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`self.span_cop = (weighted / elec if elec >= 0.0 else None) if turned else None`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.GUARD_OFF.60c6595a.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.GUARD_OFF.60c6595a.json
new file mode 100644
index 0000000000..4c2ab2f9a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.GUARD_OFF.60c6595a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe_cop GUARD_OFF 60c6595a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if cop is not None and elec_kwh is not None and elec_kwh > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observed.RETURN_DEL.b23d7224.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observed.RETURN_DEL.b23d7224.json
new file mode 100644
index 0000000000..fc2e230998
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observed.RETURN_DEL.b23d7224.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observed RETURN_DEL b23d7224",
+  "killed_by": "tests/features.py",
+  "old": "        return self.heat_output_kw is not None or self.cop_reading is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.BOOLOP.c98d2d1e.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.BOOLOP.c98d2d1e.json
new file mode 100644
index 0000000000..e6843f5b0d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.BOOLOP.c98d2d1e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_entity_needs_power BOOLOP c98d2d1e",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    changed = any(k in page and page[k] != current.get(k) for k in keys)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`changed = any(k in page or page[k] != current.get(k) for k in keys)`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.GUARD_OFF.eecec15d.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.GUARD_OFF.eecec15d.json
new file mode 100644
index 0000000000..c3aca89c89
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.GUARD_OFF.eecec15d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_entity_needs_power GUARD_OFF eecec15d",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if changed and saved.get(keys[0]) and not any(map(saved.get, keys[1:])):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.RETURN_DEL.5e4fa825.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.RETURN_DEL.5e4fa825.json
new file mode 100644
index 0000000000..abdbe92cd1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_entity_needs_power.RETURN_DEL.5e4fa825.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_entity_needs_power RETURN_DEL 5e4fa825",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.1d188586.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.1d188586.json
new file mode 100644
index 0000000000..c8b6b07f2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.1d188586.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence GUARD_OFF 1d188586",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if heat_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.7f6866c8.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.7f6866c8.json
new file mode 100644
index 0000000000..2d260df419
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.7f6866c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence GUARD_OFF 7f6866c8",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if observed_cop is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.ca23aa4e.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.ca23aa4e.json
deleted file mode 100644
index c99c1c92e4..0000000000
--- a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.GUARD_OFF.ca23aa4e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence GUARD_OFF ca23aa4e",
-  "killed_by": "tests/features.py",
-  "old": "    if heat_kw is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 9586fce081411da3e552aab930919c40e2b2b233: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.3c86214d.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.3c86214d.json
deleted file mode 100644
index b50253a2d6..0000000000
--- a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.3c86214d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence RETURN_DEL 3c86214d",
-  "killed_by": "tests/features.py",
-  "old": "    return observed, cop_scale * observed / modelled_cop",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 9586fce081411da3e552aab930919c40e2b2b233: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.4c6eb198.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.4c6eb198.json
new file mode 100644
index 0000000000..7a67f9a363
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.4c6eb198.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence RETURN_DEL 4c6eb198",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return observed_cop, cop_scale * observed_cop / modelled_cop",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.b1940bdc.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.b1940bdc.json
deleted file mode 100644
index 348c5dcdd0..0000000000
--- a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.b1940bdc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence RETURN_DEL b1940bdc",
-  "killed_by": "tests/features.py",
-  "old": "        return observed, cop_scale * commanded_kw / electrical_kw",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 9586fce081411da3e552aab930919c40e2b2b233: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.fc3cbfe1.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.fc3cbfe1.json
new file mode 100644
index 0000000000..7bb8317a8f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_evidence.RETURN_DEL.fc3cbfe1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_evidence RETURN_DEL fc3cbfe1",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            return observed, cop_scale * commanded_kw / electrical_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_scale_step.CLAMP_DROP.da9abae1.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_scale_step.CLAMP_DROP.da9abae1.json
new file mode 100644
index 0000000000..82cc426cc3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_scale_step.CLAMP_DROP.da9abae1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_scale_step CLAMP_DROP da9abae1",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return float(np.clip((1.0 - alpha) * cop_scale + alpha * target_scale, cop_scale - step, cop_scale + step))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float(((1.0 - alpha) * cop_scale + alpha * target_scale))`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_scale_step.RETURN_DEL.da9abae1.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_scale_step.RETURN_DEL.da9abae1.json
new file mode 100644
index 0000000000..d08e2b25e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_scale_step.RETURN_DEL.da9abae1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_scale_step RETURN_DEL da9abae1",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return float(np.clip((1.0 - alpha) * cop_scale + alpha * target_scale, cop_scale - step, cop_scale + step))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/learns_cop.RETURN_DEL.38aeb052.json b/tests/mutation_ledger/killed_by/flow_meter.py/learns_cop.RETURN_DEL.38aeb052.json
new file mode 100644
index 0000000000..d9e52dd48e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/learns_cop.RETURN_DEL.38aeb052.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:learns_cop RETURN_DEL 38aeb052",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return bool((config or {}).get(const.CONF_COP_LEARNING_ENABLED, const.DEFAULT_COP_LEARNING_ENABLED))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/observe_water.BOOLOP.11f65291.json b/tests/mutation_ledger/killed_by/flow_meter.py/observe_water.BOOLOP.11f65291.json
new file mode 100644
index 0000000000..bc669cc2c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/observe_water.BOOLOP.11f65291.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:observe_water BOOLOP 11f65291",
+  "killed_by": "tests/features_inputs.py",
+  "old": "                     counter and meter.span_turned)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`counter or meter.span_turned)`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/observe_water.BOOLOP.6eda2464.json b/tests/mutation_ledger/killed_by/flow_meter.py/observe_water.BOOLOP.6eda2464.json
new file mode 100644
index 0000000000..3f569ea298
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/observe_water.BOOLOP.6eda2464.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:observe_water BOOLOP 6eda2464",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    counter = meter is not None and meter.counter",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`counter = meter is not None or meter.counter`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.BOOLOP.eb93286d.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.BOOLOP.eb93286d.json
new file mode 100644
index 0000000000..97616294ae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.BOOLOP.eb93286d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_cop BOOLOP eb93286d",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return got.value if got.ok and low <= got.value <= high else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return got.value if got.ok or low <= got.value <= high else None`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.CMP_BOUND.eb93286d.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.CMP_BOUND.eb93286d.json
new file mode 100644
index 0000000000..8af65daaa3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.CMP_BOUND.eb93286d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_cop CMP_BOUND eb93286d",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return got.value if got.ok and low <= got.value <= high else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return got.value if got.ok and low < got.value <= high else None`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.GUARD_OFF.44258a2d.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.GUARD_OFF.44258a2d.json
new file mode 100644
index 0000000000..41e4a05c1c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.GUARD_OFF.44258a2d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_cop GUARD_OFF 44258a2d",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not (config or {}).get(const.CONF_COP_ENTITY):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.RETURN_DEL.eb93286d.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.RETURN_DEL.eb93286d.json
new file mode 100644
index 0000000000..d4b61b9e2d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_cop.RETURN_DEL.eb93286d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_cop RETURN_DEL eb93286d",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return got.value if got.ok and low <= got.value <= high else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/space_reference_cop.GUARD_OFF.212f94a7.json b/tests/mutation_ledger/killed_by/flow_meter.py/space_reference_cop.GUARD_OFF.212f94a7.json
new file mode 100644
index 0000000000..3e087af202
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/space_reference_cop.GUARD_OFF.212f94a7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:space_reference_cop GUARD_OFF 212f94a7",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not observed or supply_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/space_reference_cop.GUARD_OFF.245a0a89.json b/tests/mutation_ledger/killed_by/flow_meter.py/space_reference_cop.GUARD_OFF.245a0a89.json
deleted file mode 100644
index 6d7d3f2ba4..0000000000
--- a/tests/mutation_ledger/killed_by/flow_meter.py/space_reference_cop.GUARD_OFF.245a0a89.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:space_reference_cop GUARD_OFF 245a0a89",
-  "killed_by": "tests/features.py",
-  "old": "    if heat_kw is None or supply_c is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 9586fce081411da3e552aab930919c40e2b2b233: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
-}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/CounterDelta.observe.CMP_BOUND.27c3ee2b.json b/tests/mutation_ledger/killed_by/heat_energy.py/CounterDelta.observe.CMP_BOUND.27c3ee2b.json
new file mode 100644
index 0000000000..920129caa7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/CounterDelta.observe.CMP_BOUND.27c3ee2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:CounterDelta.observe CMP_BOUND 27c3ee2b",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        self.step = None if kwh is None or self.last is None or kwh < self.last else kwh - self.last",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`self.step = None if kwh is None or self.last is None or kwh <= self.last else kwh - self.last`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.cycle_elec_kwh.GUARD_OFF.5aa9cc06.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.cycle_elec_kwh.GUARD_OFF.5aa9cc06.json
new file mode 100644
index 0000000000..5c31852444
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.cycle_elec_kwh.GUARD_OFF.5aa9cc06.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.cycle_elec_kwh GUARD_OFF 5aa9cc06",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if power_kw is not None and prev is not None and now is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.cycle_elec_kwh.RETURN_DEL.1c612cf3.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.cycle_elec_kwh.RETURN_DEL.1c612cf3.json
new file mode 100644
index 0000000000..7a7df023de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.cycle_elec_kwh.RETURN_DEL.1c612cf3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.cycle_elec_kwh RETURN_DEL 1c612cf3",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self.elec.step",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.span_turned.RETURN_DEL.72675008.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.span_turned.RETURN_DEL.72675008.json
new file mode 100644
index 0000000000..73574b562c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.span_turned.RETURN_DEL.72675008.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.span_turned RETURN_DEL 72675008",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self._opened",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.02deb433.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.02deb433.json
new file mode 100644
index 0000000000..1aae2c48b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.02deb433.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 02deb433",
+  "killed_by": "tests/features_plan.py",
+  "old": "_SELF_PRICED_ROUNDS = 3  #: rounds the all-off arm's hot water gets to price itself at its own walk",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_SELF_PRICED_ROUNDS = 6  #: rounds the all-off arm's hot water gets to price itself at its own walk`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.c4491d3e.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.c4491d3e.json
new file mode 100644
index 0000000000..190858af8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.c4491d3e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST c4491d3e",
+  "killed_by": "tests/features_plan.py",
+  "old": "_OFF_DHW_SHORTFALL_K = 0.05  #: the combi flux-exchange check's bound on a shipped plan's hot-water shortfall",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_OFF_DHW_SHORTFALL_K = 0.1  #: the combi flux-exchange check's bound on a shipped plan's hot-water shortfall`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
deleted file mode 100644
index 6d7a3c4c00..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize CMP_BOUND 50b6e4ab",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            if score < best_score - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if score <= best_score - 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.GUARD_OFF.50b6e4ab.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.GUARD_OFF.50b6e4ab.json
deleted file mode 100644
index 05ace93b1e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.GUARD_OFF.50b6e4ab.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize GUARD_OFF 50b6e4ab",
-  "killed_by": "tests/features.py",
-  "old": "            if score < best_score - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.GUARD_OFF.51065ba3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.GUARD_OFF.51065ba3.json
deleted file mode 100644
index 4d759ac4a6..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.GUARD_OFF.51065ba3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only GUARD_OFF 51065ba3",
-  "killed_by": "tests/features.py",
-  "old": "        if h.extra_starts:",
-  "reason": "Recorded by `mutation_table.py --drain` against c3530277373ddf87652858f9ecb0ee1cf36f4347: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.83140538.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.83140538.json
new file mode 100644
index 0000000000..d0a18b6686
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.83140538.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw CLAMP_DROP 83140538",
+  "killed_by": "tests/features_plan.py",
+  "old": "        init_base = np.clip(p_max * 0.6 * _price_guess_weights(prices) * anticipatory_weights, p_min * 0.5, p_max * 0.8)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`init_base = (p_max * 0.6 * _price_guess_weights(prices) * anticipatory_weights)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.e0af8192.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.e0af8192.json
deleted file mode 100644
index 766f45e27c..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_with_dhw.CLAMP_DROP.e0af8192.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw CLAMP_DROP e0af8192",
-  "killed_by": "tests/features.py",
-  "old": "        init_base = np.clip(init_base, p_min * 0.5, p_max * 0.8)",
-  "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`init_base = (init_base)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json
deleted file mode 100644
index 2e2cd23356..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports BOOLOP 02bb0a69",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            if requirement is not None and dhw_trajectory:",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): BOOLOP (`if requirement is not None or dhw_trajectory:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 02bb0a69 no requirement, no tank shortfall'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json
deleted file mode 100644
index 3515b726b1..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 499eb4d6",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                steps = min(planned.size, req.size)",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`steps = (planned.size)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 499eb4d6 long tank trajectory on the overlap'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
deleted file mode 100644
index 5f0e4af353..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 557edcd3",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))",
-  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.max((req[:steps] - planned[:steps]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json
deleted file mode 100644
index 42d2351126..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND 979263b5",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                if steps > 0:",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 979263b5 empty requirement, no shortfall'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json
deleted file mode 100644
index 9c2503bfca..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND b373b301",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                planned = planned[1:] if planned.size > req.size else planned",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`planned = planned[1:] if planned.size >= req.size else planned`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer b373b301 equal-length tank trajectory from its first'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.02bb0a69.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.02bb0a69.json
deleted file mode 100644
index 8d20ac7d74..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.02bb0a69.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports GUARD_OFF 02bb0a69",
-  "killed_by": "tests/features.py",
-  "old": "            if requirement is not None and dhw_trajectory:",
-  "reason": "Recorded by `mutation_table.py --drain` against a1da8d381aa0afd2d1be6753678a8fc6191604ec: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.979263b5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.979263b5.json
deleted file mode 100644
index 81fe23aa9a..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.979263b5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports GUARD_OFF 979263b5",
-  "killed_by": "tests/features.py",
-  "old": "                if steps > 0:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.51065ba3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.51065ba3.json
deleted file mode 100644
index 10357dd6c9..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.51065ba3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space GUARD_OFF 51065ba3",
-  "killed_by": "tests/optimality.py",
-  "old": "        if h.extra_starts:",
-  "reason": "Recorded by `mutation_table.py --drain` against 9a51f6d7295e1b5bf57f723485ae5dc9da7c0bec: GUARD_OFF (`if False:`) took tests/optimality.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.81756dca.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.81756dca.json
new file mode 100644
index 0000000000..9d6f6db3a9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_space.GUARD_OFF.81756dca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space GUARD_OFF 81756dca",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if arm == _OFF:  # the all-off arm stands undescended at its scope's own objective (D0-s3-02)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # the all-off arm stands undescended at its scope's own objective (D0-s3-02)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json
deleted file mode 100644
index 5c088ae8b4..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                    and candidate.objective_value < fixed_objective - 1e-9",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`and candidate.objective_value <= fixed_objective - 1e-9`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.8a193362.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.8a193362.json
new file mode 100644
index 0000000000..c43a5be12e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.8a193362.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 8a193362",
+  "killed_by": "tests/features.py",
+  "old": "                if _better_objective(result, candidate) is candidate:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.CMP_BOUND.11566350.json b/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.CMP_BOUND.11566350.json
deleted file mode 100644
index a5ed8ad60c..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.CMP_BOUND.11566350.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_avoid_priced_switches CMP_BOUND 11566350",
-  "killed_by": "tests/features.py",
-  "old": "            if score < base - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if score <= base - 1e-9:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.GUARD_OFF.11566350.json b/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.GUARD_OFF.11566350.json
deleted file mode 100644
index 195f6f6c2b..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.GUARD_OFF.11566350.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_avoid_priced_switches GUARD_OFF 11566350",
-  "killed_by": "tests/features.py",
-  "old": "            if score < base - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_dhw_shortfall_k.RETURN_DEL.0e6d27ce.json b/tests/mutation_ledger/killed_by/optimizer.py/_dhw_shortfall_k.RETURN_DEL.0e6d27ce.json
new file mode 100644
index 0000000000..668656c7dc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_dhw_shortfall_k.RETURN_DEL.0e6d27ce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_dhw_shortfall_k RETURN_DEL 0e6d27ce",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return 0.0 if requirement is None or trajectory is None else float(np.max(hot_water_gaps(requirement, trajectory), initial=0.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.CMP_BOUND.a678edd1.json b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.CMP_BOUND.a678edd1.json
new file mode 100644
index 0000000000..21850d9166
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.CMP_BOUND.a678edd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_hot_water_better CMP_BOUND a678edd1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return total(*candidate) < total(*incumbent) - 1e-9",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return total(*candidate) <= total(*incumbent) - 1e-9`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.RETURN_DEL.a678edd1.json b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.RETURN_DEL.a678edd1.json
new file mode 100644
index 0000000000..be24bd12bc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.RETURN_DEL.a678edd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_hot_water_better RETURN_DEL a678edd1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return total(*candidate) < total(*incumbent) - 1e-9",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.total.RETURN_DEL.736fe21f.json b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.total.RETURN_DEL.736fe21f.json
new file mode 100644
index 0000000000..db3a8550e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.total.RETURN_DEL.736fe21f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_hot_water_better.total RETURN_DEL 736fe21f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return score + hot_water_breach_cost(requirement, tank, h.prices) * opt.config.price_weight",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_off_breaches_hot_water.CMP_BOUND.86c09f3b.json b/tests/mutation_ledger/killed_by/optimizer.py/_off_breaches_hot_water.CMP_BOUND.86c09f3b.json
new file mode 100644
index 0000000000..3b88f0c345
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_off_breaches_hot_water.CMP_BOUND.86c09f3b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_off_breaches_hot_water CMP_BOUND 86c09f3b",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return bool(off.dhw_shortfall_k > _OFF_DHW_SHORTFALL_K >= descended.dhw_shortfall_k)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return bool(off.dhw_shortfall_k >= _OFF_DHW_SHORTFALL_K >= descended.dhw_shortfall_k)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_off_breaches_hot_water.RETURN_DEL.86c09f3b.json b/tests/mutation_ledger/killed_by/optimizer.py/_off_breaches_hot_water.RETURN_DEL.86c09f3b.json
new file mode 100644
index 0000000000..90e41a29d6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_off_breaches_hot_water.RETURN_DEL.86c09f3b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_off_breaches_hot_water RETURN_DEL 86c09f3b",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return bool(off.dhw_shortfall_k > _OFF_DHW_SHORTFALL_K >= descended.dhw_shortfall_k)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.BOOLOP.147443ff.json b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.BOOLOP.147443ff.json
new file mode 100644
index 0000000000..b4892c0dc9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.BOOLOP.147443ff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_published_walk BOOLOP 147443ff",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if np.allclose(walked[1], prior[1], atol=1e-4) or np.allclose(walked[2], prior[2], atol=1e-6):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.GUARD_OFF.147443ff.json b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.GUARD_OFF.147443ff.json
new file mode 100644
index 0000000000..922c27e930
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.GUARD_OFF.147443ff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_published_walk GUARD_OFF 147443ff",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.GUARD_OFF.255b914a.json b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.GUARD_OFF.255b914a.json
new file mode 100644
index 0000000000..93b1822171
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.GUARD_OFF.255b914a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_published_walk GUARD_OFF 255b914a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if arm != _OFF or wood is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.RETURN_DEL.236a8dbc.json b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.RETURN_DEL.236a8dbc.json
new file mode 100644
index 0000000000..d7ebeee41f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.RETURN_DEL.236a8dbc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_published_walk RETURN_DEL 236a8dbc",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return (*_walk_inputs(opt, space, dhw, p_max), status)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.RETURN_DEL.3997c584.json b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.RETURN_DEL.3997c584.json
new file mode 100644
index 0000000000..5bf5e77b1e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_published_walk.RETURN_DEL.3997c584.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_published_walk RETURN_DEL 3997c584",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return (*walked, status)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_walk_inputs.RETURN_DEL.d6b359c7.json b/tests/mutation_ledger/killed_by/optimizer.py/_walk_inputs.RETURN_DEL.d6b359c7.json
new file mode 100644
index 0000000000..216d710fc1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_walk_inputs.RETURN_DEL.d6b359c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_walk_inputs RETURN_DEL d6b359c7",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return space, dhw, _shipped_and_received(opt, space, dhw, opt._space_avail)[2]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_measured.BOOLOP.243f54ee.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_measured.BOOLOP.243f54ee.json
new file mode 100644
index 0000000000..49e68cef45
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_measured.BOOLOP.243f54ee.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.cop_measured BOOLOP 243f54ee",
+  "killed_by": "tests/features.py",
+  "old": "            (self.cop_sensor or self.measured_heat and self.cop_electric())",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`(self.cop_sensor or self.measured_heat or self.cop_electric())`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.BOOLOP.5ab43698.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.BOOLOP.5ab43698.json
new file mode 100644
index 0000000000..65202dace2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.BOOLOP.5ab43698.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.cop_sample BOOLOP 5ab43698",
+  "killed_by": "tests/features.py",
+  "old": "            return None if self.cop_sensor or (self.measured_heat and not self.heat_counter) else False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return None if self.cop_sensor or (self.measured_heat or not self.heat_counter) else False`) took tests/features.py from rc=0 failed=0 to rc=1 failed=35."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.BOOLOP.d31f43a0.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.BOOLOP.d31f43a0.json
deleted file mode 100644
index 0d86ffde07..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.BOOLOP.d31f43a0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.cop_sample BOOLOP d31f43a0",
-  "killed_by": "tests/features.py",
-  "old": "            return None if self.measured_heat and not self.heat_counter else False",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return None if self.measured_heat or not self.heat_counter else False`) took tests/features.py from rc=0 failed=0 to rc=1 failed=18."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.GUARD_OFF.1d188586.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.GUARD_OFF.1dcc76a4.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.GUARD_OFF.1d188586.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.GUARD_OFF.1dcc76a4.json
index 3dfa8635d2..854c5563ad 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.GUARD_OFF.1d188586.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.cop_sample.GUARD_OFF.1dcc76a4.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.cop_sample GUARD_OFF 1d188586",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.cop_sample GUARD_OFF 1dcc76a4",
   "killed_by": "tests/features.py",
-  "old": "        if heat_kw is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        if reading is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.reads_cop.RETURN_DEL.a3fcb7d0.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.reads_cop.RETURN_DEL.a3fcb7d0.json
new file mode 100644
index 0000000000..c6d65f9600
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.reads_cop.RETURN_DEL.a3fcb7d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.reads_cop RETURN_DEL a3fcb7d0",
+  "killed_by": "tests/features.py",
+  "old": "        return self.measured_heat or self.cop_sensor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/survivor_triage/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.60c6595a.json b/tests/mutation_ledger/survivor_triage/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.60c6595a.json
new file mode 100644
index 0000000000..92727d30a5
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.60c6595a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe_cop CMP_BOUND 60c6595a",
+  "old": "        if cop is not None and elec_kwh is not None and elec_kwh > 0.0:",
+  "reason": "R11-OUTSIDE-COP-SOURCE part 2 (#4002): FlowCurveBias.observe_cop weighs a COP reading into the open span only for a cycle with electricity above 0 kWh. The CMP_BOUND mutant `elec_kwh >= 0.0` also admits a 0 kWh cycle, which adds cop x 0 to the weighted sum and 0 to the electricity: both sums, span_cop and every later read are unchanged, so no input can tell the two bounds apart. A negative figure, the case the bound refuses, is refused by both.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_published_walk.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_published_walk.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..739b56758f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_published_walk.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_published_walk RETURN_DEL da9e8e97",
+  "old": "    return None",
+  "reason": "Equivalent (RETURN_DEL, `return None` -> `pass`): the statement is the last one in _published_walk, after the self-pricing loop whose converged round returns, so deleting it lets the function fall off its own end and return None -- the same value, on every input, to every reader (_lowest_arm withdraws the all-off arm on None either way). Measured by `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_plan.py` at #4183's 8d3c3abbb6 (ratchet base dc0facbae7): SURVIVED with tests/features_plan.py green, whose T3 row and stub-loop withdrawal row read the None that both forms return.",
+  "verdict": "equivalent"
+}
diff --git a/tests/plants.py b/tests/plants.py
index 853aaf2e65..4aeae257da 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -991,3 +991,130 @@ def _hp_learned_derate():
         for _ in range(30):
             derate.observe(t, 90.0, 0.75)
     return derate
+import sys  # noqa: E402
+import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
+import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
+from golden import make as _wf_mk, START as _WF_START, SCENARIOS as _WF_SC  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402
+from profiles import solve_inputs  # noqa: E402
+
+_WF_ADOPT_ATOL = 1e-4  # _co_optimize's adoption tolerance, the replan vs the entry schedule
+_WF_WOOD_CAP_K = 0.05
+_WF_DRAW_CAP_KW = 2e-4
+
+
+def _wf_window(calls, start, end):
+    """The credited draws of one build: the one _dhw_planner_draws call made
+    between its start and end, else None (no call, or several)."""
+    inside = calls[start:end]
+    return inside[0] if len(inside) == 1 else None
+
+
+def _wf_one(found, what):
+    """The single member of ``found`` (by identity), or the refusal naming it."""
+    uniq = list({id(x): x for x in found}.values())
+    if len(uniq) != 1:
+        return None, f"{len(uniq)} {what} (ran on nothing / ambiguous)"
+    return uniq[0], None
+
+
+def _wf_pair(builds, joints, walks, shipped):
+    """(P, walk, B, Q, refusal): the build that priced the published plan."""
+    walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")
+    if why:
+        return None, None, None, None, why
+    dhw_in, why = _wf_one([d for d, out in joints if out[1] is shipped.dhw], "published joint inputs")
+    if why:
+        return None, walk, None, None, why
+    b, why = _wf_one([x for x in builds if x.schedule is dhw_in], "published builds")
+    if why:
+        return None, walk, None, None, why
+    q = [x for x in builds if x.requirement is shipped.kept[1]]
+    q = q[0] if len(q) == 1 else None
+    p = b
+    if (q is not None and np.shape(q.schedule) == np.shape(b.schedule)
+            and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):
+        p = q
+    return p, walk, b, q, None
+
+
+def _wf_verdict(builds, joints, walks, shipped, n):
+    """(wood ok, draws ok, detail) of the two checks over one solve's records."""
+    p, walk, b, q, why = _wf_pair(builds, joints, walks, shipped)
+    if why:
+        return False, False, why
+    wood = None if p.wood is None else np.asarray(p.wood, dtype=float)
+    read = np.asarray(walk.read, dtype=float)
+    m = min(wood.size, read.size) if wood is not None else 0
+    gap = float(np.max(np.abs(wood[:m] - read[:m]))) if m else float("nan")
+    applied = np.asarray(walk.applied, dtype=float)
+    cred = None if p.credited is None else np.asarray(p.credited, dtype=float)
+    dm = min(cred.size, applied.size) if cred is not None else 0
+    dgap = float(np.max(np.abs(cred[:dm] - applied[:dm]))) if dm else float("nan")
+    site = f"P={p.site} B={b.site} Q={q.site if q is not None else None}"
+    return (
+        m > 1 and gap <= _WF_WOOD_CAP_K,
+        dm > 1 and applied.size == n and dgap <= _WF_DRAW_CAP_KW,
+        f"max |priced - published coil read| {gap:.4f} K over {m} steps; "
+        f"max |credited - applied| {dgap:.6f} kW over {dm} steps ({applied.size} coil calls); {site}",
+    )
+
+
+# The live solve: the tests/golden.py wood_coil scenario with a fading external
+# heat, every record spied where production makes it.
+_wf_real_sim = _wf_tm.ThermalModel.simulate_trajectory_with_dhw
+_wf_real_red = _wf_tm.dhw_coil_draw_reduction
+_wf_real_pd = _WfPlanner._dhw_planner_draws
+_wf_real_build = _WfPlanner._build_dhw_requirements
+_wf_real_joint = _wf_mod._realize_joint
+_wf_real_lowest = _wf_mod._lowest_arm
+_wf_applied: list = []
+_wf_pd: list = []
+_wf_builds: list = []
+_wf_joints: list = []
+_wf_walks: list = []
+_wf_shipped: list = []
+
+
+def _wf_sim_spy(self, *a, **k):
+    if k.get("coil_wood_read") is None:
+        n = len(k["space_power_schedule"] if "space_power_schedule" in k else a[1])
+        k["coil_wood_read"] = np.full(n, np.nan)
+    _wf_applied.clear()
+    out = _wf_real_sim(self, *a, **k)
+    _wf_walks.append(SimpleNamespace(out=out, read=k["coil_wood_read"], applied=list(_wf_applied)))
+    return out
+
+
+def _wf_red_spy(*a, **k):
+    out = _wf_real_red(*a, **k)
+    _wf_applied.append(out[0])
+    return out
+
+
+def _wf_pd_spy(self, raw, wood):
+    out = _wf_real_pd(self, raw, wood)
+    _wf_pd.append(np.array(out, dtype=float, copy=True))
+    return out
+
+
+def _wf_build_spy(self, *a, **k):
+    start = len(_wf_pd)
+    out = _wf_real_build(self, *a, **k)
+    caller = sys._getframe(2).f_code.co_name  # _dhw_build's caller: the build site
+    _wf_builds.append(SimpleNamespace(
+        schedule=out[0].schedule, requirement=out[1], wood=k.get("wood_temps"),
+        credited=_wf_window(_wf_pd, start, len(_wf_pd)), site=caller))
+    return out
+
+
+def _wf_joint_spy(*a, **k):
+    out = _wf_real_joint(*a, **k)
+    _wf_joints.append((k["dhw"] if "dhw" in k else a[2], out))
+    return out
+
+
+def _wf_lowest_spy(*a, **k):
+    out = _wf_real_lowest(*a, **k)
+    _wf_shipped.append(out)
+    return out
diff --git a/tests/requirements-ci.txt b/tests/requirements-ci.txt
index 5b21a56ed4..4d77c4cdc3 100644
--- a/tests/requirements-ci.txt
+++ b/tests/requirements-ci.txt
@@ -327,9 +327,9 @@ frozenlist==1.8.0 \
     --hash=sha256:fa47e444b8ba08fffd1c18e8cdb9a75db1b6a27f17507522834ad13ed5922b93 \
     --hash=sha256:fb30f9626572a76dfe4293c7194a09fb1fe93ba94c7d4f720dfae3b646b45027 \
     --hash=sha256:fe3c58d2f5db5fbd18c2987cba06d51b0529f52bc3a6cdc33d3f4eab725104bd
-idna==3.20 \
-    --hash=sha256:a7db850025b95ded1eae8a46181a1a6c56c92c96f0e2b005d9ff8dc0210cab44 \
-    --hash=sha256:ab7ae7122974553370f0bdb919e1a960b2cd1bc1ef0276416d896db81c14582c
+idna==3.21 \
+    --hash=sha256:13c8b14853c5c336eaab526f3390817e9c8fcd8fa175abdd1a7480a5c94f99cb \
+    --hash=sha256:387ab0bbea1ee7a196ea5b24eb007bad0242cc3127fe96713939942bc9e720d7
 multidict==7.2.1 \
     --hash=sha256:02009b402129a73e1f3da68f48eb999afbacd29f25aef0d5052b84ff5c2786a2 \
     --hash=sha256:02d9c04d395a36eeebe89e45f2269614a4675b8e83fddcba15bba2be903971e5 \
diff --git a/tests/requirements-typing.txt b/tests/requirements-typing.txt
index 2a79123192..1fce44c621 100644
--- a/tests/requirements-typing.txt
+++ b/tests/requirements-typing.txt
@@ -57,9 +57,9 @@
 # `--print-requirements` re-resolves unpinned names and moved unrelated
 # packages when run on 2026-10-20.
 
-acme==5.10.0 \
-    --hash=sha256:12f7de98431d39028e02daafe512a82a1496964cbebcfe6d9a115147c9ad1861 \
-    --hash=sha256:406c2ee832ad7903cba9d300fb53c5f2a66b4fe0793ee0eb8b1a19760db3f71a
+acme==5.11.0 \
+    --hash=sha256:38f50f8fc31ab8648ec6f9c012a030703a21c56f878f391faa8670d4e6769720 \
+    --hash=sha256:8921572593e197b769263a6fc665693eb0f3287c56ce480bb74b2f7130d05c44
 aiodns==4.0.4 \
     --hash=sha256:c24dd605bac70a1676ce503f967a98483ff163507198557d8e9db16267e6cfd2 \
     --hash=sha256:cb10e0c0d2591636716ad2fe402e977c16d71bdaf76bb8cb49e8a6633596f736
@@ -524,12 +524,12 @@ bluetooth-data-tools==1.29.24 \
     --hash=sha256:f3cd96de927ddf3ec44813a829eea7ac1aea53592c0d1355866b4f5170026cd6 \
     --hash=sha256:f54ef148ad751eaf1686380b48847fec7f95c7a12c1593b8b062d92f38619e3d \
     --hash=sha256:fe6ef046b7182e7bc083f43835f8768c842d99f136cb6af1eeb9201928521608
-boto3==1.44.18 \
-    --hash=sha256:232b51762ec4dc19e3d309f06494b5107101fd487aac9a976f7dfab2a2277304 \
-    --hash=sha256:f5a718e7a500dbbaa4a229d64f60f3251f66b1d7923eafc7943ac35ffd156797
-botocore==1.44.18 \
-    --hash=sha256:300bc45095e810c5d915cefacdd6ea9ef786fe566aa4e221bf0449b4e0e95076 \
-    --hash=sha256:c78f0a2346b4700d77702530d04c1fed525ef0bb9723218eb8a7cfeae07b6b28
+boto3==1.44.22 \
+    --hash=sha256:935fa4ec62e5dba5dda81175694249275b1c06a978d510de07670051428aff1d \
+    --hash=sha256:f73f5901153695f79837f01ba36e2f59e7289bf55da489e752805940c8648278
+botocore==1.44.22 \
+    --hash=sha256:4a453149555deadb4a75ec8f40147f89b1e71c5d8260a66a7f8fd0f81a7fa7b2 \
+    --hash=sha256:fa327eefd8859c23fd0c0bc9868044f7ae60c180044c88fca077f54d37679d54
 btsocket==0.3.0 \
     --hash=sha256:7ea495de0ff883f0d9f8eea59c72ca7fed492994df668fe476b84d814a147a0d \
     --hash=sha256:949821c1b580a88e73804ad610f5173d6ae258e7b4e389da4f94d614344f1a9c
@@ -893,69 +893,69 @@ ciso8601==2.4.1 \
     --hash=sha256:fedb48c008b1c6559f22588929ccd331ea25cd78b33f8f77364b512c8c0db415
 cronsim==2.9 \
     --hash=sha256:fcee664c9a206ac06913d8fc4b41b5fc1bd9c38b8242b0d5cb14d21f142b8bda
-cryptography==51.0.0 \
-    --hash=sha256:007677e0c867b98b5c94e1e907a8414deb35df684af772cffde4b02b78e898ee \
-    --hash=sha256:0078bf2dd3721c224299553d04cb6655ce80618346911c22bf98dab8e84aeaf2 \
-    --hash=sha256:03831c5b3f75173083478bf02b4c478e3c9df14768d85bd1502bf5f8475cb989 \
-    --hash=sha256:08c6df8cd70b341716b5e579220faba357fd17679987ac26820592daff36396d \
-    --hash=sha256:12a73c2270a45e622c35426c9c9886b4d923e249da38e8236e55d4021e79f5e8 \
-    --hash=sha256:16ac4f6d99bc5d1c5f21c37414b0c2feedc0fc6db8c8121f58a14941b8796e28 \
-    --hash=sha256:22442939a9710f178a80b08f7c16f18528937c9ab4f937a5c71af1fb462a954b \
-    --hash=sha256:25d1c32715cdd1580e981916c7ea59609b3f107796813377b9febfff8d9355cb \
-    --hash=sha256:2ba0ff8bcdc3f3da7440568ae98ebd9ca66047ffc0d9d690b4caf9faa9d8154f \
-    --hash=sha256:30e3a43bc2e8365d9674ad4259ae4d8921f81e8a8e6a8d31b73118a3f4abbe21 \
-    --hash=sha256:319bd6145cb7b91648cd9f928d11316ede0b233abed955de058d844436e6693b \
-    --hash=sha256:328c29e3a8f5666ab36c117292387caa9826444adcc0092404b1e98e37824121 \
-    --hash=sha256:3898e3430c0dcdaae7baa136c9c9c309db4b98dd6113fe4284518285a0fe13d0 \
-    --hash=sha256:3d2573b7f3ff3d26d5ea1a6dc2d856f759d5a5a61d584d28b388cb35305b2a99 \
-    --hash=sha256:3dd1512019d97b817b7c6f1ca30e9b23ac75c23485057c00388ad5fca9a903a2 \
-    --hash=sha256:4476bb2a35b4d803d91fd0744db900db19860d8cabe3027ba166a2dbef00ef9c \
-    --hash=sha256:46073c86a52cf41af1053805513879cc0d045a50d9e17b10cd59e28a9291360d \
-    --hash=sha256:474dc22c8ebf7eb1c7fa3a5ac64e459e830301de37d63838e03f7c6e488dde68 \
-    --hash=sha256:51e66c9b84f2ad66593037b34b5e1301a1fb91bbb82c0e5c03fa4dd6c8451140 \
-    --hash=sha256:53abe5f651e5413469c7b67dc4ee0a39b856c63474d0600feb7df17dcd786235 \
-    --hash=sha256:58d983eeb5813ada63995aa492d03e74e3529532397c4eec6919b8976107f62e \
-    --hash=sha256:62397b8cf8f451775384317245259e571889d1fb386f44e38270bbd785f11514 \
-    --hash=sha256:625b3525aa9d5d6533d3a4c6d16cbfc2fb399f6eebce03cce4bda4aa23ac6b13 \
-    --hash=sha256:6486d026e6ca12fa9908849e82b48485d2ef7506bc5a6f3f588a334f318831b9 \
-    --hash=sha256:70963ef18bb8e87c1db79ec86f5e15a72a0fd2487f1cb55341f7e5b9a3e81656 \
-    --hash=sha256:71d2dc15b4ed9b29e432fde509cafb03787cfeb04119dc1053e7af1ba6ba85c2 \
-    --hash=sha256:737415559b4dcd89487e84d3bf1960e80c9d5f4a0b7bf565d82cf2658762c499 \
-    --hash=sha256:755418d59e38def1d63670a59bacb7316b51fa061e0213c4d6111779f5a79ec1 \
-    --hash=sha256:76efc1321741ca418fde630ed3403e281b286db6ecaccf74b5f84bb6b462a57d \
-    --hash=sha256:7a989952cf8699bd290574e12e0c743b7d3ddafcd30d6d040f22ecad4c16f3bd \
-    --hash=sha256:7c46e943c80e7ece7a5820b282d75173ae14a08e809e5cd3e5fdaa86c4c58fcb \
-    --hash=sha256:82514ea9b5e16715c8c1c758170b691ba36ecb4224088b9f6e85acf4f89ca690 \
-    --hash=sha256:85f1a7e52e11eb4c6080862c1e9585b90b55f065abe3e72ac8096fdc74a543a0 \
-    --hash=sha256:8671127e4eee73f3d67b1e64f7f88fd202d127f01d1b6ad76187881095fc427c \
-    --hash=sha256:8f5676bf6cbd9ada7a24bd0e799acd64e806d8555fad50cae351b29ef52a2a43 \
-    --hash=sha256:8fee66fa5555fb4971c199a77ef398e36c4b38c7ecf7307d3034235a49e09d55 \
-    --hash=sha256:929ff8f2db503e280c3bc051deb6c191cd16a37bcf4389f8535ed8e663fca062 \
-    --hash=sha256:973d0073dfce49d4dfa13cec33bc3d01d771743ce8753822152f5b8c1e8350d4 \
-    --hash=sha256:9d9e753e740d4435d19fc16411acd4b0d1f5318773b5e4ce03bbf1ce11aa42e3 \
-    --hash=sha256:a07a2e5d26fc430e61013026a98d72025cb84354ead9f28302232ecc5facb946 \
-    --hash=sha256:a1c141af084c6db07111b95bd923e41176888ed190310b2d71d725dd78605e54 \
-    --hash=sha256:a7ca779c55fecaf4bd19da6244b547f1f890f33b099d409975b9428a00951f77 \
-    --hash=sha256:aa8b383bce542756f53b30129531061bf235879e8d2b62e916168865a530070e \
-    --hash=sha256:ceab773e137cf710445de136cd4ac3f5befdd8bc88d11e109b2a59aad7c581ab \
-    --hash=sha256:cf3337d021cb846fbe5aee10d215c586bf519990f0a81f014c06eda11d9ffbf7 \
-    --hash=sha256:d25a5503a318d2170fed51052eff2ecb370d93be02e9ce76b851017461bfd359 \
-    --hash=sha256:d377381691102a232e35e8f9a2e43db430e059c62a4b39c747826e630ad694c4 \
-    --hash=sha256:d44b24206285d3dd974b72a46656a2d396bc209695df22146771540ff16ecc10 \
-    --hash=sha256:d517635b914155d942115e8561a6fcabfd3f7e1c729218014d8b48e74d23fbca \
-    --hash=sha256:d8fff3b8bc172b64e02ece0d06afb10fd998edb1f3d9e07c44fcfbd634c985fd \
-    --hash=sha256:d9773a19c57126d255a7fa3ca00138e2cc829fbfa3e69b1b268a32bfefa4999b \
-    --hash=sha256:e032d1c25a1be1967c4e6ccf5531a7a59dcba3c2d8ab6070831bd7b59d4d18ef \
-    --hash=sha256:e0de4d4939458eb3e8efac86b398959959930babc6931572792f9ba8e5c5d47d \
-    --hash=sha256:ea66d4ae1199830d75f9a0a53ae019b923d41a8822a3f93949cac46b041f5dfa \
-    --hash=sha256:ec2dae4de10ffb3679e1b3428e9ddb78b6aa9e8212bd2386cc923c117682c989 \
-    --hash=sha256:eef8e1b3a6b787fbc128545cf805d9bdbd6cf5e36eb0a77e64b588843cd4b386 \
-    --hash=sha256:f709e56f2f734f5b636f7bee7142a1c0028f2330ec851d38dc283ed618f2c873 \
-    --hash=sha256:f757462a434cacd8ce84f669b6ff375bf4dcf15588bbba66fa8fd0ddb8b6483d \
-    --hash=sha256:f8434b57c5dcca187a0421e271ebd51ac0df08f463bc8588c91edf289880357b \
-    --hash=sha256:fcaa9b98387a833007393c001d9700111350e923585c791f2bf49d3fe666981c \
-    --hash=sha256:fd40a5dd73f51d1e9ffb9dde628ea03390b184ab13189cd48f1c97299ae9f9be \
-    --hash=sha256:febadd893784b9d2039eeda1454424775927a5b0b0615f9230c0b0fda08405ca
+cryptography==51.0.1 \
+    --hash=sha256:0555f595f0c11827b2560d7f426cb8e7f149647fea4c51c459145864aca46d4c \
+    --hash=sha256:0cef2293d42372bff229bf460f4f54901f57bc5cfdd3ad22db5eae905e28fd1b \
+    --hash=sha256:113c0b44fd338759c34f3abeb13e702f1eafba3208ab17657a837871ce6be955 \
+    --hash=sha256:17805e0fa1d90997b0841d4091e7f96b333af9ad5807f6dfee3ea2e630f5ed54 \
+    --hash=sha256:1910e35b139d9521455c7883e17b07d11a47ecbf45c75abf31324e27b0987eae \
+    --hash=sha256:1f4ade0139eedcecb3777744c75b200b1886ca5d039f817030f5b6f49fdc40b8 \
+    --hash=sha256:1f763c5bcb70bd3edcf94ba085ea576de3e1f8ca77703b7c06838a67762d7483 \
+    --hash=sha256:2dee44de9454b6530a36f2eb8cc4945c4240b9c5684f6196b19500c5ab647fff \
+    --hash=sha256:3014ecec309c8d55716d36d0541d18f0bfaf6194e3651b3d4b0a9fe56163e2f7 \
+    --hash=sha256:3123f6118e8a944984a6ad1aace9ef2431641702af27538830f2487a3b19bf0d \
+    --hash=sha256:3129a043c0e81426c840e6f0c2d7d90a7e316fe7eef4491338f3d78850d94fdc \
+    --hash=sha256:3616218ba56489bb9c78efea46a3b0e89c0ab9df261a2a8311bd08014eeb2d60 \
+    --hash=sha256:3743b3b910d843ff9fd6727b90e19db8c8109d692b017e3389a1632f06eabfb5 \
+    --hash=sha256:4378e87a8501905bbc787de83e54bc6e443e414733a761d121f565d6627d75ac \
+    --hash=sha256:4cff43c6fde29acf0466adca952a9be5832e08fc4486d2e2bc500578b15c4854 \
+    --hash=sha256:4e802f7997fb7f77fe425df9d5e2da5e32ee2f01225a63ca785b8022cc811d41 \
+    --hash=sha256:4f5bfcf5736c4ab02a0fe25ae0fd1f9fc4153632e52bbe4a6f61a2cdd89d8ebe \
+    --hash=sha256:51cc4746ce08b4c6eb6d923e2951e020f4caf4f42a9859a9e24a6fa9ca448536 \
+    --hash=sha256:52cbae405ab72281a338266a7a265885389d6fec26c9b74b217a317265b9616f \
+    --hash=sha256:572def0ba14f110ea594f35291e812b934c411f7f02b62142256bfe74787fb73 \
+    --hash=sha256:5aab91224c3816f77309554a2ffa0d00df12c335fee028e17d448678a2bd71c3 \
+    --hash=sha256:5d2e7fddfe039993a8603acb4f57638a0126705f1f04273325ae8f49cc8941a0 \
+    --hash=sha256:5ed059e81573cec7d19f9e98d64579e80350a4ba02d492d4c3de5a9cfd2a961d \
+    --hash=sha256:6751dd8c1aedc60b4fe0bb2cac64cd09aace74025b0d3214c6a958e7ecf724d2 \
+    --hash=sha256:68713d40dab5766a3549bd8b1d07e9aa0ba268c149cf72e2e6f074f095dc6104 \
+    --hash=sha256:69553d93ce383972bd24714f54eed406a793c6d9e8fe2c0054f9d7d57aa0f43e \
+    --hash=sha256:6fe917cfba469a4a74cb2fd809d8ea31948f6435c3ce188cec79442667ab3490 \
+    --hash=sha256:752469503cefd78c5bf8a3fce5891c33e7a8599ea24975baf3a1625c965b72cc \
+    --hash=sha256:7c0ecac00bd3c9701f1c2c81e9c7e7a277522435fac7ae9bbefb89e9fa033679 \
+    --hash=sha256:8388960eb7b44bab321f8141dceeca9e10e329d48caf94352ff210ef66e09610 \
+    --hash=sha256:890b7fa3558f189b2e23386f4465f43ba1271b94e15b5740b742b29317d4643b \
+    --hash=sha256:8a16167d118419d8d0e1a1b9121259f29eed950cb850f09842f917f8e1922e04 \
+    --hash=sha256:8d0835ab911560fe3f05a7788962702100bdc7a0673448f9079fe1daf5218a80 \
+    --hash=sha256:98df6c6e677430eb70bdde8311be813fb08cafecd0bd6e702c6c4ab780b9ec3c \
+    --hash=sha256:9eb8ff98ecf6e3e9e6e8b71bf0c5947d9d78fce1ef1ee4f170448d3b3576d733 \
+    --hash=sha256:9f4e27da5422095442ac7d68acaa0f132e07ba9504ea9fe6f0950ecc311aab10 \
+    --hash=sha256:a9ce87e3b7c2c61e1372b350b2456e8944704f816fb1d9c16e884e783bf013e3 \
+    --hash=sha256:ac0637b46738379d47752aba8beeb081fb5872e185616037a9879d5c3bf9d1cd \
+    --hash=sha256:aed7bd2c5880af4e8dca50e56433c2f796a024fd6320f6eec904e228fccecae9 \
+    --hash=sha256:b1748ebfe8a32c2540eccc4e6924f7029f8f689d5edf4a76121b00ce66c40198 \
+    --hash=sha256:b5490f60ed5d4f30ac82248c09ed32fbf9c6db71d1bf71037063e4bbd7fce94f \
+    --hash=sha256:bd30acaa76c9f3a0037cb2a9250558bf207b98b9fc97dc1322654986f8a789c2 \
+    --hash=sha256:c3b5831a0f464c3f1606b7e1bc788cddf4860d24f07c0564ba346bfca9724f92 \
+    --hash=sha256:c7c16cd854c7f1108c32deec31d5339cfc776a913b3d6f76fc8a259db11d90d2 \
+    --hash=sha256:cb527240fde4208f58f70060afe969f8918d44c040b806fea33f61656364fc3e \
+    --hash=sha256:cbb33b9310d5e7e6a7d3858f5f28d623086f30cecfa96f6907fa140c777384d7 \
+    --hash=sha256:cd58d026106a02004e3ddb0e4c117ae6dcd84efb2db406d5732e6410580d5dc9 \
+    --hash=sha256:d22a62b50dd47cdc029f83a577a3323c93b68a7f739cc2dce48802e39b86f55c \
+    --hash=sha256:d5de04ef28dd58d97305f2f654da669357e47c60c8f2e4fdb2c5f7dd810e8f91 \
+    --hash=sha256:da039a0be9bf0d9f45d9993dc73335791f254049fb0acedf83b8af86d6dd99d4 \
+    --hash=sha256:ddebf1cabba0b0b02a1d27f2ecbfe3f50f4fc2adcf05f013af2cbea7107d0692 \
+    --hash=sha256:e0b1179e7035bd77020762cf396a32c05f2a6f1baaa81763bd1817b8f9577d2e \
+    --hash=sha256:e144bf3a24ddf7aeec2310e9ffb56d55fc690e8a2e6f6c1b4bb6a565acc152ce \
+    --hash=sha256:e64d87b262b6c63d85fadb2a90d464d0f966c2d57162b4ef5a96de8f3cce6fdb \
+    --hash=sha256:ea75cbfc150a4341ba46e24242031aba4600321941a17b356ee740d9078e1f67 \
+    --hash=sha256:ebbced27e4707c8871ba65533b3375a2686592f14a5e928d8006ecce8d548c95 \
+    --hash=sha256:f2c7f771c1259e2641bc58beb94fbabb062dffe303f8b2b3c6723c1ba2bee454 \
+    --hash=sha256:f2fba05f966c2b3e7f04b7978ffaf79c6c857d1535b8345968bd81958ff3f89b \
+    --hash=sha256:f5e4a92b9082051e025a19452879fb8007059a6b284830e02761ef01afd6981e \
+    --hash=sha256:f6fd4281d300fcdae8e26c8de037ad750eebba51a167199542d3b231992945eb \
+    --hash=sha256:f9c18c710877eb0207015c39cc5bb13d923072e3410fa21c0f8dbccd78ca4ef7 \
+    --hash=sha256:fe98363c62de07fa9ac1644432df4981eeefede15d14284b75dd365493b0a4dd
 dbus-fast==5.2.0 \
     --hash=sha256:0858d3f0a9b9fe506e6847c8200e85fda4b62319aa5712e61dfa696f19e0d1f3 \
     --hash=sha256:0a772708d25c11e980642781f603882e3dc51b5767be19075ffc5a484c4d3411 \
@@ -1338,67 +1338,67 @@ grpcio==1.86.0 \
 h11==0.16.0 \
     --hash=sha256:4e35b956cf45792e4caa5885e69fba00bdbc6ffafbfa020300e549b208ee5ff1 \
     --hash=sha256:63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
-habluetooth==7.1.3 \
-    --hash=sha256:0045e07d77345c82f127c9a0aa977c0026e59fdbf39e3c9d6f179c9f58d8a9cf \
-    --hash=sha256:0057aa576a5f5ca1bdcd22c719534ff5f598c9e0ec345f3df0921f304c605fa1 \
-    --hash=sha256:0611a758b26675cc15553d8bbdf0ac6675c136d20edc941e39fca83d364f8920 \
-    --hash=sha256:0c5791471343aad13ff9bf23635370426f6cf997fd8af4d200fb02174b2116aa \
-    --hash=sha256:103084e3070d8bdbe908fed2b905aa49383eae04a0eadec1b27758648728917f \
-    --hash=sha256:10efa2542831229334536351ee96a007379111169124f3479c2a682640edf25c \
-    --hash=sha256:1322dcdb0c555493cfdce92525bc374c122d5a6927e14ba5defab96f8284df70 \
-    --hash=sha256:1396be0280866509efd60a93001348abbf9741dd8d2068e0684cf983a4b9bbbc \
-    --hash=sha256:1d82ffd58f3986669406c66980844adfe22bd9096197a311f4f03007159adeae \
-    --hash=sha256:1ec02d3900ca92a48bba2773c7448825f1f6000d63545f0444ab853a9060d07c \
-    --hash=sha256:1fca5cc883d7e79e6f9bc085758a3ff1a98606a4fa71533ffee601fab7b03e27 \
-    --hash=sha256:21c3664c7dc4e2e8e7bc31e832d48b3b6c4980c9311d861c8f0d0f0dacda06b5 \
-    --hash=sha256:221aeed51fea30dcaedb18cfa432c1ce447d5f975ea36c6373db749e5f732f7c \
-    --hash=sha256:230d88756ad9b1c565486d2e4c9fd7ed9d7a170dd872e8b6e50ddbb4693ce3a2 \
-    --hash=sha256:27acb7aedd964ae0d67b32e21830ec26c8de2e324bfbe8d587dc7d2d25047c92 \
-    --hash=sha256:2bac4e170737df16aefb5f3acb92d9e0ccd1216d2f4c38aa1fbeb61e7cca169c \
-    --hash=sha256:2cb45fa9f2b8814cd16f878f3062e21462a6179be7c8437575fa8a8fd5247be9 \
-    --hash=sha256:2cee3e9f5bd08338b55c5907aff05d72fbee27064a604c468db54ef346d8e297 \
-    --hash=sha256:2d2ed1b0aeb774362ad235ef99dc9989942a1759ec254581fd7a62d70109c931 \
-    --hash=sha256:30513640e8bbc5bd8ca58d2289fea7f2acad2ee324b2a11a26e94bdbdf8a9767 \
-    --hash=sha256:33c8c422d61abc0e2a910284879e466453fc170e57b4bd36c5296c66a33e2b02 \
-    --hash=sha256:37f8af561a71f15848611cfe456328b2882fdc6f346b4ad9758c5d7cab8c4258 \
-    --hash=sha256:3ce6fa52338a5455a7d1dba86234e23e7a7f8f5f0c504ac317cc694ce2cda466 \
-    --hash=sha256:3d9fe336a089f074f67353efd460ba8f7375cd8b62e57415e0de01926e96c1c4 \
-    --hash=sha256:3dd037c14c0ee465a77383f4a036468d8f9479cf61855fa7f6cd6c49520f9938 \
-    --hash=sha256:3e93b07a6a36c409c7283fc64b00365632bdf8e275098a8b668b648ee28bf36c \
-    --hash=sha256:422b03cebca5bbacaf4c857ca3f4039e1cce6cf90df55a8fad2ab184dca78de0 \
-    --hash=sha256:4313a5b6b79ef2adf4d97d13002bca91bd4d76f60679caa898405593818f165f \
-    --hash=sha256:437b8b6f27724f2b0a2059dbfb3c907eee56cb1f678692b91d22146873e2ec78 \
-    --hash=sha256:455981b849615eb3ee90917735c14c2c64243e5844b0499bcf3770ef1a3d0b14 \
-    --hash=sha256:4a3239c6f93c2fd7cccdd28ffd5b2750422084373487fe6b1a2cf75eadfa253c \
-    --hash=sha256:4d6d92a34bed6fab4de16760619271ce93921096a1aee7dd6d7440afc99a378b \
-    --hash=sha256:55d49e614677862b2fbaa918f9fcb74196852f9f81f5b21e38ad467a2a978740 \
-    --hash=sha256:658aab5f0c5df9bb5d94046faad90801daf536ff4a1ca11108b89350fded6069 \
-    --hash=sha256:682f796917b5642efaf5cff3f71a1828f0387d5e0ac42fa682e8496dc673693d \
-    --hash=sha256:6d79ad894491028e54cfad6b84eec4e152a44d8a97f810531821fd21dbd1d5b3 \
-    --hash=sha256:78ac50dc56bbecf14e1a25f6b74cf8be501d09fa47e32b2ceaa94f8d7113f48d \
-    --hash=sha256:7c23258aedbfa2325b9dfbf18670113bb464a12bfa827999e9079d85a9881bbc \
-    --hash=sha256:7ce72928bbc985fee37ebad9284605e0102ff82431684f4d42ee1f939df7f4a1 \
-    --hash=sha256:8413e1ce0237a268f8e61cecb6597412e896f5933942ac47850df3ac9f313f5b \
-    --hash=sha256:94bba75d970d272c75ea8725a104d4199636ced91a3b810f39d0a8c913901fe9 \
-    --hash=sha256:9a13b2f19d34f7cddc788d040dad547fb5e747d37b272a4b2683687c6937ea2c \
-    --hash=sha256:9a2d2fc5e1910b4a1e55aee8f79a41fd8adda1a7117e5ea5fee2b986e6d8cacd \
-    --hash=sha256:9d51cd7f3527ddcfb795537155fc9ab4a0329e1559815c0897acaecb6bee97cf \
-    --hash=sha256:a388cfdf46c2cab5bfd9a1f4d22200772ce867b0a87359420d5fe8692fe901b6 \
-    --hash=sha256:a6b52e1e0c213ba6ccfadc9c7d4df6b8582ac832cba6711099814f7ef94b3a09 \
-    --hash=sha256:a766499e5f18c7731d23ce739a746cad0d87db412391e0945ddcc96aebcd4da8 \
-    --hash=sha256:a946bba90ded2dcaed673bcfd66f6b018e2ca5cad8c0f9fea5a6280b7f7f06ca \
-    --hash=sha256:ab380caaa8048a95bc2e01f0e2a838c166dd05a54e1d00837dcaddef37d5677d \
-    --hash=sha256:ab3a985a8e369672caefcd1bd0cd5f39136d0d241b3e35051c3db7bb79702a45 \
-    --hash=sha256:bb3331b6c05892db98ac7802bad557cdd03f0d17695e80503bce1e5bfcefa91b \
-    --hash=sha256:be63239cdeb23c267395f12b27057a055e29b3fdd0d15182cb9e502659bcfbd0 \
-    --hash=sha256:c3b5bfe9f77189ae51c353292120c6d079a203c86b01ad99c35f39e033d52564 \
-    --hash=sha256:c4b8f6b2c786e13b951f42570c642bd4cba27584fcd09b4c2cf5917a94b7d75a \
-    --hash=sha256:c66a3e8d402a5d0a8f90a07cf454abc2dcc47eee496f499591f6820e60a6750a \
-    --hash=sha256:d45f1f6f171e8ea6b209c6f2affd99b9e8b8ab5d4ff9b21dd45835d719e48b98 \
-    --hash=sha256:d86bfc24051f76f2049bce3bd03020b35699c7ea8962a0738833989d2b40cff6 \
-    --hash=sha256:eab75b5667a4b6a794589642bf080d2c68a83ebb9d93dba3e8083470bc8babc2 \
-    --hash=sha256:f008cb0811f5b19927748cab0c51de55a7fdea4dddec7a685779318b9f6bc90f \
-    --hash=sha256:f01cb142eec77d5f0b6ac4401f58964cb329faa2290aae42084f298f8cd3fdf0
+habluetooth==7.3.0 \
+    --hash=sha256:00ece86c03983d8f72f748faa14ada3c9ac5ba34a69bfb60e1e90ba1893fc64a \
+    --hash=sha256:057b738f26480b3489c7169d28a8c91f1fa9239e7d9d2c7052776d1c5d32ec7c \
+    --hash=sha256:059c48efd7026655422b345eb7230e38d0e3c961e2804eb62feda7568801a7b9 \
+    --hash=sha256:08381144c4519456ace189eb427f2bc8ad125fa601229a8f25755566779c900f \
+    --hash=sha256:0fa27613d11593e4e784224207f7380713cb5554ab5978d5e4ce2b7d2c2297cb \
+    --hash=sha256:151578863a1039fd0c591ed31f3a1f53160cfee3a102f4d41d0cc9ad4e8c2e7b \
+    --hash=sha256:18b82d841b787ecb18e00e3017bb7ed4fa81ece11e895bf31b40e7f73ad8d7a0 \
+    --hash=sha256:1b53d3adc8044e545836a97cee23df2bb7c59be25257ecdf34a0e713292cc4d6 \
+    --hash=sha256:1bfa5f16679e58c5ed7db8310245b7f4f289b5d0ed8165039c6af857a440c508 \
+    --hash=sha256:1d1f58593aebefe0d52e14bcd718fe2d479721e7b231ff1ca26cef91f394a544 \
+    --hash=sha256:1d2c48373654fa9f196c7e371e4b2ff433b6e513acc92cb825d2cec854015260 \
+    --hash=sha256:24144acc8dcf90d5f8fa958fb9a4a11556a19a97c1545818b81983d03aa3b338 \
+    --hash=sha256:24f144b94cae2d9b658b24eb821bcaae55ed3062a61349a69a686051a610eb54 \
+    --hash=sha256:2ff87fc40ea7de101f864d62ee078def9fd8296018c629673167f786147bdb35 \
+    --hash=sha256:33def9174cc2e6fdf4ad9619801425910e356876ebc88efd03be46728a097006 \
+    --hash=sha256:3f41e0191d8594c7e4768f7a723204eb111266ba58e39ad1bebdb76f6530a368 \
+    --hash=sha256:3ffa9f8b0d6f8357360e8f6f1cf795fb16ec7a22ee4857408a115e4cbc434754 \
+    --hash=sha256:4332c5e1343a01f5c2d30a1a64cba0fc139ff2bc6c1fe7918f34d679caae3cb2 \
+    --hash=sha256:4439eb1d7b734a8fcebedab6cc1ddc1ec55547c2f652c104d8c6644721210590 \
+    --hash=sha256:481f11633b14f8ba7759d77d8ea60789cbd7c8759cfd9ba7378cb8670aa35dff \
+    --hash=sha256:484cd3a654387666ceff8c77c62c6d9f2a277589585ab5c63e136dc7928f22e9 \
+    --hash=sha256:49fd75b817db01215981ff510ee38046d36aa9456a1a8007cc827fb2d80f42d2 \
+    --hash=sha256:4dd97a6735c99e584284aac27e03aa80a536cf66f48154a621b2fa1980a4880a \
+    --hash=sha256:51596712ba87c8757976f01c808d34b2dbd9414bf1c2a08e7f7e049818e2ee53 \
+    --hash=sha256:54f96ad1d52fce32476f96cf8b1cde4940d850a3eae27abf1ce52f91e6c3a89b \
+    --hash=sha256:5db3ded071fc26d85c7b049fcd2e8cfb8749fdebbcbed4274c2330e8650c4717 \
+    --hash=sha256:6260762935201259a338ba531b489c317e34e8b1a5cd9ad11deebc7dc1de4b90 \
+    --hash=sha256:66cde154fe8cb38ee7af8c99633d7051a3dd7fe29abc9162b884737cf0d70756 \
+    --hash=sha256:67a59648094d115f543eb711a1c6e865eb2b801c674ca11920ca521452d50da1 \
+    --hash=sha256:6a5867f91e3cec60ae38c1c6b1ba35990b1f11e119f64436684f3ec829b32a4c \
+    --hash=sha256:6f98c6231f2f4ca9f610f01bbd62ac19d70eb5a5a2178ca1e09757a36e389ed7 \
+    --hash=sha256:73f913582b0fe5756bac834cb5da3801a13e7f33a74cf7aab935b3ef933e835d \
+    --hash=sha256:79e000932f9af940b440ea842bba31b428864b3d837719f93707bfdc1d362f95 \
+    --hash=sha256:8299c1522ec42347930cd9d098c6a0474f7b9a62d746c7a44cb7ad904a21b641 \
+    --hash=sha256:8428b68a18889a5e27898ea56e5430ea5109c8b6787782ed5a4c33a0d2fb6fcd \
+    --hash=sha256:88a40799c23c27ea30c97a2ec181ab359f1d51e565da44a37ab1e41a2567c245 \
+    --hash=sha256:8936b2319704ca0bb88f15206b0ee46ca05a9fbeaaf61ef139346d69082ffbf8 \
+    --hash=sha256:9abb459c12fd8b0af8ec68320133e58488051f41668bac5d2f5b0de9b3c3beb5 \
+    --hash=sha256:9ca1b314dccd6c4667b8c85161a9c945de8aa468a26c6fbe4755a9b9c2b07221 \
+    --hash=sha256:9dcb98dcb458958f5aeafb3371db79c71cd632240fca3e3b005ff64f941b7dfb \
+    --hash=sha256:a86583d415faba6b99aa39524c4635763c21f602e9ac5a55ba36bab2158bad89 \
+    --hash=sha256:ad540dc133f4eebeb25a51d6e40eeee00f00f9aff7cf93dba6feeec757db819e \
+    --hash=sha256:b09ff2e7b97023e3b9a027744adcee7974ba9497b848040e043bd6a0df467a39 \
+    --hash=sha256:b0be52a7cc674fede5bff994c56f905ade3c9a520a471a5a914b2ba9b42c59b4 \
+    --hash=sha256:b487fb39bd35cf135fc316f5b38cddec347024a311971c195598c57614d0ee59 \
+    --hash=sha256:bfa2475baa6f289bd4665a569a77ccdb6a2c35747ee9da0a77e83ef13c94fd3c \
+    --hash=sha256:bfec00b40bc937c860e7c17fe3dc345b02d189a36768617dfd65e60d49b22e48 \
+    --hash=sha256:c4a7bff789935c2edee677fffbc735dbdb6fefaef67d14b7b3b88791e1bf7b85 \
+    --hash=sha256:c89ab23a830ba02fdf6bd755f9be9f44f2559f53d388244e7d3e48632733ebf4 \
+    --hash=sha256:cbe0b0dfbc41175d7d656c3569a61536f91fe8615c5f979fea6dac4b3dbe572f \
+    --hash=sha256:ccdd08f8ddd237bd20a1403e7f641596a22921fb04efd4c449535bf2037c38b1 \
+    --hash=sha256:cf51c1f6e9056c8a93bbe0951925363acf97104eac35b8164dc396cd9793ec11 \
+    --hash=sha256:db4eb1cbed03fbbe74999c54d4b4a1a6145299992221499bcbaf32969a0dd6fd \
+    --hash=sha256:e3d7bfc702f8d09baf871eb2d8df544ad2312b40c862142902a2560f2ab8d58b \
+    --hash=sha256:e652e970259c587841fa4d256d076364d8f56479734e93fcffe1313cbef8d6f4 \
+    --hash=sha256:e77b13b1986a97f2cefb05eec73a9080d28b556eb59c1f9954ab288352eec7d2 \
+    --hash=sha256:e8ad56c9162133b02cea073dd00f91af73c24c25ba04146d3380b489e1c0c34f \
+    --hash=sha256:eaf4d083cfb480a5c219f9ca8660edde4967fda17f17ad4cfce9d2697e43a968 \
+    --hash=sha256:f559ac462b5019161f8c989d2de030d3eaf8ca249fbdb826166e5e5c710797bc \
+    --hash=sha256:f704ce89d29e694c90c81ad6650edf041bf50538e99d5c4cc8482b4569111bbc
 hass-nabucasa==2.9.1 \
     --hash=sha256:32fce895689b58933db91f45b655ba54f1362e7995ffeac9bd48c12ea1edca9c \
     --hash=sha256:41f640fbba4a82da2b7de68902af7d8fa631ff9a04008c901a8ad12dd3b68173
@@ -1414,21 +1414,21 @@ homeassistant-stubs==2026.9.3 \
 httpcore==1.0.9 \
     --hash=sha256:2d400746a40668fc9dec9810239072b40b4484b640a8c38fd654a024c7a1bf55 \
     --hash=sha256:6e34463af53fd2ab5d807f399a9b45ea31c3dfa2276f15a2c3f00afff6e176e8
-httpcore2==2.17.0 \
-    --hash=sha256:72e3674317e5d6bdfc4ca5ea52e4b05302b0b185f95eecfb7dd9399230c51a6f \
-    --hash=sha256:cf652b1f8e892ada4ab189b395c444ca3afbea4cb9a05f9a8359431228c0d040
+httpcore2==2.18.1 \
+    --hash=sha256:102fedc5041ea203b7776445c5a3a41566d8225b030a4bb33cd9c7486645cd5e \
+    --hash=sha256:7efa2a2bb6ee1c499859276252e65083b7ac434f9781a96c9a6d7178b9eec252
 httpx==0.29.0 \
     --hash=sha256:6734dcf742ced6e8018e45d3f9f7728975b6b3e1085a24f3e2c056069d858bd1 \
     --hash=sha256:700928ee6c1f4213795e67c47eba8f8553639069fea89199f71d654e38edc593
-httpx2==2.17.0 \
-    --hash=sha256:4345a932391496a082b65929f72260dbc9ce5cd2d21bcb28d00f0569935a6eb1 \
-    --hash=sha256:807d9eb393c8d8c20accf33a6a596343dfda6c7cdbcb972ed4163c900dcdf89f
+httpx2==2.18.1 \
+    --hash=sha256:72412b3d2491b60287ed0d261b197e3b1b884212a2054925cc486a8f3d878372 \
+    --hash=sha256:f88c9d269efd0b6ee4a8e646a58d2729e91deca8573c99b735de5c9623cb58d6
 icmplib==3.0.4 \
     --hash=sha256:336b75c6c23c5ce99ddec33f718fab09661f6ad698e35b6f1fc7cc0ecf809398 \
     --hash=sha256:57868f2cdb011418c0e1d5586b16d1fabd206569fe9652654c27b6b2d6a316de
-idna==3.20 \
-    --hash=sha256:a7db850025b95ded1eae8a46181a1a6c56c92c96f0e2b005d9ff8dc0210cab44 \
-    --hash=sha256:ab7ae7122974553370f0bdb919e1a960b2cd1bc1ef0276416d896db81c14582c
+idna==3.21 \
+    --hash=sha256:13c8b14853c5c336eaab526f3390817e9c8fcd8fa175abdd1a7480a5c94f99cb \
+    --hash=sha256:387ab0bbea1ee7a196ea5b24eb007bad0242cc3127fe96713939942bc9e720d7
 ifaddr==0.2.0 \
     --hash=sha256:085e0305cfe6f16ab12d72e2024030f5d52674afad6911bb1eee207177b8a748 \
     --hash=sha256:cc0cbfcaabf765d44595825fb96a99bb12c79716b73b44330ea38ee2b0c4aed4
@@ -2161,9 +2161,9 @@ numpy==2.5.5 \
     --hash=sha256:f82a7567c590ff266f8c18fd527a0662edde074de11be256541a656e274f2b05 \
     --hash=sha256:fd47c92e0d1e53f9498b1a30305072434fbae6b5a305cbcab514f959e9ce0fab \
     --hash=sha256:ff5c1ab54a637c0adcdbb69ad10e5c4f1c4dedba69c0d1de383249b70c36908f
-numpy-typing-compat==20260602.2.5 \
-    --hash=sha256:1885a678e9a24564839ed5d1711c0031735fb7de7f0b5ed88d550e5d45a8d4f9 \
-    --hash=sha256:21ba7757c8924d359a9ed3ab2163c282a70983ae64498fdba6d1892a6641c8b1
+numpy-typing-compat==20261209.2.6 \
+    --hash=sha256:10aa2e92bc775c5ab6fa8022996a75d905618701fa29e24a47c148b4f2a74407 \
+    --hash=sha256:15754316c586ff6679d02f0ce9e2463aa6abcf5f9882084a8fe20d5b2f5ca6ce
 optype==0.19.0 \
     --hash=sha256:31bff7d2e51e88916a11affed80dbe306ca9e74c76b93b143f1355bb127a7a8c \
     --hash=sha256:50ce4c0ca419026eeae4130dc90c6a0b9a0b54ffe1d940fc26e8d0058903de4c
@@ -2633,9 +2633,9 @@ pyserial==3.5 \
 python-dateutil==4.0.0 \
     --hash=sha256:a5e246f79eb80475e691bf93862cead98decd8a498cf53ba0516fcdc0f50dc1c \
     --hash=sha256:d7295ff14fdc0f92f662100bfb6c551d160ca090f2939f1ec5b9794265c03f06
-python-slugify==9.2.0 \
-    --hash=sha256:7298dcfc65e9ccdf834b3c398f163af0d09a9a8fc1ee6a7b2dffd8d38bfb756e \
-    --hash=sha256:cee32948083476013804de1667724fb1362dacb71e47b1d5d92adf8db6ee3298
+python-slugify==9.2.1 \
+    --hash=sha256:6fc4952279d6f757f4d1a3f4818a2a712d17aeaa38e5123a44bda56df81fe37c \
+    --hash=sha256:e8632a79ae1acda22ce0fc0d57e996dcd996fcb8fab6e4bfdf94c60ad7bfa0d8
 pytz==2026.6 \
     --hash=sha256:3b0fc2727707663d6e517936f444fd8a8b240f1fc32f4bf7ee03274245945284 \
     --hash=sha256:7fed3fee8fd6bd4a2b7b75a8d56021d0624127bf69bd5691f115db929ac570b3
@@ -2715,121 +2715,121 @@ pyyaml==6.0.4 \
     --hash=sha256:f1a4a85b419f5cb6470dd4be5f766bc59532f11b9c22c076b58a0348f05dca5f \
     --hash=sha256:f5c410f9e2ffc9286279a46f2e8c107edaf3b1123510af59c828a9c15b23c9db \
     --hash=sha256:f617e4e5c619fef5284335b24e3af3a77ce08dc5c389ff4b25033bb2749032b7
-regex==2026.12.2 \
-    --hash=sha256:0070573c5253d4b9c887b83d06f4712d230aaf369df52b352eef2c4164f02e2a \
-    --hash=sha256:00724d8afb0b6263969f940eb8c802f3d36cabfaf1477dd6d5a085b6af471eb0 \
-    --hash=sha256:0184f8c1e9f505adc966d2714ae6b42cbd218c787a6346d47f5c91172db31de3 \
-    --hash=sha256:088e8165daa59a38730a2a4b06aa64023110b509b5ce8597f72ca67b58950944 \
-    --hash=sha256:089fb247c53650cf542d63f1aee06d1b2dd5fc1778dda28f73ac864cb6001f75 \
-    --hash=sha256:0c74ceb2065f3e7b6b28506a13db7320fbf5c10f113271bc1147b8f393229649 \
-    --hash=sha256:0cf7d3fb6f9d3df364b4604877fca8ac5d525d3dda88897b5e34f9a7b1120853 \
-    --hash=sha256:0e1e8eec1a43b7a9cba6f7f464e8f66d9e382d2167f7aec0622025dfe4772854 \
-    --hash=sha256:0f847b085c17a97f20ab73cc295057ade38cc48067fb81d82a9a1f84f4d8a9a4 \
-    --hash=sha256:0f936d294db51e03444eebf1f59b7293ee37d8293d876ed82032a4214667701c \
-    --hash=sha256:0ff6861d4ecc74e108914dabc939bbae995c6c06602170d4a6f20e486ffa5107 \
-    --hash=sha256:11b330b6e1dd90cd0ffe28cfdc84d503a79046c18fbf454c8d642838dca0bfe0 \
-    --hash=sha256:1b542941080c4f0af5dd7fcf2d62369683ae93ddc36b1dd80d021ccc61397ee2 \
-    --hash=sha256:1b616ba52d528074d32f9f58a076016fd154c303d0b472497127eb22635c4f83 \
-    --hash=sha256:1d7cb427e5d86beb77bfa298a648f6079a31b261baec467b15b134b33c31fed1 \
-    --hash=sha256:1da15b5c757a6c417d2887a2b8765f3ddd83f169b84a500f041f483208b2d8fc \
-    --hash=sha256:1fe6512f71257fe9f3c887147671da5ebe4b50785658b5da8aa292df939c3b6d \
-    --hash=sha256:23419759711f7086915a2fdb537fbc8389a4f390dbba82c01cab2aad18b6a78a \
-    --hash=sha256:2598eb7d574f826ce5e502d251593604fc8d762364550a287fc6057d16c807b0 \
-    --hash=sha256:2713fe49b55a1ed9387c97140b3b007b217ebfaccfbeaaa3d77c749734bcc32e \
-    --hash=sha256:2c62e8fd583dbe46dfffccfafa6e19f5ab1a42ca525bca8cbf3c88ab1538653e \
-    --hash=sha256:2e3dc4ca9d0f67813b2bc9eb14c08159ee89cc1a2811e683eec8767e1973ecc5 \
-    --hash=sha256:2e4ae56cd87297b9bb1aa8f6b3191adca8456194e30969488318d258c3e9b113 \
-    --hash=sha256:31b4ab5ef59d02e8e0838a4b69f71e2d863534c1efc81dbbb03a560cbba38470 \
-    --hash=sha256:321a6eb0bec56d3efd192b0ae95a927c9cfcbe0b7b347bd6c29f22c2f329854a \
-    --hash=sha256:345408fa198b3e818baf8080e6860d2e97daaba943c82cebb8adb1ffeb112276 \
-    --hash=sha256:39d1cd7f592a56cacd2a7c90286964a3adf2bce1d3f1ed0e2f24dd45b218606d \
-    --hash=sha256:3aa51c6c8a79e2bbcc1816eb9a17b034bc770f5974a0717cafe41a0566ad65d3 \
-    --hash=sha256:3b23ef34c2d75c819d41140c4f6bf5d897c368432ebb41e922175061a32d6637 \
-    --hash=sha256:42a73a3e4e5c9cfb33dafd8e529721039969ca74d4621c762c2863233bc7e8e8 \
-    --hash=sha256:432a79d263bf931c9d90e8db1dde14f5e32e3c73f3b5bfe0e21e04f9e9c9d250 \
-    --hash=sha256:43dac5a38dd1138f21a86c0c20cdde26695003630d0f134f0d68e9a1b53a5abf \
-    --hash=sha256:45b0fc418c74cc959608b08eb6ed45fa58b9c9f0f80b1ec82026494666221207 \
-    --hash=sha256:47c8bee937aa27f683ff4ee4b58fd6247427cf247b4fb998bf7ac331bc75d15d \
-    --hash=sha256:49e3ffc3249998497bdde7f3dd3eefa7ad83b6c69b4f2954cc3f93eb5841aa90 \
-    --hash=sha256:4d98797223d2e85c8a10200fe90491974355b3c3a640976a62b0cd8a4a1880c3 \
-    --hash=sha256:4e6e0a5898286d9ce750413eb4122276515d1fc5a449d4e14a4125c63546f59a \
-    --hash=sha256:50ac7e4949934575a5fc4e2bde51e73495491ec74e3c130d1dcbb945203aa499 \
-    --hash=sha256:54b58631714c9b26dcc3329b0cbe359d34f89e613b395cec4c85e42195a767fd \
-    --hash=sha256:54d5528b44320d4c8ef3a4dd940f3e65f55787c614480fe6c043b6092f2031e1 \
-    --hash=sha256:55ac9b6eac4df28db209ae7d04ba00f6aacf7701d8f0a7a5a0b9aecd2f67fa83 \
-    --hash=sha256:565136846c9b50c54bcb77e7243ad088353a14eb68b288884fc6f3295983235f \
-    --hash=sha256:56a7b1741e9f018353db06828f7b4df1cb4c99532611767687aa107ee99a51ea \
-    --hash=sha256:58abee9044e5ce0186b2e134abe8e989c01827780e86db0d81af084688c3393f \
-    --hash=sha256:5b563809b5b37505cd844a6ae49cf6a8a8b5d542c2d01b3261bb02ae3a235032 \
-    --hash=sha256:62e1ef95a16e388ad59735a1a7296116c8a768ed4b8e710b8df793938269f681 \
-    --hash=sha256:642702ec141b1b8a56cb30217a06674dbd8270b12f0a1e704b18117ee04737bd \
-    --hash=sha256:644d49c31e2af56176bf8f1e7936696924b254e25169a78c66605287fbe09d99 \
-    --hash=sha256:64a0b46f5f1b3dc0513f97271eaf2bfeb8be1677f3797b50ac86c8bb328688f5 \
-    --hash=sha256:64b741dcea5eeaf8a3647049e5da368914173cf069fb7992b2147c229d3120fd \
-    --hash=sha256:66e373c6b92b90f977e3d5f32080ed58b861ca6fcf66a27b146f237edf0c0412 \
-    --hash=sha256:68352b8cdf32e6a884e3d29b5780f23556ced639e3751221c0c6ca53d7574c3f \
-    --hash=sha256:6854b2b29e6e125b47b6847c2631173f00c2f7c56cffab7805bccd2fd0d5fe6a \
-    --hash=sha256:6b3a8c7c12b1e6988d699fb20108209365db8a94f2c0e7034897345af057bc3c \
-    --hash=sha256:6bcc7d206a1f28730167d7802f43408788c020281035cf15bec2f29289d64907 \
-    --hash=sha256:6beaaa8f4a4fa590c085396ee9768e18e9412272eba86e7945effee55f4d5a19 \
-    --hash=sha256:6c404ba6156adf26e28cba4909387f3830d3b9d41e328e87a63b20fcdc2bd27c \
-    --hash=sha256:6cec95d069ee179cfacd032435486a0399510eedebbbf36488636b0514705f1e \
-    --hash=sha256:6ee749249b63f8fb8fba18710a79565a7c59d40b5d57cb7b4a366eb30af7b4e9 \
-    --hash=sha256:6f05b065152fc4aca94235e1b4a7ef1e49f968e74c401ab16b3605dd86a73841 \
-    --hash=sha256:6faa9fcb7fabaa13e8e4b2a9accc3653d1f7277098cf0deed6c7f1c015fba17c \
-    --hash=sha256:70ad25e9d6795029c85026a642acdde1e3d103643273e08ecde52bc98932d92e \
-    --hash=sha256:70bd15ab5eb2eaef0a5a6cd98a80b913cb24a9c1797e3e649a54f71365f4f9f9 \
-    --hash=sha256:729275423e60fca4fa12f56905236c3b659615569670289098c44cc17168147b \
-    --hash=sha256:73c33a053dea2e80934de746cd5694151b297315784c7c77c937b5980bc562ec \
-    --hash=sha256:76d74a7a27af14862353bd362b90e65ca1cfbf1931ca80aa73d41795a1de9be5 \
-    --hash=sha256:797f3853cf69f09c0eb7f53ef844be65efdb9e0e71365c8e16e3d7b093e0b5cd \
-    --hash=sha256:7bdefdfed2116f9a22aab0b11a4cf874fa0461861e43d967f6a9358588d4a2e1 \
-    --hash=sha256:7ddca92b5f20386ce92f490761122139c3573ea44426a86577d28d694e3488f1 \
-    --hash=sha256:841a0272011b5460542bd2aa60edffa9b0901fb6b6e07ab116066833e94b4b0d \
-    --hash=sha256:867c425d1ae16151f400bdbcf4988f4ce681fbe732fd25e443f64b9b98f77a8f \
-    --hash=sha256:8714564bcd743e99231dd556bc002d908062d9985cf01add2997e8f98f10c590 \
-    --hash=sha256:898da7982e66ac6f07bb51b0f66bc50df83061d910094b488a94427c7035a273 \
-    --hash=sha256:8b2431399acfa6140cbf3eb4db751d858438be4b3c4be35049be4fc188119ed9 \
-    --hash=sha256:8ce743acf4c35e5b69e499326476ee0d6b0a44551fc2a6f6de85749646438389 \
-    --hash=sha256:95d967d13ef9d244398b3702497dca621fd8368587f03929d30b576f00065f5a \
-    --hash=sha256:95dcc3c72900a9aafb2648deee22aa088cb8ac96cc261923b69cf82a46be61f9 \
-    --hash=sha256:9628caa93f2dae602e241ba98379b3cad71e676c06e801bf78945ae4b5034667 \
-    --hash=sha256:9aa0dbc9973e4d6063365e1223866588ec21383e3920e611bd109e722d4e3cf1 \
-    --hash=sha256:9ac257e77ae1b982389c2573a95992ed10910827dac4803356667e83c7f34d4a \
-    --hash=sha256:a0e6bec53d7cc711cdebe44d7079b7c1dc9f114819e8db45313d652aa2cc8e8a \
-    --hash=sha256:a365b773ebcca4d841361a968021e9b681f61a12bf7383206619c74af808508b \
-    --hash=sha256:a41ff3a6f83cdc5313064a785046af9e3a401474030cda3fa40f5709cb3227fb \
-    --hash=sha256:a630105f0c5d02b586fbdb10738c52e8118bd5056b62df05499533c9d3c5391d \
-    --hash=sha256:aa3812c3643614b589c72b63d3975ce7fa6b96b514316a988689cf0a48f048b6 \
-    --hash=sha256:acb97985e1ca143d01d44c459d52742d63bc843182e8c56d92111621e5923e17 \
-    --hash=sha256:b68e317aaaf5d008f20c3ffc355bcc77c793819bdc7b5410ca186b473b0813ee \
-    --hash=sha256:b871550bc7496c8f2e13b9ac8715ba7b2195776cb52e0d8554291622b80c6122 \
-    --hash=sha256:b8e8d4f7f5c5ad37c36de4a03c6b5205a8bfcb0c29aa8f1368f0fd83422b99d5 \
-    --hash=sha256:be2d2f55f001b03374750100ef1073486cd3304a900e23bbf29ed9cda9f1f3c6 \
-    --hash=sha256:c26c528b861062865dfd9651bc80a194447692a05f7d9035c1a3b7cc8db61700 \
-    --hash=sha256:c2c1ebba97bcb7dce7bad6cdd31e4f046ab2f7c4e636dc2377a3088d56f45383 \
-    --hash=sha256:c3943b2ee9733e5e2daceba470c9defcaa4a3a0b444fe7f9f10067850df63966 \
-    --hash=sha256:c4f8f548f76b57b03c6f687ad90bf17fab532487f61f22d11953df8b9cc0a2d2 \
-    --hash=sha256:c789320349eb1546a3fac5a2ff3aaa78db32eee8002fbec9b2c53517493c07b9 \
-    --hash=sha256:c7d9ff282c20ca911dad4db9f26593bbd9553a46d8d53caa95b29019d7ad66e8 \
-    --hash=sha256:cc27b9346a90c33d2020cc104409a47e16d83e592f38dd047e59732d1f765910 \
-    --hash=sha256:cd9f14157a05616fa821b904c0e9db830fd0bebe9c224a961115058fc5cfe73c \
-    --hash=sha256:cf9ee9ca479c33c257c3538fa25d18e5216f59f9519fe613235b009edd2e0919 \
-    --hash=sha256:cfed7b33895ad0bc8a0ee28d7304aac27f3de5e9e206efac4265b55003e46ec0 \
-    --hash=sha256:d591ad293ffc8c73d3380f1c1e92dff2d9537ef645d0a5ca38911e31ecaa619f \
-    --hash=sha256:d7b8f6e87ba7b715006f284cdfb81dcfb8f6a2f6f5eadc455e0aeed860981eb2 \
-    --hash=sha256:d8fb5fa6b8af3384b5b972ddd51846f8787f87c98d49268c796fc941b5efbe09 \
-    --hash=sha256:db28a597e7fb4a1aa7b74a4741afd704f0bfd6b654f4c3b153c462bef38c1f00 \
-    --hash=sha256:df70e0dd7b7ecea888bd9653e8246da6388294d24d87f322f3e36ec9745ccb8d \
-    --hash=sha256:e004886df48746588a3f8876c9e996da019483a6a2e7941d08e3adffd8000172 \
-    --hash=sha256:e1a7e74aa115c2b7e5662bdfc94d120159afedbd7af5d83f79e384a323253c80 \
-    --hash=sha256:e385ea92d3fb68ff499aeefc286ff66892f8e91ef4545ddc0a2cf4d42eeb0c5c \
-    --hash=sha256:eaec4c1bd84b9936c57b86924046bd2e51d736055a10f7aeebef500074dc99d0 \
-    --hash=sha256:f39899ddf03398d43607c863b5502f0ef2224fb8d24535c4320cb64392744c39 \
-    --hash=sha256:f56efbd38b9a49dca5e10f4c7abdb054578ab12fa34130843ffc71f668c6c208 \
-    --hash=sha256:f682256faf0d9fe1bf73ebbd525c0e390c5f68135f52098c22ac82d2bdb574cd \
-    --hash=sha256:f814f955236aa5520afb48e98d87133c8f234738f0b57cd44c1a4e1aba4795bd \
-    --hash=sha256:fc7bc643df9b65325e38c797d3e19a8bf70e88318f0bfb5490dda4fb3d50dd5e
+regex==2026.12.8 \
+    --hash=sha256:0014af31be39ab7a3ebf531b958824a0e13d1a3c482ff091111eee3077a8215a \
+    --hash=sha256:011ecc4fea02c66ad105d3c1e806d37a2d04bc6f1567f4552423a84ad1f1f2c1 \
+    --hash=sha256:01dbaa3c489fd0b131f869b661ff47c210d5814f70876dd1b7b2ac8acac463f1 \
+    --hash=sha256:03b327232260a831aea67ee14ea7e9f52c1addd83ee5b6f2501f973090a2698a \
+    --hash=sha256:06a816a31c2c4bf866ea41a9f9e818970d7b813125ccc508e602f16f305b614e \
+    --hash=sha256:08848b25fb9d1c814b89afcb5d3ba7da4cbd83c5656dad2a0cb518b8748123a4 \
+    --hash=sha256:0aa7c2d5b7e38f914b46cce9efee55af93b4cb5b25fc142a9d6c4aaf3db7de60 \
+    --hash=sha256:0b3ce7882b73ef47bba70535f42fc9c6b8f7f9f34b51358eee2c88ef55a6a4e6 \
+    --hash=sha256:0b5cde43e02a5d32caffc6b4684bf9b6e8458119d9952f0915feac013fd3959d \
+    --hash=sha256:0daf5903df8b8d3a6d5e998f7a53efc9dcc00c7805fcf65e91a401aec42f2200 \
+    --hash=sha256:10170249846d185687d300f1090c2157ec4208b8d7dc8438ac2c8f8a4585ddec \
+    --hash=sha256:11a6a226081cb33dfb9cf27c6cc5f406795c2ad19b99ac2b0320bb6590868b54 \
+    --hash=sha256:13241bf34502af65045a3ed72cb02659a625d209d24523f5484ac18237cc7a9c \
+    --hash=sha256:13adfa0394be54613d868fe87b6f03fa8fe4203b3b4ccaf041b5b918a0601d44 \
+    --hash=sha256:1958c10ff5bf7fdab6f284f9bca0885b153785ff8deeb2418e72bca8a8596629 \
+    --hash=sha256:19b2d268baf655348ea2ddd98001cbd2218ca6f382c55d3455b6b2f40de16dcc \
+    --hash=sha256:1a1e5c44b85ef595e701b3743d8f60b2f0b6d3e564840cb2a9b93f34d04df337 \
+    --hash=sha256:1b8b0ad06daf30a503f4df9d2751a0004dcaa041e2fa88f0b097cb52d69dd983 \
+    --hash=sha256:1c7cfc5d0d7154812b8afd6030a2b53f489a7ccb96e085b61d34fb12075af07b \
+    --hash=sha256:1fc79abeae0058ebd3092939f2b1d1e6d28c810de76dc41c825df99953134e15 \
+    --hash=sha256:1fe00ea3db025f9e659ae54effd018fe88f24c4935794ed3a9444be7d7c45459 \
+    --hash=sha256:1ff0fc40989aaa9a0215796f0f613a0f024c639258d1d824643dacec918e08e0 \
+    --hash=sha256:23ca24e840c72b0d84c1adfd67bcbee2a0e18cb4ac1cdb0b3984953f66217fbd \
+    --hash=sha256:23f08a8502949b1d86de90d7160c15274d8afabea0e2c83f43922a3a0d4d4bbd \
+    --hash=sha256:2493949b513ca367d36056149d90b2bb1b3f74571a42b228c119adef45371609 \
+    --hash=sha256:2724986cb3ed6657bf13a26ff60714c87d8ed0faa43429fcec9900a98abb0fd3 \
+    --hash=sha256:2a5f495cc23a2a5ddf33bdfb5bfda135c52f3caf1f76e0e36dbcc803d0f2d4de \
+    --hash=sha256:2b3e98b1831659fd483b660c74e043c1a1a8ce007ae54d3da3a93c5ed914f7df \
+    --hash=sha256:2cabeff9d032b0a1d1f52c82963f1bc46ff8d3e07e9008b72f47f5ffb6db42e2 \
+    --hash=sha256:308277703b8658de714a23185616c31ee97dd58930d17441aedbe2a02537b1d4 \
+    --hash=sha256:31d1df439007ca5ee37db1709b4199f18c5f290ae261e48529e27d58efb3a195 \
+    --hash=sha256:33294bfa4b8f73f5fe57aa80f01c7858d77319dc128bc30af0d7c6b6ed3ec436 \
+    --hash=sha256:35688121cbf5d5d64703ebc4f7f76097b97ff23e563057ece54f3d4442b49e5b \
+    --hash=sha256:3604f7364b603bb6509a9eb0c79aa52b92d11519480f3ef54f47ce41125be0fe \
+    --hash=sha256:3882a5364f9c2b7b523f1bdb794d7935f4ecfc3d81168ecf47b4b337560ab312 \
+    --hash=sha256:38932f0d5cd1a41041ea00e6135ae3408f746bf641b481e4165207fd71ed7fc1 \
+    --hash=sha256:39911451191ec9f3353a955755aa0d4365791946324a841c044c8969f5f32766 \
+    --hash=sha256:3a0c7deae9ff047885d72e099c38f1431733c492869e524d13a89cdfbd0be149 \
+    --hash=sha256:3d8fc0f1082c837ed509bdb06540d28bee1d54b30cdf34cb200a6e01dabc3bb5 \
+    --hash=sha256:4051f1b7ed80b08e6b64da2a0a941c2cdfdcde079f25be797ae58c59dea13a0b \
+    --hash=sha256:4077043aec66d3144495c851b77447e9ea519883c5d745f7cfd2a75632458c6a \
+    --hash=sha256:40badb844312a7403317e17f57ad90d01707a1ab37a47c05abc1f90aee052754 \
+    --hash=sha256:4169aa46f985883fb78e9ab6cf9e7d8c2ca91b41972bf8677b6c40e77058ff05 \
+    --hash=sha256:4192e328bdd38bea232340218fd2d8751b5e3b98c1f76c1fb3caa64ad2527f47 \
+    --hash=sha256:421a47a2b81cbab9931a354ec180c82bcfd3c8eb17ffdb31e3135dac5ecbaa0f \
+    --hash=sha256:47c57b574b63227b43f9fcd56eed5653431fe89791b94bd6539fb180bea5cbe9 \
+    --hash=sha256:4b965c1e8ea0aee8598745b120fa65f1782397a0ab8fd3ea220e821e6d22663c \
+    --hash=sha256:4c7ccc95e5e7a3787c96d90497ee279168f926a1535f3a8576667cb2d632a0f3 \
+    --hash=sha256:4d9a13af25f510987c8a0c84617445552aa31660e3eda540016209769fd58344 \
+    --hash=sha256:53e7e4c3324f4f2adb98ababb026c66278ac37f0438b353a082f2a66b9415030 \
+    --hash=sha256:5eb2b5ec70e31b56ec609bf3cd99f5966b575e301ac8d57f254932d09402f070 \
+    --hash=sha256:62b0bb3206a4dfbb7eec08401fa8ea89980aa1a7fe06f1d4df9070ae167702f7 \
+    --hash=sha256:633ce55b676012350a243f18c88c5af975ae0630d0ef6f44e5fc8c657ad8c2e5 \
+    --hash=sha256:64c730fea9beca21ea66e873b57f5043dafdbb4a6066fffdbd2061a37f0ef1bc \
+    --hash=sha256:653951e9cfd7ecb923eb24c19aae4fbc739c747b21c35c0da23702dba5153cce \
+    --hash=sha256:65a8c55e94c1b14948937585a1bb419ff11bbfad37917f9dc52fef59cd31f58d \
+    --hash=sha256:67ac08a58af0c986cd8807fbf408344e2c174aaee75e54343948a71c03995345 \
+    --hash=sha256:684550642eac61013951913cdd4fccbae3d8430fcee7cf7ec3e5c37582cde08a \
+    --hash=sha256:6a17684174cf255515b67ace7f6e86814d5e5728ea831fa41a147b4479bb09c4 \
+    --hash=sha256:6adefe7913c8b935f21841da5fbdae09b17845a5fc6458d5a053be0b87a66406 \
+    --hash=sha256:70abf099759602c70568b8e5e05794818415842050d723d0a72b38b702fcc1f7 \
+    --hash=sha256:7178083074911fd8a6154f4d154467acbfdfe6feef88c6383fe5a9c2d11c9c6f \
+    --hash=sha256:75eef4738ecd3f0bd348f23c0b1f04edc4528067b7a7540c163c78b8d93592c7 \
+    --hash=sha256:75f6382724d4c7abe9fc63852b1498d9d08e53ae4978964c2c4f064b32c619bc \
+    --hash=sha256:7621b5dc2583ed3398bda6a227405c247604f25322fc47f1f36534f7d3eeee9e \
+    --hash=sha256:76374187b0db3f09af2d8e5eac808c857d5ba00c67412a6ea74787f4c70095d6 \
+    --hash=sha256:777b10ce4a36c2b2f75428c64011a28108db1c1b4ee44e5dfb8fcbb4b573c4d5 \
+    --hash=sha256:778f9f6594b3c4daef57328862aeb89b16f49c10e98a8a7f2bb7aa1bc03bb86d \
+    --hash=sha256:7795775598125acda875d5dcbce92f49cd24d65a460e04c538285e8f9440d634 \
+    --hash=sha256:7c6ea28c7b125728b4123c1b87c8340c55c757755c707b1568edccfff6a9f8a8 \
+    --hash=sha256:7d6e8facec2859fc6fea18843203888047795d8df3a6590be70d3931e3a17986 \
+    --hash=sha256:821d0332a53e257cf8a2588848db26c6c33f08bf89ab90b21845912e8f0cd259 \
+    --hash=sha256:823aac6df7263949e0dd26fb087acd8d27440b5cb7b67e66eefe0621eca452cc \
+    --hash=sha256:8673227fa56776120d1e45125323e444e856120cc98e7ad425054b9ea4f7afb4 \
+    --hash=sha256:86ee268cd410c9a5e0216b0df5e6ade546d8fc8cc87f1d3e909957c4a1e43ee0 \
+    --hash=sha256:8dda1fc68f6bbdd836c64122ee9617d979c0c7f1948468ad7522f58d9390974d \
+    --hash=sha256:8f63b3025c1d28a66177355b6a3e1a8fbd2f808d04f8833acfd993a8b679a4ba \
+    --hash=sha256:90222433ef25c64c5928e12058a40b5585184890a2f1924f76d6aedc7758ad7e \
+    --hash=sha256:918d2219141258f1dc0beea8be5adaf15a813bfe68cefeed67671d88642ef5b0 \
+    --hash=sha256:9480949e363eb0b137fe4506b3b8d42f00a593858cd168a37d3aee90eb41e64b \
+    --hash=sha256:98fce407cd7235b551474b4cede6ff7a759acf8cd67971c63f6512cf023b8114 \
+    --hash=sha256:9a94440d9d09821dfd2b3c7c1f003144d41cc56da5dea83c8ec25efc8e10a49a \
+    --hash=sha256:9b16a6caef718f6a7b5257fa2688faf33a16e95bc2496ac0c4d8b988681958c7 \
+    --hash=sha256:9b22bf2fbef08c53bd18e37c1263549940a58ffbe6faac29d5978377a9b2c922 \
+    --hash=sha256:a027f750507540c9109d70b4c618fc000597609318fa37d7b49792cf9c9ac11b \
+    --hash=sha256:a4be20f0062b190d5465d3c2f6f98b9cd4d6ac242975b24ea5186cb9ce379640 \
+    --hash=sha256:a5ee5116be543208a92499a325fdd0e44f0b328473640bf39669bc638041c597 \
+    --hash=sha256:a6652f829b4479ac5835f4edfba235958716385b8e6bc327632c4bcab72d939b \
+    --hash=sha256:aad544fec4ff9eca1a37edc8d0f5385447f254fbcb96e7a1076ee137a848604c \
+    --hash=sha256:ae44d746ed0146f9bd6dd44cb6e182ca1eeb9c520f0f6f5df6eac38081ac34e8 \
+    --hash=sha256:b2bb964d6bf5a3f762e918a804c5b2045cefd687423d45dd2c9b543c9eb0914f \
+    --hash=sha256:be794432e67caf5b164b5ab0318d26429f3f87ff394bab930f4a485acc8874ef \
+    --hash=sha256:bec1ec59857754e035d6e1e6f15363e53837c9efa96df44c120b920784cc44b2 \
+    --hash=sha256:c7e757560da9c928bc91250478f1d56451a79c9e4579fda98b7b75aa2eded3e0 \
+    --hash=sha256:c98d9d0b6ba37d0bdcd07ddf2f146fc957bc5715e1dc0ccc5cb2e25fc2b9026f \
+    --hash=sha256:cac1b926a3b876b37109fc4c1fcd2bfaae3fa911730181b5d8e92bdd67be9ecd \
+    --hash=sha256:cd3231a4119b2c92d9d1180a13b9f40f6dcfd3cbecc91e7ee2649b3c994b3445 \
+    --hash=sha256:d1a4617fdef21642c150afd7f3318956e7ad970dd8baa9e6697e23affec39b1a \
+    --hash=sha256:d34db7f617469905aa12a851147e481d1c87efd402c93a2fcf8fc6285bc910a4 \
+    --hash=sha256:d43dd7154909c15cc0e2d95e6724ced71c8ad3fb78ffd2304a3c0e14a30620c5 \
+    --hash=sha256:dceca4c761da8655f7666061bfa85d0b447f328ff80ded63b51a0b0ce3d0bab5 \
+    --hash=sha256:e1779470d49b029670200ace7cf765b635ff5748cefa7dfe362561b0652406cd \
+    --hash=sha256:e695c82cbfedaafbeb73d8e16a096d4fad45b75987cb5ced421c6414a837fd86 \
+    --hash=sha256:e6a969ace6f8594686d9f5d8d92a34bc53a3887327f221216a98f2ca13b6322c \
+    --hash=sha256:ea6be314fbf745ecaab8cb77ac12f146a3af3398e7368b6a8a117d9aa4b5a8d9 \
+    --hash=sha256:ec739ebad249f1f4396697ad5800da439668130268dfaad7a9d00e4d50eacd54 \
+    --hash=sha256:eedf7475ede81d4440ffbad26b6a69f12df2f0eeab5b64e3c68857511d99a777 \
+    --hash=sha256:ef3832f5090e951bcb8fe1ca1a015778b7f8b4ad7227ee44d69e32b09426b0c1 \
+    --hash=sha256:f06a087549ae6e2b11713b075e860989090aa5ead7f297ae32572d35d0957c38 \
+    --hash=sha256:f0dd93a643cd17a26b6d1265ca2aa826d8785bcc63972507f974d51c70ddba5e \
+    --hash=sha256:f5c37de7ed61279020fe97d7808c1e097c37e2362c0e523b657af250c798f671 \
+    --hash=sha256:f7aa228af601b8107a603b83e1b5a66d215fc995c40c7d74fed13e366948f367 \
+    --hash=sha256:f9b6eb64d348877adfd1a47a7399b6ccbbaa2db370f9a68da0cb5d6e83eb67eb \
+    --hash=sha256:fd2d8495b6fd0ec0929de8fb0b6045f7521a05c6e35308908fbb546201d64f19
 requests==2.34.2 \
     --hash=sha256:2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0 \
     --hash=sha256:f288924cae4e29463698d6d60bc6a4da69c89185ad1e0bcc4104f584e960b9ed
@@ -2851,79 +2851,79 @@ six==1.17.0 \
 snitun==0.47.0 \
     --hash=sha256:264975472011b7a211e44880c614d5534f6fe953c125e0cec365bae3a169c578 \
     --hash=sha256:57eb4710f13a03360c07527c8e2d442b8c90e8ff7b94c71228cde5da8dbb755a
-sqlalchemy==2.1.9 \
-    --hash=sha256:0970970fe6bc64e1718d85acf45a32728e5d33817de4c89a8bf6d5b3a3fa4f4d \
-    --hash=sha256:0b44f50bd32fac29e12fce362f37a8b7e8f1e4d0dea02dcc837f00b5238ef5fc \
-    --hash=sha256:0b6a25e87f313154e639632fdee02311c9b855ea957dc1a2c9e91ef1bd9b96cd \
-    --hash=sha256:0c133621f738fb04bb9ce4f019c9626d61dfd29c8c54af23259bc3e54802dfd3 \
-    --hash=sha256:1067003a2ae897c38600a54cb0ed9672780705c96d2002599844c782a87388f9 \
-    --hash=sha256:1329560cc12ce4f345aa0e925df1bf0bc4a521a34f20f97cf9ec732f12b62bef \
-    --hash=sha256:150ddf9a2a54cae9f3d44b32b8cbe5c2bcbf32b34a9f421c1a2a5c08242c4d1f \
-    --hash=sha256:15fb00f016b72e4e89bff3cd3b71f95012882aa5493c6c8c92a46d40714fa0dc \
-    --hash=sha256:165ce424cd48f761da91aaabdb858ba523399a708f70bcce6f90e0f8209df119 \
-    --hash=sha256:1c25b817d2a71a21467c6a14bcf8f875a680e7a5a040a82f732e19571db74e20 \
-    --hash=sha256:1fe87d8319f8169b937621e21637dc3a34f69c1ad2c060088839c228ddc08455 \
-    --hash=sha256:21ac08d200391224caf30d7af1ab613ec9ad3a1e0a26c31a299c7698d6a10160 \
-    --hash=sha256:26785148cdd107fcd247675eb04d156fc8e73a564e8000676b977ba6587e0894 \
-    --hash=sha256:270316120e888b117a396f09401bff0517a2c66fe367f07a82133b661d29fcca \
-    --hash=sha256:28c86f96f35b456c5e011797b727e7c42a4b862c8e14f9d2666638afb3a450b8 \
-    --hash=sha256:291a98eda626118253d325019f8b48f9ffbee91c7028fb76604da434bb1a7fae \
-    --hash=sha256:2a88a1084e7968ad4abc7feba09258ff3eeb3e8f67cc79d2a06103afaa39554b \
-    --hash=sha256:2aa3c04ce13d0066595bcfa4fb743ae20ed9e0b6ef4d95cfd116ffd79511c54b \
-    --hash=sha256:2fa4d3726e4e72706d93b137637fbdc43f868e938cbcb36c338d2c97ea0dc106 \
-    --hash=sha256:3196a027c0505f6069966169c436ec98b0f26263df394086ce30481de02ad166 \
-    --hash=sha256:31b560adf8163528d6400ddb41ad5437315dae024fdb164e2a9fc19f5291f74f \
-    --hash=sha256:33f72d808b15daca5c236911559220e2a7fa31327a549bc31888ccb9a6761c4c \
-    --hash=sha256:35c888a3a48addf18475966c06695cf93ae921e5cbf7444cac6fb7f96d86fb9f \
-    --hash=sha256:3a24b459e52b3ac138f6a05e99a4bd0589443a1ae18041a59c1cfdee12134a2b \
-    --hash=sha256:3c05f8823fa9e1d09f8c3751adb26c830b3416726210a0e9242b6638c2bdd3dd \
-    --hash=sha256:3c0b5ae779051e98a1d1b614fa8f73c973f7ce65ad6ea2411b916e304da02652 \
-    --hash=sha256:3df67abfb222f9865fe529b987458e4cc20f546dab8f0110db22ca7782538ce4 \
-    --hash=sha256:41d80583158f9322003269660181196f08d357dca5fd160bc75898e16e5cf930 \
-    --hash=sha256:43f06bc438916c29b1eb7b16b4041a4112fb6b88dd90489b48aff5126ecd2fcf \
-    --hash=sha256:449fed5c2caa3b278cc57499d09db001fb3f28dc7f18affc48142aee4dcc0cdf \
-    --hash=sha256:4790b72d53f7e38465d27733e33136cf63c5e68c6b3d2b231c771f4bbd0f4cef \
-    --hash=sha256:4f14a26742437f50c188f41611a07e5f205eb336c502033a16b92c2713c14876 \
-    --hash=sha256:525684729a2143c43ed5516f1e51cd434e73c5672a32112112cb9adb25fc6608 \
-    --hash=sha256:5aaa251aacbe1e44aa8db5945e9b723df26143910864fce7a3aeb930047bd439 \
-    --hash=sha256:5ce2535f442a5aa018c3be5a5dc7521d4a23f712e0caba17b621339901771042 \
-    --hash=sha256:5d49ca5a67876b07551ea7aed7d20ef1af424cfc53edefa488c130605d586ba9 \
-    --hash=sha256:65b8257c62c6151f8c5f03680fe6e470153a94c92196e9e5d00be3f1510edae3 \
-    --hash=sha256:65db26ed0e2b33b2ffdee9ddee217ce909b172f8a2b93d7c4eaa99f7460886b3 \
-    --hash=sha256:6aa5d70f1dcdeb73ef56ea8fd442f997baa4b0cd17f810c0df1d5a28ca96e257 \
-    --hash=sha256:7d87e6efad46a57f8fc38866dda15e5696565cf8aa4f7d2fbff5a19856923e4d \
-    --hash=sha256:7dcbcdb1e478b9483c0bfa37d45ddd458f2f8ecc01e42e8822912e6830bfbe73 \
-    --hash=sha256:7fa9e073eaabcd9286fd60ec587a9e0d7a2ff10136056df954c50639815785c6 \
-    --hash=sha256:832ef6152ce2a21ad40ed4581d90cd57defcfbc4028cede11d6509989484b173 \
-    --hash=sha256:88dff46df7c8661f507052e15b24ec66938ca532e64098e1e65a8c6221fd9a5d \
-    --hash=sha256:9322b7e32ed3151031f28e5cdbc562d0daa947cec84fc4ecbbdee7d27ca2d906 \
-    --hash=sha256:941a86634943cd820b0bf90ba9a0556d62993a2a7f3b446bca2c6afba27471ca \
-    --hash=sha256:a34db4877c03138d12488b36a5935485bfb9de618eeb75248ffcc3ee87a1509b \
-    --hash=sha256:a5e474bbfdf98c01e17e625954759f6237f0394af18bae7c0bc742151aca507a \
-    --hash=sha256:a6f231831edf7d51b22187078c161c853fbb07e89886c7de8f2e1c2ef83c80e9 \
-    --hash=sha256:aa51a902e2ce569ab97a9462bfd9237bd4d8c266ab75a259819d17e27e93bae3 \
-    --hash=sha256:aa5497a470a3e10b2e1fadf6813bd8edabfaff14a64b03244585927f3f9fcd03 \
-    --hash=sha256:ad7eab72de4b3b6d5b87beb532e28e0fa8272069cb71d68eb43a633c52da76f2 \
-    --hash=sha256:b142698c27f862694f0d37c17d7e90064f3bbc7606185ce30e58bf347c356fb8 \
-    --hash=sha256:c3f64ba66781c76c22e092188ac138a25b046ddf55bb5bd341722bb5e787f8cd \
-    --hash=sha256:c752098e3c5d8b452628dd87868d4232ac2e1eb893d413a3dcb951dfc44e43c7 \
-    --hash=sha256:c75ef03c2ad895480748a081a968314e5e6f1f6a48b3cc65c6d664fdfc5110e8 \
-    --hash=sha256:c7d8e10c1f9b82c21be141a21f3fb94469eec820d946c14544e0734de42e7614 \
-    --hash=sha256:ca4819ce57c6f520026ef603c954e13f34cc029c17a6bae9b4d01154535ccb2d \
-    --hash=sha256:cc6abcaa02c3efcd369ef33dc6e05a1c028338beda0af96f6ef776faa0fd06bb \
-    --hash=sha256:ccdfb9948e7636f10a8269cb38c24d89c18d86f0f453877e6982ae346c61860f \
-    --hash=sha256:d31cdf9e0b6d4c5cb2ed30131c85be50ec1a74143e4fdeb4f961ffdf64d5b483 \
-    --hash=sha256:d700a8b2edfb26282a470333d6bc4a454c4acda4d201a3bea7b72fa76c217d28 \
-    --hash=sha256:dd84494baba79f6689cb413b0e6b2251dcc33fa1e0ad1ccc896078009929e525 \
-    --hash=sha256:e285d6cf781fb70359113707d72c48bd6ed42fbd7d6bfc092d0c60c58a51ecf0 \
-    --hash=sha256:ec9224840e51d03d28ec1e55a01b01b114fa44c0e113deab6d46fb39492e8523 \
-    --hash=sha256:ed8ac76df0b6a03a9ac76dadc0d242eb47774d2f27458b35ac6a3597886177ac \
-    --hash=sha256:f0d2193cd3e9ce0d28671ad00474bb2a6d30afa37578f90670e64ffe67726c12 \
-    --hash=sha256:f54e630683df1548cadbd764ed0ba3bc0b7818ee90c1eca1c988dba4113fb33d \
-    --hash=sha256:f5e3be1ad5277ce9215e32b235271a97970b449f30277851c20a5a7cdea23ff7 \
-    --hash=sha256:fa03eb713c7a67a09d4c53f0ce3acaf6452b6fd3e9358014045082bbb120400f \
-    --hash=sha256:fcff5267a11d865efaff9ffc37ba3c8eab775bb4f4880a957c13dd7e63df5469 \
-    --hash=sha256:fead94f45b0f7fe21fad9725a4c935722acefb3d4da175562b02fc630044e4d3
+sqlalchemy==2.1.10 \
+    --hash=sha256:00be316a58033765b73b1a863275a973c14c21e0ea0800cca0c7e82f5ef4132c \
+    --hash=sha256:00e8ad332db1bee2f77141aade7a216355359e78707cbfec50b57de0235a35ea \
+    --hash=sha256:03096bcc6a05bb25b34ff6f8c33eb2a6289b613761845f5ee7b3e6e80eac901f \
+    --hash=sha256:03245c68dc9edf682e535c178445aa7bc116790210ed1708bf6e3a7c21ae54cc \
+    --hash=sha256:068d5b1dfd06a0714f42314d2d95a64b076c4e23e30aa096c4dab7e770faf486 \
+    --hash=sha256:0d02373b0353a167160d4b9fd380010ed7b2a2cfd406cbe867d2333caf9d0f3b \
+    --hash=sha256:116de0c8db2820a38259455175df4fa8121fbe155dedfbb0786b427936ff02f6 \
+    --hash=sha256:13011ec69ef10051745d25073c74e37192df6049e3d6129e14f94b6fea016528 \
+    --hash=sha256:1be67991475d13a06bb05aa3a4405416a691381d44e5fdfe8dd5f611ba40925d \
+    --hash=sha256:26beedca7a67ecaac3fd3337e407c1af653a384e46584e00474d37a7548170c9 \
+    --hash=sha256:271736bfbc7a269595d97e8013b9ec29e5f84696bb64b3ceee8e4a7dfe3da380 \
+    --hash=sha256:2d7fd5c6a2c2e80a0a75cc638e64d2370992d4ccecaba18d69be37969a1b1758 \
+    --hash=sha256:2faf5052c3b926878e292fca21d02b440f1df1d354235be3460bd0991f59600e \
+    --hash=sha256:2ff1e64b58ff3592f2e2ed11a43830c94996505236ba99b6acbfbb2a1515695f \
+    --hash=sha256:32587bc70e377dc4b7b3dbd988e51b84829c18e9cd79fcb4d207a9f6b43bc813 \
+    --hash=sha256:343c939c77423569648cbba489019069c64406020d2d57a1370bf6bb200fd5d3 \
+    --hash=sha256:36e0fa81c6913ea27d3d7785a9ee93e3d136563cb70b24b87286de3cd37cf12c \
+    --hash=sha256:3ccd336ed64e642ffdd19fdae812fb524ed6e6891de0c3bd0b3a5347d02fe9bc \
+    --hash=sha256:41c0815070caf5b162395ebfaaaf5d141887147a0391efa6799c09ea765d8a58 \
+    --hash=sha256:42bdb304d34cecf49305b5b85e3a91c6615d4647b128096b83a2ec754257c950 \
+    --hash=sha256:4441a04e0f0745fb13ae95da61e9f373b46f542c4fde2c01327a77c7ff0e9d11 \
+    --hash=sha256:489455dde612127f5a57dd20af630d3f906233829a2ad2984fdf2d3e49dcefa7 \
+    --hash=sha256:58b87678080bfcd2fce92e110bcef992daf2629fd22a5316ffadb411d34f3eca \
+    --hash=sha256:5b307b9c5d0c95d36008a0f33e5eedaffb84d1ddf845a0225e8fbf425673179e \
+    --hash=sha256:5b8c53e5a4f4eaa6244cd5ba892aad38378e496d6f1c34cbb1b50f871d7e4f09 \
+    --hash=sha256:5f0697c502dddf09535cdf45f38bd46dfc9390e97f702a23cd0723088b068565 \
+    --hash=sha256:633ec32b196c928c0c84c44d01d3e559a330f470205a7c821dee067b8e6bb6f5 \
+    --hash=sha256:63558b9c3b59c633d65dd27c482dd8c8028b63ca3b330cbc5152c72396a8a543 \
+    --hash=sha256:65ddc8227b707e7d7e7bfe929078b69cd62b176a9cf176b5fff216a89d46aeeb \
+    --hash=sha256:6c02abfdbeef774ff564147e3ba8c9a4c6b1ba573fc8a66c438139ffb13057f7 \
+    --hash=sha256:6db111e4c7493793a60293b8cb13040837f04a64d474b72d1f29d17712f4e5b9 \
+    --hash=sha256:77f112aca1e56b30748275b63ff460e50b0d661dd55edb7cbe8ed7467516e0e9 \
+    --hash=sha256:7d5209e23b05ae01d2235df96c77ae0ae231cd79ce91248367e85b6c9759fe89 \
+    --hash=sha256:7dd258f5a976715891a787cc081ba3f575d46c1b3505548f0cd0381f666f1764 \
+    --hash=sha256:7e74de0be489738037a2534dc8629a3c5fa51879b564ed25487c17fe2efc1f9e \
+    --hash=sha256:7f1acc2edab9ea9b43ee6c0ed007dc7c5ca814aff4941e2e9b578403e188a067 \
+    --hash=sha256:7f2d271f9dd2d35746bf80a2d860d07969d51f6e2d804aee4bbdb2d1f9c6ba1c \
+    --hash=sha256:855a04bef3074dbf08abe71cb0786c460cd8ab7ef00c9b336e51075cae4b1744 \
+    --hash=sha256:88be5a376d1856508b30c4788f936091fd75a9ed8da8c127174916b9a8f69ed5 \
+    --hash=sha256:896407b8bd07fa3d7f58d99741945c33569b7142f570e0d45dfd44ea38663867 \
+    --hash=sha256:89ade0673cdc18c7d13617c2e02ba81f3940dd22b038ac26d9fe7563a4a44844 \
+    --hash=sha256:8cccb691c93e9e5924e1ad7fc914c43652c55d0d1e62aa20a8c26cf94b42039c \
+    --hash=sha256:95a4e822d2f8dcc2fb3f4a84aa1515d05efd737be0078ce974d5c47e0c8ad675 \
+    --hash=sha256:97b14ad9637814642fd6ec0d3be2a789a60c282f4a0d56ef2b8aab280f1859ef \
+    --hash=sha256:982fda32fb4c8186aaabafa4d2d858dc813372a3528de23b47b3cdfaafdaf773 \
+    --hash=sha256:b3877f3753ddb634f9fa1c33cf3392386616ce0f0b854f2692404ba5bfab50cf \
+    --hash=sha256:bef8d4f723c008b694d873aef9d8d6ed35369105b7c20a3d9078ebddf833c19e \
+    --hash=sha256:c06197f6953717b0693600c020a5523cd448b56b12194d0d4798073f9a3d0f42 \
+    --hash=sha256:c189f791cca86ecbc745c8ef84148753ab9efe3614d8b8488d9b12dc554a99b0 \
+    --hash=sha256:c2f60275fdbfa3576dbbd34df484c92b6f7bbaa1c04c462dc10db91c37af7b09 \
+    --hash=sha256:c375ec4d6d12139c7d2b4cfc991f5e485e66427118ac24577a19fd61316ab76b \
+    --hash=sha256:c63bfa1005a9825194d23ce556f3adb2799cd6e4765dca85951cd8cd0d05f697 \
+    --hash=sha256:c9a8b091128989e40ef9d08aa7073b1615fde98b75af019fff99fc2fbabe9fdf \
+    --hash=sha256:cba00dbd1a78b8499fceb9d90ca09ab24a773d1ac889640860292f1d338dc8b9 \
+    --hash=sha256:cc659b004249d531b6691227357dd6f692d40ad09f44e962d3c910cb6379a010 \
+    --hash=sha256:cd1b7e64de994af1e6eab5a8aace691cc186389068cbf2d5345634b8b10a1d5c \
+    --hash=sha256:d482276c1f7243959ea5fd2f0c54be0cab11c39df9e1600258e93df12317d46f \
+    --hash=sha256:d4d6b4ce9174aa77965f37219e29ef04f0178e0533418d25cdf3dfb0fe450d00 \
+    --hash=sha256:d537ce73213c5fc37795bf672a9a3dddcc1e3b465c65e249f3992a39f0d10163 \
+    --hash=sha256:d92196cf4cb45893a4dcbe8a21510c5d05ccb69f3a3746510c52657a52c9f43e \
+    --hash=sha256:da096e6bac5e7bf9c4c6cf058515759c040873d3dceb5be80290077d00ce80f3 \
+    --hash=sha256:db4f4a76bb86e54e36866142e0f670e8edf4ee336b807a2f5b58a13ea27eee3c \
+    --hash=sha256:dcc5f6745198e59f47607448b50f01f6960bea272b941f007c15859a77f7a685 \
+    --hash=sha256:de5d512b81599d3f7be954b37445b67805844d23d7be93f5701685594540e4f3 \
+    --hash=sha256:e218ec8d1daa24492b4ab4c5365ac20bd8af7c4e9b2d43bc4a462e15ed413350 \
+    --hash=sha256:e27283ca568e70197dca4f44e25be3d74c6825f34b9fa5e87fe748ac507891f2 \
+    --hash=sha256:e2a8b2602a100a9c57ce82e9f346360f26348f4da1ec288f7c72b1b08c4e3ca0 \
+    --hash=sha256:e8d45e7c12e66b4c17e3d34b70ff4c9ef3531c23030d3217f01f21e0bdf673c3 \
+    --hash=sha256:ec7283919098b67d3cea1821b38d371aaf52f44effc72492a890419bebcdb3b8 \
+    --hash=sha256:eff05b72c21dbf54598249e30f92d1bd9918294eacdade473bdb0cb51a58c73e \
+    --hash=sha256:fea5643722303be9cd9a9bb18924fb451046522d3a83d9b1dea118411575b182 \
+    --hash=sha256:ffdb4b99a3fb20215cd6fb2dd7ebbd1f6e82c949d641ed5831c8098cd32e8e7c
 standard-aifc==3.13.0 \
     --hash=sha256:64e249c7cb4b3daf2fdba4e95721f811bde8bdfc43ad9f936589b7bb2fae2e43 \
     --hash=sha256:f7ae09cc57de1224a0dd8e3eb8f73830be7c3d0bc485de4c1f82b4a7f645ac66
@@ -3005,26 +3005,26 @@ urllib3==2.8.0 \
 usb-devices==0.5.1 \
     --hash=sha256:8ef45c401490391a3651b3ba748eb213a654ac165be10a0786ab963668c49cc3 \
     --hash=sha256:e77e7972b5ac6a883b3778b0273d9582c5b8ae847ac78fba3d080dd4a4cc69ad
-uv==0.13.12 \
-    --hash=sha256:09bd9067661d4b2967c694043d514527a96edcb3e639af7e28c00b1bc57983dc \
-    --hash=sha256:18ce80a310574733178d4886cf1f2c9f7a33f3db7a2114c7488a72b059701306 \
-    --hash=sha256:1ebad2400b2531a047c4fc290ed73e8bbf9ab8dd30d69f7192b991865efc0dc2 \
-    --hash=sha256:2339b389eb42ab303e0e9fd9990c94a410d9cdbafa0b5a564cdd9773c893a0b6 \
-    --hash=sha256:5bce122984d771498cec574f7631e70aa46709b8c1356af97436e47c2561fd44 \
-    --hash=sha256:5e0bbb0cdb487e5f24d4bdf3aef4ac47b272c8a8b5357984cddb42914a9a027e \
-    --hash=sha256:6122dd1196dc2fcd236c4d13a327eeae995ec62bf3b85428c8aef7c72ccf0808 \
-    --hash=sha256:749a1b181ccfc14fca46e452b7700c7e401f23423a4c6e58ac65a2f722d119f8 \
-    --hash=sha256:90312f3e4f7e2d8c7b2476ad8014029db15d533d5e093f6bc92ed4d8753c8c34 \
-    --hash=sha256:94a74a08f5cf1723dc6f4ea8f51a21e99b48dc42f8c920e05ab939f57ef12dba \
-    --hash=sha256:b2901f0d8648dcbb7133dce535373c0d5a260782f63af3942d5935d0f10cf4b7 \
-    --hash=sha256:b474962e22ab0a1ee00921698763df427e944c166e27b0699c7f87db4dc80f7a \
-    --hash=sha256:b936899bf70be332514f79d405d9c5ffaf9b3a76b9a300b6d377e3b5bc6ecb83 \
-    --hash=sha256:ba12ae5734b5a354ed85fd973889936f8879bba858f66e53c97194a6698ec9fd \
-    --hash=sha256:e39f6f52175e621249f25623e6827694e63bd008006a9d54e1059ea06e2ed45b \
-    --hash=sha256:e5f0790f65cd19bd5c3ec442887559f427f230ff079b40f6410c5bdbfe2942ce \
-    --hash=sha256:ea089187bcc07ea7556072c008be5d29c527dfa697386dc49afe82a5ea3632b4 \
-    --hash=sha256:eb96dacbdf28bb9850da383be8407c7444bd83775941885fd6f5477565c687bf \
-    --hash=sha256:fcf03c6860b993162402801f766741503429abd2a9278d5a24686864a07cd154
+uv==0.13.13 \
+    --hash=sha256:126fb0b32079248bd3973834a04600d1c36e9c4dc7b8f8234922f604bb602caa \
+    --hash=sha256:1940dbe7edbfe40bbd997353386d3f1c3027b4cb422db4314b70eeea2ce5b06b \
+    --hash=sha256:1ea07f3b99c765389a9373b132d221da89fe592571a10c561a7f0571c5a2292f \
+    --hash=sha256:27e52e46bbb9d6e50c7ddc04e8a836348d122fdd3a7b0a6b96c53ee75ea3d1d4 \
+    --hash=sha256:282acd989aab172885143c209d8ecf3b5cce1d38a8756f243567853039f26dde \
+    --hash=sha256:28571f3f3eba49401cf23bdcfd7ce5d35dd163ab091e0806b76dd4abf792cf9a \
+    --hash=sha256:2e06e6c9c8e6bce94553379ef952214591acc88a9ecd126e9ebfea96da5aa746 \
+    --hash=sha256:490f19f0d5ba33f72a1681d316c427c54ae30ce0ad3f45a41c456bc010c53fa4 \
+    --hash=sha256:54d185565596e2334fb500ce27e427a3cac267ea43c3a68be35690fbcf1ff641 \
+    --hash=sha256:625f07269f939662530f975d22d2f4c15eafbcdc6dc6ad048d919b8b0e0a7922 \
+    --hash=sha256:7b692e532e5246ff64ebe32dbe02fa5e06f80ef4a24dae7a96b8da6abecf837d \
+    --hash=sha256:aa6ea0be619c7513a4dfd2d8d85df9f66e00d7cc262d29e6523249b226f218e6 \
+    --hash=sha256:c2fb77e3002ee32e993f964a0f5edb2df289bf4e20ca0cc4f0b82e0668910c02 \
+    --hash=sha256:ce3efdfd8ad9db1fc1f4a091695b9c8ad39451d75e4e780dc41e9ef066a932f4 \
+    --hash=sha256:d6dea2396ce6549b333199aa46560ebb4aab1bc6dc8b557a810162fa5bfd2e67 \
+    --hash=sha256:e0d6787ffa47f808d33644de5649c7b93d701eca1a0a43a5bf487c1ba2f4a03a \
+    --hash=sha256:e6d16ba6143f566dcbc854393844962db22c713a8fe6281d396d3c11089a5165 \
+    --hash=sha256:ee224b944845c4ce7cb87e89e46fd6df93f18535809166150ebf605a03ed1a1c \
+    --hash=sha256:f277dce8e056d98dc9733acac201456456aaf048b439489ecaeb3d5d995adb36
 voluptuous==0.16.0 \
     --hash=sha256:006535e22fed944aec17bef6e8725472476194743c87bd233e912eb463f8ff05 \
     --hash=sha256:ee342095263e1b5afbd4d418cb5adc92810eebfd07696bb033a261210df33db4
@@ -3170,75 +3170,75 @@ yarl==1.25.1 \
     --hash=sha256:f53dcd26694f148f738edc052b5a69234833e739f10f4c3287bdfd8ec0f7b326 \
     --hash=sha256:f61964f235a43738bfac50da46fc4254943a7eea3051aeb0b6fc7c992c29fadc \
     --hash=sha256:fe01645169a2112aa1d4ebc3e4c5f029c5c8f97adfc32e5d37c993b39a994d75
-zeroconf==0.154.0 \
-    --hash=sha256:02d19c8f609014eb05ec6fa9bc0fad66c0797400d1d75e5c5f5be712e7ab06ac \
-    --hash=sha256:039509dddf6f54cab9d5029da6577218875ea66215f8cc54eb3bd4c70c9df5b4 \
-    --hash=sha256:160fc8c319bbd990b43582ed944871fbd4097921f5767ef184d4ad1db4c823f0 \
-    --hash=sha256:164a2f0616e9fcc6d2a864df0ad9294fb464440db8b056b5e643a05f6688e7ec \
-    --hash=sha256:17534074d8149fad7aa7ed56d6f040b09667b86e7b5e9534b99a618968b586fd \
-    --hash=sha256:18597d418b5c2b4c4ff8372a79d68899411bc0bc2902a17c53510a4ea95518b4 \
-    --hash=sha256:1ab7ba475e3a51562759249f67bb90cf76eb113d1bda4e2103e682a9b111d3b1 \
-    --hash=sha256:1b535408fca05c1dfb87fede077ab2cb897d8b9ee55a1970a94ed05b75c4f6ee \
-    --hash=sha256:1ec3a746da43321fa44c95a2da9e2d546656a33ee3f5753c39e50b4c9fd865c4 \
-    --hash=sha256:214543e5fb0c30da471eab36017237366d1d57073921debc766f871404e1309f \
-    --hash=sha256:21b25ca02d6e8d6c8b2cd7b8d972d17db6c70ac8b245375542f61b9391301c41 \
-    --hash=sha256:24f60229e4ac32de25d69a75dd39ba49e37cc1d6a5cd967c87ecbc36eae09456 \
-    --hash=sha256:2521af42467ce46a9fff5867d7541161f01d51f34b406623f4653953a046840c \
-    --hash=sha256:27b93dc11b553fd66df27a5696d829742fd51e8145d985672fec2b0ca0379cd3 \
-    --hash=sha256:2c8ee1fe1fdbe367002f7db78b2c0e0fc3ce679f3c506d7f2adf0064a9aef071 \
-    --hash=sha256:2f99f8aef37ce3d4ee6ca72a1b7d8355b84b44588cd4b302bbca8ef742368018 \
-    --hash=sha256:30b986b1de2757ffa418546904e69bdee8f01f727023af0a0c40cdf17c2aaee7 \
-    --hash=sha256:318b0b0d262bc77bb185a826006f75250e718873c82089daf4537c17514fe6a4 \
-    --hash=sha256:31c59731acd40826a2485b9e83ea074326ab114eef1255ea2d3e753569982e06 \
-    --hash=sha256:3774b7f94ddb352252710d569cb9132cf3a7f7fceee3a0a688c19ce02dea2653 \
-    --hash=sha256:3947774aec2b7e186251b397c7d6836e3d682662883a330c31d8798513828283 \
-    --hash=sha256:39a2c4d41917563a84a48d58721876a4fdba4890ff52e07a89d97ef71334a7a9 \
-    --hash=sha256:486630ac12ae2f727791376d375ae1277c7e4a0be52ac95b5cff328e43697711 \
-    --hash=sha256:518da1786854a18667b1d6af542b45fa3daf045d95ff04ce3ccd8b49fda2868a \
-    --hash=sha256:5481f14cb4e8f035d3554ccfb9d3930da21ff60f5350955191f1e4782fb2cc2e \
-    --hash=sha256:55b7cfaea8c1f9ddb3906cad56d90733b625885746a927abc5ccbb0d95cf9875 \
-    --hash=sha256:57d7f0b64391589651c1c26534d72dc08a1c3e511c2de9ca44fb0fee59c83823 \
-    --hash=sha256:5a2a5c727b4e5c81df2979f85df4248dffd967baa6756ee0438d956092fb856f \
-    --hash=sha256:5b4affc09a4427455057c1de0579ffde8e180bc542dffe7e321ba5eb70f002f1 \
-    --hash=sha256:5bdd166fab8e5c0c71ea193703a7a068633f8b01cf346749f39573038ac7bcf9 \
-    --hash=sha256:5c1a89be8faeea97348f3021acafb27d77989856744719eb9b14dd67c91600ce \
-    --hash=sha256:5c42932c5a548ecc0704fa22383263c8583d7dd7e9e00d18b0b342f059259f6c \
-    --hash=sha256:62d8500c99d0cecbd4508cdf62be281c712624459adf431242dd4ccf27a89f84 \
-    --hash=sha256:65152812c949b9e0e1c69ffec0ae7d8e605dfba94a57f047dc53b2e1cf46d7e9 \
-    --hash=sha256:67d18e9a1644aebebaa297fd31b1d23128aebc9e3b5d6813cdb215bd23a6601a \
-    --hash=sha256:6b165f7b3854591177e4287635cd520b78dd0fb17f5b6c951d470550163804ae \
-    --hash=sha256:6d381533c64def2117928dd275343d74292ca0d4af0df7a5d38e62c1ed30e20e \
-    --hash=sha256:6f47ac2c9b0f36deee15cf0d1fbdf2d82d5685b7bf7f31a31c9a6061e8d8534b \
-    --hash=sha256:755bd8317f36095fb2cf42ec3ba74fe7ee2e33b90d630fc3910b5af73b3bf918 \
-    --hash=sha256:7c0649ad9fb596e298f217c82c788902edbbdf619af297a87b83095e9b2725b0 \
-    --hash=sha256:7e29657c081ed7ff08cda05dfbeb66a6c9a198729a5f1c67eb6df8f4253d3550 \
-    --hash=sha256:7e7c91da1f63e66a05854fad01555dfbb8dc9c4e84a1844c4d1c17614d07b638 \
-    --hash=sha256:830315497af9bbd75924c2218cd3b64f0bde0e808ee316aabb5d9288836c0c43 \
-    --hash=sha256:921412f59bc1cf91b5fa2b126b9d3b5b5f69d8f7ac07e7cd989b8c120e29c488 \
-    --hash=sha256:92d31ce91ad07198a5802d9856f7ede03dcc36a9f47146f4ea0cd2af7365db7a \
-    --hash=sha256:958d57825f8d7253c9ed2c9be13eaf374c896b6f67588d578808556c746095e5 \
-    --hash=sha256:960d0fbb3ab5e8142b38a1a23a55b940aaa913ed6b28f0f472aa0e8fcb555964 \
-    --hash=sha256:9d7014a08c7e1d54fa04810b0450288734a46e1dfb11816156bc6df28b4b0faf \
-    --hash=sha256:9effc125f35da8dcb2510cf7a0a4bcbc3ed833963d926efd9a879f8324cabaed \
-    --hash=sha256:a200c6565eb6a604fcd2329c0f83c1bb198aaca1fccba2a210282848e8d91e6c \
-    --hash=sha256:a4971277a519a363b8b088836e23965ddb03743b8e745851a642071c0618b6ed \
-    --hash=sha256:a4be890d31f349a22e3b6dee1d874bf44446239f69812f21b7347a0d7a8b0ce0 \
-    --hash=sha256:a507098318c117c7efd7c7ca53c0b53e54d2c5c7289495275628bafb49987b22 \
-    --hash=sha256:b7709f32247176699657dfa9dcf068c3763caa7675c5aa11c1b35cbd5d1b7e01 \
-    --hash=sha256:b7d35af27a84ea1c395739bcbacba1f4dfb20071c2439b7800d9cdd8d195c5ea \
-    --hash=sha256:b903ad80e51fe86b719ff9a392b3dca6fcb68bb965732bd65064eaa734008fe2 \
-    --hash=sha256:bb72d5bde7f7a2ce8d75de2e62ab0115d6c5a4da9414f2118a74893b24803f8e \
-    --hash=sha256:c1fd35219bb548a9b145d248d65b7eec5d1e05d2569c3134cde25069ea52e800 \
-    --hash=sha256:c450e4abc68a6b92e38d4030a317a1107490978a20d526150bb1b20e71c1f24d \
-    --hash=sha256:c82774e54cbf5898f73445bf59f3e61c6450f18bf9c1a7a4739b889738bf5b13 \
-    --hash=sha256:c88068715745a723ceef1af72e7a6a5e376908b8ff052fcc13c129566bb1aca4 \
-    --hash=sha256:c9f5c5d37a777003e066f3fdca49fd1d067edc9e538a49db72928e2f2adb1311 \
-    --hash=sha256:cb9f97b3c4c1447aaf903ecf3916ed7f08c2c4380bce69a73543b7a975c08216 \
-    --hash=sha256:d0f04330b76746047cd44a9b701e5d07aae6a3541a009017325f7092763f26c7 \
-    --hash=sha256:d8efb0ce0fc37727a69300d7544931f9ce6fd1ae384440ceaed7057b70d5d71c \
-    --hash=sha256:db75fe7abca753f462eb468a2b977d552f4d38914295da59c86368d7eb016dfa \
-    --hash=sha256:e635d9dddfb029f03aae06a8bb2b6d12bcb1d8aa9895d8974a2cf451f6f1a4b7 \
-    --hash=sha256:e80c8b82c8c41091eaea0076e296159742d64a0596c3588d6f7d8b8ea5747eb1 \
-    --hash=sha256:f77d8668a700e11d9ce324787915245d678db9fec093a1f09ebf19f814e8f6ac \
-    --hash=sha256:fa91cdb2ce6b08aee526e6419de620202ce23fdc7971eaeb2f73c68e47b3a524 \
-    --hash=sha256:febf9b0865940f4ae6b53d19648117c4f272f52bac0a3c91e4d65937908c8845
+zeroconf==0.154.1 \
+    --hash=sha256:01c4f261f22897e9d26eea3da87b374b146f61c3b2d4131d0f1637654ce87eb5 \
+    --hash=sha256:0aea35d6733efac53e3b016b74ec9c82397a019c7eac3ff2dbe0494e3df5f2bc \
+    --hash=sha256:0d77f7147c09146919cbafde763d3ec89a67b2ba3725e03474fc7839690e1feb \
+    --hash=sha256:0dfe4a57dff6b325295ee50212f6eb5b40d9c48d2381673bfcedf90bb099ff5b \
+    --hash=sha256:175d299ac4d7170e94fd392f443eea93569ebd482a749c3838b116588b35f6b4 \
+    --hash=sha256:19a2b0aecd96314b77f265bae9261bf46dc33affdfb8bda2f97041168676b784 \
+    --hash=sha256:1c2d1749bcba80e78f0d02524243cb7ffb2523f1af477c8e81a3159a88867203 \
+    --hash=sha256:1e3a330c3be1df5331081e5e39712cf5691e831a5e017ec3667146bbc2b70734 \
+    --hash=sha256:1fe07a1eadac56cf46d31c68fbe0803048618905903bf01243517538e6c30928 \
+    --hash=sha256:25b31a5b62f59982db394a9b0596a9eddc605d63fb60db9b66c529cf8440d8af \
+    --hash=sha256:2fca3578ef75cbb4d623b35679849b7dfbb2ed956910153039354d297e1910b9 \
+    --hash=sha256:35e8f3375ece386d98cad458c879d80481243871b2705a594867a3f37951d49e \
+    --hash=sha256:39400dd1a65e96dd70dce8eba57cbf91268fa3d542d3324361a1511859321e70 \
+    --hash=sha256:3a3d0d050360348d218507376cbe1299761de76fb646e516913129e822cf70d4 \
+    --hash=sha256:3c23ba4f180529345df4895c0c5ce0c7ace7cf6b99cc2b3d85fcea12e48f0bfc \
+    --hash=sha256:400d837c64c1f8a47d424464b4a1d4be7497377745468706c936ef944a3bd77b \
+    --hash=sha256:43e50e928db669df37b2da8971ec0705a82a43aea74f1233058a4ec9ad9690ef \
+    --hash=sha256:485a683d067e6fa97a60dccb07dbf7eead76ae04f4ad8a350420ee12b37b275f \
+    --hash=sha256:4879444e5d55903155946de237eda39c47778adba5362a6c9b8e7c0f097b8507 \
+    --hash=sha256:4f40800df97cfa64bc6810561e3513de35779e3eb86d58ba20f8950380825c4e \
+    --hash=sha256:570a2adcd83026135588c9bd327aed8a8345aad531f2d34e5c2c9d586d819a7d \
+    --hash=sha256:5a5408e0726cf2a2e1dc6b2eb6fbaa2896217e56dfe98b8ff9a0f2477f5378e8 \
+    --hash=sha256:5d7d7849d1f1884e6802c0e6a6d9279fbdea864c511fd9bf960b7d759e2dce0d \
+    --hash=sha256:5e4488904cf6de431733abcb3978ac2884391106dcdfc6b93ff58493be28cade \
+    --hash=sha256:60f1329b5f1d0257a311271d16e4642d3f522737d291acfe330302bbaa865ca8 \
+    --hash=sha256:614153ac6a4e8386248fefbd42d1b3a1e0eeba550df6c113ee0d33b601bc335d \
+    --hash=sha256:62101075f43e3d19dcb8041af781a724f43e9e0e7e6d6fa2dd020e7844ed91e9 \
+    --hash=sha256:658d922f117d5574d5e62613df1f7b34e1c607d5a734e16c0e3fa106e1faa40b \
+    --hash=sha256:6f5a51abae77f5ebcc9f2ad63001cb51f18f5ba86822ee6905ce17318d8969a2 \
+    --hash=sha256:70d9bba8d5159ab6e063240aa444ab4240964daeb62851c71ee8c521023e775a \
+    --hash=sha256:7d5fe634d2c4c422930ea7868045087aa631b6964d819c3648627d74c4a58891 \
+    --hash=sha256:80a24da03564841c604fd7bd02722595f9e3c20a8a5651720771529e32d012cb \
+    --hash=sha256:817ecc30c41889336c12b28838cf583ff044c0a6d863a762a4a50483003d4276 \
+    --hash=sha256:82cacfecc40fe62c882963d20632bdc7ff0cdca838f4b4acf381e61b89964f8f \
+    --hash=sha256:836a0289570085e635c286cff0aff78867b50dea5834b7ec020fa1b4be18aeaf \
+    --hash=sha256:8a7b3ee22745a51de5865191afaa60fee5f39b91227983d5484a94ced09c2fd7 \
+    --hash=sha256:8a8cf1e731088bf2b7f4d500e5529507c7e2a75fcbcb92f9d22152571ed84cf8 \
+    --hash=sha256:8de786d804cd16220f660b114d4a47f6f64a2bf62cbce2c371ac61517244a8cd \
+    --hash=sha256:8df4c9432c86b96aebef835812f6e8553f70c100f891692c3de040b2f3d02136 \
+    --hash=sha256:92769b15fd9a3f1fea1843934665fc3095c8b906b40b70557beabd434b1bfea0 \
+    --hash=sha256:96c56446ad27a2fbeecb7eea8749365db8a1b04b1a289293c095689366ecf663 \
+    --hash=sha256:9792f3238fc7e97e1520f973d3b1d15b6a871ef7dd8c1d259209d41111f6298d \
+    --hash=sha256:995e235b04200636b85105b689da62d28cfed5092c7fecbe8cffc464a2bd501c \
+    --hash=sha256:a64afa0a2d013a1a356c823344af3c4d713b9a1f8d27a93d1b7d4c7c5460cc39 \
+    --hash=sha256:a9465d0db9bf726dd9fbc14af3c07512ec334749501bb264ad8a8471a7a029a4 \
+    --hash=sha256:a9f59671e73617681fefa79496156cef2af865ea16cc2fa30a2cdc7708d832ba \
+    --hash=sha256:ab09602a952331e20fc968c824c16a634dc03d517c15fe3796a9fd9fd7657186 \
+    --hash=sha256:ad39bf29b0618482092bba3cf70372d556f50f1a89dce5ce967182d908055667 \
+    --hash=sha256:b1bb0361fdebeae8e8c709b935ee01e1ebe6653dd4c996754f4686f85dc73498 \
+    --hash=sha256:b45d90345ae8ecba8becb8698cd44586633243dd0400993584ff60ee897a1de4 \
+    --hash=sha256:b5ae1d10a446a9d4418f3fb327553c0de0e6d52b2ba5fcd6b0d51babb179bedc \
+    --hash=sha256:b80cd8e3f6eb311b817c97b432e9082599e6858ea4a31a539186c7113a0da88f \
+    --hash=sha256:ba24a4ea126d683c03fc55289cbd262f5af82ba0643940235ec7950b45b738ae \
+    --hash=sha256:bc43bc7269c402c78d7b6c49c586f34a06863063464d46da31940d8d584ac19e \
+    --hash=sha256:bf0fdcccb79862113ecb1deeb22c08ec7e295c12bcbc3260d973fb49410504c6 \
+    --hash=sha256:c294a388015f8a36af2b01577aadb25d9be3a817cf48a45f6f32cee742a290a4 \
+    --hash=sha256:c677bcea18d8dd71f3a380c773326bd103657e8e3e52eddbe730ff872e9f0f01 \
+    --hash=sha256:ca625315a850b695573bc27505eba47257bdd4e743a909f8914b818b444ea555 \
+    --hash=sha256:caa5468c0ba1b3841efe70ef62a0ef37a8dff9400b7a74d210d021afd031e881 \
+    --hash=sha256:cac827f22b5b5b510571ad978719d52067f2b6850faf67e4245092c320326850 \
+    --hash=sha256:d1ccc1520f0e2cd5c253c9bb97413ff8ab3fa66ec2f834b3bd13d8e4a74d462d \
+    --hash=sha256:d3af6b50fb4e9878b4f88f367ba06013904734262763ce4b6183b8defa067a8d \
+    --hash=sha256:dad74bbd87dc51047095728e4ffbcc3b018c5f1fbb54808358607b76d66d530a \
+    --hash=sha256:dbd85f42067551c5b178909332de04a33851ee06575d0842eb4c487f847ac92a \
+    --hash=sha256:dc9704143345872c98383d6980e0aeb810a6777ef07f142d5ab0ecc356d7216d \
+    --hash=sha256:de86e35832990b68580b19711a749c34ce360c36176f7bdbded104d3c0adf458 \
+    --hash=sha256:e16aadb22b8ab5c3a3dae7b09c83b4e1ebb4ce28d66ed00b539314627528aa01 \
+    --hash=sha256:e929b8f713bd64029f5a52c5dd54d4e56a41ffac10e6180f38ed6c595c763958 \
+    --hash=sha256:eb268ec30253682eb329d1edd87eb6dd58880933ac7fd0699faed3cb1dfc5490 \
+    --hash=sha256:ef9cbd09f779a3769e5b02efae7ab791534df4daeec4d677b624a7294eafb8bb \
+    --hash=sha256:fe15eaf7c42d2145ae31de98882c0a98be25abd7b1f712214f1c65ec5cf5c55e
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 12d45333fa..f96a8cbd44 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16805,
+ "class_excess_loc": 16760,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21539,
+ "module_excess_loc": 21612,
  "name_kept_members": 38,
- "recorded_at": "5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3",
+ "recorded_at": "98f4f5e89244f9074ac4aa62b76c5b22df4e766f",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }
diff --git a/tools/audit/seat/instruments/merge_train.py.md b/tools/audit/seat/instruments/merge_train.py.md
index 053d5cd69a..b9028d90b4 100644
--- a/tools/audit/seat/instruments/merge_train.py.md
+++ b/tools/audit/seat/instruments/merge_train.py.md
@@ -113,6 +113,27 @@
   critical-path entries, then arrival order; an entry maps to its group by
   branch, else by its pull request (`roster_lib.group_for_pr`), so a fork head
   ranks as its group does.
+  Inside each of those tiers, never across them, the blast rank orders the
+  drain (R11-TRAIN-THROUGHPUT-P2, owner order tvofi 2026-12-12): `blast_world`
+  reads every open pull request (`gh pr list`, `ls-remote`, a fetch by sha),
+  and an entry lands earlier the fewer open PRs its merge newly makes conflict
+  (`blast_sets` HARD: clean on main, conflicting on main+entry under `git
+  merge-tree` with this clone's claimnotes/ledgermerge drivers, `BlastOracle`),
+  counting first those holding a merge verdict at or carrying to their live
+  head (`churn_guard.parse_verdict`, `review_carry.classify`), then all, then
+  file-sharing SOFT ones, then roster dependents unblocked (`blast_key`); ties
+  keep arrival order, and a record pull request (`record_pr`) or one already
+  conflicting with main is never ranked. A spool drain is then walked onto
+  main+A1+A2... (`Train.drain_batches`, `blast_batch`): an entry conflicting
+  with the accumulated tip is logged `BLAST LEFT #<pr>` with the paths and
+  becomes the next batch; one conflicting with main itself is not walked and
+  keeps its tier place in the first batch. Any failed read is `BLAST unread`: arrival order and
+  one batch, as before. `blast-replay --since ISO --until ISO --watch N,...`
+  (read-only) replays a window's main moves under the realized order and the
+  blast order and prints each watched PR's re-merges (a move adding a path
+  GitHub's merge of its head leaves conflicted, `conflicts`) and lost merge
+  verdicts (a content conflict, `dirty_repair`, while a merge verdict is
+  committed); its rules are `blast_replay`'s docstring.
   A head that is a fork's (`Train.fork_head`: `tools/pr/outside.py`'s
   `pull_facts` and `cross_repository`, executed only once the checkout's copy
   is byte-equal to origin/main's blob) is put to outside.py's whole `check` at
diff --git a/tools/audit/seat/loop_ledger.py b/tools/audit/seat/loop_ledger.py
index ff05c2ffd2..41079b5631 100644
--- a/tools/audit/seat/loop_ledger.py
+++ b/tools/audit/seat/loop_ledger.py
@@ -102,7 +102,8 @@ from pathlib import Path
 
 sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script's directory
 import roster_lib  # noqa: E402
-import round_metrics  # noqa: E402  the producer of --runs's directory: its reader, clock and merge subject
+import round_metrics  # noqa: E402  the producer of --runs's directory: its reader and clock
+import topic_grammar  # noqa: E402  the merge-subject grammar's one owner, shared with round_metrics and merge_train
 from scorecard import escape_sets  # noqa: E402  line E's two sets are the escapes
 
 ESCAPE_FIELDS = ("found_by", "owned_by", "caused_by")
@@ -337,7 +338,7 @@ def gate_reds(d: Path, subject) -> "tuple[list[dict], int] | None":
         if op is EDGE:
             return UNREAD, "main red at the first main run read, no green main run read before it"
         if op is not None:
-            m = round_metrics.SUBJECT.match(subject(op.get("head_sha")) or "")
+            m = topic_grammar.MERGE_SUBJECT.match(subject(op.get("head_sha")) or "")
             return (f"#{m.group(1)}", f"main red since run {op['id']}") if m else (
                 UNREAD, f"main red since run {op['id']}, whose subject names no pull request")
         later = [x for x in runs if _when(x) > _when(r) and green.get(x["id"])]
@@ -583,6 +584,15 @@ def _self_test_reds(check, tmp: Path, repo: Path) -> None:
     check("reds: a merge subject naming no pull request reads unread: the row stays and the count is whole",
           got[0].startswith("gate_reds 4 (main 2, heads 2) caused {}; cause unread 3; uncleared 1")
           and " cause unread (main red since run 11, whose subject names no pull request)" in row(got, 12))
+    own, topic_grammar.MERGE_SUBJECT = topic_grammar.MERGE_SUBJECT, re.compile(r"^Merged #(\d+) into (\S+)")
+    try:  # the cause reads topic_grammar's grammar at call time: a variant owner pattern names no pull request
+        moved = lines(spell, listed, subj)
+    finally:
+        topic_grammar.MERGE_SUBJECT = own
+    check("reds: the merge-subject grammar is topic_grammar's, shared with round_metrics and merge_train: a variant "
+          "owner pattern reads unread, the owner's own reads #41 (null control)",
+          " cause unread (main red since run 11, whose subject names no pull request)" in row(moved, 12)
+          and " cause #41 (main red since run 11)" in row(lines(spell, listed, subj), 12))
     got = lines(spell, listed, {**subj, M: "Merge pull request #0 from o/fix/x"})
     check("reds: a derived word the cause test refuses reads unread, never the word",
           " cause unread (derived #0 is no caused_by cause)" in row(got, 11) and "{#" not in got[0])
@@ -780,6 +790,9 @@ MUTANTS = {
     "found_by on main alone": (' if x["main"] else "")', ")", "reds: found_by ci-main on a main row"),
     "subject of a missing commit": ("if r is not None and r.returncode == 0 else None", "if r is not None else None",
                                     "reds: git_subject reads"),
+    "own subject copy": ("topic_grammar.MERGE_SUBJECT.match(subject(",
+                         're.compile(r"^Merge pull request #(\\d+) from [^/\\s]+/(\\S+)").match(subject(',
+                         "reds: the merge-subject grammar is topic_grammar's"),
 }
 _MUTANT_RUN = ("import runpy, sys; p, *dirs = sys.argv[1:]; sys.path[:0] = dirs; "
                "sys.argv = [p, '--self-test', '--no-mutants']; runpy.run_path(p, run_name='__main__')")
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index 13ef089ccb..796f7e30ef 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -1580,6 +1580,216 @@ QUEUE_SEEN = "queue.seen.json"        # every PR the live train held: {pr: {verd
 ADD_SETTLE_SECONDS = 10              # how long `add` waits on a train.sh starting, or one closing
 
 
+# THE BLAST RANK (R11-TRAIN-THROUGHPUT-P2, carries 8ffdacdb and 8f089ac0; owner
+# order tvofi 2026-12-12). The ruleset is not strict, so a merge stales another
+# open pull request only when git's merge of the new main with its head
+# conflicts, with this clone's claimnotes/ledgermerge drivers applied: that PR
+# must absorb main, which drops its CI proof and, for a content conflict
+# (`dirty_repair`), its merge verdict. Inside a tier the train lands first the
+# entry whose merge does that to the fewest others, and walks the order into
+# one batch whose accumulated tip every entry merges onto clean.
+
+class BlastOracle:
+    """`onto(tip, head)` -> (the merge commit, or None on a conflict; the
+    conflicted paths): `git merge-tree --write-tree` with this clone's merge
+    drivers, the tree committed so the next merge can build on it. Memoised:
+    a pair is asked once per oracle. Raises RuntimeError when git cannot
+    answer, never reads a failure as clean."""
+
+    def __init__(self, run):
+        self.run, self.memo = run, {}
+
+    def onto(self, tip: str, head: str) -> "tuple[str | None, list[str]]":
+        if (tip, head) not in self.memo:
+            code, o = self.run(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", tip, head])
+            lines = [x.strip() for x in o.splitlines() if x.strip()]
+            if code not in (0, 1) or not lines or not is_sha(lines[0]):
+                raise RuntimeError(f"merge-tree {tip[:8]} {head[:8]}: rc {code} {o.strip()[-160:]}")
+            if code:
+                self.memo[(tip, head)] = (None, sorted(set(lines[1:])))
+            else:
+                c, m = self.run(["git", "-c", "user.name=blast", "-c", "user.email=blast@invalid",
+                                 "commit-tree", lines[0], "-p", tip, "-p", head, "-m", "blast tip"])
+                if c or not is_sha(m.strip()):
+                    raise RuntimeError(f"commit-tree {lines[0][:8]}: rc {c} {m.strip()[-160:]}")
+                self.memo[(tip, head)] = (m.strip(), [])
+        return self.memo[(tip, head)]
+
+
+def blast_sets(onto, main: str, prs: dict, cands) -> dict:
+    """{a: {"hard": [b...], "soft": [b...]}} for each candidate a. HARD: the
+    open pull requests b that merge clean onto main but conflict once a is
+    on it (`onto`, drivers applied). SOFT: the others sharing a changed file
+    with a. Two heads sharing no changed file cannot conflict, so only a
+    shared file is merged. <prs> maps a number to {"head", "files"}."""
+    clean = {n: onto(main, p["head"])[0] is not None for n, p in prs.items()}
+    out = {}
+    for a in cands:
+        tip = onto(main, prs[a]["head"])[0]
+        hard, soft = [], []
+        for b in sorted(prs):
+            if b == a or not set(prs[a]["files"]) & set(prs[b]["files"]):
+                continue
+            if tip and clean[b] and onto(tip, prs[b]["head"])[0] is None:  # mut:blast-hard
+                hard.append(b)
+            else:
+                soft.append(b)
+        out[a] = {"hard": hard, "soft": soft}
+    return out
+
+
+def blast_key(n: int, prs: dict, inter: dict) -> tuple:
+    """The rank inside a tier (the caller's outer key, never crossed): hard
+    blast over the ready and near-ready pull requests, then over every open
+    one, then soft, then roster dependents unblocked (more first). Ties keep
+    the caller's order (arrival in the train, number in `order`)."""
+    hard = inter[n]["hard"]
+    return (sum(1 for b in hard if prs[b].get("state") in ("ready", "near")),  # mut:blast-key
+            len(hard), len(inter[n]["soft"]), -int(prs[n].get("dependents") or 0))
+
+
+def blast_batch(onto, main: str, heads: dict, ranked) -> "tuple[list, str, dict]":
+    """(batch, its tip, {left out: the conflicted paths}): <ranked> walked
+    onto main+A1+A2...; an entry conflicting with the accumulated tip is
+    left out, so main moves once for a batch no member of which breaks
+    another."""
+    tip, batch, left = main, [], {}
+    for n in ranked:
+        new, files = onto(tip, heads[n])
+        if new is None:  # mut:blast-tip
+            left[n] = files
+            continue
+        tip = new
+        batch.append(n)
+    return batch, tip, left
+
+
+def blast_replay(run, since: str, until: str, watch: "list[int]", out=print) -> dict:
+    """`blast-replay`: <watch>'s re-merges and lost merge verdicts over the main
+    moves in [since, until], under the realized order (what drain_order landed)
+    and under the blast order re-sequencing the same merges. Rules, stated:
+    - a watched PR keeps its head live at <since> (its first head when opened
+      later); a move OWES it a re-merge when GitHub's merge of that head with the
+      new tip (`conflicts`) leaves a path conflicted that its last re-merge did
+      not; that re-merge LOSES its verdict when a merge verdict on verdict/<pr>
+      is committed by then and a path is no claim file (`dirty_repair`'s rule);
+    - a move with no PR (a stamp, a bot push) keeps its slot; at a PR slot the
+      blast order takes, among the PRs merged later in the window holding a
+      merge verdict by then and merging clean onto the simulated tip, the least
+      (tier, `blast_key`) over those PRs and the unmerged watched ones, ties in
+      realized order; a merged PR's content is its merged head.
+    Returns {"old": {pr: [re-merges, lost]}, "new": ..., "seq_old", "seq_new"}."""
+    import churn_guard
+    import roster_lib
+    import topic_grammar  # the merge-subject grammar's one owner, shared with round_metrics.merge_rows
+    when = lambda iso: datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()  # noqa: E731
+
+    def git(*a: str) -> str:
+        code, o = run(["git", *a])
+        if code:
+            raise RuntimeError(f"git {' '.join(a[:2])}: {o.strip()[-160:]}")
+        return o
+    t0, t1 = when(since), when(until)
+    moves = []
+    for ln in git("log", "--first-parent", "--format=%H %ct %P%x09%s", "origin/main").splitlines():
+        meta, _, subj = ln.partition("\t")
+        sha, ct, *par = meta.split()
+        if float(ct) < t0:
+            break
+        mm = topic_grammar.MERGE_SUBJECT.match(subj)
+        if float(ct) <= t1:
+            moves.append({"sha": sha, "t": float(ct), "pr": int(mm[1]) if mm and len(par) > 1 else None,
+                          "branch": mm[2] if mm else None, "head": par[1] if len(par) > 1 else sha})
+    moves.reverse()
+    if not moves:
+        raise RuntimeError("no main move in the window")
+    base0 = git("rev-parse", moves[0]["sha"] + "^1").strip()
+    nums = sorted({m["pr"] for m in moves if m["pr"]} | set(watch))
+    refs = {r.strip(): s for s, _, r in (ln.partition("\t") for ln in git(
+        "ls-remote", "origin", *[f"refs/heads/verdict/{n}" for n in nums],
+        *[f"refs/pull/{n}/head" for n in watch]).splitlines())}
+    git("fetch", "-q", "--no-tags", "origin", *refs.values())
+    verdicts = {}
+    for n in nums:
+        tip = refs.get(f"refs/heads/verdict/{n}")
+        rows = [(float(ct), churn_guard.parse_verdict(s)) for ct, _, s in
+                (ln.partition("\t") for ln in (git("log", "--format=%ct%x09%s", tip).splitlines() if tip else []))]
+        verdicts[n] = sorted(ct for ct, v in rows if v and v[0] == "merge")
+    holds = lambda n, t: any(ct <= t for ct in verdicts.get(n, []))  # noqa: E731
+    h0 = {}
+    for n in watch:
+        chain = [ln.split() for ln in git("log", "--first-parent", "--format=%H %ct", "-n", "400",
+                                          refs[f"refs/pull/{n}/head"]).splitlines()]
+        before = [h for h, ct in chain if float(ct) < t0]
+        h0[n] = before[0] if before else chain[-1][0]
+    try:
+        rref = roster_lib.reader_ref(str(ROOT), None)
+        roster, crit = roster_lib.show_roster(str(ROOT), rref), roster_lib.critical_path_groups(str(ROOT), rref) or set()
+    except Exception:
+        roster, crit = {"groups": []}, set()
+    tier = {}
+    for m in moves:
+        if m["pr"]:
+            gid = roster_lib.group_for_branch(roster, m["branch"] or "") or roster_lib.group_for_pr(roster, m["pr"])
+            tier[m["pr"]] = roster_lib.dispatch_rank(roster, gid, crit) if gid else roster_lib.RANK_OTHER
+    files = {}
+
+    def changed(h: str) -> "list[str]":
+        if h not in files:
+            files[h] = git("diff", "--no-renames", "--name-only", f"{base0}...{h}").split()
+        return files[h]
+    oracle = BlastOracle(run)
+    rank = {m["sha"]: i for i, m in enumerate(moves)}
+    claim_attr = lambda f: git("check-attr", "merge", "--", f).strip().endswith(": claimnotes")  # noqa: E731
+
+    def simulate(blast: bool):
+        tip, seq, merged = base0, [], set()
+        seen = {p: set(conflicts(run, tip, h0[p]) or []) for p in watch}
+        counts = {p: [0, 0] for p in watch}
+        left = list(moves)
+        for i, slot in enumerate(moves):
+            mv = slot
+            if blast and slot["pr"]:
+                pool = [m for m in left if m["pr"] and oracle.onto(tip, m["head"])[0] is not None]
+                cands = [m for m in pool if m is slot or holds(m["pr"], slot["t"])] or pool[:1]
+                mv = cands[0] if cands else next(m for m in left if m["pr"])
+                if len(cands) > 1:
+                    prs = {m["pr"]: {"head": m["head"], "files": changed(m["head"]), "state": "ready"} for m in cands}
+                    prs.update({p: {"head": h0[p], "files": changed(h0[p]),
+                                    "state": "near" if holds(p, slot["t"]) else "open"}
+                                for p in watch if p not in merged and p not in prs})
+                    inter = blast_sets(oracle.onto, tip, prs, [m["pr"] for m in cands])
+                    mv = min(cands, key=lambda m: (tier[m["pr"]], blast_key(m["pr"], prs, inter), rank[m["sha"]]))
+            left.remove(mv)
+            seq.append(mv["pr"] or mv["sha"][:8])
+            new = mv["sha"] if not blast else oracle.onto(tip, mv["head"])[0]
+            if new is None:
+                raise RuntimeError(f"slot {i}: {mv['sha'][:8]} conflicts with the simulated tip")
+            tip = new
+            if mv["pr"] in counts:
+                merged.add(mv["pr"])
+            for p in watch:
+                if p in merged:
+                    continue
+                now = set(conflicts(run, tip, h0[p]) or [])
+                added = now - seen[p]
+                if added:
+                    counts[p][0] += 1
+                    counts[p][1] += bool(holds(p, slot["t"]) and "does not carry" in dirty_repair(
+                        sorted(added), [f for f in added if claim_attr(f)]))
+                    seen[p] = now
+        return counts, seq
+    old, seq_old = simulate(False)
+    new, seq_new = simulate(True)
+    out(f"BLAST-REPLAY {since} .. {until}: {len(moves)} main moves, base {base0[:10]}")
+    out("ORDER old " + " ".join(f"#{s}" if isinstance(s, int) else s for s in seq_old))
+    out("ORDER new " + " ".join(f"#{s}" if isinstance(s, int) else s for s in seq_new))
+    for p in watch:
+        out(f"PR #{p} head {h0[p][:8]}: old re-merges={old[p][0]} verdicts-lost={old[p][1]}; "
+            f"new re-merges={new[p][0]} verdicts-lost={new[p][1]}")
+    return {"old": old, "new": new, "seq_old": seq_old, "seq_new": seq_new}
+
+
 def queue_batches(raw) -> "list[list[dict]]":
     """The queue file as batches, in order: a list of entries is ONE batch (the
     format every caller wrote before, run exactly as before); a list of
@@ -2222,7 +2432,7 @@ class Train:
                  skip_bad: bool = False, overlap: bool = False,
                  approval_carry: bool = False, main_moved_tries: int = 0,
                  bot_prs: bool = False, pre_flight: bool = False,
-                 free_holders: bool = False, critical=None, outside=None, hotfix=None,
+                 free_holders: bool = False, critical=None, outside=None, hotfix=None, blast=None,
                  clock: "callable" = time.monotonic, wall: "callable" = time.time, stamp: bool = False,
                  detach=None) -> None:
         self.repo, self.state, self.mandate, self.role = repo, state, mandate, role
@@ -2269,6 +2479,11 @@ class Train:
         # Is an entry's group a hotfix (`roster_lib.is_hotfix`), the --priority
         # tier without the flag; the roster's by default.
         self.hotfix = hotfix or self._hotfix
+        # The blast world of a drain (entries -> {"main", "heads", "keys"} or
+        # None, `blast_world`'s shape): the live read by default, a fixture's
+        # in the self-test. None is arrival order inside each tier, today's.
+        self.blast = blast or self._blast_live
+        self.blast_last: "dict | None" = None  # the world drain_order last read
         self.cp_read: "tuple[dict, set] | None" = None  # (roster, critical ids), read once per run
         self.skipped: list[dict] = []
         self.approved: dict[int, str] = {}  # {pr: head} this run approved (P86: never twice at one head)
@@ -5314,10 +5529,111 @@ class Train:
                                            "--json", "headRefName", "--jq", ".headRefName").strip()
             return {"branch": b, "pr": e["pr"]}
         items = {id(e): item(e) for e in added}
-        return sorted(added, key=lambda e: (not (e.get("priority") or e.get("front")
-                                                 or self.hotfix(items[id(e)])),  # mut:drain-hotfix
-                                            not (self.outside(items[id(e)])  # mut:drain-outside
-                                                 or self.critical(items[id(e)]))))  # mut:drain
+        self.blast_last = w = self.blast(added)
+        keys = (w or {}).get("keys") or {}
+        return sorted(added, key=lambda e: ((not (e.get("priority") or e.get("front")
+                                                  or self.hotfix(items[id(e)])),  # mut:drain-hotfix
+                                             not (self.outside(items[id(e)])  # mut:drain-outside
+                                                  or self.critical(items[id(e)]))),  # mut:drain
+                                            keys.get(int(e["pr"]), ())))  # mut:blast-fence
+
+    def drain_batches(self, added: "list[dict]") -> "list[list[dict]]":
+        """`drain_order`'s entries as batches: the order walked onto the base
+        (`blast_batch`) is one batch, and the entries conflicting with its
+        accumulated tip are the next, logged `BLAST LEFT` with the paths, so
+        main moves once per batch no member of which breaks another. An entry
+        conflicting with the base itself stays in the first batch at its place.
+        No blast world read is the one batch of today."""
+        order = self.drain_order(added)
+        w = self.blast_last if len(order) > 1 else None
+        if not w:
+            return [order] if order else []
+        # an entry conflicting with the base itself conflicts with every tip:
+        # it is not walked, so it keeps its place in its tier, never moved behind a lower one
+        _, _, left = blast_batch(w["onto"], w["main"], w["heads"],
+                                 [int(e["pr"]) for e in order if int(e["pr"]) in w["heads"]
+                                  and w["onto"](w["main"], w["heads"][int(e["pr"])])[0] is not None])  # mut:blast-base
+        for n, files in left.items():
+            self.log(f"BLAST LEFT #{n}: conflicts with the batch tip in {', '.join(files[:4]) or '(unnamed)'}; next batch")
+        return [b for b in ([e for e in order if int(e["pr"]) not in left],
+                            [e for e in order if int(e["pr"]) in left]) if b]
+
+    def _blast_live(self, entries: "list[dict]") -> "dict | None":
+        """`blast_world` over the drained entries; None (logged) when any
+        read fails, so an unread world is today's arrival order."""
+        try:
+            return self.blast_world({int(e["pr"]) for e in entries})
+        except Exception as e:
+            self.log(f"BLAST unread ({str(e)[:160]}): arrival order inside each tier")
+            return None
+
+    def blast_world(self, ready: "set[int]") -> dict:
+        """The blast read over every open pull request: {"main", "heads",
+        "keys": {pr: blast_key} for each candidate in <ready> (never a record
+        pull request, `record_pr`, nor one already conflicting with the base),
+        "inter", "prs", "onto"}. A ready-set member is "ready"; another is
+        "near" when its newest verdict (`churn_guard.parse_verdict` over
+        verdict/<pr>) is `merge` at its live head or `review_carry.classify`
+        carries it there. Raises on any failed read."""
+        import churn_guard
+        import review_carry
+        code, o = self.run(["gh", "pr", "list", "--repo", self.repo, "--state", "open", "--limit", "200",
+                            "--json", "number,headRefOid,headRefName"])
+        raw = json.loads(o) if code == 0 else None
+        if not isinstance(raw, list):
+            raise RuntimeError(f"open pull requests unread: {o.strip()[-160:]}")
+        code, o = self.run(["git", "ls-remote", "origin", f"refs/heads/{self.base}", "refs/heads/verdict/*"])
+        if code:
+            raise RuntimeError(f"ls-remote: {o.strip()[-160:]}")
+        refs = {r.strip(): sha for sha, _, r in (ln.partition("\t") for ln in o.splitlines())}
+        main = refs.get(f"refs/heads/{self.base}")
+        heads = {int(p["number"]): p["headRefOid"] for p in raw}
+        vtips = {n: refs[f"refs/heads/verdict/{n}"] for n in heads if f"refs/heads/verdict/{n}" in refs}
+        code, o = self.run(["git", "fetch", "-q", "--no-tags", "origin", main, *heads.values(), *vtips.values()])
+        if code or not main:
+            raise RuntimeError(f"fetch: {o.strip()[-160:]}")
+        prs = {}
+        for p in raw:
+            n = int(p["number"])
+            code, o = self.run(["git", "diff", "--no-renames", "--name-only", f"{main}...{heads[n]}"])
+            if code:
+                raise RuntimeError(f"diff #{n}: {o.strip()[-160:]}")
+            prs[n] = {"head": heads[n], "files": [x for x in o.splitlines() if x], "branch": p.get("headRefName")}
+        oracle = BlastOracle(self.run)
+        cands = [n for n in sorted(ready) if n in prs and not record_pr(prs[n]["files"])
+                 and oracle.onto(main, heads[n])[0] is not None]
+        inter = blast_sets(oracle.onto, main, prs, cands)
+        for n in {b for a in inter.values() for b in a["hard"]} | set(cands):
+            prs[n]["state"] = "ready" if n in ready else self._near(n, heads[n], vtips.get(n), main,
+                                                                     churn_guard, review_carry)
+        for n in cands:
+            item = {"branch": prs[n]["branch"], "pr": n}
+            try:
+                gid, crit = self._roster_group(item)
+                roster = self.cp_read[0]
+                st = churn_guard.standing(roster, crit, {n: gid}, {}, n)
+                prs[n]["dependents"] = st["cp_dependents"] + st["other_dependents"]
+            except Exception:  # an unread roster: no dependents, as `_critical` reads nothing critical
+                prs[n]["dependents"] = 0
+        keys = {n: blast_key(n, prs, inter) for n in cands}
+        keys.update({n: (float("inf"),) for n in ready if n in prs and n not in keys})
+        return {"main": main, "heads": heads, "keys": keys, "inter": inter, "prs": prs, "onto": oracle.onto}
+
+    def _near(self, n: int, head: str, vtip: "str | None", main: str, churn_guard, review_carry) -> str:
+        """"near" when <n>'s newest parsed verdict is `merge` at <head> or
+        carries to it (`review_carry.classify`), else "open"."""
+        if not vtip:
+            return "open"
+        code, o = self.run(["git", "log", "--format=%s", vtip])
+        v = next((x for x in map(churn_guard.parse_verdict, o.splitlines() if code == 0 else []) if x), None)
+        if not v or v[0] != "merge":
+            return "open"
+        if v[1] == head:
+            return "near"
+        try:
+            return "near" if review_carry.classify(str(ROOT), v[1], head, main)[0] == "CARRY" else "open"
+        except Exception:
+            return "open"
 
     def queue_take(self, batches: "list[list[dict]]", k: int) -> bool:
         """Between batches: drain the spool into ONE new batch after those still
@@ -5331,7 +5647,7 @@ class Train:
             for ln in bad:
                 self.log(f"ADD UNREADABLE (dropped): {ln[:160]}")
             fresh = []
-            for e in self.drain_order(added):
+            for e in added:
                 held = already_held(int(e["pr"]), e.get("verdict"), self._seen, set(),
                                     lambda n=int(e["pr"]): self.live_head(n))
                 if held:
@@ -5339,9 +5655,9 @@ class Train:
                     continue
                 self._seen[str(int(e["pr"]))] = {"verdict": e.get("verdict"), "state": "pending"}
                 fresh.append(e)
-            if fresh:
-                batches.append(fresh)
-                self.log(f"ADDED {' '.join('#%d' % int(e['pr']) for e in fresh)}: batch {len(batches)} of this train")
+            for b in self.drain_batches(fresh):
+                batches.append(b)
+                self.log(f"ADDED {' '.join('#%d' % int(e['pr']) for e in b)}: batch {len(batches)} of this train")
             if k >= len(batches):
                 for f in (QUEUE_OPEN, QUEUE_PENDING, QUEUE_SEEN):
                     (self.state / f).unlink(missing_ok=True)
@@ -5757,6 +6073,9 @@ def _self_test() -> int:
     # object no fixture below answers: every case here is a branch of ours, and
     # `_outside_self_test` puts the real reader back for the cross-repository cases.
     real_fork_head, Train.fork_head = Train.fork_head, lambda self, pr: None
+    # No fixture below reads a blast world (gh, ls-remote, fetch): each drains in
+    # arrival order inside its tier, and `_blast_self_test` injects its own.
+    real_blast_live, Train._blast_live = Train._blast_live, lambda self, entries: None
 
     def check(name: str, cond: bool) -> None:
         nonlocal passed, failed
@@ -7689,10 +8008,330 @@ def _self_test() -> int:
     _introduced_self_test(check)
     _moved_head_readmit_self_test(check)
     _undefined_names_self_test(check)
+    _blast_self_test(check, real_blast_live)
     print(f"merge_train self-test: {passed + failed} checks, {failed} failed")
     return 1 if failed else 0
 
 
+def _blast_cases(m, real_blast_live=None) -> "dict[str, bool]":
+    """The blast rank's cases over one throwaway repository, through module <m>
+    (this one, or a mutant `_blast_self_test` loads): #1 edits lines 2 and 8 of
+    x.txt, #2 line 2, #3 line 8, #4 y.txt; #5 and #6 the same line of a file a
+    union `ledgermerge` driver merges; #7 and #8 files no one else touches.
+    `blast_world` is read through a stub answering gh, ls-remote and fetch, with
+    every other git call made in the repository. Each case is True when it holds."""
+    sys.path.insert(0, str(ROOT / "tests"))
+    from throwaway_git import throwaway_git_init
+    res: "dict[str, bool]" = {}
+    with tempfile.TemporaryDirectory() as d:
+        env = throwaway_git_init(d, "-q", "-b", "main")
+
+        def git(*a: str) -> str:
+            return subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True, text=True).stdout
+
+        def write(path: str, text: str) -> None:
+            Path(d, path).parent.mkdir(parents=True, exist_ok=True)
+            Path(d, path).write_text(text)
+        x = [str(i) for i in range(1, 10)]
+        for path, text in (("x.txt", "\n".join(x) + "\n"), ("y.txt", "y\n"), ("v.json", "0\n"),
+                           ("z.txt", "z\n"), ("w.txt", "w\n"), (".gitattributes", "v.json merge=ledgermerge\n")):
+            write(path, text)
+        git("config", "merge.ledgermerge.driver", "git merge-file --union %A %O %B")
+        git("add", "-A")
+        git("commit", "-qm", "base")
+        main = git("rev-parse", "HEAD").strip()
+
+        def branch(n: int, edits: dict) -> str:
+            git("checkout", "-q", "-b", f"b{n}", main)
+            for path, text in edits.items():
+                write(path, text)
+            git("add", "-A")
+            git("commit", "-qm", f"pr {n}")
+            git("checkout", "-q", "main")
+            return git("rev-parse", f"b{n}").strip()
+        line = lambda **kw: "\n".join(kw.get(f"l{i}", v) for i, v in enumerate(x, 1)) + "\n"  # noqa: E731
+        heads = {1: branch(1, {"x.txt": line(l2="A", l8="A")}), 2: branch(2, {"x.txt": line(l2="B")}),
+                 3: branch(3, {"x.txt": line(l8="C")}), 4: branch(4, {"y.txt": "d\n"}),
+                 5: branch(5, {"v.json": "5\n"}), 6: branch(6, {"v.json": "6\n"}),
+                 7: branch(7, {"z.txt": "7\n"}), 8: branch(8, {"w.txt": "8\n"})}
+        # main2 adds q.txt; #9 adds its own q.txt (so it conflicts with main2) and edits #7's z.txt;
+        # #10 changes only a programme record (`record_pr`)
+        more = {9: branch(9, {"q.txt": "9\n", "z.txt": "9\n"}), 10: branch(10, {"dev/programme/HANDOVER.md": "r\n"})}
+        main2 = branch(0, {"q.txt": "m\n"})
+        tree = git("rev-parse", f"{main}^{{tree}}").strip()
+        verdict = lambda kind, n: git("commit-tree", tree, "-m", f"Fix review: {kind} {heads[n]}").strip()  # noqa: E731
+
+        def world(open_prs, base=None, verdicts=None):
+            every = {**heads, **more}
+            def run(argv, cwd=ROOT, stdin=None):
+                if argv[:3] == ["gh", "pr", "list"]:
+                    return 0, json.dumps([{"number": n, "headRefOid": every[n], "headRefName": f"b{n}"}
+                                          for n in open_prs])
+                if argv[:2] == ["git", "ls-remote"]:
+                    return 0, f"{base or main}\trefs/heads/main\n" + "".join(
+                        f"{v}\trefs/heads/verdict/{n}\n" for n, v in (verdicts or {}).items())
+                if argv[:2] == ["git", "fetch"]:
+                    return 0, ""
+                p = subprocess.run(argv, cwd=d, env=env, capture_output=True, text=True)
+                return p.returncode, p.stdout + p.stderr
+            return run
+
+        def train(open_prs, blast=True, cp=(), base=None, verdicts=None):
+            box = []
+            t = m.Train("o/r", Path(d), None, "", (), 1, run=world(open_prs, base, verdicts), log=box.append,
+                        critical=lambda it: it["pr"] in cp, outside=lambda it: False, hotfix=lambda it: False,
+                        blast=(lambda e: t.blast_world({int(q["pr"]) for q in e})) if blast else (lambda e: None))
+            t.cp_read, t.box = ({"groups": []}, set()), box
+            return t
+        ents = lambda *ns, prio=(): [{"pr": n, "branch": f"b{n}", **({"priority": True} if n in prio else {})}  # noqa: E731
+                                     for n in ns]
+        def take(t, spooled):
+            with tempfile.TemporaryDirectory() as sd:
+                t.state, t._seen, batches = Path(sd), {}, [[{"pr": 99}]]
+                for e in spooled:
+                    spool_append(t.state, e)
+                t.queue_take(batches, 1)
+                return [[e["pr"] for e in b] for b in batches]
+        prs = {n: {"head": heads[n], "files": git("diff", "--no-renames", "--name-only", f"{main}...{heads[n]}").split()}
+               for n in heads}
+        oracle = m.BlastOracle(world(()))
+        try:
+            inter = m.blast_sets(oracle.onto, main, prs, list(prs))
+            res["blast"] = ({n: inter[n]["hard"] for n in (1, 2, 3, 4, 5)}
+                            == {1: [2, 3], 2: [1], 3: [1], 4: [], 5: []} and inter[5]["soft"] == [6]
+                            # the driver's null: GitHub's driver-free merge of the same pair conflicts
+                            and conflicts(world(()), oracle.onto(main, heads[6])[0], heads[5]) == ["v.json"])
+        except Exception:
+            res["blast"] = False
+        cases = {
+            # inside one tier the smallest blast lands first, #1 (it breaks #2 and #3) last
+            "order": lambda: [e["pr"] for e in train(range(1, 9)).drain_order(ents(1, 2, 3, 4))] == [4, 2, 3, 1],
+            # a priority #1 (and a critical-path one) stays first, its blast notwithstanding
+            "fence": lambda: ([e["pr"] for e in train(range(1, 9)).drain_order(ents(2, 3, 4, 1, prio=(1,)))]
+                              == [1, 4, 2, 3]
+                              and [e["pr"] for e in train(range(1, 9), cp=(1,)).drain_order(ents(2, 1, 4))] == [1, 4, 2]),
+            # the walk onto the accumulated tip leaves out what conflicts with it, into the next batch
+            "batch": lambda: ([[e["pr"] for e in b] for b in train(range(1, 9)).drain_batches(ents(1, 2, 3, 4))]
+                              == [[4, 2, 3], [1]]
+                              and [[e["pr"] for e in b] for b in
+                                   train(range(1, 9)).drain_batches(ents(2, 3, 4, 1, prio=(1,)))] == [[1, 4], [2, 3]]),
+            # a spool drained between batches lands as those batches, after the ones still to run
+            "take": lambda: take(train(range(1, 9)), ents(1, 2, 3, 4)) == [[99], [4, 2, 3], [1]]
+            and take(train(range(1, 9), blast=False), ents(1, 2, 3, 4)) == [[99], [1, 2, 3, 4]],
+            # null control: heads sharing no file order and batch exactly as without the blast read
+            "null": lambda: all([[e["pr"] for e in b] for b in train(range(1, 9)).drain_batches(ents(*q))]
+                                == [[e["pr"] for e in b] for b in train(range(1, 9), blast=False).drain_batches(ents(*q))]
+                                == [list(q)] for q in ((8, 4, 7), (7, 8, 4), (4, 7, 2))),
+            # #1 hard-blasts #2 and #3: the key's first term counts those ready or near (a `merge`
+            # verdict at the live head), never one open or `blocked` at its head
+            "states": lambda: states(),
+            # a `merge` verdict at an older head is near only when review_carry.classify carries it
+            "carry": lambda: carry(),
+            # on main2: #9 conflicts with the base, so it is no candidate and soft to #7, never hard;
+            # the record #10 is no candidate; both keep the bare (inf,) key
+            "base": lambda: base_case(),
+            # a priority #9 that conflicts with the base stays first in the first batch
+            "base-batch": lambda: [[e["pr"] for e in b] for b in
+                                   train((7, 8, 9), base=main2).drain_batches(ents(7, 9, prio=(9,)))] == [[9, 7]],
+        }
+
+        def states():
+            got = []
+            for ready, vs, want in (({1}, {}, ("open", "open", 0)),
+                                    ({1}, {2: verdict("merge", 2), 3: verdict("blocked", 3)}, ("near", "open", 1)),
+                                    ({1, 2}, {3: verdict("merge", 3)}, ("ready", "near", 2))):
+                w = train(range(1, 9), verdicts=vs).blast_world(ready)
+                got.append((w["prs"][2]["state"], w["prs"][3]["state"], w["keys"][1][0]) == want
+                           and w["keys"][1][1] == 2)
+            return all(got)
+
+        def carry():
+            import churn_guard
+            t, vt = train(range(1, 9)), verdict("merge", 4)
+            rc = lambda out: type("RC", (), {"classify": staticmethod(out)})  # noqa: E731
+            def boom(*a):
+                raise RuntimeError("undecidable")
+            return (t._near(2, heads[2], vt, main, churn_guard, rc(lambda *a: ("CARRY", "", 0, []))) == "near"
+                    and t._near(2, heads[2], vt, main, churn_guard, rc(lambda *a: ("REVIEW", "", 1, []))) == "open"
+                    and t._near(2, heads[2], vt, main, churn_guard, rc(boom)) == "open"
+                    and t._near(2, heads[2], None, main, churn_guard, rc(boom)) == "open")
+
+        def base_case():
+            w = train((7, 8, 9, 10), base=main2).blast_world({7, 9, 10})
+            return (w["inter"][7] == {"hard": [], "soft": [9]} and set(w["inter"]) == {7}
+                    and w["keys"][9] == w["keys"][10] == (float("inf"),) and w["keys"][7] == (0, 0, 1, 0))
+        for name, case in cases.items():
+            try:
+                res[name] = bool(case())
+            except Exception:
+                res[name] = False
+        if real_blast_live is not None:  # an unreadable world is arrival order, logged
+            t = train((1, 2))
+            t.run = lambda argv, cwd=ROOT, stdin=None: (1, "gh: network down")
+            res["unread"] = (real_blast_live(t, ents(1, 2)) is None and any("BLAST unread" in s for s in t.box))
+    # the key's terms, in order: hard over ready/near, hard over all, soft, dependents (more first)
+    st = {1: "open", 2: "open", 3: "ready", 4: "near"}
+    prs = {**{n: {"state": s} for n, s in st.items()}, **{n: {} for n in range(10, 15)}, 15: {"dependents": 2}}
+    inter = {10: {"hard": [1, 2], "soft": []}, 11: {"hard": [3], "soft": []}, 12: {"hard": [4], "soft": []},
+             13: {"hard": [1], "soft": [2, 3]}, 14: {"hard": [1], "soft": [2]}, 15: {"hard": [1], "soft": [2]}}
+    k = {n: m.blast_key(n, prs, inter) for n in inter}
+    res["key"] = k[10] < k[11] == k[12] and k[14] < k[13] and k[15] < k[14]
+    # a failed merge-tree is never read as a merge or a conflict, whatever it prints
+    def rc(code):
+        return lambda argv, cwd=ROOT, stdin=None: (code, "a" * 40 + "\nx.txt\n")
+    try:
+        m.BlastOracle(rc(128)).onto("t", "h")
+        res["onto-fail"] = False
+    except RuntimeError:
+        res["onto-fail"] = m.BlastOracle(rc(1)).onto("t", "h") == (None, ["x.txt"])
+    return res
+
+
+def _blast_replay_cases() -> "dict[str, bool]":
+    """`blast_replay` over a throwaway origin: main merges #1 (x.txt line 8)
+    then #2 (y.txt); watched #3 edits line 8 and is never merged; every PR's
+    merge verdict predates the window. And its null: #1 edits z.txt instead,
+    so no PR shares a file and the blast order is the realized one."""
+    sys.path.insert(0, str(ROOT / "tests"))
+    from throwaway_git import throwaway_git_init, throwaway_git_clone
+    res: "dict[str, bool]" = {}
+    for shared in (True, False):
+        with tempfile.TemporaryDirectory() as d:
+            o, c = Path(d, "o"), Path(d, "c")
+            env = throwaway_git_init(o, "-q", "-b", "main")
+
+            def git(*a: str, date: str = "2010-01-01T00:00:00Z") -> str:
+                e = {**env, "GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date}
+                return subprocess.run(["git", *a], cwd=o, env=e, check=True, capture_output=True, text=True).stdout
+            x = "".join(f"{i}\n" for i in range(1, 10))
+            for path, text in (("x.txt", x), ("y.txt", "y\n"), ("z.txt", "z\n")):
+                Path(o, path).write_text(text)
+            git("add", "-A")
+            git("commit", "-qm", "base", date="2001-01-01T00:00:00Z")
+            base = git("rev-parse", "HEAD").strip()
+
+            def branch(n: int, path: str, text: str) -> str:
+                git("checkout", "-q", "-b", f"b{n}", base)
+                Path(o, path).write_text(text)
+                git("commit", "-qam", f"pr {n}", date="2002-01-01T00:00:00Z")
+                git("checkout", "-q", "main")
+                h = git("rev-parse", f"b{n}").strip()
+                git("checkout", "-q", "--orphan", f"verdict/{n}")
+                git("commit", "-q", "--allow-empty", "-m", f"verdict: #{n} Fix review: merge {h}", date="2002-01-01T00:00:00Z")
+                git("checkout", "-q", "-f", "main")
+                return h
+            branch(1, "x.txt" if shared else "z.txt", x.replace("8\n", "A\n") if shared else "A\n")
+            branch(2, "y.txt", "B\n")
+            h3 = branch(3, "x.txt", x.replace("8\n", "C\n"))
+            git("update-ref", "refs/pull/3/head", h3)
+            git("config", "uploadpack.allowAnySHA1InWant", "true")
+            for n in (1, 2):
+                git("merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from o/b{n}", f"b{n}")
+            throwaway_git_clone(o, c, "-q")
+
+            def run(argv, cwd=None, stdin=None):
+                p = subprocess.run(argv, cwd=c, env=env, capture_output=True, text=True)
+                return p.returncode, p.stdout + p.stderr
+            try:
+                got = blast_replay(run, "2005-01-01T00:00:00Z", "2100-01-01T00:00:00Z", [3], out=lambda s: None)
+            except Exception as e:
+                print(f"  blast_replay fixture raised: {e}")
+                got = {}
+            if not shared:  # the subject grammar is topic_grammar's: a variant owner pattern reaches blast_replay
+                import topic_grammar
+                own, topic_grammar.MERGE_SUBJECT = topic_grammar.MERGE_SUBJECT, re.compile(r"^Merge PR #(\d+) from (\S+)")
+                try:  # no subject matches, so both merges read as moves with no PR: kept slots, never [1, 2]
+                    moved = blast_replay(run, "2005-01-01T00:00:00Z", "2100-01-01T00:00:00Z", [3], out=lambda s: None)
+                    res["replay-owner"] = [type(n) for n in moved.get("seq_old", [])] == [str, str]
+                except Exception as e:
+                    print(f"  blast_replay owner fixture raised: {e}")
+                    res["replay-owner"] = False
+                finally:
+                    topic_grammar.MERGE_SUBJECT = own
+            if shared:  # #1 breaks the watched #3 in either order; the blast order lands #2 first
+                res["replay"] = (got.get("seq_old") == [1, 2] and got.get("seq_new") == [2, 1]
+                                 and got.get("old") == {3: [1, 1]} and got.get("new") == {3: [1, 1]})
+            else:
+                res["replay-null"] = (got.get("seq_old") == got.get("seq_new") == [1, 2]
+                                      and got.get("old") == got.get("new") == {3: [0, 0]})
+    return res
+
+
+def _blast_self_test(check, real_blast_live) -> None:
+    """R11-TRAIN-THROUGHPUT-P2's cases (`_blast_cases`) on this module, then on
+    mutants: the source with one marked line replaced, loaded as a module of its
+    own, each owing a red in the case it names."""
+    got = _blast_cases(sys.modules[__name__], real_blast_live)
+    check("BLAST: #1 (lines 2 and 8) breaks #2 and #3, each breaks #1, #4 none; the ledgermerge driver "
+          "resolves #5 x #6, so that pair is soft, never hard", got.get("blast", False))
+    check("BLAST order: inside one tier #4 (blast 0), #2, #3 (1 each, arrival), #1 (2) last", got.get("order", False))
+    check("BLAST tier fence: a priority #1 and a critical-path #1 drain first, whatever their blast",
+          got.get("fence", False))
+    check("BLAST batch tip: #1 conflicts with the tip #4+#2+#3 and is the next batch; a priority #1 first "
+          "leaves #2 and #3 out instead", got.get("batch", False))
+    check("BLAST queue_take: a spool drained between batches lands as the blast batches, after the batch "
+          "still to run (null: no blast read is the one batch of arrival order)", got.get("take", False))
+    check("BLAST null: heads sharing no file drain in the order and the one batch of no blast read",
+          got.get("null", False))
+    check("BLAST unread: a failed read is None and logged, arrival order inside each tier", got.get("unread", False))
+    check("BLAST states: #1's first key term counts #2/#3 ready or near (`merge` at the live head), never open "
+          "or `blocked` (0, 1, 2 over three verdict sets)", got.get("states", False))
+    check("BLAST near carry: a `merge` verdict at an older head is near only when review_carry.classify "
+          "answers CARRY; REVIEW, a raise or no verdict ref is open", got.get("carry", False))
+    check("BLAST base: a head conflicting with the base is no candidate and soft to #7, never hard; a record "
+          "PR is no candidate; both keep (inf,)", got.get("base", False))
+    check("BLAST base batch: a priority entry conflicting with the base stays first in the first batch",
+          got.get("base-batch", False))
+    check("BLAST key: hard over ready/near, then hard, then soft, then more dependents first", got.get("key", False))
+    check("BLAST onto: a failing merge-tree exit raises, whatever it prints; exit 1 is the conflict",
+          got.get("onto-fail", False))
+    rep = _blast_replay_cases()
+    check("BLAST replay: #1 re-merges the watched #3 once, its verdict lost, in either order; the blast order "
+          "lands #2 first", rep.get("replay", False))
+    check("BLAST replay null: no PR shares a file, so the blast order is the realized one, counts equal",
+          rep.get("replay-null", False))
+    check("BLAST replay subject: blast_replay reads topic_grammar's merge-subject grammar, shared with "
+          "round_metrics; a variant owner pattern matching no subject leaves no PR move (null: the replay cases)",
+          rep.get("replay-owner", False))
+    mark = "# mut" + ":"
+    src = Path(__file__).resolve().read_text().split("\n")
+    def fence(body, i):  # the blast term crosses the tier fence: it becomes the outer key
+        body[i - 4] = body[i - 4].replace("key=lambda e: ((", "key=lambda e: (keys.get(int(e[\"pr\"]), ()), (")
+        body[i] = body[i].replace("keys.get(int(e[\"pr\"]), ())))", "()))")
+
+    def drop(body, i):  # the blast term dropped: arrival order inside each tier
+        body[i] = body[i].replace("keys.get(int(e[\"pr\"]), ())))", "()))")
+
+    def line(repl):
+        def put(body, i):
+            body[i] = body[i][:len(body[i]) - len(body[i].lstrip())] + repl
+        return put
+    def walk_all(body, i):  # an entry conflicting with the base is walked, so left behind lower tiers
+        body[i] = body[i].replace(' and w["onto"](w["main"], w["heads"][int(e["pr"])])[0] is not None]', "]")
+    mutants = (("blast-fence", fence, "fence"), ("blast-fence", drop, "order"), ("blast-base", walk_all, "base-batch"),
+               ("blast-hard", line("if tip and clean[b] and False:"), "blast"),
+               ("blast-tip", line("if new is None and False:"), "batch"))
+    for name, edit, owed in mutants:
+        hit = [i for i, ln in enumerate(src) if ln.rstrip().endswith(mark + name)]
+        if len(hit) != 1:
+            check(f"  mutant {name}: one marked line (found {len(hit)})", False)
+            continue
+        body = list(src)
+        edit(body, hit[0])
+        if body == src:
+            check(f"  mutant {name} ({edit.__name__}): the edit changed nothing", False)
+            continue
+        mod = type(sys)("merge_train_mutant")
+        mod.__file__ = str(Path(__file__).resolve())
+        try:
+            exec(compile("\n".join(body), mod.__file__, "exec"), mod.__dict__)
+            red = not _blast_cases(mod).get(owed, False)
+        except Exception as e:
+            red = False
+            print(f"  mutant {name} did not load: {e}")
+        check(f"  mutant {name} ({edit.__name__}): the {owed} case goes red", red)
+
+
 def _ruleset_etag_self_test(check) -> None:
     """R10-GH-READ-RESIDUE-P3 item 1: the train's two ruleset reads are conditional and shared
     through the state dir (P625: 235 reads an hour from 120 processes, each reading once)."""
@@ -13155,6 +13794,12 @@ def _parser() -> argparse.ArgumentParser:
                              "flow --bench-green's file); rc 1 when any has none, 2 unreadable")
     ga.add_argument("out")
     ga.add_argument("prs", type=int, nargs="+")
+    br = sub.add_parser("blast-replay", parents=[common],
+                        help="re-merges and lost merge verdicts of --watch over a window's main moves, under the "
+                             "realized order and the blast order (`blast_replay`); read-only")
+    br.add_argument("--since", required=True)
+    br.add_argument("--until", required=True)
+    br.add_argument("--watch", required=True, help="comma-separated pull request numbers")
     sub.add_parser("owed-reds", parents=[common],
                    help="the check names whose red a pull-request body owes an answer, one per line: "
                         "judged(gating_names(required(pr_head=True))); an unreadable ruleset is rc 2")
@@ -13225,6 +13870,13 @@ def main(argv: list[str]) -> int:
         return 1 if isinstance(got, str) else 0
     if a.cmd == "green-at":
         return green_at_cmd(Train(a.repo, Path("."), None, "", (), a.min_runs), a.prs, Path(a.out))
+    if a.cmd == "blast-replay":
+        try:
+            blast_replay(Train._run, a.since, a.until, [int(n) for n in a.watch.split(",") if n.strip()])
+        except (RuntimeError, ValueError) as e:
+            print(f"REFUSE blast-replay: {e}")
+            return 2
+        return 0
     if a.cmd == "owed-reds":
         rc, out = owed_reds(Train(a.repo, Path("."), None, "", (), a.min_runs))
         print(out)
diff --git a/tools/audit/seat/round_metrics.py b/tools/audit/seat/round_metrics.py
index 4061a0631c..2156184565 100644
--- a/tools/audit/seat/round_metrics.py
+++ b/tools/audit/seat/round_metrics.py
@@ -106,7 +106,6 @@ WEEK_S = 7 * 86400
 JOB_FETCH_MAX = 400
 MERGES_MIN = 200  # merges.tsv keeps at least the newest 200, so scorecard's last-50 windows read
 ROSTER_PATHS = ("dev/programme/rosters/", ".claude/workflows/")
-SUBJECT = re.compile(r"^Merge pull request #(\d+) from [^/\s]+/(\S+)")
 ADDED = re.compile(r'^\+\s*"group":\s*"([^"]+)"')
 TSV = ("sha", "pr", "ct", "class", "tokens", "group", "entered")
 DAY_S = 86400
@@ -471,7 +470,9 @@ def plan_history(repo: Path, n: int, cache: dict) -> dict:
 
 def merge_rows(repo: Path, since: float, old: list[dict], groups: list[dict], entered: dict) -> list[dict]:
     sys.path.insert(0, str(HERE.parent))
+    sys.path.insert(0, str(HERE))
     import machinery_ratchet as mr
+    import topic_grammar  # the merge-subject grammar's one owner, shared with merge_train.blast_replay
     cached = {r["sha"]: r["class"] for r in old}
     by_pr = {}
     for g in groups:
@@ -485,7 +486,7 @@ def merge_rows(repo: Path, since: float, old: list[dict], groups: list[dict], en
         sha, parents, ct, subj = ln.split("\t", 3)
         if int(ct) < since and i >= MERGES_MIN:
             break
-        m = SUBJECT.match(subj)
+        m = topic_grammar.MERGE_SUBJECT.match(subj)
         pr, branch = (int(m[1]), m[2]) if m else (None, "")
         cls = cached.get(sha) or mr.diff_stats(str(repo), parents.split()[0], sha)["kind"]
         grp = group_of(pr, branch, by_pr, names)
diff --git a/tools/audit/seat/round_metrics_selftest.py b/tools/audit/seat/round_metrics_selftest.py
index e27e26b192..daae55bcef 100644
--- a/tools/audit/seat/round_metrics_selftest.py
+++ b/tools/audit/seat/round_metrics_selftest.py
@@ -118,6 +118,16 @@ def git_cases(m, tests: Path, r: dict) -> None:
             [(5, "production", "G-B", T0 + 2 * H), (7, "machinery", "G-PR", T0 + 2 * H)]
         r["merges: a cached class is not re-derived"] = \
             m.merge_rows(repo, T0, [{"sha": rows[0]["sha"], "class": "record"}], groups, {})[0]["class"] == "record"
+        import re
+        tg = sys.modules["topic_grammar"]  # merge_rows reads the subject grammar from its one owner at call time
+        own, tg.MERGE_SUBJECT = tg.MERGE_SUBJECT, re.compile(r"^Merge pull request #(\d+) from (\S+)")
+        try:
+            moved = [x["tokens"] for x in m.merge_rows(repo, T0, [], groups, {})]
+        finally:
+            tg.MERGE_SUBJECT = own
+        r["merges: the subject grammar is topic_grammar's, shared with merge_train: a variant owner pattern moves "
+          "the rows' branch, the owner's own reads the head (null control)"] = \
+            moved == ["o/fix/g-b-p2", "o/fix/other"] and [x["tokens"] for x in rows] == ["fix/g-b-p2", "fix/other"]
         w = m.round_window(repo, 2, T0 + 9 * H)
         r["window: an open round runs from its opening tag to now"] = w == (float(T0 + 2 * H), float(T0 + 9 * H), "open")
         r["window: a closed round runs from its opening tag to its own"] = \
@@ -477,4 +487,5 @@ def run(path: Path, mutants: bool, tests: Path) -> int:
 
 if __name__ == "__main__":  # a mutant copy runs its cases only: argv is the tests dir and tools/audit
     sys.path.insert(0, sys.argv[2])
+    sys.path.append(str(Path(sys.argv[2]) / "seat"))  # topic_grammar, merge_rows' subject grammar; after the copy's own dir
     sys.exit(run(Path(__file__).with_name("round_metrics.py"), False, Path(sys.argv[1])))
diff --git a/tools/audit/seat/topic_grammar.py b/tools/audit/seat/topic_grammar.py
index 0a294e0a67..502b122eee 100644
--- a/tools/audit/seat/topic_grammar.py
+++ b/tools/audit/seat/topic_grammar.py
@@ -36,6 +36,10 @@ group. A split adds `-p<N>` partway through the work, so a join keyed on the exa
               case composes what it composed before.
   branch_topic / part_topic  a branch less one `handoff/` or `fix/` (a topic holds no slash), and
               a topic's part `<base>-p<N>`, never a second suffix on a topic that carries one.
+  MERGE_SUBJECT  GitHub's merge-commit subject `Merge pull request #<n> from <owner>/<head>`: group 1
+              the PR number, group 2 the head branch (slashes kept, `fix/<t>` reads through pr_topic).
+              merge_train.py's blast-replay and round_metrics.py's merge rows both read it here, one
+              definition, so the two readers cannot diverge (agreement.mjs reads a copy as unregistered).
   case_twins  the held refs a name collides with ignoring case, ancestors counted (`fix/a` against
               `Fix/b`); `resolve` reads a name in either case until the old spelling is archived,
               and refuses when origin holds it in two. `census` lists every colliding set on origin;
@@ -52,6 +56,7 @@ import sys
 
 PART = re.compile(r"(.+)-p\d+")
 TOPIC = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # bus.sh topic_ok, cloud_dispatch.dispatch_ref
+MERGE_SUBJECT = re.compile(r"^Merge pull request #(\d+) from [^/\s]+/(\S+)")
 
 
 def ref_topic(group_id: str) -> str:
@@ -323,6 +328,11 @@ def self_test() -> int:
        and cli_in(["case-twins", "refs/heads/design/r10-x"], "1\trefs/heads/design/r10-x\n") == ("", 0))
     ck("TOPIC: letters, digits, . _ - and no slash or leading dash",
        [bool(TOPIC.fullmatch(t)) for t in ("r11-a.b_c", "fix/a", "-a", "")] == [True, False, False, False])
+    ck("MERGE_SUBJECT: number and head (slashes kept) of a GitHub merge subject; a squash subject, an owner-less "
+       "head and a space in the owner do not match", [(m[1], m[2]) if (m := MERGE_SUBJECT.match(s)) else None for s in (
+           "Merge pull request #12 from o/fix/a-pr", "Merge pull request #3 from o/b extra", "Fix x (#12)",
+           "Merge pull request #12 from fix", "Merge pull request #12 from o p/b", " Merge pull request #1 from o/b")]
+       == [("12", "fix/a-pr"), ("3", "b"), None, None, None, None])
     ck("ref-topic CLI prints the lower-case topic, rc 0", cli_in(["ref-topic", "R11-A"], "") == ("r11-a\n", 0))
     ck("census CLI: one line per colliding set and the count, rc 0; a free set counts 0",
        cli_in(["census"], "1\trefs/heads/a/X\n2\trefs/heads/a/x\n")
diff --git a/tools/pr/prepr.sh b/tools/pr/prepr.sh
index 4e884ae846..e2210d180f 100755
--- a/tools/pr/prepr.sh
+++ b/tools/pr/prepr.sh
@@ -3327,11 +3327,19 @@ EOF
   # comment in a selectable script) must stay quiet, and each red the
   # predictor names is planted alone on its own branch and must trip it with
   # its own PREDICT line -- R9-RO-11's perturbation, one arm per class.
+  # The fixture's origin/main re-records tests/structure_budgets.json at its own
+  # tree: body_push's review packet runs tests/structure.py on each zz-lint head
+  # merged with it, so a host checkout over a budget (a PR's merge ref) refused
+  # every body push the block expects to land (r11-hotfix-prepr-selftest-zzlint).
+  # The table is breached first (class_excess_loc 0), so every host takes the
+  # over-budget path and the re-record is exercised wherever this runs.
   PDX=$(mktemp -d)
   (throwaway_git_clone -q --shared . "$PDX/r" && cd "$PDX/r" \
     && $G checkout -q --detach && $G checkout -q -b pfork \
     && git update-ref refs/remotes/origin/main pfork \
     && cp "$OLDPWD/tools/pr/ci_predict.py" tools/pr/ci_predict.py \
+    && python3 -c "import json,pathlib as P;p=P.Path('tests/structure_budgets.json');t=json.loads(p.read_text());t['class_excess_loc']=0;s=json.dumps(t);p.write_text(s);P.Path('$PDX/breached.json').write_text(s)" \
+    && python3 tests/structure.py --record --allow-regression="prepr self-test fixture: the host tree's ratchet verdict is not under test" \
     && $G add -A && $G commit -qm predictor --allow-empty \
     && git update-ref refs/remotes/origin/main HEAD \
     && $G checkout -q -b pnull && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pnull \
@@ -3372,6 +3380,8 @@ EOF
     && python3 -c "import pathlib as P;p=P.Path('custom_components/heatpump_optimizer/away.py');t=p.read_text();o='    return stored_instant(value, dt_util.DEFAULT_TIME_ZONE)\\n';assert o in t;p.write_text(t.replace(o,o[:-1]+' or None\\n'))" \
     && $G commit -qam pstale \
     && $G checkout -q -b pstaleun pstale && echo "# a comment" >> tests/wood_advisor.py && $G commit -qam pstaleun) >/dev/null 2>&1
+  python3 -I -c "import json,sys;sys.exit(json.load(open(sys.argv[1]))['class_excess_loc'] != 0)" "$PDX/breached.json" 2>/dev/null
+  st $? 0 "the fixture's origin/main is cut from a breached budget table, so its re-record runs on every host (the body_push block's precondition)"
   predict_at() { (cd "$PDX/r" && git checkout -q "$1" && predict_line origin/main 2>&1 >/dev/null; echo "rc=$?"); }
   got=$(predict_at pnull); st "$(tail -1 <<<"$got")" rc=0 "6d stays quiet on a comment in a selectable script (null control)"
   got=$(predict_at porphan); grep -q 'PREDICT tests / fast (3.14) .*UNCLASSIFIED custom_components/heatpump_optimizer/zz_planted.py' <<<"$got"

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
