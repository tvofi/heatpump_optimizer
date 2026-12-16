# Review packet #4154
head: b02e4ceab2b51281f65d295282629b902233273e
base: dc0facbae733e874449a7733d8f349964c8c68a0

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=150643135477 success
arch-score / arch-score id=150640816470 success
budget-raise-gate / budget-raise-gate id=150640816489 failure
cancel-superseded id=150634935704 success
codeql id=150640818272 skipped
codeql / Analyze (actions) id=150639500256 success
codeql / Analyze (javascript-typescript) id=150639500225 success
codeql / Analyze (python) id=150639500254 success
gate id=150644249676 failure
governance id=150640817683 skipped
governance / env-matrix id=150639500240 success
governance / instrument-self-tests id=150639500244 in_progress
governance / policy-docs id=150639500333 success
governance / record id=150639501825 skipped
governance / wave-script id=150639500235 success
hassfest id=150640817669 skipped
hassfest / hassfest id=150639500146 success
kernel-points id=150640817917 skipped
pr-contract id=150644250509 skipped
prelude id=150634935455 success
sweep-self id=150645034455 skipped
tests id=150640818305 skipped
tests / arch-instrument id=150646782739 success
tests / briefs id=150639500166 success
tests / browser id=150646782754 queued
tests / closure-scope id=150639500325 success
tests / closures id=150646782758 in_progress
tests / coverage id=150646782794 queued
tests / fast (3.14, 1/4) id=150646782768 queued
tests / fast (3.14, 2/4) id=150646782792 queued
tests / fast (3.14, 3/4) id=150646782820 queued
tests / fast (3.14, 4/4) id=150646782831 queued
tests / mutation id=150639500239 in_progress
tests / nightly-ha (floor) id=150646782761 queued
tests / nightly-ha (stable) id=150646782750 in_progress
tests / nightly-status id=150639500213 success
tests / replay id=150646782798 queued
tests / typing id=150646782721 success
validate id=150640817937 skipped
validate / validate-hacs id=150639500345 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4154's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at b02e4ceab2b51281f65d295282629b902233273e (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4154's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 150639500244: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 1af37daf: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item 296550d7: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item b9616ad9: R11-D12-tank-ambient-entity: R11-D12-tank-ambient-entity resolved on origin/handoff/audit-r11-roster
NOTE body item 536b58e1: dismissed:earlier rounds' evidence records stay as written
NOTE body item 305527aa: dismissed:the fire prompt's pin is the later instruction
NOTE body item 44b8a2e1: dismissed:harness limit, not a repository defect
CARRY-AUDIT: 6 finding item(s): 6 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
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

FIGURES: 14 resolved, 0 not verified, 0 refused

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


## Review scope: delta (later round over the reviewed head c473240c6d177cc8b06591258427b2c63a450148)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at c473240c6d177cc8b06591258427b2c63a450148
Fix review: merge c473240c6d177cc8b06591258427b2c63a450148

bus-nonce: 81513aba62bdcae732bcf082a1686c14
pending-ci: gate

Round: sixth review of #4154, a later round over the reviewed head 3aa5b90e179823deefffdde8253a921d80c270fe (delta scope, fix-review.md step 12). The previous verdict was merge at 3aa5b90e. The PR's own code diff is unchanged apart from one translation commit, so no re-cut is owed for the code.

## Evidence

- RESULT head: the live REST head `pulls/4154 .head.sha` is c473240c6d177cc8b06591258427b2c63a450148, the dispatched head (ev/HEAD.txt). `review_carry.py 3aa5b90e c473240c` prints FRESH-REVIEW because own commit 924e6637 changes the branch's content. So I reviewed the delta. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT delta: the own three-dot diff at 3aa5b90e (base 3fe682eb) and at c473240c (base fdb191b0) differ in two ways (ev/own-diff-delta.txt). First, 924e6637 adds `buffer_room_temp_entity` data and data_description to da.json, fi.json and nb.json, and the card's `health.input_buffer_room_temp_entity` for fi, nb and da. Second, the tests/structure_budgets.json baselines moved with main: class_excess_loc 16963->16964 and module_excess_loc 21538->21553, so the raise stays +1 and +15; max_class_loc 7568->7563, so it stays -5. Main #4192 added the da, fi and nb languages, so this commit closes the language set: all 6 translations and strings.json carry the key twice, and the card carries the label in all 6 languages (ev/lang_coverage.txt).
- RESULT merge resolution: `git merge-tree --write-tree 924e6637 fdb191b0` exits 0 with `LEDGER-MERGE: resolved` for structure_budgets.json and closures.json and `MERGE-CLAIM: resolved` for claimed_drift.txt. Its tree is byte-identical to the head's tree (empty `git diff`), so the two hand merges (cad96f19, c473240c) add nothing beyond the drivers' resolution (ev/merge_tree.txt).
- RESULT widening (step 12): main's production delta 3fe682eb..fdb191b0 touches config_flow.py, coordinator.py, topology.py, store.py and 11 other files under custom_components/. Its only changed lines naming `tank_room|buffer_room|_buffer_charge_ceiling|ua_tank` are da/fi/nb `tank_room_temperature` strings. The `tank_room|buffer_room` reader lines under custom_components/*.py are identical at 3aa5b90e and at c473240c: same md5 over the line texts and the same per-file counts (ev/widening.txt). No widening is owed.
- RESULT mutation (step 1) on the delta: deleting the da.json `buffer_room_temp_entity` data line makes tests/entities.py fail `da.json has exactly strings.json's keys` and `every flow field has a label ... in da.json`, which is the reason the commit states (ev/entities_mut_da.log against ev/entities_head.log). Deleting the fi card label makes tests/card.mjs fail 3 checks: `fi: missing health.input_buffer_room_temp_entity`, its planted control, and UX-HEALTH A for fi (ev/card_mut_fi.log). At the head, tests/card.mjs prints `ALL CARD CHECKS PASSED`. The mutation proof of the code stands from d1863a2e and 663a1805 over the same own code diff.
- RESULT checks at head (ev/checks_head.txt): tests/features_model.py `ALL 172 FEATURE CHECKS (MODEL SEAM) PASSED`; tests/features_inputs.py `ALL 52 FEATURE CHECKS (inputs) PASSED`; tests/structure.py `STRUCTURE RATCHET PASSED`. `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT merge (step 13): `git merge-tree --write-tree origin/main c473240c` exits 0 against origin/main c2661b83 (ev/merge_tree.txt).
- RESULT version (step 5): the delta does not touch VERSION, manifest.json or RELEASE_NOTES.md.
- RESULT D12 matrix, goldens and budget-raise payments: judged at earlier heads over the same own code diff, and unchanged by a translation-only delta. The language axis is now complete (see above).
- RESULT reds at head (step 11, ev/checks_live.txt, ev/owed_reds.txt): `tests / fast (3.14, 2/4)` is red. Its only real failures are 4 tests/entities.py checks: `tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records`, and three null controls that carry the same message (ev/fast2_tail.txt). My local run at the head reproduces it: `4 of 3073 ENTITY CHECKS FAILED`, the same checks (ev/entities_head.log). The red is inherited, not the PR's. main fdb191b0, this head's main parent, already has 106245 lines against 106244, and main's own `tests / fast (3.14, 2/4)` is red there (ev/main_checks.txt). The same holds at origin/main c2661b83. The PR's own three-dot diff on tests/features.py is +5/-5 (net 0), and it does not touch features_frozen_budgets.json. `tests / replay` and `tests / nightly-status` are red and are outside the owed set. `budget-raise-gate` is red: that is the raise's owner-approval point, which follows this verdict.
- RESULT CI wait: classify polled from 06:41Z to 07:10Z and printed `WAIT c473240c6d177cc8b06591258427b2c63a450148 pending: gate red: none` throughout (ev/classify_log.txt). Classify does not count the inherited fast 2/4 red as the PR's.
- review_packet.py refused `head-ready` because classify was unreadable through GraphQL (HTTP 403 in this session). I read the live checks through REST and ran classify directly.

## Findings

- Note: inherited-red: main fdb191b0 and c2661b83 are red on `tests / fast (3.14, 2/4)`. tests/features.py has 106245 lines, above the frozen 106244, and the line comes in with main's own merges, not this PR. The head stays red on that context until main is repaired and merged in. Carry: dismissed: main's own red, outside this PR's diff; the orchestrator's repair of main owns it

## Delta diff: git diff c473240c6d177cc8b06591258427b2c63a450148 b02e4ceab2b51281f65d295282629b902233273e
diff --git a/.github/workflows/dependency-graph.yml b/.github/workflows/dependency-graph.yml
index f135bd7d72..b4cf4abfc2 100644
--- a/.github/workflows/dependency-graph.yml
+++ b/.github/workflows/dependency-graph.yml
@@ -17,6 +17,14 @@ name: Dependency graph
 #   (pip, npm, actions); red when the graph and the tree differ. The alerts
 #   arm is a seat's (`depgraph.py check --repo`): GITHUB_TOKEN cannot read
 #   Dependabot alerts.
+# * the daily run submits too, after check has read the graph (r11-hotfix-
+#   depgraph-stale). A push event is delivered once: merge 084d325e
+#   (2026-12-07 19:12Z), the only lock-touching push of that week, started no
+#   run of this file while every other push workflow at it ended
+#   startup_failure, so the graph kept the 2026-11-30 snapshot and check was
+#   red from 12-08 on. Submitting daily bounds a lost push to one red check,
+#   repaired in the same run; check runs first so it still measures what the
+#   last submission left.
 #
 # A push by GITHUB_TOKEN triggers no workflow, but every merge to main is
 # pushed by an account or an App (dependabot-automerge.yml arms auto-merge
@@ -41,42 +49,43 @@ concurrency:
   cancel-in-progress: false
 
 jobs:
-  submit:
-    if: github.event_name != 'schedule'
+  check:
+    if: github.event_name == 'schedule'
     runs-on: ubuntu-latest
     timeout-minutes: 5
     permissions:
-      contents: write
+      contents: read
     steps:
       - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
         with:
           persist-credentials: false
 
-      - name: Submit the pip locks' snapshot
+      - name: Refuse a dependency graph that differs from the tree's pins
         env:
           GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
         run: |
           set -euo pipefail
-          python3 -I tools/pr/depgraph.py snapshot --sha "$GITHUB_SHA" --ref "$GITHUB_REF" \
-            --job-id "$GITHUB_RUN_ID" > "$RUNNER_TEMP/snapshot.json"
-          gh api -X POST "repos/${GITHUB_REPOSITORY}/dependency-graph/snapshots" \
-            --input "$RUNNER_TEMP/snapshot.json"
+          gh api "repos/${GITHUB_REPOSITORY}/dependency-graph/sbom" > "$RUNNER_TEMP/sbom.json"
+          python3 -I tools/pr/depgraph.py check --sbom "$RUNNER_TEMP/sbom.json"
 
-  check:
-    if: github.event_name == 'schedule'
+  submit:
+    needs: check
+    if: ${{ !cancelled() }}
     runs-on: ubuntu-latest
     timeout-minutes: 5
     permissions:
-      contents: read
+      contents: write
     steps:
       - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
         with:
           persist-credentials: false
 
-      - name: Refuse a dependency graph that differs from the tree's pins
+      - name: Submit the pip locks' snapshot
         env:
           GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
         run: |
           set -euo pipefail
-          gh api "repos/${GITHUB_REPOSITORY}/dependency-graph/sbom" > "$RUNNER_TEMP/sbom.json"
-          python3 -I tools/pr/depgraph.py check --sbom "$RUNNER_TEMP/sbom.json"
+          python3 -I tools/pr/depgraph.py snapshot --sha "$GITHUB_SHA" --ref "$GITHUB_REF" \
+            --job-id "$GITHUB_RUN_ID" > "$RUNNER_TEMP/snapshot.json"
+          gh api -X POST "repos/${GITHUB_REPOSITORY}/dependency-graph/snapshots" \
+            --input "$RUNNER_TEMP/snapshot.json"
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index 8c82efe618..175e075ee4 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,46 @@
+## v10.4.0
+
+**Minor stamp: 3 merges since v10.3.1: the optimizer carries a priced second heat source (the first part of the hybrid-source request, #4001), a refused system-identification cause shown in the user's language, and the feature tests back under their frozen size.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4202 Hybrid heat source, part 2: the optimizer's forecast and horizon carry a priced second source and its fuel cost per kWh of heat; a step with no finite, non-negative cost gives that source no capacity. External-heat readings take the value the input reader already converted. The source is not yet offered in the configuration; later parts add it.
+- #4219 The refused system-identification cause is shown in the user's language instead of English.
+
+### Evidence, tests and tooling
+
+- #4238 `tests/features.py` is back under its frozen line budget, clearing main's red.
+
+## v10.3.1
+
+**Patch stamp: 16 merges since v10.3.0: Finnish, Norwegian and Danish translations, store loaders that drop one bad record instead of a whole month, a non-store buffer named for what it is, and the lower-floor learner gated on an indoor sensor.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4192 Finnish, Norwegian (bokmål) and Danish translations: `fi.json`, `nb.json` and `da.json` carry every `strings.json` key, and the narrative, preset warning and topology texts gain the three languages.
+- #4221 The store loaders drop a single malformed record and keep its container: one bad ledger line no longer quarantines its whole month.
+- #4211 A buffer that is not a store is named "System water" in the text summary and the other views that apply the `buffer.is_store` rule.
+- #4216 The lower-floor learner no longer learns without an indoor sensor, where the replay coupled its prediction to a stand-in upper zone.
+- #4232 `silent_mode.py`'s step-cap guard is pinned by tests that see a moved bound.
+- #4233 `config_flow.py`'s mutation sites are killed and pinned; an unused options-flow view is removed.
+
+### Evidence, tests and tooling
+
+- #4229 Root cause of main's closures red on `verify_eight.py`.
+- #4230 `verify_eight.py` joins `tests/entities.py`'s recorded closure.
+- #4227 CI absorbs main's measured self-test reads.
+- #4212 Instrument self-tests read their own caps, not the live ledger.
+- #4130 Every mutation survivor is routed to a classification.
+- #4208 The nightly coil-wood checks pair the published build by identity.
+- #4164 The documentation is brought to the code.
+- #4236 Roster: R11-D4-WHATIF-REFUSED-TEXT landed.
+- #4139 Site dependency: mermaid 12.3.0 to 12.4.1.
+- #4141 Test dependency: playwright 1.65.1 to 1.65.2.
+
 ## v10.3.0
 
 **Minor stamp: 21 merges since v10.2.6: the card's plan chart can show the price of a kWh of heat per step (outside request #4167), an optional house-circuit flow meter, firewood's cost subtracted from the saving, and fixes for idle-draw learning and installs without indoor readings; the rest is plan page, CI and tooling.**
diff --git a/VERSION b/VERSION
index 0719d81025..816c0711af 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.3.0
+10.4.0
diff --git a/custom_components/heatpump_optimizer/button.py b/custom_components/heatpump_optimizer/button.py
index 8bc7166ac7..cb27188d77 100644
--- a/custom_components/heatpump_optimizer/button.py
+++ b/custom_components/heatpump_optimizer/button.py
@@ -179,8 +179,8 @@ class SystemIdentificationButton(_OptimizerButtonBase):
             raise ServiceValidationError(
                 f"System identification was not armed for {self._entry.entry_id}: {refused}",
                 translation_domain=DOMAIN,
-                translation_key="system_identification_not_armed",
-                translation_placeholders={"entry_ids": self._entry.entry_id, "reason": refused},
+                translation_key=f"system_identification_not_armed_{refused.key}",
+                translation_placeholders={"entry_ids": self._entry.entry_id, **refused.values},
             )
 
 
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 0cd7584f37..3ded604f68 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1985,6 +1985,10 @@ INPUT_PLAUSIBLE_RANGE_C: Final = {
     CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: WATER_RANGE_C,
     CONF_EXTERNAL_HEAT_ENTITY: FLUE_RANGE_C,
 }
+#: Slots offered for a quantity other than a temperature. Their window gates
+#: a temperature or a unitless reading only. A boiler power sensor at 12000 W
+#: in the external-heat slot is a reading, not a fault code (#4001).
+INPUT_RANGE_TEMPERATURE_ONLY: Final = frozenset({CONF_EXTERNAL_HEAT_ENTITY})
 
 
 # --- Entity families (N-name-sort barrier, #1760) ---------------------------
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 4e93d61cd2..740f88a4e5 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -5135,7 +5135,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         probe = reader.read(CONF_EXTERNAL_HEAT_ENTITY)
         if probe.ok and probe.value is not None:
             self._external_probe_stale_warned = False
-            return probe.value > 30.0
+            return extheat.reading_of(probe.value, probe.unit)
         if probe.stale:
             # Warned once per outage, not once per cycle: a probe that has
             # gone quiet stays quiet, and a line every five minutes for days
@@ -10783,7 +10783,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     def system_identification_active(self) -> bool:
         return self._sysid.active
 
-    def arm_system_identification(self, sweep: bool = False) -> str | None:
+    def arm_system_identification(self, sweep: bool = False) -> sysid.ArmCause | None:
         """Arm an experiment for the next suitable moment (``sweep``: the sweep button's); why not, else ``None``."""
         ctx = getattr(self, "_ctx", self)
         return sysid.arm_refusal(
diff --git a/custom_components/heatpump_optimizer/external_heat.py b/custom_components/heatpump_optimizer/external_heat.py
index 097854f47e..9cbc2620a9 100644
--- a/custom_components/heatpump_optimizer/external_heat.py
+++ b/custom_components/heatpump_optimizer/external_heat.py
@@ -26,13 +26,16 @@ from __future__ import annotations
 import logging
 from dataclasses import dataclass, field
 from datetime import datetime
+from typing import Any
 
 from .drift import utc_elapsed_seconds
 from .const import (
     EXTERNAL_HEAT_FORECAST_MAX_HOURS,
+    TEMPERATURE_UNIT_TO_C,
     WATER_SPECIFIC_HEAT,
     WOOD_TANK_MIN_MARGIN,
 )
+from .inputs import normalize_power_kw
 from .payload import ExternalHeat, ExternalHeatView
 from .pump_signals import PumpSignals
 
@@ -44,6 +47,35 @@ _LOGGER = logging.getLogger(__name__)
 _NO_MIX = "valve outlet hotter than the wood tank top"
 
 
+#: A flue probe above this reads a fire burning, degC.
+EXTERNAL_HEAT_FLUE_ON_C = 30.0
+#: A power sensor in the slot reads "on" above this, kW: over a boiler's
+#: reported standby draw (31 W, #4001), under any firing boiler's minimum
+#: modulation.
+EXTERNAL_HEAT_POWER_ON_KW = 0.1
+
+
+def reading_of(value: float, unit: Any) -> bool | None:
+    """The external-heat slot's number read as on/off by its unit (#4001,
+    Markus8510), ``None`` where the unit names nothing this slot can read.
+
+    ``value`` is ``InputReader.read``'s, already in model units. A
+    temperature is degC whatever the sensor's unit, and is the flue test. A
+    power unit is converted to kW and reads on above
+    ``EXTERNAL_HEAT_POWER_ON_KW``. No unit reads 1 as on and any other number
+    as a flue probe: a unitless wattage cannot be told from a unitless probe.
+    An energy or other unit is ``None``.
+    """
+    if unit is None:
+        # A 0/1 flag: 0 is off by the flue test too, so only 1 needs a branch.
+        return value == 1.0 or value > EXTERNAL_HEAT_FLUE_ON_C
+    if (unit := str(unit).strip()) in TEMPERATURE_UNIT_TO_C:
+        return value > EXTERNAL_HEAT_FLUE_ON_C
+    # A power unit in kW, or None for an energy or other unit.
+    kw = normalize_power_kw(value, unit)
+    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW
+
+
 def wood_mean_temperature(
     top: float | None, bottom: float | None
 ) -> float | None:
diff --git a/custom_components/heatpump_optimizer/inputs.py b/custom_components/heatpump_optimizer/inputs.py
index 6364665968..f9ca788dbc 100644
--- a/custom_components/heatpump_optimizer/inputs.py
+++ b/custom_components/heatpump_optimizer/inputs.py
@@ -57,6 +57,7 @@ from .const import (
     INPUT_MAX_AGE_MINUTES,
     INPUT_ON_CHANGE_MAX_AGE_MINUTES,
     INPUT_PLAUSIBLE_RANGE_C,
+    INPUT_RANGE_TEMPERATURE_ONLY,
     POWER_UNIT_TO_KW,
     PRICE_ENERGY_TO_KWH,
     PRICE_MAJOR_SYMBOLS,
@@ -127,6 +128,10 @@ class InputReading:
     #: Stale for control, but no Input Problem: a pushed pump flag past its
     #: limit (:data:`PUSHED_FLAG_KEYS`).
     quiet: bool = False
+    #: The state's ``unit_of_measurement`` as ``read`` found it, ``None``
+    #: without one: ``value`` is already in model units, so this names the
+    #: quantity, never a second conversion (#4001).
+    unit: Any = None
 
     @property
     def ok(self) -> bool:
@@ -273,17 +278,24 @@ def state_age(state: Any, now: datetime) -> timedelta | None:
     return now - stamp
 
 
-def plausible_c(key: str, value_c: float) -> bool:
+def plausible_c(key: str, value_c: float, unit: Any = None) -> bool:
     """Whether ``value_c`` lies in the physical window of what ``key`` measures.
 
-    ``True`` for a key with no window. The boundary D1-s5-52 found missing:
+    ``True`` for a key with no window, and for a reading of a slot in
+    :data:`~.const.INPUT_RANGE_TEMPERATURE_ONLY` whose ``unit`` is neither
+    absent nor a temperature: the window is a temperature window (#4001). The boundary D1-s5-52 found missing:
     a DS18B20 reports -127 degC for a lost bus and 85 degC for a power-on
     reset, both finite numbers in the right unit, and ``read`` delivered
     them as measurements to every consumer. See
     :data:`~.const.INPUT_PLAUSIBLE_RANGE_C` for the windows.
     """
     window = INPUT_PLAUSIBLE_RANGE_C.get(key)
-    return window is None or window[0] <= value_c <= window[1]
+    if window is None:
+        return True
+    if (key in INPUT_RANGE_TEMPERATURE_ONLY and unit is not None
+            and str(unit).strip() not in TEMPERATURE_UNIT_TO_C):
+        return True
+    return window[0] <= value_c <= window[1]
 
 
 def max_age_for(
@@ -1216,8 +1228,9 @@ class InputReader:
             return self.health.record(reading)
 
         reading.value = value
+        reading.unit = state_unit(state)
         self._age_gate(reading, state)
-        if not plausible_c(key, value):
+        if not plausible_c(key, value, reading.unit):
             # A sensor fault code is not a measurement at any age: withheld
             # outright, where a stale value stays readable (D1-s5-52).
             reading.value = None
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index c0c7fe7adc..a6f01d576e 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.3.0"
+  "version": "10.4.0"
 }
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 2102e6f2ef..8eb9d234f1 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -116,6 +116,11 @@ from .thermal_model import (
     added_power_for_heat_per_cop_kw,
 )
 from .valve_store import (
+    SecondSource,
+    end_price,
+    fuel_cost,
+    fuel_report,
+    priced_source,
     valve_charge_demand,
     valve_hold_temperature,
     valve_top_draw,
@@ -2678,6 +2683,11 @@ class OptimizationResult:
     # Two-zone trajectories
     upper_temp_trajectory: list[float] = field(default_factory=list)
     lower_temp_trajectory: list[float] = field(default_factory=list)
+    #: The priced second source (#4001): its planned kW per step and the fuel
+    #: it costs over the horizon, money, never in ``predicted_cost``; both
+    #: ``None`` without a source.
+    source_kw_schedule: list[float] | None = None
+    source_fuel_cost: float | None = None
     solar_gain_trajectory: list[float] = field(default_factory=list)
     upper_setpoints: list[float] = field(default_factory=list)
     lower_setpoints: list[float] = field(default_factory=list)
@@ -3092,6 +3102,10 @@ class _Horizon:
     #: and the reference thermostat is granted the same free heat rather than
     #: booking it as savings. ``None`` means none.
     external_heat_kw: np.ndarray | None = None
+    #: The priced source and its cost per kWh of heat per step
+    #: (``valve_store.priced_source``, #4001); ``None`` off.
+    second_source: SecondSource | None = None
+    source_cost: np.ndarray | None = None
     #: Per heat source, its fuel cost per kWh of heat (``ForecastSeries``).
     fuel_sek_per_kwh: Mapping[str, float | None] | None = None
     #: Optional per-step mixing-valve target schedule, fully resolved. Only
@@ -3177,10 +3191,15 @@ class ForecastSeries:
     price_sigma: np.ndarray | None = None
     humidity: np.ndarray | None = None
     external_heat_kw: np.ndarray | None = None
-    #: Per heat source besides the pump, its fuel cost per kWh of heat, which
-    #: the saving subtracts (owner ruling, 2026-12-02) and the objective never
-    #: weighs; a source absent or ``None`` adds none. ``wood_fuel.WOOD_SOURCE``
-    #: is wood's, with ``external_heat_kw`` its planned heat.
+    #: A priced second heat source (R11-OUTSIDE-HYBRID-SOURCE-P2, #4001,
+    #: Markus8510) and its fuel cost per step, money per kWh of heat. The
+    #: source is planned only with a cost; ``None`` is off.
+    second_source: SecondSource | None = None
+    source_cost: np.ndarray | None = None
+    #: Per heat source besides the pump and the priced one (``source_cost``),
+    #: its fuel cost per kWh of heat, which the saving subtracts (owner ruling,
+    #: 2026-12-02) and the objective never weighs; a source absent or ``None``
+    #: adds none. ``wood_fuel.WOOD_SOURCE`` is wood's, ``external_heat_kw`` its heat.
     fuel_sek_per_kwh: Mapping[str, float | None] | None = None
 
 
@@ -3270,6 +3289,7 @@ def _horizon_weather(series: ForecastSeries, n_steps: int) -> WeatherSeries:
         outdoor_temps=series.outdoor_temps[:n_steps], wind_speeds=wind_speeds[:n_steps],
         precipitation=precipitation[:n_steps], solar_radiation=solar_radiation[:n_steps],
         humidity=humidity, external_heat_kw=external_heat_kw,
+        second_source=priced_source(series.second_source, series.source_cost, n_steps)[0],
     )
 
 
@@ -3488,6 +3508,17 @@ def _bought_back(
     return heat_per_cop if law is None else law(heat_per_cop)
 
 
+def _source_capped(
+    row_cost: Callable[[Iterable[float]], float], source_price: float,
+    term_values: Iterable[float],
+) -> float:
+    """One plan's terminal cost, at most the source's price for the heat:
+    the deficit is bought back at the cheaper of the pump and the source
+    (#4001). Both twins run it per row, so they agree bit for bit."""
+    values = list(term_values)
+    return min(row_cost(values), source_price * sum(values))
+
+
 def _terminal_row_cost(
     refill_price: float,
     cop_end: float,
@@ -3750,6 +3781,7 @@ class HeatPumpOptimizer:
         temp_min_bounds: np.ndarray,
         temp_max_bounds: np.ndarray,
         comfort_band: np.ndarray,
+        fuel_cost_of: Callable[[np.ndarray], float] | None = None,
     ) -> np.ndarray:
         """The batched objective's cost half: every term, once per batch (#948).
 
@@ -3773,10 +3805,13 @@ class HeatPumpOptimizer:
             traj["room"], traj["upper"], traj["lower"],
             comfort_targets, temp_min_bounds, temp_max_bounds, comfort_band,
         )
+        energy = energy_cost_of(grid_power) * weight
+        if fuel_cost_of is not None:  # per row, the scalar objective's own function (#4001)
+            energy = energy + np.array([fuel_cost_of(row) for row in traj["source"]]) * weight
         # ``np.asarray`` on the sum is a no-op view: it types the value
         # without touching a bit of it.
         return np.asarray(
-            energy_cost_of(grid_power) * weight
+            energy
             + penalty
             + comfort_cost
             + level_cost * weight
@@ -3821,6 +3856,7 @@ class HeatPumpOptimizer:
         outdoor_temps: np.ndarray,
         solar_gains: np.ndarray | None = None,
         humidity: np.ndarray | None = None,
+        source_price: float | None = None,
     ) -> tuple[Callable[..., float], Callable[[dict[str, np.ndarray]], np.ndarray]]:
         """Price the heat the plan leaves unstored at the end of the horizon.
 
@@ -3847,6 +3883,8 @@ class HeatPumpOptimizer:
 
         The shortfall is priced against the same reference the savings
         settle-up uses — the 25th-percentile price and the mean-outdoor COP,
+        capped at ``source_price``, a priced source's cost per kWh of heat
+        at the last step (``valve_store.end_price``, #4001) —
         exactly as ``_deferred_energy_cost`` prices it — so the plan and the
         reported savings agree. Scaled by ``price_weight`` because the energy
         term is: an unscaled terminal cost at a non-default weight changes the
@@ -3917,6 +3955,9 @@ class HeatPumpOptimizer:
             refill_price, cop_end, cop_buffer, stores,
             _refill_law(params, len(prices), self.config.dt_hours),
         )
+        if source_price is not None:
+            row_cost = partial(
+                _source_capped, row_cost, source_price * self.config.price_weight)
 
         def cost(
             room_temps: np.ndarray,
@@ -4007,6 +4048,7 @@ class HeatPumpOptimizer:
         """Per-zone setpoints implied by a power schedule.
 
         Empty in single-zone mode, where there is only one setpoint series.
+        Both zones map the one power schedule onto [min_temp, max_temp].
         """
         if not self.model.params.two_zone_enabled:
             return [], []
@@ -4018,9 +4060,7 @@ class HeatPumpOptimizer:
         for value in power:
             p_norm = _power_fraction(value, self.model.params)
             upper.append(round(float(self.config.min_temp + p_norm * span), 1))
-            lower.append(
-                round(float(self.config.min_temp + p_norm * (span + 1.0)), 1)
-            )
+            lower.append(upper[-1])
         return upper, lower
 
     def _build_result(
@@ -4048,6 +4088,7 @@ class HeatPumpOptimizer:
         dhw_ready: np.ndarray | None = None,
         dhw_legionella_step: int | None = None,
         dhw_floors: np.ndarray | None = None,
+        source_kw: np.ndarray | None = None,
     ) -> OptimizationResult:
         """Assemble the result both solve paths return, once, so the two cannot
         diverge; what is specific to hot water arrives through the optional
@@ -4065,6 +4106,7 @@ class HeatPumpOptimizer:
         grid = self._grid_report(total_power, baseline_load, h.dt, h.start_time, h.compressor_running)
         upper_setpoints, lower_setpoints = self._zone_setpoints(space_power)
         room = upper_temps if self.model.params.two_zone_enabled else room_temps
+        source_report = fuel_report(h.source_cost, source_kw, h.dt)
 
         return OptimizationResult(
             power_schedule=space_power.tolist(),
@@ -4095,6 +4137,7 @@ class HeatPumpOptimizer:
             ),
             upper_temp_trajectory=upper_temps.tolist(),
             lower_temp_trajectory=lower_temps.tolist(),
+            source_kw_schedule=source_report[0], source_fuel_cost=source_report[1],
             solar_gain_trajectory=[
                 self.model.compute_solar_gain(sr) for sr in h.solar_radiation
             ],
@@ -4670,6 +4713,8 @@ class HeatPumpOptimizer:
                 power_caps=power_caps,
                 power_caps_extra=caps_extra_arr,
                 external_heat_kw=external_heat_kw,
+                second_source=weather.second_source,
+                source_cost=priced_source(series.second_source, series.source_cost, n_steps)[1],
                 fuel_sek_per_kwh=series.fuel_sek_per_kwh,
                 valve_targets=valve_targets,
                 humidity=humidity,
@@ -5503,8 +5548,8 @@ class HeatPumpOptimizer:
         # a fixed quadratic penalty.
         comfort_band = np.maximum(comfort_targets - temp_min_bounds, 1.0)
         terminal_cost, terminal_cost_batch = self._terminal_cost(
-            prices, outdoor_temps, h.solar_gains, h.humidity
-        )
+            prices, outdoor_temps, h.solar_gains, h.humidity, end_price(h.second_source, h.source_cost))
+        fuel_cost_of = None if h.source_cost is None else partial(fuel_cost, h.source_cost, dt=dt)
         capacity, capacity_batch = self._grid_terms(h.n_steps, dt, h.start_time)
         energy_cost_of = self._energy_cost_fn(prices, dt)
         start_cost, switch_cost = _start_cost_fn(self, h.compressor_running), _switch_cost_fn(self)
@@ -5529,7 +5574,7 @@ class HeatPumpOptimizer:
             """Compute the total cost with predictive weather anticipation."""
             space_power, dhw_plan_power, heat_power = _shipped_and_received(
                 self, space_power, dhw_plan_power, avail, descent)
-            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _, _ = (
+            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _, source_kw = (
                 _space_traj(heat_power, buffer_exo_kw)
             )
 
@@ -5545,9 +5590,9 @@ class HeatPumpOptimizer:
             # Electricity cost, piecewise in PV surplus. ``float()`` is
             # identity on the 1-D branch's return and states it.
             drawn = combined if heat_power is space_power else heat_power + (0.0 if dhw_plan_power is None else dhw_plan_power)
-            energy_cost = (
-                float(energy_cost_of(drawn)) * self.config.price_weight
-            )
+            energy_cost = float(energy_cost_of(drawn)) * self.config.price_weight
+            if fuel_cost_of is not None:  # inside the objective both arms score (#4001)
+                energy_cost = energy_cost + fuel_cost_of(source_kw) * self.config.price_weight
 
             penalty, comfort_cost = self._comfort_terms(
                 room_temps, upper_temps, lower_temps,
@@ -5620,6 +5665,7 @@ class HeatPumpOptimizer:
                 temp_min_bounds=temp_min_bounds,
                 temp_max_bounds=temp_max_bounds,
                 comfort_band=comfort_band,
+                fuel_cost_of=fuel_cost_of,
             )
 
         return (
@@ -5750,7 +5796,7 @@ class HeatPumpOptimizer:
             buffer_temps,
             _,
             wood_temps,
-            _,
+            source_kw,
         ) = _space_traj(_shipped_and_received(self, optimal_power, None, None)[2])
         # The achieved objective, for candidate comparison across valve
         # schedules. One extra evaluation, robust on the failure path too.
@@ -5764,11 +5810,7 @@ class HeatPumpOptimizer:
         predicted_cost = float(paid_cost_of(optimal_power))
 
         optimized_end = self._replay_end_state(
-            initial_state, optimal_power, outdoor_temps, wind_speeds,
-            precipitation, solar_radiation, dt,
-            external_heat_kw=h.external_heat_kw,
-            valve_targets=h.valve_targets, humidity=h.humidity,
-        )
+            initial_state, optimal_power, weather, dt, valve_targets=h.valve_targets)
         deferred_cost = self._settle_horizon(
             h, weather, comfort_targets, _sharing_wood_side(baseline_end, optimized_end), optimized_end, baseline_cost,
         )
@@ -5799,6 +5841,7 @@ class HeatPumpOptimizer:
             deferred_cost=deferred_cost,
             fuel_cost=fuel_cost,
             baseline_power=baseline_power,
+            source_kw=source_kw,
         )
 
     # ------------------------------------------------------------------
@@ -6004,7 +6047,7 @@ class HeatPumpOptimizer:
         shipped = _lowest_arm(self, arm_through, h.branch_descents)
         optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
         published_end, achieved_objective = shipped.end, shipped.objective_value
-        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps, _ = shipped.walk
+        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps, source_kw = shipped.walk
 
         # Baseline cost. The reference holds the comfort schedule, not the comfort the plan
         # delivered (#2255): the baseline must not move with the plan's start.
@@ -6072,6 +6115,7 @@ class HeatPumpOptimizer:
             dhw_ready=dhw_ready_temps,
             dhw_legionella_step=dhw_plan.legionella_step,
             dhw_floors=dhw_floor_temps,
+            source_kw=source_kw,
             predictive_info={
                 "dhw_peak_usage_hours": [
                     int(step_hours[idx]) % 24
@@ -6559,14 +6603,9 @@ class HeatPumpOptimizer:
         self,
         initial_state: ThermalState,
         power_schedule: np.ndarray,
-        outdoor_temps: np.ndarray,
-        wind_speeds: np.ndarray,
-        precipitation: np.ndarray,
-        solar_radiation: np.ndarray,
+        weather: WeatherSeries,
         dt: float,
-        external_heat_kw: np.ndarray | None = None,
         valve_targets: np.ndarray | None = None,
-        humidity: np.ndarray | None = None,
     ) -> ThermalState:
         """Final state after running a power schedule through the model.
 
@@ -6574,7 +6613,12 @@ class HeatPumpOptimizer:
         state rebuilt from them silently falls back to defaults for the zone and
         buffer temperatures. Replaying the schedule keeps every part of the
         state consistent with the model in both single and two-zone mode.
+        ``weather`` is the plan's, its free heat and priced source included.
         """
+        outdoor_temps, external_heat_kw, humidity, second_source = (
+            weather.outdoor_temps, weather.external_heat_kw, weather.humidity, weather.second_source)
+        wind_speeds, precipitation, solar_radiation = weather_or_calm(
+            len(power_schedule), weather.wind_speeds, weather.precipitation, weather.solar_radiation)
         state = initial_state
         for i in range(len(power_schedule)):
             state = self.model.simulate_step(
@@ -6591,6 +6635,7 @@ class HeatPumpOptimizer:
                     else None
                 ),
                 humidity=_step_humidity(humidity, i),
+                source=None if second_source is None else second_source.at(i),
             )
         return state
 
diff --git a/custom_components/heatpump_optimizer/silent_mode.py b/custom_components/heatpump_optimizer/silent_mode.py
index b645198f1e..aa13c75796 100644
--- a/custom_components/heatpump_optimizer/silent_mode.py
+++ b/custom_components/heatpump_optimizer/silent_mode.py
@@ -71,6 +71,8 @@ def caps(
     weekday when the spec names days. Inside a window the ceiling is
     ``max(fraction, CAPACITY_FLOOR_FRACTION) * p_max``; outside it, nameplate.
     """
+    # An early-out before the step walk: a fraction of 1.0, a zero nameplate or
+    # an empty horizon would cap nothing anyway; a negative horizon would raise.
     if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:
         return None
     if not windows and weekly is None:
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 2ce6ec1cb7..01978ab5bc 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "System identification is turned off for {entry_ids}: turn on \"Allow a one-off measurement experiment\" in the options to arm it"
     },
-    "system_identification_not_armed": {
-      "message": "System identification was not armed for {entry_ids}: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "System identification was not armed for {entry_ids}: an experiment is already armed or running"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "System identification was not armed for {entry_ids}: no metered flow set-point to sweep"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "System identification was not armed for {entry_ids}: the configured power band is too narrow to sweep"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "System identification was not armed for {entry_ids}: slab constants not configured; the two-state slab fit cannot be seeded on this plant"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "System identification was not armed for {entry_ids}: the experiment cannot be armed now"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "System identification was not armed for {entry_ids}: house already converged, and no metered flow set-point to probe the ceiling on"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "System identification was not armed for {entry_ids}: ran {fit_days} days ago; waiting for the {fit_min_days} day minimum, and no metered flow set-point to probe the ceiling on"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "System identification was not armed for {entry_ids}: house already converged; the ceiling probe ran {probe_days} days ago, waiting for the {probe_min_days} day minimum"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "System identification was not armed for {entry_ids}: ran {fit_days} days ago; waiting for the {fit_min_days} day minimum; the ceiling probe ran {probe_days} days ago, waiting for the {probe_min_days} day minimum"
     },
     "simulate_plan_failed": {
       "message": "The what-if simulation could not run for {entry_ids}"
diff --git a/custom_components/heatpump_optimizer/sysid.py b/custom_components/heatpump_optimizer/sysid.py
index b081297b39..d8da230530 100644
--- a/custom_components/heatpump_optimizer/sysid.py
+++ b/custom_components/heatpump_optimizer/sysid.py
@@ -65,16 +65,10 @@ PHASE_DONE = "done"
 PHASE_ABORTED = "aborted"
 
 #: The comfort allowance a default install gives the experiment, and the
-#: reference the confidence scores the achieved excursion against.
-#:
-#: It is a DESIGN constant on purpose. Scoring the achieved excursion against
-#: the *configured* bound (v6.3.3) made the confidence fall when the bound was
-#: widened: the same finished experiment, having gathered strictly more
-#: information, scored less because its allowance was larger. That inverted
-#: the whole point of the factor and shut the gate on every install that lifts
-#: the bound (D7-01's own positive control went from 4 of 8 admitted to 0 of
-#: 8). Against a fixed reference the factor is monotone in the excursion the
-#: room actually made, which is what identifiability depends on.
+#: reference the confidence scores the achieved excursion against. A DESIGN
+#: constant (D7-01): against the configured bound, an install that widens it
+#: would score the same experiment lower; against a fixed reference the factor
+#: is monotone in the excursion the room made, which identifiability rests on.
 DEFAULT_MAX_EXCURSION_C = 0.8
 
 #: How far under the allowance a two-zone step is sized (#1524). The sensor
@@ -654,13 +648,8 @@ def slab_mode_identifiability(params: ThermalParameters) -> tuple[bool, str]:
     recorded thermal power, so a slab-room fast mode slower than the
     protocol's shortest phase is MODELLED rather than required to settle.
     The one-state regression's predicate (``FAST_MODE_SETTLE_TAUS``) is not
-    this gate's requirement. Pricing the arm/adopt gate with it refused
-    every plant the integration ships — tau_fast 0.94-3.72 h against the
-    0.33 h bound is 0 of 360 preset-answer combinations, 0 of 80 derivable
-    presets, the item-18 button inert on every install the tree can produce
-    (finding #1329). That predicate lives where it is needed instead: the
-    cadence-gap fallback that would otherwise hand a slow-slab plant to the
-    one-state regression (:func:`slab_mode_one_state_identifiability`).
+    this gate's requirement (#1329): it gates the cadence-gap fallback
+    instead (:func:`slab_mode_one_state_identifiability`).
 
     What remains at arm time is the two-state rollout's own precondition:
     the configured ``(C_s, k_s)`` pair must be non-degenerate, or the fit
@@ -672,10 +661,7 @@ def slab_mode_identifiability(params: ThermalParameters) -> tuple[bool, str]:
     c_s = float(params.slab_thermal_mass)
     k_s = float(params.slab_heat_transfer)
     if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):
-        return False, (
-            "slab constants not configured; the two-state slab fit cannot "
-            "be seeded on this plant"
-        )
+        return False, ArmCause("slab_unconfigured")
     return True, "ok"
 
 
@@ -684,9 +670,7 @@ def slab_mode_one_state_identifiability(
 ) -> tuple[bool, str]:
     """Whether the ONE-STATE regression can read this plant (#991/#942).
 
-    The predicate #991 introduced, moved off the arm/adopt gate by #1329 --
-    which prices the two-state fit that actually runs there -- and kept at
-    its one remaining consumer: :meth:`SystemIdentification.identify_slab`'s
+    Its one consumer is :meth:`SystemIdentification.identify_slab`'s
     cadence-gap fallback, which reroutes to the one-state regression.
 
     The plant the optimizer simulates is two-state: heat lands in the slab
@@ -697,11 +681,9 @@ def slab_mode_one_state_identifiability(
     mode that cannot settle within the SHORTEST phase is still visibly
     two-state everywhere the fit looks — the relax rows carry slab
     discharge that a one-state model can only explain with a negative UA,
-    which is what the sign guards refuse. On every preset this integration
-    ships tau_fast = C_r·C_s/((C_r+C_s)·k_s) is 0.9–3.7 h against a
-    shortest phase of 1 h, so this predicate refuses them all — the right
-    answer for the ONE-STATE fit, and the reason it no longer gates the
-    two-state one.
+    which is what the sign guards refuse. Every shipped preset's tau_fast =
+    C_r·C_s/((C_r+C_s)·k_s) is 0.9–3.7 h against a 1 h shortest phase, so
+    this refuses them all, rightly for the ONE-STATE fit.
     """
     window = config.settle_hours + config.step_hours + config.relax_hours
     settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)
@@ -1356,7 +1338,45 @@ def night_gains_prior_kw(plant: ThermalParameters, config: SysIdConfig) -> float
     ]))
 
 
-def _probe_waits(probe: DrawRange, probe_run: datetime | None, now_s: float) -> str | None:
+#: Each part of an arm's cause, in English (R11-SEAM-REASON-TEXT-SPLICE).
+_ARM_CAUSE_TEXT = {
+    "converged": "house already converged",
+    "fit_recent": "ran {fit_days} days ago; waiting for the {fit_min_days} day minimum",
+    "probe_recent": "the ceiling probe ran {probe_days} days ago, waiting for the {probe_min_days} day minimum",
+    "running": "an experiment is already armed or running",
+    "sweep_no_flow": "no metered flow set-point to sweep",
+    "sweep_narrow": "the configured power band is too narrow to sweep",
+    "slab_unconfigured": "slab constants not configured; the two-state slab fit cannot be seeded on this plant",
+    "cannot_arm": "the experiment cannot be armed now",
+    "disabled": "disabled",
+}
+#: ``armable``'s composite refusals: a refused fit, and why the probe cannot run instead.
+_NO_FLOW = "no metered flow set-point to probe the ceiling on"
+_ARM_CAUSE_TEXT.update({f"{fit}_{probe}": _ARM_CAUSE_TEXT[fit] + sep + text for fit in ("converged", "fit_recent")
+                        for probe, sep, text in (("no_flow", ", and ", _NO_FLOW),
+                                                 ("probe_recent", "; ", _ARM_CAUSE_TEXT["probe_recent"]))})
+#: ``arm_refusal``'s causes, each translated as ``system_identification_not_armed_<key>``.
+ARM_REFUSAL_KEYS = ("running", "sweep_no_flow", "sweep_narrow", "slab_unconfigured", "cannot_arm", "converged_no_flow",
+                    "fit_recent_no_flow", "converged_probe_recent", "fit_recent_probe_recent")
+
+
+class ArmCause(str):
+    """Why an arm waits or was refused, in the English the result and log carry, keyed (``key``,
+    ``values``) so a press raises it in the user's language, as ``DHWWindowError.reason`` does."""
+
+    key: str
+    values: dict[str, str]
+
+    def __new__(cls, key: str, **values: str) -> ArmCause:
+        cause = super().__new__(cls, _ARM_CAUSE_TEXT[key].format(**values))
+        cause.key, cause.values = key, values
+        return cause
+
+    def __getnewargs_ex__(self) -> tuple[tuple[str], dict[str, str]]:  # a copy or pickle rebuilds from the key
+        return (self.key,), dict(self.values)
+
+
+def _probe_waits(probe: DrawRange, probe_run: datetime | None, now_s: float) -> ArmCause | None:
     """Why the ceiling probe's clock refuses a run now, or ``None``.
 
     The clock is the store's newest PROBE sample, which persists, or the
@@ -1372,7 +1392,7 @@ def _probe_waits(probe: DrawRange, probe_run: datetime | None, now_s: float) ->
     if since is None or (now_s - since) / 86400.0 >= wait:
         return None
     days = (now_s - since) / 86400.0
-    return f"the ceiling probe ran {days:.1f} days ago, waiting for the {wait:.0f} day minimum"
+    return ArmCause("probe_recent", probe_days=f"{days:.1f}", probe_min_days=f"{wait:.0f}")
 
 
 def armable(
@@ -1397,8 +1417,7 @@ def armable(
     Otherwise the ceiling probe first where the pump's top is unlearned and
     the probe's clock allows (R10-DRAW-MAP-EVIDENCE [CE] 2, owner ruling
     2026-11-14). The learned top sets every plan's booked level. The fit only
-    refines the house. An unconverged house used to keep the probe from
-    ever running. Then the fit while the house learner is unconverged and its
+    refines the house. Then the fit while the house learner is unconverged and its
     own clock allows; then the probe on its clock (``_probe_waits``). An
     install that cannot probe arms as it always did.
 
@@ -1415,30 +1434,30 @@ def armable(
     if why is None:
         return KIND_FIT, waits or ""
     if probe is None:
-        return None, f"{why}, and no metered flow set-point to probe the ceiling on"
+        return None, ArmCause(f"{why.key}_no_flow", **why.values)
     if waits is not None:
-        return None, f"{why}; {waits}"
+        return None, ArmCause(f"{why.key}_{waits.key}", **why.values, **waits.values)
     return KIND_PROBE, ""
 
 
-def _fit_waits(cfg: SysIdConfig, now: datetime, last_run: datetime | None, learner_samples: int) -> str | None:
+def _fit_waits(cfg: SysIdConfig, now: datetime, last_run: datetime | None, learner_samples: int) -> ArmCause | None:
     """Why the fit may not arm now, or ``None``: the house learner converged,
     or the fit's own clock waits."""
     if learner_samples >= cfg.converged_samples:
-        return "house already converged"
+        return ArmCause("converged")
     days = None if last_run is None else utc_elapsed_seconds(now, last_run) / 86400.0
     if days is None or days >= cfg.min_days_between_runs:
         return None
-    return f"ran {days:.1f} days ago; waiting for the {cfg.min_days_between_runs:.0f} day minimum"
+    return ArmCause("fit_recent", fit_days=f"{days:.1f}", fit_min_days=f"{cfg.min_days_between_runs:.0f}")
 
 
 def _sweep_armable(probe: DrawRange | None, sweep: Sequence[tuple[int, float]]) -> tuple[str | None, str]:
     """The sweep button's press: the sweep and its upper cost bound, every
     level at the band top, or why this install cannot run one."""
     if probe is None:
-        return None, "no metered flow set-point to sweep"
+        return None, ArmCause("sweep_no_flow")
     if len(sweep) < SWEEP_MIN_LEVELS:
-        return None, "the configured power band is too narrow to sweep"
+        return None, ArmCause("sweep_narrow")
     top_kw = max(kw for _rows, kw in sweep)
     return KIND_SWEEP, (
         f"up to {len(sweep) * CYCLE_HOURS * top_kw:.1f} kWh ({len(sweep)} levels of "
@@ -2230,22 +2249,13 @@ class SystemIdentification:
 
     # -- fitting ------------------------------------------------------------
 
-    # HARNESS-ONLY (#1395). The production call sequence never enters
-    # ``identify`` below: the coordinator always arms with a declared plant
-    # (``arm_system_identification`` passes ``_thermal_params``), so
-    # ``_finish`` routes every experiment production can finish to
-    # ``identify_slab``, and ``identify`` is entered zero times by that
-    # sequence. #1330 removed this method's last production route by refusing
-    # the cadence-gap fallback BY NAME rather than handing a slow-slab plant to
-    # the one-state regression. What reaches here is a harness that drives the
-    # state machine with no declared plant (round-3/4/5 D7 and D2 harnesses
-    # call it directly, and ``tests/features.py`` drives it through
-    # ``arm``/``step``), which is why the method is retained rather than
-    # deleted. ``tests/features.py`` pins both halves: the production sequence
-    # enters it zero times, the no-plant harness path enters it. That pin is
-    # BEHAVIOURAL, because a name-based scan cannot see this shape -- ``_finish``
-    # does reference ``identify`` by name, so ``tests/structure.py``'s
-    # ``dead_methods`` census correctly reads 0.
+    # HARNESS-ONLY (#1395, #1330). The coordinator always arms with a declared
+    # plant, so ``_finish`` routes every experiment production can finish to
+    # ``identify_slab`` and the production sequence enters ``identify`` zero
+    # times. A harness driving the state machine with no declared plant reaches
+    # it, which is why it is retained; ``tests/features.py`` pins both halves.
+    # The pin is BEHAVIOURAL: ``_finish`` names ``identify``, so
+    # ``tests/structure.py``'s ``dead_methods`` census correctly reads 0.
     def _usable_samples(self) -> list[Any]:
         """The samples both fits read: settling, step and relax, never the
         phases before the experiment holds its setpoint."""
@@ -2416,17 +2426,11 @@ class SystemIdentification:
         # norm keeps the solve honest; the correction and prior terms are
         # applied in the SAME scaled units.
         #
-        # D2-07: the data weight is GONE from this solve, because it only
-        # ever entered as a ratio against the prior's weight and cancels.
-        # v6.3.3 carried it explicitly as 1/max(s_noise, 1e-3) — and that
-        # floor is a bug with teeth: on a clean night s_noise is ~1e-15, the
-        # floor caps the data's weight at 1e3, and the prior it was supposed
-        # to out-weigh instead takes about a fifth of the near-collinear
-        # intercept direction. Measured on the audit's own null control, a
-        # noise-free window's UA went from +0.0000 to -1.58 %. Carrying the
-        # RATIO s_noise/prior_sd restores the documented intent — clean data
-        # out-weighs the prior and recovers the truth exactly — with no
-        # floor and no 1e9 to make the solve singular.
+        # D2-07: the data weight enters only as a ratio against the prior's
+        # weight, so the solve carries the RATIO s_noise/prior_sd: clean data
+        # out-weighs the prior and recovers the truth exactly, with no floor on
+        # s_noise (a 1e-3 floor moved a noise-free window's UA by -1.58 %) and
+        # no 1e9 to make the solve singular.
         col_scale = np.maximum(
             np.sqrt(np.mean(np.square(a), axis=0)), 1e-12
         )
@@ -2535,17 +2539,11 @@ class SystemIdentification:
         # The intercept's identifiability scales with how far ΔT actually
         # moved; R² cannot see that (a flat fit explains flat data well), so
         # the blend weight is tempered by the achieved excursion directly.
-        # D7-02: normalised by the default comfort allowance, not by a
-        # literal 2 °C — the comfort constraint caps the excursion at
-        # max_excursion_c (0.8 by default), so the old /2 divisor held every
-        # legal experiment at or below 0.4 here, and together with the /20
-        # row cap it kept the default protocol's confidence under the 0.3
-        # adoption gate on every install: the experiment could never be
-        # adopted at all (inert on target houses). Against the design
-        # reference, a protocol-maximal excursion earns 1.0 — and, unlike
-        # the configured bound v6.3.3 divided by, it stays monotone: an
-        # install that widens its allowance cannot score lower for the same
-        # room movement (see DEFAULT_MAX_EXCURSION_C).
+        # D7-02: normalised by the default comfort allowance, which caps the
+        # excursion, so a protocol-maximal excursion earns 1.0 and an install
+        # that widens its allowance cannot score lower for the same room
+        # movement (see DEFAULT_MAX_EXCURSION_C). A literal 2 °C held the
+        # default protocol under the 0.3 adoption gate on every install.
         #
         # D2-07: measured on the room's REAL movement. A drifting sensor
         # inflates the ΔT range with its own ramp, and crediting that as
@@ -2694,22 +2692,12 @@ class SystemIdentification:
             # A cadence gap breaks the rollout's state chain, and the answer
             # is NOT the one-state regression: the arm was granted on a
             # DECLARED two-state plant (see _finish), so identify() fits the
-            # model class this experiment exists to replace. #1329 made this
-            # fallback REACHABLE by admitting the arm on slow-slab plants and
-            # guarded it with the #991 predicate, on the premise that where
-            # the predicate passes the one-state regression "can read the
-            # plant". The audit measured that premise false (#1330): on the
-            # heavy_old preset the predicate passes at k_s x100, and the
-            # fallback then ADOPTS a one-state fit of the two-state plant at
-            # confidence 0.436 and +7.29 % UA bias (round-5 D7 harness,
-            # RESULT gap_settle_bias_heavy_old) -- the one-state regression
-            # is the model class the arm was declared against, so the
-            # substitution, not the gap, is the error. The predicate check
-            # stays FIRST, because its naming is right for the slow-slab
-            # plants it refuses and the #942 protection must survive
-            # verbatim; the path it admits
-            # is refused BY NAME instead, with a reason about the slab mode
-            # that caused it rather than about excitation.
+            # model class this experiment exists to replace: where the #991
+            # predicate passes (heavy_old at k_s x100), a one-state fit of the
+            # two-state plant was adopted at +7.29 % UA bias (#1330). The
+            # predicate check stays FIRST, its naming right for the slow-slab
+            # plants it refuses (#942); the path it admits is refused BY NAME,
+            # with a reason about the slab mode that caused it.
             self._slab_fit_used = False
             one_state_ok, one_state_why = slab_mode_one_state_identifiability(
                 float(cr0), float(slab_mass), float(slab_transfer), self.config
@@ -2839,13 +2827,13 @@ def arm_from_config(
 
 
 #: ``arm_refusal``'s answer when the options page has the experiment off.
-ARM_REFUSED_DISABLED = "disabled"
+ARM_REFUSED_DISABLED = ArmCause("disabled")
 
 
 def arm_refusal(
     ident: SystemIdentification, now: datetime, config: Any, plant: ThermalParameters,
     learner_samples: int, draw: DrawRange, sweep: bool = False,
-) -> str | None:
+) -> ArmCause | None:
     """``arm_from_config``, answering why nothing was armed (``None``: armed).
 
     The press that asked must hear a refusal (D10-s1-02): ``ARM_REFUSED_DISABLED``
@@ -2857,5 +2845,6 @@ def arm_refusal(
     if not config.system_identification_enabled:
         return ARM_REFUSED_DISABLED
     if ident.active:
-        return "an experiment is already armed or running"
-    return ident.result.reason or "the experiment cannot be armed now"
+        return ArmCause("running")
+    reason = ident.result.reason
+    return reason if isinstance(reason, ArmCause) and reason.key in ARM_REFUSAL_KEYS else ArmCause("cannot_arm")
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index ffa4131bae..e0a2bd8911 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -3092,6 +3092,7 @@ class WeatherSeries:
             solar_radiation=h.solar_radiation,
             humidity=h.humidity,
             external_heat_kw=h.external_heat_kw,
+            second_source=h.second_source,
         )
 
 
diff --git a/custom_components/heatpump_optimizer/translations/da.json b/custom_components/heatpump_optimizer/translations/da.json
index d699e8ed45..57268d0183 100644
--- a/custom_components/heatpump_optimizer/translations/da.json
+++ b/custom_components/heatpump_optimizer/translations/da.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "Systemidentifikation er slået fra for {entry_ids}: slå \"Tillad et enkeltstående måleeksperiment\" til i indstillingerne for at aktivere den"
     },
-    "system_identification_not_armed": {
-      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: et eksperiment er allerede aktiveret eller i gang"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: der er intet fremløbssætpunkt med målt gennemstrømning at gennemløbe"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: det konfigurerede effektbånd er for smalt til en gennemløbning"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: gulvpladens konstanter er ikke konfigureret; tilpasningen med to tilstande for gulvpladen kan ikke startes på dette anlæg"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: eksperimentet kan ikke aktiveres nu"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: huset er allerede indlært, og der er intet fremløbssætpunkt med målt gennemstrømning at afprøve loftet med"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: kørte for {fit_days} dage siden; venter på mindst {fit_min_days} dage, og der er intet fremløbssætpunkt med målt gennemstrømning at afprøve loftet med"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: huset er allerede indlært; loftprøven kørte for {probe_days} dage siden, venter på mindst {probe_min_days} dage"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "Systemidentifikation blev ikke aktiveret for {entry_ids}: kørte for {fit_days} dage siden; venter på mindst {fit_min_days} dage; loftprøven kørte for {probe_days} dage siden, venter på mindst {probe_min_days} dage"
     },
     "simulate_plan_failed": {
       "message": "What-if-simuleringen kunne ikke køre for {entry_ids}"
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 50bd1aedc0..4acfa30850 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "Die Systemidentifikation ist für {entry_ids} ausgeschaltet: „Einmaliges Messexperiment zulassen“ in den Optionen einschalten, um sie vorzubereiten"
     },
-    "system_identification_not_armed": {
-      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: ein Experiment ist bereits vorbereitet oder läuft"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: es gibt keinen Vorlauf-Sollwert mit gemessener Leistung für den Leistungsdurchlauf"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: das eingestellte Leistungsband ist für einen Leistungsdurchlauf zu schmal"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: die Estrich-Konstanten sind nicht konfiguriert, daher kann die Zwei-Zustands-Anpassung des Estrichs für dieses Haus nicht gestartet werden"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: das Experiment kann jetzt nicht vorbereitet werden"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: das Haus ist bereits eingelernt, und es gibt keinen Vorlauf-Sollwert mit gemessener Leistung, um die Obergrenze zu messen"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: lief vor {fit_days} Tagen; Wartezeit mindestens {fit_min_days} Tage, und es gibt keinen Vorlauf-Sollwert mit gemessener Leistung, um die Obergrenze zu messen"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: das Haus ist bereits eingelernt; die Obergrenzen-Messung lief vor {probe_days} Tagen, Wartezeit mindestens {probe_min_days} Tage"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "Die Systemidentifikation wurde für {entry_ids} nicht vorbereitet: lief vor {fit_days} Tagen; Wartezeit mindestens {fit_min_days} Tage; die Obergrenzen-Messung lief vor {probe_days} Tagen, Wartezeit mindestens {probe_min_days} Tage"
     },
     "simulate_plan_failed": {
       "message": "Die Was-wäre-wenn-Simulation konnte für {entry_ids} nicht ausgeführt werden"
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 2ce6ec1cb7..01978ab5bc 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "System identification is turned off for {entry_ids}: turn on \"Allow a one-off measurement experiment\" in the options to arm it"
     },
-    "system_identification_not_armed": {
-      "message": "System identification was not armed for {entry_ids}: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "System identification was not armed for {entry_ids}: an experiment is already armed or running"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "System identification was not armed for {entry_ids}: no metered flow set-point to sweep"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "System identification was not armed for {entry_ids}: the configured power band is too narrow to sweep"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "System identification was not armed for {entry_ids}: slab constants not configured; the two-state slab fit cannot be seeded on this plant"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "System identification was not armed for {entry_ids}: the experiment cannot be armed now"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "System identification was not armed for {entry_ids}: house already converged, and no metered flow set-point to probe the ceiling on"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "System identification was not armed for {entry_ids}: ran {fit_days} days ago; waiting for the {fit_min_days} day minimum, and no metered flow set-point to probe the ceiling on"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "System identification was not armed for {entry_ids}: house already converged; the ceiling probe ran {probe_days} days ago, waiting for the {probe_min_days} day minimum"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "System identification was not armed for {entry_ids}: ran {fit_days} days ago; waiting for the {fit_min_days} day minimum; the ceiling probe ran {probe_days} days ago, waiting for the {probe_min_days} day minimum"
     },
     "simulate_plan_failed": {
       "message": "The what-if simulation could not run for {entry_ids}"
diff --git a/custom_components/heatpump_optimizer/translations/fi.json b/custom_components/heatpump_optimizer/translations/fi.json
index a1c3889464..5660f7c82f 100644
--- a/custom_components/heatpump_optimizer/translations/fi.json
+++ b/custom_components/heatpump_optimizer/translations/fi.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "Järjestelmän tunnistus on pois päältä kohteelle {entry_ids}: ota asetuksissa käyttöön \"Salli kertaluonteinen mittauskoe\" virittääksesi sen"
     },
-    "system_identification_not_armed": {
-      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: koe on jo viritetty tai käynnissä"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: ei ole mitattua menoveden asetusarvoa, jolla pyyhkäistä"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: määritetty tehoalue on liian kapea pyyhkäisyyn"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: lattialaatan vakioita ei ole määritetty; laatan kahden tilan sovitusta ei voi alustaa tässä laitoksessa"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: koetta ei voi virittää nyt"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: talo on jo opittu, eikä ole mitattua menoveden asetusarvoa, jolla kattoa voisi koetella"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: ajettiin {fit_days} päivää sitten; odotetaan {fit_min_days} päivän vähimmäisaikaa, eikä ole mitattua menoveden asetusarvoa, jolla kattoa voisi koetella"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: talo on jo opittu; kattokoe ajettiin {probe_days} päivää sitten, odotetaan {probe_min_days} päivän vähimmäisaikaa"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "Järjestelmän tunnistusta ei viritetty kohteelle {entry_ids}: ajettiin {fit_days} päivää sitten; odotetaan {fit_min_days} päivän vähimmäisaikaa; kattokoe ajettiin {probe_days} päivää sitten, odotetaan {probe_min_days} päivän vähimmäisaikaa"
     },
     "simulate_plan_failed": {
       "message": "Mitä jos -simulaatiota ei voitu ajaa kohteelle {entry_ids}"
diff --git a/custom_components/heatpump_optimizer/translations/nb.json b/custom_components/heatpump_optimizer/translations/nb.json
index 34b15b99da..ea5d1f8192 100644
--- a/custom_components/heatpump_optimizer/translations/nb.json
+++ b/custom_components/heatpump_optimizer/translations/nb.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "Systemidentifisering er slått av for {entry_ids}: slå på \"Tillat et engangs måleeksperiment\" i alternativene for å aktivere det"
     },
-    "system_identification_not_armed": {
-      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: et eksperiment er allerede aktivert eller i gang"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: det finnes ikke noe turvannssettpunkt med målt strømning å kjøre gjennom"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: det konfigurerte effektbåndet er for smalt til en gjennomkjøring"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: gulvplatens konstanter er ikke konfigurert; tilpasningen med to tilstander for gulvplaten kan ikke startes på dette anlegget"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: eksperimentet kan ikke aktiveres nå"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: huset er allerede innlært, og det finnes ikke noe turvannssettpunkt med målt strømning å prøve taket med"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: kjørte for {fit_days} dager siden; venter på minst {fit_min_days} dager, og det finnes ikke noe turvannssettpunkt med målt strømning å prøve taket med"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: huset er allerede innlært; takprøven kjørte for {probe_days} dager siden, venter på minst {probe_min_days} dager"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "Systemidentifisering ble ikke aktivert for {entry_ids}: kjørte for {fit_days} dager siden; venter på minst {fit_min_days} dager; takprøven kjørte for {probe_days} dager siden, venter på minst {probe_min_days} dager"
     },
     "simulate_plan_failed": {
       "message": "Hva-hvis-simuleringen kunne ikke kjøre for {entry_ids}"
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 59c386cca3..d6083a938d 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -529,8 +529,32 @@
     "system_identification_disabled": {
       "message": "Systemidentifiering är avstängd för {entry_ids}: slå på \"Tillåt ett engångsförsök för att mäta huset\" i alternativen för att aktivera den"
     },
-    "system_identification_not_armed": {
-      "message": "Systemidentifiering aktiverades inte för {entry_ids}: {reason}"
+    "system_identification_not_armed_running": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: ett försök är redan förberett eller pågår"
+    },
+    "system_identification_not_armed_sweep_no_flow": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: det finns inget framledningsbörvärde med uppmätt effekt att göra effektsvepet med"
+    },
+    "system_identification_not_armed_sweep_narrow": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: det inställda effektbandet är för smalt för ett effektsvep"
+    },
+    "system_identification_not_armed_slab_unconfigured": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: plattans konstanter är inte inställda, så tvåtillståndsanpassningen av plattan kan inte startas för det här huset"
+    },
+    "system_identification_not_armed_cannot_arm": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: försöket kan inte förberedas nu"
+    },
+    "system_identification_not_armed_converged_no_flow": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: huset är redan inlärt, och det finns inget framledningsbörvärde med uppmätt effekt att prova taket med"
+    },
+    "system_identification_not_armed_fit_recent_no_flow": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: kördes för {fit_days} dagar sedan; väntar tills minst {fit_min_days} dagar har gått, och det finns inget framledningsbörvärde med uppmätt effekt att prova taket med"
+    },
+    "system_identification_not_armed_converged_probe_recent": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: huset är redan inlärt; takprovet kördes för {probe_days} dagar sedan, väntar tills minst {probe_min_days} dagar har gått"
+    },
+    "system_identification_not_armed_fit_recent_probe_recent": {
+      "message": "Systemidentifiering aktiverades inte för {entry_ids}: kördes för {fit_days} dagar sedan; väntar tills minst {fit_min_days} dagar har gått; takprovet kördes för {probe_days} dagar sedan, väntar tills minst {probe_min_days} dagar har gått"
     },
     "simulate_plan_failed": {
       "message": "Simuleringen kunde inte köras för {entry_ids}"
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index 8f91af691e..9b9f91b8cf 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -336,6 +336,54 @@ def source_track(series: SecondSource | None, track: np.ndarray) -> np.ndarray |
     return None if series is None else track
 
 
+def priced_source(
+    series: SecondSource | None, cost: Any, n_steps: int,
+) -> tuple[SecondSource | None, np.ndarray | None]:
+    """The source a solve plans and its cost per kWh of heat, ``n_steps``
+    long (R11-OUTSIDE-HYBRID-SOURCE-P2, #4001, Markus8510).
+
+    A step with no finite, non-negative cost carries no capacity: a source
+    the plan cannot price is not planned. No capacity on any step is
+    ``(None, None)``, the solve without a source bit for bit.
+    """
+    if series is None or cost is None:
+        return None, None
+    head = np.asarray(cost, dtype=float)[:n_steps]
+    cost = np.pad(head, (0, n_steps - head.size), constant_values=np.nan)
+    priced = np.isfinite(cost) & (cost >= 0.0)
+    cap = np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)[:n_steps]
+    capacity = np.where(priced, np.pad(cap, (0, n_steps - cap.size)), 0.0)
+    if not np.any(capacity > 0.0):
+        return None, None
+    return replace(series, capacity_kw=capacity), np.where(priced, cost, 0.0)
+
+
+def fuel_cost(cost: np.ndarray, source_kw: np.ndarray, dt: float) -> float:
+    """The source's fuel over one trajectory, money: per step its cost times
+    its delivered kW times ``dt``. ``math.fsum`` over the elementwise
+    products, so a batch twin running it per row agrees bit for bit whatever
+    the row's memory layout (``fixer.md`` step 15)."""
+    return math.fsum((cost * source_kw).tolist()) * dt
+
+
+def fuel_report(
+    cost: np.ndarray | None, source_kw: np.ndarray | None, dt: float,
+) -> tuple[list[float] | None, float | None]:
+    """A plan's source kW per step and its fuel, money; ``(None, None)``
+    without a source."""
+    if cost is None or source_kw is None:
+        return None, None
+    return source_kw.tolist(), fuel_cost(cost, source_kw, dt)
+
+
+def end_price(series: SecondSource | None, cost: np.ndarray | None) -> float | None:
+    """The source's cost per kWh of heat at the horizon's last step, ``None``
+    where it is off there: the price a terminal refill is capped at."""
+    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:
+        return None
+    return float(cost[-1])
+
+
 def source_active(source: SourceStep | None) -> bool:
     """Whether a step's source delivers at all: off is ``None`` or no capacity."""
     return source is not None and source.capacity_kw > 0.0
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 35d5ecc784..07fa446489 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.3.0";
+const CARD_VERSION = "10.4.0";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/harnesses/r11_outside_hybrid_source.py b/dev/audit/harnesses/r11_outside_hybrid_source.py
index 03008d893d..defb5da9f3 100644
--- a/dev/audit/harnesses/r11_outside_hybrid_source.py
+++ b/dev/audit/harnesses/r11_outside_hybrid_source.py
@@ -25,6 +25,14 @@ a 20 C house and a 30 C tank, unless a row says otherwise.
 
 The control for the share arm is its perturbation: a law not reading the
 spread or the hold would print one value across each row.
+
+    priced  part 2 (R11-OUTSIDE-HYBRID-SOURCE-P2): the solve with the source's fuel
+            at 0, 0.1, 0.3, 1 and 3 per kWh of heat, prices 1.0 +- 0.8 over the day.
+            Per row the objective of the shipped plan, of pump-never (zeros) and of
+            the request's rule (the pump at its maximum where price / COP is below
+            the fuel's cost, off elsewhere), each scored by the solve's own
+            objective, with the pump kWh and source kWh of the plan. ``off`` is the
+            solve with no source, the null: its objective is the mode-off one.
 """
 
 import math
@@ -109,3 +117,43 @@ for label, two_zone in (("single", False), ("two-zone", True)):
         print(f"cap {label} {cap:>4}: source {float(sc[7].sum()) * 0.25:7.3f} kWh, "
               f"max {float(sc[7].max()):.3f} kW, room {float(sc[0][-1]):.3f} C")
     print(f"cap {label} none: room {float(none[0][-1]):.3f} C")
+
+
+# -- priced: part 2's objective against pump-never and the request's rule.
+from datetime import datetime, timezone  # noqa: E402
+
+from heatpump_optimizer import optimizer as om  # noqa: E402
+
+_PRICES = 1.0 + 0.8 * np.sin(2 * np.pi * (np.arange(N) - 30) / 96.0)
+_captured = []
+_real = om.HeatPumpOptimizer._optimize_space_only
+
+
+def _capture(self, h):
+    _captured.append(h)
+    return _real(self, h)
+
+
+om.HeatPumpOptimizer._optimize_space_only = _capture
+for label, two_zone in (("single", False), ("two-zone", True)):
+    for cost in (None, 0.0, 0.1, 0.3, 1.0, 3.0):
+        p = params(two_zone)
+        opt = om.HeatPumpOptimizer(ThermalModel(p), om.OptimizationConfig())
+        src = None if cost is None else vs.SecondSource(capacity_kw=np.full(N, math.inf), design_spread_k=5.0)
+        state = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                             lower_floor_temperature=20.0, buffer_tank_temperature=30.0, outdoor_temperature=OUT)
+        res = opt.optimize(inputs=om.SolveInputs(
+            state=state, start_time=datetime(2026, 1, 10, tzinfo=timezone.utc),
+            forecast=om.ForecastSeries(prices=_PRICES, outdoor_temps=np.full(N, OUT), second_source=src,
+                                       source_cost=None if cost is None else np.full(N, cost))))
+        h = _captured[-1]
+        _, objective, _, _ = opt._solve_objectives(h)
+        cop = opt.model.compute_cop(OUT)
+        rule = np.where(_PRICES / cop < (math.inf if cost is None else cost), p.max_electrical_power, 0.0)
+        plan = float(objective(np.asarray(res.power_schedule)))
+        never, ruled = float(objective(np.zeros(N))), float(objective(rule))
+        print(f"priced {label} {'off' if cost is None else cost:>4}: plan {plan:9.3f} never {never:9.3f} "
+              f"rule {ruled:9.3f} plan<=never {plan <= never} plan<=rule {plan <= ruled}; "
+              f"pump {sum(res.power_schedule) * 0.25:6.2f} kWh source "
+              f"{0.0 if res.source_kw_schedule is None else sum(res.source_kw_schedule) * 0.25:6.2f} kWh")
+om.HeatPumpOptimizer._optimize_space_only = _real
diff --git a/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md b/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
new file mode 100644
index 0000000000..ca85cf2298
--- /dev/null
+++ b/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
@@ -0,0 +1,206 @@
+# R11-RCA-CLOSURES-VERIFY-EIGHT: main carries an in-process read of an INERT file filed under `inert_reads`
+
+The root-cause seat beside hotfix `r11-hotfix-closures-verify-eight`. It follows
+`dev/governance/roles/root-cause.md` and `dev/governance/rules/defect-root-cause.md`,
+and ran at `origin/main` `513331e0b9`. It changed no production or test code,
+posted nothing and filed no issue. Trigger: the second one (a required check,
+`tests / closures`, red on PRs whose diff did not cause it, where a pre-push
+detector existed and ran).
+
+## 1. The cause, reproduced
+
+**The read.** `0cd09e404c` added to `tests/entities.py` (`_PYC_SEAT`, line 37708
+at `513331e0b9`):
+
+    _pyc_fns(Path("tools/audit/seat/verify_eight.py"), "worker", "run")
+
+`_pyc_fns` runs `ast.parse(_src.read_text())`: an **in-process** open by the
+`tests/entities.py` process. The closures recorder files an in-process read
+under the recording's `files`, which `closure.py check` compares against the
+committed `closures` table only (`committed = table["closures"]`,
+`tests/closure.py:2413`). `inert_reads` is compared only against a recording's
+own `inert_reads` (child-process reads, `tests/closure.py:2490-2495`).
+
+**The classification.** `tools/audit/seat/verify_eight.py` is INERT (the
+`tools/audit/seat/` prefix; `closure.is_inert(...)` returns `True` at
+`513331e0b9`) and is not in `INERT_EXCEPT`. An INERT file cannot enter a
+closure: `inert_closure_violations` refuses that pair in `check` and in
+`merge`. So the only repair that clears the red is the one 31 earlier
+`INERT_EXCEPT` entries record: add the file to `INERT_EXCEPT` in
+`tests/closure.py` and to `tests/entities.py`'s closure (e.g. `gh_calls.py`,
+#4172 job 146495441906; `topic_grammar.py`, job 128825445404; `review_carry.py`,
+#3954).
+
+**The repair that was applied instead.** `4c658176d0` ("closures: entities.py
+reads verify_eight.py (ci_predict --apply-inert)") added the file to
+`inert_reads["tests/entities.py"]`. That key is not what `check` reads for an
+in-process read, so the red stands on every run that records
+`tests/entities.py`.
+
+**Which instrument sent it there (reproduced).** `tools/pr/ci_predict.py
+--base 69dce95ccd` at `0cd09e404c` (the code commit, before the repair), 30 s:
+
+    PREDICT tests / closures INERT READS tests/entities.py: tools/audit/seat/verify_eight.py (a new file beside 60 it lists)
+    CI PREDICT: an INERT READS entry is written with `python3 tools/pr/ci_predict.py --apply-inert` and committed: ...
+    CI PREDICT: 3 predicted red(s) on governance / wave-script, tests / closures against 69dce95ccd5a -- repair before the handoff; `--apply-inert` repairs the 1 INERT READS, the lines above the rest
+
+At `4c658176d0`, the same command predicts no `tests / closures` red (only
+`governance / wave-script`). The predictor was green on a head CI reddened.
+
+The line comes from the `inert-siblings` arm (`inert_siblings`,
+`tools/pr/ci_predict.py:283`). It fires on any **changed** INERT file beside
+three or more same-suffix siblings in a script's `inert_reads`, on the model
+that the script reads the directory by glob from a child process
+(`harness_headers.py` over `dev/audit/harnesses/`). `tests/entities.py` lists
+60 such siblings in `tools/audit/seat/`, so the arm treated a changed
+`verify_eight.py` as a glob read. It does not check whether the reading
+script names the file as a literal, which is an in-process read. The docstring
+names this case ("so the one file `entities.py` names in `tools/audit/seat/`
+is not mistaken for a glob"). The three-sibling threshold was meant to guard
+it, and 60 siblings get past that threshold. The import case is excluded
+(`imported`, `inert_imports`). A literal-path read has no exclusion, and no
+arm predicts one statically: `self_test_reads` covers only reads a changed
+file's `--self-test` makes.
+
+**CI's side.** The closures job at `#4218`'s head `4d39fb6a` (run 48498508786,
+job 149018300757, `SCOPE_CASE: full`, 09:36-10:13Z) printed
+`UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure
+does not list: tools/audit/seat/verify_eight.py`. `closures-autofix` (job
+149069515100, 10:42Z) printed `closure: files on the INERT list are actually
+read by tests: tools/audit/seat/verify_eight.py ... AUTOFIX: skip-merge-failed`.
+Both reds were correct, and the second one names the right repair.
+
+**Reach of the class.** The same shape is a test that newly reads, in process,
+a file under an INERT prefix. It already has 31 `INERT_EXCEPT` entries whose
+comments cite a CI red: 13 entries were first named in `tests/closure.py` on
+or after 2026-11-01, and 4 of them in December (`git log -S`, which gives a
+proxy date). It is class **I2** in `dev/audit/config/bugclasses.json`
+(`barriered`, R11: 5 instances, detector: the closures job). This instance is
+new in one way: the pre-push predictor ran and named the wrong repair. No
+earlier instance in the cited comments followed `--apply-inert`.
+`R10-RCA-INERT-PREDICT` covers the opposite failure: the right prediction,
+with no route to the repair. A search of `ci_predict.py` found no other arm
+that could misroute a literal read, because no arm reads literals at all.
+
+## 2. The process state
+
+**(c) the process was followed and did not produce the intended result.**
+The process is `tools/pr/prepr.sh` step 6d (`ci_predict.py`; its comment at
+`prepr.sh:645-652` names `--apply-inert` as "the pre-push repair"). The commit
+message of `4c658176d0` shows the fixer followed it. The predictor's
+`inert-siblings` arm misread an in-process literal read as a glob read, so the
+repair it advised could not clear the red. After the repair, the predictor
+read green. A firmer instruction to the fixer would not have helped: the fixer
+did what the instrument said.
+
+**Why it landed although the gates refused it (a second finding, state
+undetermined).** The closures job and closures-autofix both refused `#4218`'s
+head before the merge. `tests / closures` is in `merge_train.py owed-reds`.
+The record shows:
+
+- `Fix review: merge 4d39fb6a` was committed 08:20Z (probe/rev-4218-babb9a03).
+  That was before `tests / closures` started (09:36Z) or concluded red
+  (10:13Z). Under `fix-review.md` a verdict carries while the diff is
+  unchanged, so it was never re-read against that red.
+- The body's `## Red checks` answers `tests / closures` only at `a7cb4671`
+  (`cancelled`). It does not answer the failure at `4d39fb6a`.
+- The orchestrator's approving review (10:50Z) cites the verdict, not the
+  checks.
+- `gate` at `4d39fb6a` concluded `failure` at 09:07Z and 11:34Z, each time
+  with `FAIL run(s) [...] at this head are still being judged; their gate
+  decides`. The PR went `ready_for_review` at 11:47:08Z and was merged by
+  `tvofi` at 11:47:23Z.
+
+This seat cannot see which merge path ran or whether the required `gate`
+status was bypassed, so it records no state for this finding. Two things
+settle it: the merging seat's log for 11:47Z, and whether `merge_train.py`
+admits a head whose owed red is unanswered in the body. If the train refused
+and a manual merge went around it, the state is (b). If the train admitted it,
+the state is (c), and the unit to change is the train's owed-red read.
+
+## 3. The cost test, with numbers
+
+Read from `gh api .../actions/runs` (900 runs created since 2026-12-10T02:00Z,
+292 of them `CI code|edit|review`) and from each failed closures job's log,
+at 19:53Z:
+
+| measure | value |
+|---|---|
+| `tests / closures` jobs red naming `tools/audit/seat/verify_eight.py` | **20** (09:36Z to 18:28Z) |
+| distinct PRs among them | **17** (#4218 itself, then #4179 ×2, #4201 ×2, #4216, #4224, #4211, #4202, #4173, #4226, #4227, #4148, #4221, #4222, #4192, #4223, #4130, #4154) |
+| main pushes red on it | 1 (`d191021e5d`, job 149161111451); later main closures runs cancelled by supersession |
+| runner minutes in those 20 red jobs | **1147** (mean 57) |
+| paired `closures-autofix` jobs | 18 `failure`, 1 `cancelled`, 1 `skipped`; 3 sampled: 2 `skip-merge-failed` naming `verify_eight.py`, 1 `skip-failed-recording` |
+| main red on it | from 11:47Z (merge of #4218) to at least 19:53Z: **8.1 h**, still open at `513331e0b9` |
+| seats spent | 2 (this hotfix and this RCA), plus the re-runs the 16 affected PRs owe after the hotfix: about 16 × 57 = **~910 runner-min** if each re-runs a full closures job |
+
+`cost(defect)` per occurrence, wall clock: about 8 h with main's `tests /
+closures` red. Every PR that selects `tests/entities.py` carries a required
+red it did not cause until the hotfix lands. Runner time comes on top: about
+1150 min spent red and about 910 owed.
+
+`P(recurrence)`: the exact shape needs three things in one diff. The diff
+adds an in-process literal read of an INERT file, it also changes that file,
+and the reading script lists three or more siblings in that directory. One
+instance is known (this one). The wider class, a new in-process read of an
+INERT file, has 13 CI-red-cited `INERT_EXCEPT` entries since 2026-11-01, about
+2.3 per week. The share of the wider class with the file also changed in the
+diff is not measured. This seat's estimate is a third, because a fixer often
+reads the file it edits. That gives about 0.75 occurrences per week. Each one
+is misrouted only when the `inert-siblings` arm fires, which needs three or
+more siblings. In `tools/audit/seat/` that is always true for
+`tests/entities.py` (60 listed). Not measured: `loop_ledger.py` (so the L7
+kill criterion is not evaluated here).
+
+`cost(countermeasure, recurring)`: measured **13.6 ms** on this container to
+read each script that carries `inert_reads` (3 scripts) and test one literal
+path. That cost is added to a ci_predict run of about 30 s. Induced work is
+one arm edit with its self-test, and no generated pins go stale. The
+inequality holds by orders of magnitude: 13.6 ms per prepr run, against about
+8 h × 0.75 per week.
+
+## 4. Countermeasure (proposal only; the instrument freeze triages it at round end, nothing is built)
+
+It addresses state (c): the instrument that was followed gave the wrong repair.
+
+Rungs, in order:
+
+1. **Delete** the `inert-siblings` arm: not possible. It predicts real glob
+   reads, which CI reddened on #2157, #2251 and #2244 (`R10-RCA-INERT-PREDICT`).
+2. **Self-repair**: `closures-autofix`, on `files on the INERT list are
+   actually read by tests: <f>`, would add `<f>` to `INERT_EXCEPT` and merge
+   the recording. This would have repaired `#4218` at 10:42Z. It is not
+   proposed first, for two reasons. An `INERT_EXCEPT` entry carries a
+   classification comment that no bot can write. Once the red is on main,
+   each of the 16 inheriting PRs would carry the same `tests/closure.py` edit
+   and conflict at merge. Record it as the alternative for triage.
+3. **Narrow** (proposed). In `inert_siblings`, before predicting `INERT READS
+   <script>: <f>`, read `<script>`'s source. If it names `<f>` as a string
+   literal, route the pair to the existing UNDER-SCOPED INERT advice instead
+   (`ci_predict.py:1577-1578`: "leaves INERT through INERT_EXCEPT in
+   tests/closure.py and joins" the closure). Leave it out of `pairs`, so
+   `--apply-inert` never writes it. This is a correction to an existing arm.
+   It adds no new refusal.
+
+The demonstration it owes before it gates (`defect-root-cause.md`, "A detector
+must be shown to detect"):
+
+- **On the defect:** `ci_predict.py --base 69dce95ccd` at `0cd09e404c` must
+  print the INERT_EXCEPT route for `tools/audit/seat/verify_eight.py`, not
+  `INERT READS`. At `4c658176d0` it must still predict the `tests / closures`
+  red. Today it predicts none (reproduced above).
+- **Once fixed:** at the hotfix head it prints no `tests / closures` line.
+- **Null control:** the `R10-RCA-INERT-PREDICT` plant (a new harness under
+  `dev/audit/harnesses/` with no literal read in `tests/harness_headers.py`)
+  still prints `INERT READS`, and `--apply-inert` still writes it. On the last
+  20 healthy heads the arm's output is unchanged.
+
+The merge-side finding (section 2) gets no countermeasure from this seat until
+its state is settled. The rules it would apply (`fix-review.md` C8,
+`owed-reds`) already exist.
+
+## 5. Not done
+
+No issue was filed, nothing was posted, and no code was changed. The `I2` row
+in `bugclasses.json` is not updated: that is the roster's and the round-end
+triage's. The hotfix seat owns the repair (`INERT_EXCEPT` plus the closure).
diff --git a/dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py b/dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py
new file mode 100644
index 0000000000..7b80d601f8
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py
@@ -0,0 +1,75 @@
+#!/usr/bin/env python3
+"""D12-p3 lead 4: the two-zone published lower set-point, optimizer.py Optimizer._zone_setpoints
+(lower = min + p_norm*(span + 1.0), upper = min + p_norm*span, span = max_temp - min_temp),
+published as current_action["lower_setpoint"] -> lower_floor_setpoint (entity.zone_setpoint_attributes).
+
+Metric (one line): over_max[arm] = max over the horizon of (lower_setpoint - max_temp) returned by the
+real _zone_setpoints in a real HeatPumpOptimizerCoordinator._async_update_data solve (K, >0 = the
+published lower set-point exceeds the user's configured maximum); gain[arm] = (lower-min)/(upper-min)
+on steps with upper > min; pub_lower/pub_upper = the published current_action values.
+Count key: the values _zone_setpoints returned (wrapped, not re-implemented) and data["current_action"].
+Arms: lower_emitter floor (null: the "slab" store is a screed) vs radiators (store is the radiator loop),
+same plant otherwise: GEN_BASE + presets.derive(BuildingPreset(two_zone=True, lower_emitter=X)),
+two_zone_mode on, lower-floor thermometer mapped.
+Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_setpoint_emitter.py [--max T] [--rooms]
+Perturbation: lower_emitter (floor -> radiators) is the lead's axis; --max moves span (23 -> 25 moves
+gain 1.25 -> 1.167) so the instrument is shown to respond; emitter does not move it.
+"""
+import asyncio, importlib.util, logging, os, sys
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+argv = sys.argv[1:]
+def opt(n, d):
+    return float(argv[argv.index(n) + 1]) if n in argv else d
+MAXT, ROOMS = opt("--max", 23.0), "--rooms" in argv
+sys.argv = sys.argv[:1]
+spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
+S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
+from harness import FakeState
+from heatpump_optimizer import const as c, presets, optimizer as opt_mod
+logging.disable(logging.CRITICAL)
+
+CAP = []
+_orig = opt_mod.HeatPumpOptimizer._zone_setpoints if hasattr(opt_mod, "HeatPumpOptimizer") else None
+cls = next(v for v in vars(opt_mod).values() if isinstance(v, type) and "_zone_setpoints" in vars(v))
+_orig = cls._zone_setpoints
+def wrapped(self, power):
+    up, lo = _orig(self, power)
+    CAP.append((self.config.min_temp, self.config.max_temp, list(up), list(lo)))
+    return up, lo
+cls._zone_setpoints = wrapped
+# keep the solve in this interpreter so the wrapper sees it (the worker would re-import the module)
+from heatpump_optimizer import coordinator as cm
+cm._run_in_process = lambda fn, args: fn(*args)
+
+def run(emitter):
+    CAP.clear()
+    derived = presets.derive(presets.BuildingPreset(two_zone=True, lower_emitter=emitter, heated_area_m2=140.0))
+    cfg = {**S.GEN_BASE, **derived, "max_temperature": MAXT, c.CONF_LOWER_EMITTER: emitter,
+           c.CONF_TWO_ZONE_MODE: "on", c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}
+    states = {**S.GEN_STATES, "sensor.lower": S.T(20.6)}
+    if ROOMS:
+        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
+        for r, t in (("climate.r1", 20.1), ("climate.r2", 20.6)):
+            states[r] = FakeState("heat", attributes={"current_temperature": t, "temperature": 21.0})
+    hass, coord = S.build(cfg, states, entry_id=f"lse_{emitter}_{MAXT}_{ROOMS}")
+    asyncio.run(coord._async_update_data())
+    data = asyncio.run(coord._async_update_data())
+    act = data.get("current_action") or {}
+    mn, mx, up, lo = CAP[-1]
+    over = max(l - mx for l in lo)
+    gains = [(l - mn) / (u - mn) for u, l in zip(up, lo) if u - mn > 0.5]
+    full = sum(1 for u in up if abs(u - mx) < 0.05)
+    return dict(two_zone=data.get("two_zone_enabled"), over=over, gain=(min(gains), max(gains)) if gains else None,
+                full_steps=full, n=len(lo), pub_lower=act.get("lower_setpoint"), pub_upper=act.get("upper_setpoint"),
+                max_lower=max(lo), rpf=derived.get("radiator_power_fraction"), slab_mass=derived["slab_thermal_mass"])
+
+for em in (presets.EMITTER_FLOOR, presets.EMITTER_RADIATORS):
+    r = run(em)
+    print(f"CELL emitter={em} {r}")
+    print(f"RESULT over_max[{em}]={r['over']:.2f} K")
+    print(f"RESULT gain_min[{em}]={r['gain'][0]:.3f} ratio" if r['gain'] else f"RESULT gain_min[{em}]=nan ratio")
+    print(f"RESULT pub_lower[{em}]={r['pub_lower']} degC (pub_upper={r['pub_upper']})")
+    print(f"RESULT full_power_steps[{em}]={r['full_steps']} count of {r['n']}")
+print(f"# max_temp={MAXT} rooms={ROOMS}")
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index f1ee69db6b..85f6b2f36f 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.3.0' measured='10.3.0'",
+  "result": "documented='10.4.0' measured='10.4.0'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 45329c8105..e74faa4d8d 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.3.0' measured='10.3.0' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.4.0' measured='10.4.0' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
diff --git a/dev/programme/delivery/4148.md b/dev/programme/delivery/4148.md
new file mode 100644
index 0000000000..4625f418db
--- /dev/null
+++ b/dev/programme/delivery/4148.md
@@ -0,0 +1 @@
+- [#4148](https://github.com/tvofi/heatpump_optimizer/pull/4148) — **open**, R11-D17-lower-setpoint-max: the lower setpoint maximum behaves as documented (R11-D17-lower-setpoint-max)
diff --git a/dev/programme/delivery/4202.md b/dev/programme/delivery/4202.md
new file mode 100644
index 0000000000..b91af70907
--- /dev/null
+++ b/dev/programme/delivery/4202.md
@@ -0,0 +1 @@
+- [#4202](https://github.com/tvofi/heatpump_optimizer/pull/4202) — **open**, R11-OUTSIDE-HYBRID-SOURCE-P2: r11 outside hybrid source p2 (R11-OUTSIDE-HYBRID-SOURCE-P2)
diff --git a/dev/programme/delivery/4219.md b/dev/programme/delivery/4219.md
new file mode 100644
index 0000000000..2dd934833d
--- /dev/null
+++ b/dev/programme/delivery/4219.md
@@ -0,0 +1 @@
+- [#4219](https://github.com/tvofi/heatpump_optimizer/pull/4219) — **open**, R11-SEAM-REASON-TEXT-SPLICE: refused system-identification cause in the user's language (R11-SEAM-REASON-TEXT-SPLICE)
diff --git a/dev/programme/delivery/4229.md b/dev/programme/delivery/4229.md
new file mode 100644
index 0000000000..396762d8c8
--- /dev/null
+++ b/dev/programme/delivery/4229.md
@@ -0,0 +1 @@
+- [#4229](https://github.com/tvofi/heatpump_optimizer/pull/4229) — **open**, R11-RCA-CLOSURES-VERIFY-EIGHT: root cause of main's closures red on verify_eight.py (R11-RCA-CLOSURES-VERIFY-EIGHT)
diff --git a/dev/programme/delivery/4232.md b/dev/programme/delivery/4232.md
new file mode 100644
index 0000000000..2ee2d02c30
--- /dev/null
+++ b/dev/programme/delivery/4232.md
@@ -0,0 +1 @@
+- [#4232](https://github.com/tvofi/heatpump_optimizer/pull/4232) — **open**, R11-MUTPIN-silent-mode: mutation test debt for silent_mode.py (R11-MUTPIN-silent-mode)
diff --git a/dev/programme/delivery/4238.md b/dev/programme/delivery/4238.md
new file mode 100644
index 0000000000..7f478a849a
--- /dev/null
+++ b/dev/programme/delivery/4238.md
@@ -0,0 +1 @@
+- [#4238](https://github.com/tvofi/heatpump_optimizer/pull/4238) — **open**, R11-HOTFIX-FEATURES-FREEZE: tests/features.py back under its frozen line budget (R11-HOTFIX-FEATURES-FREEZE)
diff --git a/dev/programme/delivery/4241.md b/dev/programme/delivery/4241.md
new file mode 100644
index 0000000000..cf338b3102
--- /dev/null
+++ b/dev/programme/delivery/4241.md
@@ -0,0 +1 @@
+- [#4241](https://github.com/tvofi/heatpump_optimizer/pull/4241) — **open**, R11-HOTFIX-DEPGRAPH-STALE: the dependency graph is submitted on the daily run too, after check (R11-HOTFIX-DEPGRAPH-STALE)
diff --git a/docs/configuration.md b/docs/configuration.md
index 89a33190fc..0e1ec2dce8 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1096,7 +1096,7 @@ catalog below keys off.
 | Hot water refilled through the wood tank | off | on/off | The hot water tank's cold inlet passes through a coil in the wood tank, so refill water arrives preheated. Only takes effect when the wood tank is modelled as its own store. |
 | Wood furnace | off, unless a wood tank, coil or flue sensor is already set | on/off | Off hides the wood probes, detection and the four fuel-price fields; stored values are kept. A lone 500 L tank volume does not turn this on. |
 | Detect a wood furnace or other heat source | off | on/off | Watches the hot-water and buffer tanks for warming the heat pump cannot explain: rising while the compressor is off, or faster than the pump could deliver. While a source is believed active, planned electric hot water is held back — paying to heat water already being heated for free is the most expensive mistake available. Two consecutive confirming samples are needed before it acts. |
-| Stove or flue sensor (optional) | none | a `sensor`, `binary_sensor`, `switch` or `input_boolean` | A flue thermostat or stove switch you already have. Trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch stays trusted until you change it; a temperature probe is trusted for an hour after its last report, so one stuck reading hot on a flat battery cannot hold heating back forever. |
+| Stove or flue sensor (optional) | none | a `sensor`, `binary_sensor`, `switch` or `input_boolean` | A flue thermostat or stove switch you already have. Trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch stays trusted until you change it; a temperature probe is trusted for an hour after its last report, so one stuck reading hot on a flat battery cannot hold heating back forever. A number is read by its unit: a temperature means a fire above 30 °C; a power sensor (W or kW) means one above 100 W, so a boiler's standby draw reads off; a number with no unit reads 1 as on and is otherwise taken as a flue temperature, so a power sensor must carry its unit. |
 | Temperature rise that counts as evidence | 1.5 °C/h | 0.5–10, 0.1 steps | The tank-warming rate above which something is judged to be heating the tank. Below it, sensor quantisation and thermosiphon drift dominate. Raise it if normal operation triggers detection. |
 | How long to keep assuming it after it stops | 90 min | 15–360, 15 steps | After the evidence fades, the assumption decays over this window rather than clearing — re-planning a full charge the instant a fire burns down is the wrong move. A sensed wood tank can shorten the window, never extend it. |
 | Wood type | Mixed | Birch · Pine · Mixed | The billed species. Used with packing and the price below to get a SEK/kWh figure for the cheaper-than-pump sensor. |
diff --git a/tests/backtest.py b/tests/backtest.py
index f8e7dd128c..295c08a0c1 100644
--- a/tests/backtest.py
+++ b/tests/backtest.py
@@ -235,12 +235,10 @@ for label, two_zone, price_key, weather_key in SCENARIOS:
     # spends 3.35 against the optimizer's 4.02 but ends 4.3 kWh colder, which
     # settles at 1.01 SEK. Its true cost is 4.36.
     caps = optimizer._settlement_caps(outdoor)
-    opt_end = optimizer._replay_end_state(
-        state, optimized, outdoor, wind, rain, solar, DT
-    )
-    greedy_end = optimizer._replay_end_state(
-        state, candidates["greedy cheapest"], outdoor, wind, rain, solar, DT
-    )
+    day = WeatherSeries(
+        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar)
+    opt_end = optimizer._replay_end_state(state, optimized, day, DT)
+    greedy_end = optimizer._replay_end_state(state, candidates["greedy cheapest"], day, DT)
     greedy_settled = greedy["cost"] + optimizer._deferred_energy_cost(
         opt_end, greedy_end, price_series, outdoor, caps=caps
     )
diff --git a/tests/closures.json b/tests/closures.json
index e1aaa6f523..e3a99b2dbb 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3337,6 +3337,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3660,6 +3661,12 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/da.json",
+   "custom_components/heatpump_optimizer/translations/de.json",
+   "custom_components/heatpump_optimizer/translations/en.json",
+   "custom_components/heatpump_optimizer/translations/fi.json",
+   "custom_components/heatpump_optimizer/translations/nb.json",
+   "custom_components/heatpump_optimizer/translations/sv.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -4746,6 +4753,7 @@
    "dev/audit/rounds/round10/D6/flow_claims.py",
    "dev/audit/rounds/round10/D8/verify_indep_active_now.py",
    "dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py",
+   "dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py",
    "dev/audit/rounds/round3/D0/arms_decomposition.py",
    "dev/audit/rounds/round3/D0/budget_slack.py",
    "dev/audit/rounds/round3/D0/coopt_gate.py",
@@ -7819,7 +7827,7 @@
   },
   "tests/backtest.py": {
    "rc": 0,
-   "seconds": 201.1
+   "seconds": 90.4
   },
   "tests/block_duty.py": {
    "rc": 0,
@@ -7831,7 +7839,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 2.0
+   "seconds": 1.7
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7839,7 +7847,7 @@
   },
   "tests/card_drift.mjs": {
    "rc": 0,
-   "seconds": 10.6
+   "seconds": 5.0
   },
   "tests/config_flow_steps.py": {
    "rc": 0,
@@ -7851,7 +7859,7 @@
   },
   "tests/debug_collect.py": {
    "rc": 0,
-   "seconds": 3.2
+   "seconds": 1.4
   },
   "tests/deployment_shape.py": {
    "rc": 0,
@@ -7879,7 +7887,7 @@
   },
   "tests/features.py": {
    "rc": 0,
-   "seconds": 923.3
+   "seconds": 2891.4
   },
   "tests/features_actuation.py": {
    "rc": 0,
@@ -7887,19 +7895,19 @@
   },
   "tests/features_cycle.py": {
    "rc": 0,
-   "seconds": 1.5
+   "seconds": 1.6
   },
   "tests/features_inputs.py": {
    "rc": 0,
-   "seconds": 18.2
+   "seconds": 39.3
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 9.8
   },
   "tests/features_plan.py": {
    "rc": 0,
-   "seconds": 162.6
+   "seconds": 518.3
   },
   "tests/features_surface.py": {
    "rc": 0,
@@ -7915,11 +7923,11 @@
   },
   "tests/golden.py": {
    "rc": 0,
-   "seconds": 1.1
+   "seconds": 0.5
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 29.9
+   "seconds": 13.0
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7927,11 +7935,11 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 444.8
+   "seconds": 448.0
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 22.7
+   "seconds": 11.1
   },
   "tests/manual_plan.py": {
    "rc": 0,
@@ -7947,11 +7955,11 @@
   },
   "tests/optimality.py": {
    "rc": 0,
-   "seconds": 136.2
+   "seconds": 289.1
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 1.1
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7959,19 +7967,19 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1843.7
+   "seconds": 1756.8
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 22.7
+   "seconds": 46.9
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 30.1
+   "seconds": 0.8
   },
   "tests/validate.py": {
    "rc": 0,
-   "seconds": 22.2
+   "seconds": 45.0
   },
   "tests/wood_advisor.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index 22acc96671..52b2ae6cb5 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -4245,7 +4245,13 @@ def _p2_registry(sources):
                  lambda n: getattr(n.func, "id", getattr(n.func, "attr", None))
                  == "normalize_power_kw"),
              owners=["inputs.py::state_power_kw", "inputs.py::InputReader.read_power_kw"],
-             dispositions={}),
+             dispositions={
+                 "external_heat.py::reading_of":
+                     "the external-heat slot's reading, already read, finite and "
+                     "staleness-gated by InputReader.read, converted by its own unit "
+                     "only to test the 100 W on threshold (#4001); a slot that may "
+                     "hold a temperature cannot go through read_power_kw",
+             }),
         # D8-s1-01 (R10-ARCH-SHAPES): the draw above which a channel counts as
         # heating is thermal_model.CHANNEL_ACTIVE_KW, and whether a channel heats
         # at a step is channel_heating_steps (its own draw above the line, on
diff --git a/tests/features.py b/tests/features.py
index 1f21e3bef4..1f0d8069da 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -19350,9 +19350,8 @@ R.check(
     "2025-03" not in _bad_meta.months,
 )
 # #1518 (R8-D1-s2-01): a decimal-comma hand edit ("12,5") in one leaf loaded,
-# and every refresh then raised in line(). A line or meta mean with a leaf
-# that is no finite number is quarantined alone and the month's others stand
-# (R11-SEAM-store-cells-loaders-P2); a month that is no mapping goes whole.
+# and every refresh then raised in line(). A line or meta mean with a leaf that
+# is no finite number is quarantined alone; a month that is no mapping goes whole.
 for _leaf_name, _bad_leaf in (
     ("decimal comma", "12,5"), ("list", [1.0]), ("NaN", float("nan")), ("bool", True),
 ):
@@ -42645,9 +42644,9 @@ _ET_KEYS = {
     "set_thermal_params_no_hot_water": {"entry_ids", "keys"},
     "boost_invalid_duration": {"field", "value", "min", "max"},
     "run_optimization_no_prices": {"entry_ids"},
-    # D10-s1-02: the system-identification press's two refusals.
+    # D10-s1-02: the system-identification press's refusals; one key per sysid.ARM_REFUSAL_KEYS cause, its text's fields.
     "system_identification_disabled": {"entry_ids"},
-    "system_identification_not_armed": {"entry_ids", "reason"},
+    **{f"system_identification_not_armed_{k}": {"entry_ids", *_et_re.findall(r"\{(\w+)\}", _r9f41_sysid._ARM_CAUSE_TEXT[k])} for k in _r9f41_sysid.ARM_REFUSAL_KEYS},
     "run_optimization_solve_failed": {"entry_ids"},
     "simulate_plan_no_plan": {"entry_ids"},
     "simulate_plan_no_prices": {"entry_ids"},
@@ -52277,8 +52276,8 @@ async def _rc2_press(cls, setup):
     try:
         await ent.async_press()
     except Exception as err:  # noqa: BLE001 - an untranslated escape is the defect's shape
-        return type(err).__name__, getattr(err, "translation_key", None), coord
-    return None, None, coord
+        return type(err).__name__, getattr(err, "translation_key", None), coord, err
+    return None, None, coord, None
 
 
 def _rc2_sysid_off(coord):
@@ -52311,8 +52310,8 @@ R.check(
     _rc2_off[:2] == (_rc2_sve.__name__, "system_identification_disabled")
     and _rc2_off[2]._sysid.phase == "idle"
     and _rc2_on[:2] == (None, None) and _rc2_on[2]._sysid.phase == "armed"
-    and _rc2_recent[:2] == (_rc2_sve.__name__, "system_identification_not_armed")
-    and _rc2_recent[2]._sysid.phase == "idle",
+    and _rc2_recent[:2] == (_rc2_sve.__name__, "system_identification_not_armed_fit_recent_no_flow")
+    and _rc2_recent[2]._sysid.phase == "idle" and sorted(getattr(_rc2_recent[3], "translation_placeholders", None) or ()) == ["entry_ids", "fit_days", "fit_min_days"],
     f"option off -> {_rc2_off[:2]} phase {_rc2_off[2]._sysid.phase!r}; "
     f"ran just now -> {_rc2_recent[:2]}; "
     f"option on -> {_rc2_on[:2]} phase {_rc2_on[2]._sysid.phase!r}",
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 519a54fb6a..660f1c58f2 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -1082,4 +1082,98 @@ R.check(
 )
 
 
+R.section("R11-OUTSIDE-HYBRID-SOURCE-P2 part E (#4001, Markus8510): the external-heat slot read by its unit")
+# A boiler power sensor in the slot is a reading, not a flue code. The D12
+# rows: a temperature (degC, degF, padded unit), power (W, kW), energy (kWh),
+# unitless (0/1 and any other number), absent or unavailable.
+from heatpump_optimizer import inputs as _pe_inputs  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _PeCoord  # noqa: E402
+
+_PE_NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)
+
+
+class _PeHost:
+    _external_heat_override = _PeCoord._external_heat_override
+
+    def __init__(self) -> None:
+        self._external_probe_stale_warned = False
+
+
+def _pe_at(value, unit):
+    states = {} if value is None else {
+        "sensor.boiler": FakeState(value, last_updated=_PE_NOW, unit=unit)}
+    return _PeHost()._external_heat_override(
+        _InReader(FakeHass(states), {"external_heat_entity": "sensor.boiler"}, now=lambda: _PE_NOW))
+
+
+def _pe_read(value, unit):
+    return _InReader(
+        FakeHass({"sensor.boiler": FakeState(value, last_updated=_PE_NOW, unit=unit)}),
+        {"external_heat_entity": "sensor.boiler"}, now=lambda: _PE_NOW,
+    ).read("external_heat_entity")
+
+
+_pe_w = _pe_read("12000", "W")
+_pe_kw = _pe_read("12", "kW")
+R.check(
+    "part E: a W or kW power reading in the external-heat slot is accepted, "
+    "unit carried, not range-gated as a flue temperature (#4001)",
+    _pe_w.ok and _pe_w.value == 12000.0 and _pe_w.unit == "W"
+    and _pe_kw.ok and _pe_kw.unit == "kW",
+    f"W {_pe_w} kW {_pe_kw}",
+)
+R.check(
+    "part E: a temperature reading is still gated at FLUE_RANGE_C, in degC "
+    "and in degF converted (#4001)",
+    _pe_read("1500", "°C").problem == "implausible"
+    and _pe_read("-200", "°F").problem == "implausible"
+    and _pe_read("900", "°C").ok,
+)
+R.check(
+    "part E null control: a unitless reading is gated at FLUE_RANGE_C as "
+    "before (#4001)",
+    _pe_read("1500", None).problem == "implausible"
+    and _pe_read("-127", None).problem == "implausible"
+    and _pe_read("900", None).ok and _pe_read("-70", None).ok
+    and _pe_at("1500", None) is None
+    and _pe_inputs.plausible_c("power_entity", 1e6, "W")
+    and _pe_inputs.InputReading(key="k", entity_id=None).unit is None,
+)
+R.check(
+    "part E: FLUE_RANGE_C's upper end is inside the window, a hair above it "
+    "is not (#4202)",
+    _pe_read(str(_in_const.FLUE_RANGE_C[1]), None).ok
+    and _pe_read(str(_in_const.FLUE_RANGE_C[1] + 0.5), None).problem
+    == "implausible",
+)
+R.check(
+    "part E: a power sensor reads on above 100 W: 12 kW and 12000 W on, "
+    "31 W and 0.031 kW of standby off (#4001)",
+    _pe_at("12", "kW") is True and _pe_at("12000", "W") is True
+    and _pe_at("31", "W") is False and _pe_at("0.031", "kW") is False
+    and _pe_at("0.2", "kW") is True and _pe_at("100", "W") is False
+    and _pe_at("100", " W ") is False and _pe_at("101", " W ") is True,
+)
+R.check(
+    "part E: a unitless 0/1 reads off/on; any other unitless number is a "
+    "flue probe exactly as before (12 off, 45 and 900 on) (#4001)",
+    _pe_at("0", None) is False and _pe_at("1", None) is True
+    and _pe_at("12", None) is False and _pe_at("45", None) is True
+    and _pe_at("900", None) is True and _pe_at("30", None) is False
+    and _pe_at("30.5", None) is True,
+)
+R.check(
+    "part E: a degC flue probe reads as before, a degF one converted once, "
+    "and an energy unit reads nothing (#4001)",
+    _pe_at("45", "°C") is True and _pe_at("20", "°C") is False
+    and _pe_at("113", "°F") is True and _pe_at("68", "°F") is False
+    and _pe_at("30", "°C") is False and _pe_at("31", " °C ") is True
+    and _pe_at("5", "kWh") is None,
+)
+R.check(
+    "part E null control: an absent or unavailable slot reads nothing, as before (#4001)",
+    _pe_at(None, None) is None and _pe_at("unavailable", None) is None,
+)
+
+
 sys.exit(R.close("FEATURE CHECKS (inputs)"))
diff --git a/tests/features_model.py b/tests/features_model.py
index 33959427b4..b37b81bb1e 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -2013,6 +2013,137 @@ R.check(
     f"{_dg_rows}",
 )
 
+R.section("R11-SEAM-REASON-TEXT-SPLICE: a refused system-identification press names its cause in the user's language")
+# The press used to splice arm_refusal's English into {reason}, so sv and de read an English fragment. The census
+# drives every cause in ARM_REFUSAL_KEYS from real inputs and asserts it reached each. It reads the catalogue each
+# cause raises under: en spells exactly the text the press spliced (null control), sv and de carry none of the
+# cause's English words.
+import copy as _rts_copy  # noqa: E402
+import json as _rts_json  # noqa: E402
+import pickle as _rts_pickle  # noqa: E402
+import re as _rts_re  # noqa: E402
+
+from heatpump_optimizer import draw_range as _rts_dr  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalParameters as _rts_plant  # noqa: E402
+from plants import _CP_PROBE_CFG, _CP_T0, _cp_cfg, _CpOnCfg  # noqa: E402
+
+
+class _RtsOff(dict):
+    """An entry with the experiment switched off."""
+
+    system_identification_enabled = False
+
+
+def _rts_store(samples, days_ago):
+    """A draw store whose newest ceiling sample is ``days_ago`` old (12 samples: a learned top)."""
+    store, newest = _rts_dr.DrawRange(), (_CP_T0 - timedelta(days=days_ago)).timestamp()
+    for k in range(samples):
+        store.observe_ceiling(3.0, newest - (samples - 1 - k) * 1800.0)
+    return store
+
+
+class _RtsSilent(_tr_sysid.SystemIdentification):
+    """An arm refused with no cause published: ``arm_refusal``'s own fallback."""
+
+    def arm(self, *args, **kwargs):
+        return False
+
+
+def _rts(samples=482, cfg=None, draw=None, plant=None, last_run=None, sweep=False, ident=None):
+    ident = ident if ident is not None else _tr_sysid.SystemIdentification(_cp_cfg())
+    ident.last_run = last_run
+    return _tr_sysid.arm_refusal(ident, _CP_T0, _CpOnCfg() if cfg is None else cfg, plant, samples,
+                               _rts_dr.DrawRange() if draw is None else draw, sweep)
+
+
+_rts_probe = _CpOnCfg(_CP_PROBE_CFG)
+_rts_recent = _CP_T0 - timedelta(days=3)
+_rts_running = _tr_sysid.SystemIdentification(_cp_cfg())
+_rts_running_armed = _tr_sysid.arm_from_config(_rts_running, _CP_T0, _rts_probe, None, 482, _rts_dr.DrawRange())
+_rts_causes = {
+    "running": _rts(cfg=_rts_probe, ident=_rts_running),
+    "sweep_no_flow": _rts(plant=_rts_plant(), sweep=True),
+    "sweep_narrow": _rts(cfg=_rts_probe, plant=_rts_plant(min_electrical_power=2.0, max_electrical_power=2.0),
+                         sweep=True),
+    "slab_unconfigured": _rts(samples=150, plant=_rts_plant(slab_heat_transfer=0.0)),
+    "cannot_arm": _rts(ident=_RtsSilent(_cp_cfg())),
+    "converged_no_flow": _rts(),
+    "fit_recent_no_flow": _rts(samples=150, last_run=_rts_recent),
+    "converged_probe_recent": _rts(cfg=_rts_probe, draw=_rts_store(12, 1)),
+    "fit_recent_probe_recent": _rts(samples=150, cfg=_rts_probe, draw=_rts_store(12, 1), last_run=_rts_recent),
+}
+_RTS_PRE = "System identification was not armed for {entry_ids}: "
+_RTS_TR = Path(__file__).resolve().parents[1] / "custom_components" / "heatpump_optimizer" / "translations"
+# Every catalogue the integration ships but en, read from the directory: a language added later is held to the same
+# rule, and the precondition below refuses a census that reads fewer catalogues than the tree carries.
+_RTS_LANGS = sorted(p.stem for p in _RTS_TR.glob("*.json") if p.stem != "en")
+_rts_cat = {lang: _rts_json.loads((_RTS_TR / f"{lang}.json").read_text(encoding="utf-8"))["exceptions"]
+            for lang in ("en", *_RTS_LANGS)}
+
+
+def _rts_render(lang, cause):
+    """The press's message for ``cause`` in ``lang``, or ``None`` where the catalogue has no key for it."""
+    msg = _rts_cat[lang].get(f"system_identification_not_armed_{getattr(cause, 'key', None)}")
+    return None if msg is None else msg["message"].format(entry_ids="E", **cause.values)
+
+
+def _rts_english_words(lang, cause):
+    text = _rts_render(lang, cause)
+    return ["<no key>"] if text is None else sorted(
+        w for w in set(_rts_re.findall(r"[a-z]{4,}", str(cause))) if _rts_re.search(rf"\b{w}\b", text))
+
+
+R.check(
+    "every cause arm_refusal answers is reached from real inputs, and is the key the census names "
+    "(precondition: the census drives each of ARM_REFUSAL_KEYS); the switch off answers the keyed 'disabled'",
+    _rts_running_armed is True
+    and {k: getattr(c, "key", None) for k, c in _rts_causes.items()} == {k: k for k in _rts_causes}
+    and sorted(_rts_causes) == sorted(_tr_sysid.ARM_REFUSAL_KEYS)
+    and getattr(_rts(cfg=_RtsOff()), "key", None) == "disabled",
+    repr({k: (getattr(c, "key", None), str(c)) for k, c in _rts_causes.items()}),
+)
+_rts_vals = {"fit_days": "1.0", "fit_min_days": "7", "probe_days": "2.0", "probe_min_days": "30"}
+
+
+def _rts_published(reason):
+    """``arm_refusal``'s answer where the refused arm published ``reason`` as its result."""
+    ident = _RtsSilent(_cp_cfg())
+    ident.result = _tr_sysid.SysIdResult(completed=False, reason=reason)
+    return getattr(_rts(ident=ident), "key", None)
+
+
+_rts_domain = {k: _rts_published(_tr_sysid.ArmCause(k, **_rts_vals)) for k in _tr_sysid._ARM_CAUSE_TEXT}
+_rts_domain.update({"plain str": _rts_published("house already converged"), "empty": _rts_published("")})
+R.check(
+    "the refusal predicate's domain: a published cause the press can translate answers as itself; a part of a "
+    "composite, 'disabled', a plain or an empty string answers cannot_arm",
+    _rts_domain == {**{k: k if k in _tr_sysid.ARM_REFUSAL_KEYS else "cannot_arm" for k in _tr_sysid._ARM_CAUSE_TEXT},
+                    "plain str": "cannot_arm", "empty": "cannot_arm"},
+    repr(_rts_domain),
+)
+R.check(
+    "a cause copies and pickles as the keyed cause it is, as a str must (deepcopy, pickle round trip)",
+    all(type(d) is type(c) and [(x, getattr(x, "key", None), getattr(x, "values", None)) for x in (c, d)].count(
+        (c, getattr(c, "key", None), getattr(c, "values", None))) == 2 for c in _rts_causes.values()
+        for d in (_rts_copy.deepcopy(c), _rts_pickle.loads(_rts_pickle.dumps(c)))),
+)
+R.check(
+    "null control: each cause's en message is exactly the English the press spliced into {reason}",
+    all(_rts_render("en", c) == _RTS_PRE.format(entry_ids="E") + str(c) for c in _rts_causes.values()),
+    repr([(k, _rts_render("en", c)) for k, c in _rts_causes.items()
+          if _rts_render("en", c) != _RTS_PRE.format(entry_ids="E") + str(c)]),
+)
+R.check(
+    "every shipped language but en renders each refusal's cause in its language: no English word of the cause in "
+    "the message (precondition: the census reads sv and de among them)",
+    {"sv", "de"} <= set(_RTS_LANGS)
+    and all(not _rts_english_words(lang, c) and _rts_render(lang, c) != _rts_render("en", c)
+            for lang in _RTS_LANGS for c in _rts_causes.values()),
+    repr([(lang, k, _rts_english_words(lang, c)) for lang in _RTS_LANGS for k, c in _rts_causes.items()
+          if _rts_english_words(lang, c)]),
+)
+
+
 R.section("The DHW planner prices the coil at the published plan's wood (R11-NIGHTLY-COLD-RANK P1)")
 # The wood temperatures the DHW planner prices the coil at must be the ones the
 # published plan's coil reads, and the draws it credits the ones that coil
diff --git a/tests/features_plan.py b/tests/features_plan.py
index cc15a4677b..809a826cb0 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3802,6 +3802,40 @@ R.check(
     f"{_sco_box}",
 )
 
+R.section("R11-D17-lower-setpoint-max: the published lower-zone set-point stays at or below max_temperature")
+# The published lower-zone set-point was min_temp + p_norm * (span + 1.0), so
+# a full-power step published it 1.0 K above max_temperature. Cells: zones
+# {one, two} x lower emitter {floor, radiators} (radiator_power_fraction 0
+# and 1) x max_temperature {default, raised}, power swept below, across and
+# past the band. Null arms: one zone publishes no zone set-points; the upper
+# spans [min_temp, max_temp].
+_zs_bad = []
+for _zs_two in (False, True):
+    for _zs_frac in (0.0, 1.0):
+        for _zs_max in (_dsp_om.OptimizationConfig().max_temp, _dsp_om.OptimizationConfig().max_temp + 2.0):
+            _zs_cfg = _dsp_om.OptimizationConfig(max_temp=_zs_max)
+            _zs_up, _zs_lo = _dsp_om.HeatPumpOptimizer(
+                _dsp_om.ThermalModel(_dsp_om.ThermalParameters(
+                    min_electrical_power=1.0, max_electrical_power=6.0,
+                    two_zone_enabled=_zs_two, radiator_power_fraction=_zs_frac,
+                )),
+                _zs_cfg,
+            )._zone_setpoints(np.linspace(0.0, 7.0, 15))
+            _zs_ok = (
+                (_zs_up, _zs_lo) == ([], []) if not _zs_two else
+                max(_zs_lo) == _zs_max
+                and min(_zs_lo) == _zs_cfg.min_temp
+                and (_zs_up[0], _zs_up[-1]) == (_zs_cfg.min_temp, _zs_max)
+            )
+            if not _zs_ok:
+                _zs_bad.append((_zs_two, _zs_frac, _zs_max, _zs_up, _zs_lo))
+R.check(
+    "R11-D17-lower-setpoint-max: the published lower-zone set-point never "
+    "exceeds max_temperature and reaches it at full power; one zone publishes none",
+    not _zs_bad,
+    f"{_zs_bad}",
+)
+
 R.section("D14-s3-02: the solve an unload cancels, and the forecast both solve builds hand the solve")
 # The fixture is this script's own: a coordinator whose refresh reaches the
 # solve, with prices and weather for 48 h from the last whole hour.
@@ -4122,6 +4156,248 @@ R.check(
     f"_best_runs {_orr_best_calls}, re-solve None {_orr_rr_none}",
 )
 
+R.section("R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source in the objective")
+# -- R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source
+# inside the objective. A source with a cost prices its heat in both objective
+# twins, caps the terminal refill and is replayed; the reference never sees it.
+import math as _hs_math  # noqa: E402
+from dataclasses import replace as _hs_replace  # noqa: E402
+
+# Read through the optimizer, which imports each: the span's seam is the plan's.
+_hs_WS, _hs_Src = _dsp_om.WeatherSeries, _dsp_om.SecondSource
+_hs_vs = SimpleNamespace(priced_source=_dsp_om.priced_source, end_price=_dsp_om.end_price)
+
+_HS_N = 48
+# A fuel price inside the pump's own heat-price range on this forecast, so the
+# plan mixes the two. At 0.3 the plan leaves the source idle and its fuel is
+# solver residue, 2e-6 on one BLAS kernel and 0.0 on another (#4202).
+_HS_MID_COST = 0.1
+_hs_steps = np.arange(_HS_N)
+_hs_out = -5.0 + 3.0 * np.sin(2 * np.pi * _hs_steps / 96.0)
+_hs_prices = 1.0 + 0.8 * np.sin(2 * np.pi * (_hs_steps - 30) / 96.0)
+
+
+def _hs_opt():
+    p = _dsp_om.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=750.0)
+    p.mixing_valve_target = 21.0
+    return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(p), _dsp_om.OptimizationConfig())
+
+
+def _hs_state():
+    return _dsp_om.ThermalState(
+        room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
+        lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=35.0)
+
+
+def _hs_series(cost, cap=_hs_math.inf):
+    return _dsp_om.ForecastSeries(
+        prices=_hs_prices, outdoor_temps=_hs_out,
+        second_source=None if cap is None else _hs_Src(
+            capacity_kw=np.full(_HS_N, cap), design_spread_k=5.0),
+        source_cost=None if cost is None else np.full(_HS_N, cost))
+
+
+def _hs_solve(cost, cap=_hs_math.inf):
+    return _hs_opt().optimize(inputs=_dsp_om.SolveInputs(
+        state=_hs_state(), forecast=_hs_series(cost, cap),
+        start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+
+
+_hs_off = _hs_solve(None, None)
+_hs_free = _hs_solve(0.0)
+_hs_dear = _hs_solve(50.0)
+R.check(
+    "part 2: the source's fuel is priced inside the objective: free fuel runs the pump zero kWh, "
+    "fuel dearer than any pump heat leaves the source idle and the pump running (#4001)",
+    sum(_hs_free.power_schedule) == 0.0 and sum(_hs_free.source_kw_schedule) > 0.0
+    and sum(_hs_dear.power_schedule) > 0.0 and _hs_dear.source_fuel_cost < 0.01,
+    f"free pump {sum(_hs_free.power_schedule)} source {sum(_hs_free.source_kw_schedule or [0])}; "
+    f"dear pump {sum(_hs_dear.power_schedule)} fuel {_hs_dear.source_fuel_cost}",
+)
+_hs_nocost = _hs_solve(None)
+R.check(
+    "part 2 null control: no source, or a source with no cost, is the solve without one: "
+    "same plan bit for bit, no fuel and no source schedule (#4001)",
+    _hs_nocost.power_schedule == _hs_off.power_schedule
+    and _hs_nocost.objective_value == _hs_off.objective_value
+    and _hs_off.source_kw_schedule is None and _hs_off.source_fuel_cost is None
+    and _hs_nocost.source_fuel_cost is None
+    and _hs_vs.priced_source(_hs_Src(capacity_kw=np.zeros(_HS_N), design_spread_k=5.0), np.ones(_HS_N), _HS_N) == (None, None),
+)
+
+# The scalar objective and its batch twin, captured on the solve's own horizon.
+_hs_h = []
+_hs_real_space_only = _dsp_om.HeatPumpOptimizer._optimize_space_only
+
+
+def _hs_capture(self, h):
+    _hs_h.append(h)
+    return _hs_real_space_only(self, h)
+
+
+_dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_capture
+try:
+    _hs_cap_opt = _hs_opt()
+    _hs_mid = _hs_cap_opt.optimize(inputs=_dsp_om.SolveInputs(
+        state=_hs_state(), forecast=_hs_series(_HS_MID_COST), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+finally:
+    _dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_real_space_only
+_hs_hz = _hs_h[0]
+_, _hs_obj, _hs_objb, _hs_paid = _hs_cap_opt._solve_objectives(_hs_hz)
+R.check(
+    "part 2: the fuel is never in predicted_cost, which stays the electricity the plan buys (#4001)",
+    sum(_hs_mid.power_schedule) > 0.0 and _hs_mid.source_fuel_cost > 0.1
+    and _hs_mid.predicted_cost == float(_hs_paid(np.asarray(_hs_mid.power_schedule)))
+    and _hs_free.predicted_cost == 0.0
+    and abs(_hs_mid.source_fuel_cost - _HS_MID_COST * 0.25 * _hs_math.fsum(_hs_mid.source_kw_schedule)) < 1e-9,
+    f"pump {sum(_hs_mid.power_schedule)} fuel {_hs_mid.source_fuel_cost} predicted {_hs_mid.predicted_cost}",
+)
+_hs_rng = np.random.default_rng(4001)
+_hs_mat = _hs_rng.uniform(0.0, 3.0, size=(6, _HS_N))
+_hs_mat[0] = 0.0
+_hs_rows = [_hs_obj(row) for row in _hs_mat]
+_hs_batch = _hs_objb(_hs_mat)
+_hs_hz_off = _hs_replace(_hs_hz, second_source=None, source_cost=None)
+_, _hs_obj_off, _, _ = _hs_cap_opt._solve_objectives(_hs_hz_off)
+R.check(
+    "part 2: the batch twin equals the scalar objective bit for bit per row with the source priced, "
+    "and the source moves the objective of a schedule that leaves heat to it (#4001)",
+    all(a == b for a, b in zip(_hs_rows, _hs_batch.tolist()))
+    and _hs_obj(_hs_mat[0]) != _hs_obj_off(_hs_mat[0]),
+    f"scalar {_hs_rows} batch {_hs_batch.tolist()}",
+)
+
+# The terminal cap: a deficit is bought back at most at the source's price.
+_hs_tc_opt = _hs_opt()
+_hs_tc_args = (_hs_prices, _hs_out)
+_hs_tc_plain = _hs_tc_opt._terminal_cost(*_hs_tc_args)[0]
+_hs_tc_cheap = _hs_tc_opt._terminal_cost(*_hs_tc_args, source_price=0.01)[0]
+_hs_tc_dear = _hs_tc_opt._terminal_cost(*_hs_tc_args, source_price=1e6)[0]
+_hs_cold = [np.full(3, 15.0)] * 5
+R.check(
+    "part 2: the terminal refill is capped at the source's price where it is cheaper, "
+    "and unchanged where it is dearer (#4001)",
+    0.0 < _hs_tc_cheap(*_hs_cold) < _hs_tc_plain(*_hs_cold)
+    and _hs_tc_dear(*_hs_cold) == _hs_tc_plain(*_hs_cold)
+    and _hs_vs.end_price(_hs_hz.second_source, _hs_hz.source_cost) == _HS_MID_COST
+    and _hs_vs.end_price(None, None) is None,
+    f"cheap {_hs_tc_cheap(*_hs_cold)} plain {_hs_tc_plain(*_hs_cold)}",
+)
+
+# The replay and the reference.
+_hs_zero = np.zeros(_HS_N)
+_hs_rp = [
+    _hs_tc_opt._replay_end_state(_hs_state(), _hs_zero, _hs_WS.from_horizon(hz), 0.25)
+    for hz in (_hs_hz_off, _hs_hz)]
+_hs_ws_on = _hs_WS.from_horizon(_hs_hz)
+_hs_ws_off = _hs_WS.from_horizon(_hs_hz_off)
+_hs_bl_on = _hs_tc_opt._compute_baseline_power(_hs_ws_on, _hs_state(), 0.25)
+_hs_bl_off = _hs_tc_opt._compute_baseline_power(_hs_ws_off, _hs_state(), 0.25)
+R.check(
+    "part 2: the plan's end state is replayed with the source's heat, and the savings reference "
+    "is the pump alone: no reference path reads the source (#4001)",
+    _hs_rp[1].room_temperature > _hs_rp[0].room_temperature
+    and _hs_ws_on.second_source is _hs_hz.second_source
+    and np.array_equal(_hs_bl_on[0], _hs_bl_off[0])
+    and _hs_bl_on[1].room_temperature == _hs_bl_off[1].room_temperature,
+    f"replay {_hs_rp[0].room_temperature} -> {_hs_rp[1].room_temperature}",
+)
+_hs_ps_cost = np.full(_HS_N, 0.4)
+_hs_ps_cost[0] = np.nan
+_hs_ps_cost[-1] = 0.7
+_hs_ps, _hs_pc = _hs_vs.priced_source(
+    _hs_Src(capacity_kw=np.full(_HS_N - 2, 0.5), design_spread_k=5.0), _hs_ps_cost[:-3], _HS_N)
+_hs_end_cap = np.full(_HS_N, 2.0)
+_hs_end_cap[-1] = 0.0
+# A capacity reading below zero is a source that is off on that step, published as 0 kW.
+_hs_neg_cap = np.full(_HS_N, 1.5)
+_hs_neg_cap[2] = -3.0
+_hs_neg = _hs_vs.priced_source(_hs_Src(capacity_kw=_hs_neg_cap, design_spread_k=5.0), np.full(_HS_N, 0.4), _HS_N)[0]
+# A cost below zero is no price: that step carries no capacity and no fuel, and
+# a source priced below zero on every step is no source.
+_hs_negc_cost = np.full(_HS_N, 0.4)
+_hs_negc_cost[4] = -1.0
+_hs_negc, _hs_negc_c = _hs_vs.priced_source(
+    _hs_Src(capacity_kw=np.full(_HS_N, 1.5), design_spread_k=5.0), _hs_negc_cost, _HS_N)
+_hs_negc_all = _hs_vs.priced_source(
+    _hs_Src(capacity_kw=np.full(_HS_N, 1.5), design_spread_k=5.0), np.full(_HS_N, -1.0), _HS_N)
+R.check(
+    "part 2: a step with no cost, or past the forecast, carries no source capacity and no cost; "
+    "a capacity below zero is published as none, a cost below zero carries no capacity and no fuel; "
+    "the terminal cap reads the last step's cost, and only where the source is on there (#4001)",
+    _hs_ps is not None and _hs_ps.capacity_kw[0] == 0.0 and _hs_pc[0] == 0.0
+    and _hs_neg.capacity_kw[2] == 0.0 and _hs_neg.capacity_kw[3] == 1.5
+    and _hs_negc.capacity_kw[4] == 0.0 and _hs_negc_c[4] == 0.0
+    and _hs_negc.capacity_kw[5] == 1.5 and _hs_negc_c[5] == 0.4
+    and _hs_negc_all == (None, None)
+    and _hs_ps.capacity_kw[1] == 0.5 and _hs_pc[1] == 0.4
+    and not _hs_ps.capacity_kw[_HS_N - 3:].any() and not _hs_pc[_HS_N - 3:].any()
+    and _hs_vs.end_price(_hs_Src(capacity_kw=np.full(_HS_N, 2.0), design_spread_k=5.0), _hs_ps_cost) == 0.7
+    and _hs_vs.end_price(_hs_Src(capacity_kw=_hs_end_cap, design_spread_k=5.0), _hs_ps_cost) is None,
+    f"capacity {_hs_ps and _hs_ps.capacity_kw[:3]} cost {_hs_pc}",
+)
+
+# The hot-water path publishes the source's schedule and fuel like the space path.
+_hs_dp = _dsp_om.ThermalParameters(
+    mixing_valve_mode="manual", buffer_tank_volume=750.0, dhw_enabled=True, dhw_tank_volume=200.0)
+_hs_dp.mixing_valve_target = 21.0
+_hs_dhw = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_hs_dp), _dsp_om.OptimizationConfig()).optimize(
+    inputs=_dsp_om.SolveInputs(
+        state=_dsp_om.ThermalState(
+            room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
+            lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=35.0,
+            dhw_temperature=48.0, dhw_hours_since_legionella=20.0),
+        forecast=_hs_series(0.0), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+R.check(
+    "part 2: the hot-water solve path publishes the source's kW schedule and its fuel (#4001)",
+    _hs_dhw.dhw_power_schedule != [] and _hs_dhw.source_kw_schedule is not None
+    and sum(_hs_dhw.source_kw_schedule) > 0.0 and _hs_dhw.source_fuel_cost == 0.0,
+    f"dhw {sum(_hs_dhw.dhw_power_schedule)} source {_hs_dhw.source_kw_schedule and sum(_hs_dhw.source_kw_schedule)}",
+)
+# D12 matrix over the plant axes part 2 reaches (owner order 2026-12-04/05):
+# layout (one zone / two zones), valve mode, tank volume at its range, emitter
+# spread, and PV surplus. Per row: a zero-capacity source is the solve without
+# one bit for bit (the null), and free fuel never plans more pump kWh than off.
+_hs_mx = {}
+for _hs_tz in (False, True):
+    for _hs_mode in ("manual", "smart_write"):
+        for _hs_l in (100.0, 750.0, 3000.0):
+            for _hs_pv in (None, np.full(24, 1.0)):
+                _hs_mp = _dsp_om.ThermalParameters(
+                    mixing_valve_mode=_hs_mode, buffer_tank_volume=_hs_l, two_zone_enabled=_hs_tz,
+                    emitter_design_delta_t=15.0 if _hs_tz else 5.0)
+                _hs_mp.mixing_valve_target = 21.0
+                _hs_mcfg = _dsp_om.OptimizationConfig()
+
+                def _hs_m(cap, cost, _p=_hs_mp, _c=_hs_mcfg, _pv=_hs_pv):
+                    return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_p), _c).optimize(
+                        inputs=_dsp_om.SolveInputs(
+                            state=_hs_state(), start_time=datetime(2026, 1, 10, tzinfo=UTC),
+                            forecast=_dsp_om.ForecastSeries(
+                                prices=_hs_prices[:24], outdoor_temps=_hs_out[:24], pv_surplus=_pv,
+                                second_source=None if cap is None else _hs_Src(
+                                    capacity_kw=np.full(24, cap), design_spread_k=5.0),
+                                source_cost=None if cost is None else np.full(24, cost))))
+                _hs_m_off, _hs_m_zero, _hs_m_free = _hs_m(None, None), _hs_m(0.0, 0.0), _hs_m(_hs_math.inf, 0.0)
+                _hs_mx[(_hs_tz, _hs_mode, _hs_l, _hs_pv is not None)] = (
+                    _hs_m_zero.power_schedule == _hs_m_off.power_schedule
+                    and _hs_m_zero.objective_value == _hs_m_off.objective_value
+                    and _hs_m_zero.source_kw_schedule is None,
+                    sum(_hs_m_free.power_schedule) <= sum(_hs_m_off.power_schedule) + 1e-9,
+                )
+R.check(
+    "part 2 D12 matrix: on every layout, valve mode, tank volume and PV row a zero-capacity source "
+    "is the solve without one bit for bit, and free fuel never plans more pump kWh (#4001)",
+    len(_hs_mx) == 24 and all(a and b for a, b in _hs_mx.values()),
+    f"{ {k: v for k, v in _hs_mx.items() if not all(v)} }",
+)
+import subprocess as _hs_sp  # noqa: E402
+R.check(
+    "part 2: the hot-water planner reads no source (pricing pump hot water against it is part 5) (#4001)",
+    _hs_sp.run(["git", "grep", "-n", "second_source", "--",
+                "custom_components/heatpump_optimizer/dhw_planner.py"],
+               capture_output=True, text=True).stdout == "",
+)
 
 # --- heat price per plan step (#4167, requested by rasenschachmatt) -----------
 R.section("the plan publishes each step's heat price: its price over the COP it planned (#4167)")
@@ -4463,4 +4739,51 @@ R.check(
     "",
 )
 
+R.section("R11-MUTPIN-silent-mode: silent_mode.caps's first guard returns before the step walk")
+
+# caps's first guard is an early-out: on each of its boundaries the walk would
+# find nothing below nameplate and return None anyway, so the None alone cannot
+# see a moved bound (`>` for `>=`, `<` for `<=`). The guard owns that the step
+# grid is never built, so spy on `utc_step_starts`; a negative horizon, which
+# the walk would refuse (np.full), must be None as well.
+from zoneinfo import ZoneInfo as _SmbZone  # noqa: E402
+
+from heatpump_optimizer import silent_mode as _smb_sm  # noqa: E402
+from heatpump_optimizer.dhw_schedule import parse_windows as _smb_parse  # noqa: E402
+
+_smb_eve = datetime(2026, 1, 15, 20, 0, tzinfo=_SmbZone("Europe/Stockholm"))
+_smb_grid_seen: list[int] = []
+_smb_grid_real = _smb_sm.utc_step_starts
+
+
+def _smb_grid_spy(*args, **kwargs):
+    _smb_grid_seen.append(1)
+    return _smb_grid_real(*args, **kwargs)
+
+
+_smb_bound_cases = {
+    "fraction exactly 1.0": (96, 1.0, 5.0),
+    "nameplate exactly 0.0": (96, 0.7, 0.0),
+    "horizon exactly 0 steps": (0, 0.7, 5.0),
+    "horizon of -1 steps": (-1, 0.7, 5.0),
+}
+_smb_bound_out: dict[str, str] = {}
+_smb_sm.utc_step_starts = _smb_grid_spy
+try:
+    for _smb_bk, (_smb_bn, _smb_bf, _smb_bp) in _smb_bound_cases.items():
+        _smb_grid_seen.clear()
+        try:
+            _smb_br = repr(_smb_sm.caps(_smb_eve, _smb_bn, 0.25,
+                                        _smb_parse("22:00-06:00"), _smb_bf, _smb_bp))
+        except Exception as _smb_be:  # noqa: BLE001 -- the mutant's raise is the reading
+            _smb_br = type(_smb_be).__name__
+        _smb_bound_out[_smb_bk] = f"{_smb_br}, grids built {len(_smb_grid_seen)}"
+finally:
+    _smb_sm.utc_step_starts = _smb_grid_real
+R.check(
+    "on each bound of the first guard caps returns None before building the step grid",
+    all(v == "None, grids built 0" for v in _smb_bound_out.values()),
+    f"{_smb_bound_out}",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 9f42162c60..048d5dd6c9 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.3.0
+# claims-for: 10.4.0
 #
-# v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
+# v10.4.0: Hybrid heat source P2, reason-text splice, features freeze hotfix. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index d1c19f7d50..1b368844e7 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,22 +62,14 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.3.0
+# claims-for: 10.4.0
 #
-# v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
+# v10.4.0: Hybrid heat source P2, reason-text splice, features freeze hotfix. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-# R11-D12-BUFFER-LABEL-P2: the sensor advisor names the buffer probe's
-# candidate "System water temperature", not "Buffer tank temperature", for a
-# buffer the model does not run as a store (each of these five installs'
-# default buffer) -- the sensor_advisor candidates[*].label leaf, text only;
-# no plan value moves.
-#
-coord_all_features  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
-coord_dhw  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
-coord_grid_fee  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
-coord_minimal  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
-coord_two_zone  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
+valve_storage_flat_prices # R11-D17-lower-setpoint-max: _zone_setpoints maps the lower zone onto [min_temp, max_temp] as the upper, no longer over span + 1.0, so every lower_setpoints leaf with planned power above the band's floor moves DOWN (toward upper_setpoints, never above max_temp); no other leaf moves (the plan, power and upper_setpoints byte-identical to the merge base, env_drift.py --all).
+valve_storage_low_target # R11-D17-lower-setpoint-max: _zone_setpoints maps the lower zone onto [min_temp, max_temp] as the upper, no longer over span + 1.0, so every lower_setpoints leaf with planned power above the band's floor moves DOWN (toward upper_setpoints, never above max_temp); no other leaf moves (the plan, power and upper_setpoints byte-identical to the merge base, env_drift.py --all).
+valve_storage_small_tank # R11-D17-lower-setpoint-max: _zone_setpoints maps the lower zone onto [min_temp, max_temp] as the upper, no longer over span + 1.0, so every lower_setpoints leaf with planned power above the band's floor moves DOWN (toward upper_setpoints, never above max_temp); no other leaf moves (the plan, power and upper_setpoints byte-identical to the merge base, env_drift.py --all).
 config_flow # R11-D12-tank-ambient-entity: the heat-storage page's plant_room section gains buffer_room_temp_entity (an optional temperature-sensor EntitySelector, no default), so the seed and the seeded and plain renders each gain one field; every moved leaf (3) is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture configures the sensor, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index f85c8ba2ae..6761861e78 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -6044,7 +6044,8 @@ class _MsvOverrideHost:
 
 
 def _msv_probe(value):
-    return _MsvOverrideHost().read(SimpleNamespace(ok=True, value=value, stale=False, problem=None))
+    # A unitless probe: InputReading carries the state's unit (#4001), absent here.
+    return _MsvOverrideHost().read(SimpleNamespace(ok=True, value=value, stale=False, problem=None, unit=None))
 
 
 def _pin_msv_03186ecd():
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
deleted file mode 100644
index 57b847d5fb..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override CMP_BOUND 03186ecd",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            return probe.value > 30.0",
-  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return probe.value >= 30.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.03186ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.03186ecd.json
deleted file mode 100644
index 7f1424a60a..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.03186ecd.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 03186ecd",
-  "killed_by": "tests/features.py",
-  "old": "            return probe.value > 30.0",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.37e57468.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.37e57468.json
new file mode 100644
index 0000000000..1a14da4e74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.37e57468.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 37e57468",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return extheat.reading_of(probe.value, probe.unit)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.normalize_profile.CLAMP_DROP.2049cabe.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.normalize_profile.CLAMP_DROP.2049cabe.json
new file mode 100644
index 0000000000..a69a7a3bf7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.normalize_profile.CLAMP_DROP.2049cabe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.normalize_profile CLAMP_DROP 2049cabe",
+  "killed_by": "tests/features.py",
+  "old": "                low, high = (mid, high) if np.mean(np.clip(raw * mid, lo, hi)) < 1.0 else (low, mid)",
+  "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`low, high = (mid, high) if np.mean((raw * mid)) < 1.0 else (low, mid)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.906f4225.json b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.906f4225.json
new file mode 100644
index 0000000000..6ee198bc87
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.906f4225.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:<module> CONST 906f4225",
+  "killed_by": "tests/features_inputs.py",
+  "old": "EXTERNAL_HEAT_POWER_ON_KW = 0.1",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`EXTERNAL_HEAT_POWER_ON_KW = 0.2`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.def04d54.json b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.def04d54.json
new file mode 100644
index 0000000000..1f4f904023
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.def04d54.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:<module> CONST def04d54",
+  "killed_by": "tests/features_inputs.py",
+  "old": "EXTERNAL_HEAT_FLUE_ON_C = 30.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`EXTERNAL_HEAT_FLUE_ON_C = 60.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.3fc6034a.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.3fc6034a.json
new file mode 100644
index 0000000000..e5a1c8dcf2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.3fc6034a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of CMP_BOUND 3fc6034a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return None if kw is None else kw >= EXTERNAL_HEAT_POWER_ON_KW`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4781c238.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4781c238.json
new file mode 100644
index 0000000000..de6e2a1f10
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4781c238.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of CMP_BOUND 4781c238",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return value > EXTERNAL_HEAT_FLUE_ON_C",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return value >= EXTERNAL_HEAT_FLUE_ON_C`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4e800cb5.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4e800cb5.json
new file mode 100644
index 0000000000..d02285903d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4e800cb5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of CMP_BOUND 4e800cb5",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return value == 1.0 or value > EXTERNAL_HEAT_FLUE_ON_C",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return value == 1.0 or value >= EXTERNAL_HEAT_FLUE_ON_C`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.42c522d6.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.42c522d6.json
new file mode 100644
index 0000000000..02a8cfd42e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.42c522d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of GUARD_OFF 42c522d6",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if (unit := str(unit).strip()) in TEMPERATURE_UNIT_TO_C:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.b46fca00.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.b46fca00.json
new file mode 100644
index 0000000000..f162764fe6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.b46fca00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of GUARD_OFF b46fca00",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if unit is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.RETURN_DEL.3fc6034a.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.RETURN_DEL.3fc6034a.json
new file mode 100644
index 0000000000..af9f15689c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.RETURN_DEL.3fc6034a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of RETURN_DEL 3fc6034a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.8dc5d39f.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.8dc5d39f.json
new file mode 100644
index 0000000000..9d926e5a63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.8dc5d39f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read GUARD_OFF 8dc5d39f",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if not plausible_c(key, value, reading.unit):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.b6cd6584.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.b6cd6584.json
deleted file mode 100644
index bb60905242..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.b6cd6584.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read GUARD_OFF b6cd6584",
-  "killed_by": "tests/features.py",
-  "old": "        if not plausible_c(key, value):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 48b696c19761a7f5f0a440891a932c87fa509515: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_power_kw.GUARD_OFF.a5e2ead3.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_power_kw.GUARD_OFF.a5e2ead3.json
new file mode 100644
index 0000000000..11ab1850fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_power_kw.GUARD_OFF.a5e2ead3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_power_kw GUARD_OFF a5e2ead3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if reading.value is None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.CMP_BOUND.d91c5456.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.CMP_BOUND.d91c5456.json
new file mode 100644
index 0000000000..2931e1f9e0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.CMP_BOUND.d91c5456.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c CMP_BOUND d91c5456",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return window[0] <= value_c <= window[1]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return window[0] < value_c <= window[1]`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.GUARD_OFF.efb48170.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.GUARD_OFF.efb48170.json
new file mode 100644
index 0000000000..38561f8386
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.GUARD_OFF.efb48170.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c GUARD_OFF efb48170",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if window is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.a1129fb0.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.a1129fb0.json
deleted file mode 100644
index c328154c1e..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.a1129fb0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c RETURN_DEL a1129fb0",
-  "killed_by": "tests/features.py",
-  "old": "    return window is None or window[0] <= value_c <= window[1]",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 48b696c19761a7f5f0a440891a932c87fa509515: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.d91c5456.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.d91c5456.json
new file mode 100644
index 0000000000..ddcb6f2aa1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.d91c5456.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c RETURN_DEL d91c5456",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return window[0] <= value_c <= window[1]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._cost_terms_batch.GUARD_OFF.563cd0fa.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._cost_terms_batch.GUARD_OFF.563cd0fa.json
new file mode 100644
index 0000000000..a51739a290
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._cost_terms_batch.GUARD_OFF.563cd0fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._cost_terms_batch GUARD_OFF 563cd0fa",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if fuel_cost_of is not None:  # per row, the scalar objective's own function (#4001)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # per row, the scalar objective's own function (#4001)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_objectives.objective.GUARD_OFF.8cee9784.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_objectives.objective.GUARD_OFF.8cee9784.json
new file mode 100644
index 0000000000..a26f931922
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_objectives.objective.GUARD_OFF.8cee9784.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_objectives.objective GUARD_OFF 8cee9784",
+  "killed_by": "tests/features_plan.py",
+  "old": "            if fuel_cost_of is not None:  # inside the objective both arms score (#4001)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # inside the objective both arms score (#4001)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._terminal_cost.GUARD_OFF.6173e994.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._terminal_cost.GUARD_OFF.6173e994.json
new file mode 100644
index 0000000000..1d97368df2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._terminal_cost.GUARD_OFF.6173e994.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._terminal_cost GUARD_OFF 6173e994",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if source_price is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.CLAMP_DROP.0ebbb5cf.json b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.CLAMP_DROP.0ebbb5cf.json
new file mode 100644
index 0000000000..b1b89a77b2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.CLAMP_DROP.0ebbb5cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_source_capped CLAMP_DROP 0ebbb5cf",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return min(row_cost(values), source_price * sum(values))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (row_cost(values))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.RETURN_DEL.0ebbb5cf.json b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.RETURN_DEL.0ebbb5cf.json
new file mode 100644
index 0000000000..16bc2982ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.RETURN_DEL.0ebbb5cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_source_capped RETURN_DEL 0ebbb5cf",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return min(row_cost(values), source_price * sum(values))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/power_guard.py/GuardState.update.RETURN_DEL.6e109ed8.json b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.update.RETURN_DEL.6e109ed8.json
new file mode 100644
index 0000000000..17fad9607c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.update.RETURN_DEL.6e109ed8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/power_guard.py:GuardState.update RETURN_DEL 6e109ed8",
+  "killed_by": "tests/features.py",
+  "old": "        return window_changed",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/silent_mode.py/caps.CMP_BOUND.c6a6886c.json b/tests/mutation_ledger/killed_by/silent_mode.py/caps.CMP_BOUND.c6a6886c.json
new file mode 100644
index 0000000000..3af0281faa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/silent_mode.py/caps.CMP_BOUND.c6a6886c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/silent_mode.py:caps CMP_BOUND c6a6886c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
+  "reason": "Pinned by hand (R11-MUTPIN-silent-mode): each moved bound (`fraction > 1.0`, `p_max < 0.0`, `n_steps < 0`) builds the step grid on its boundary case, where the guard returns first. Proof: tools/audit/seat/mutant_run.py --probe with tests/features_plan.py as the killing command: killed by its check 'on each bound of the first guard caps returns None before building the step grid' (section R11-MUTPIN-silent-mode), which spies on utc_step_starts; the same check passes unmutated."
+}
diff --git a/tests/mutation_ledger/killed_by/silent_mode.py/caps.GUARD_OFF.c6a6886c.json b/tests/mutation_ledger/killed_by/silent_mode.py/caps.GUARD_OFF.c6a6886c.json
new file mode 100644
index 0000000000..154dfccbd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/silent_mode.py/caps.GUARD_OFF.c6a6886c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/silent_mode.py:caps GUARD_OFF c6a6886c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
+  "reason": "Pinned by hand (R11-MUTPIN-silent-mode): `if False:` builds the step grid on every boundary case and raises ValueError from np.full on the -1-step horizon. Proof: tools/audit/seat/mutant_run.py --probe with tests/features_plan.py as the killing command: killed by its check 'on each bound of the first guard caps returns None before building the step grid' (section R11-MUTPIN-silent-mode), which spies on utc_step_starts; the same check passes unmutated."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/ArmCause.__new__.RETURN_DEL.de62e0ab.json b/tests/mutation_ledger/killed_by/sysid.py/ArmCause.__new__.RETURN_DEL.de62e0ab.json
new file mode 100644
index 0000000000..ce544fb8d4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/ArmCause.__new__.RETURN_DEL.de62e0ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:ArmCause.__new__ RETURN_DEL de62e0ab",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return cause",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_fit_waits.RETURN_DEL.41ca9f32.json b/tests/mutation_ledger/killed_by/sysid.py/_fit_waits.RETURN_DEL.41ca9f32.json
deleted file mode 100644
index e8dc2846d1..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/_fit_waits.RETURN_DEL.41ca9f32.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:_fit_waits RETURN_DEL 41ca9f32",
-  "killed_by": "tests/features.py",
-  "old": "    return f\"ran {days:.1f} days ago; waiting for the {cfg.min_days_between_runs:.0f} day minimum\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_fit_waits.RETURN_DEL.49a5ab7b.json b/tests/mutation_ledger/killed_by/sysid.py/_fit_waits.RETURN_DEL.49a5ab7b.json
new file mode 100644
index 0000000000..1e5e0fde3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_fit_waits.RETURN_DEL.49a5ab7b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_fit_waits RETURN_DEL 49a5ab7b",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return ArmCause(\"fit_recent\", fit_days=f\"{days:.1f}\", fit_min_days=f\"{cfg.min_days_between_runs:.0f}\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_probe_waits.RETURN_DEL.b60481bc.json b/tests/mutation_ledger/killed_by/sysid.py/_probe_waits.RETURN_DEL.b60481bc.json
new file mode 100644
index 0000000000..1db575d168
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_probe_waits.RETURN_DEL.b60481bc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_probe_waits RETURN_DEL b60481bc",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return ArmCause(\"probe_recent\", probe_days=f\"{days:.1f}\", probe_min_days=f\"{wait:.0f}\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_probe_waits.RETURN_DEL.e1fb16c0.json b/tests/mutation_ledger/killed_by/sysid.py/_probe_waits.RETURN_DEL.e1fb16c0.json
deleted file mode 100644
index 0f26bacc60..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/_probe_waits.RETURN_DEL.e1fb16c0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:_probe_waits RETURN_DEL e1fb16c0",
-  "killed_by": "tests/features.py",
-  "old": "    return f\"the ceiling probe ran {days:.1f} days ago, waiting for the {wait:.0f} day minimum\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.BOOLOP.107be703.json b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.BOOLOP.107be703.json
new file mode 100644
index 0000000000..2ac637f4f4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.BOOLOP.107be703.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:arm_refusal BOOLOP 107be703",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return reason if isinstance(reason, ArmCause) and reason.key in ARM_REFUSAL_KEYS else ArmCause(\"cannot_arm\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return reason if isinstance(reason, ArmCause) or reason.key in ARM_REFUSAL_KEYS else ArmCause(\"cannot_arm\")`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.RETURN_DEL.107be703.json b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.RETURN_DEL.107be703.json
new file mode 100644
index 0000000000..9cddffca11
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.RETURN_DEL.107be703.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:arm_refusal RETURN_DEL 107be703",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return reason if isinstance(reason, ArmCause) and reason.key in ARM_REFUSAL_KEYS else ArmCause(\"cannot_arm\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.RETURN_DEL.51119fcb.json b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.RETURN_DEL.51119fcb.json
deleted file mode 100644
index 6a90056fa0..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.RETURN_DEL.51119fcb.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:arm_refusal RETURN_DEL 51119fcb",
-  "killed_by": "tests/features.py",
-  "old": "    return ident.result.reason or \"the experiment cannot be armed now\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/end_price.CMP_BOUND.710d3d6c.json b/tests/mutation_ledger/killed_by/valve_store.py/end_price.CMP_BOUND.710d3d6c.json
new file mode 100644
index 0000000000..e8d6e5d074
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/end_price.CMP_BOUND.710d3d6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:end_price CMP_BOUND 710d3d6c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if series is None or cost is None or not series.capacity_kw[-1] >= 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/end_price.GUARD_OFF.710d3d6c.json b/tests/mutation_ledger/killed_by/valve_store.py/end_price.GUARD_OFF.710d3d6c.json
new file mode 100644
index 0000000000..a6a768e8da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/end_price.GUARD_OFF.710d3d6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:end_price GUARD_OFF 710d3d6c",
+  "killed_by": "tests/stress.py",
+  "old": "    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/end_price.RETURN_DEL.05abe6bc.json b/tests/mutation_ledger/killed_by/valve_store.py/end_price.RETURN_DEL.05abe6bc.json
new file mode 100644
index 0000000000..a57b66fe8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/end_price.RETURN_DEL.05abe6bc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:end_price RETURN_DEL 05abe6bc",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return float(cost[-1])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/fuel_cost.RETURN_DEL.bb9bf013.json b/tests/mutation_ledger/killed_by/valve_store.py/fuel_cost.RETURN_DEL.bb9bf013.json
new file mode 100644
index 0000000000..8fed5af026
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/fuel_cost.RETURN_DEL.bb9bf013.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:fuel_cost RETURN_DEL bb9bf013",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return math.fsum((cost * source_kw).tolist()) * dt",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.GUARD_OFF.93075538.json b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.GUARD_OFF.93075538.json
new file mode 100644
index 0000000000..4e6d2045c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.GUARD_OFF.93075538.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:fuel_report GUARD_OFF 93075538",
+  "killed_by": "tests/plan_view.py",
+  "old": "    if cost is None or source_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.RETURN_DEL.04693fa0.json b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.RETURN_DEL.04693fa0.json
new file mode 100644
index 0000000000..e86e39cdbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.RETURN_DEL.04693fa0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:fuel_report RETURN_DEL 04693fa0",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return source_kw.tolist(), fuel_cost(cost, source_kw, dt)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CLAMP_DROP.01e53016.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CLAMP_DROP.01e53016.json
new file mode 100644
index 0000000000..5d0a12b1da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CLAMP_DROP.01e53016.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source CLAMP_DROP 01e53016",
+  "killed_by": "tests/features_plan.py",
+  "old": "    cap = np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)[:n_steps]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cap = (np.asarray(series.capacity_kw, dtype=float))[:n_steps]`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.4821f141.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.4821f141.json
new file mode 100644
index 0000000000..a9f1999418
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.4821f141.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source CMP_BOUND 4821f141",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not np.any(capacity > 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not np.any(capacity >= 0.0):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.9eed542e.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.9eed542e.json
new file mode 100644
index 0000000000..55d94ce6ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.9eed542e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source CMP_BOUND 9eed542e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    priced = np.isfinite(cost) & (cost >= 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`priced = np.isfinite(cost) & (cost > 0.0)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.4821f141.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.4821f141.json
new file mode 100644
index 0000000000..96a99f6a44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.4821f141.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source GUARD_OFF 4821f141",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not np.any(capacity > 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.9d68c696.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.9d68c696.json
new file mode 100644
index 0000000000..b5a29beb7c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.9d68c696.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source GUARD_OFF 9d68c696",
+  "killed_by": "tests/stress.py",
+  "old": "    if series is None or cost is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.RETURN_DEL.45c7cf37.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.RETURN_DEL.45c7cf37.json
new file mode 100644
index 0000000000..3982434bda
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.RETURN_DEL.45c7cf37.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source RETURN_DEL 45c7cf37",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return replace(series, capacity_kw=capacity), np.where(priced, cost, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index eb8b5a76de..a23364f9d4 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -5,6 +5,12 @@
     "owner": "debt:D3-s2",
     "run": "48199695425"
   },
+  "custom_components/heatpump_optimizer/__init__.py:_take_fresh_handover GUARD_OFF 4adf9e60": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    if payload is None or stamped_at is None:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/accuracy.py:<module> CONST 0f08d8c3": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "LEAD_SIGMA_ALPHA = 0.05",
@@ -125,6 +131,12 @@
     "owner": "debt:D3-s3",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 47706434": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "COMFORT_WEIGHT_MAX = 40.0",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.from_dict CMP_BOUND d0d7d8b0": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if stored_configured is None or abs(stored_configured - configured_weight) > 1e-6:",
@@ -137,6 +149,12 @@
     "owner": "debt:D3-s3",
     "run": "48199695425"
   },
+  "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CMP_BOUND 941112a9": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if temperature_span > comfort_band * FLAT_PROFILE_BAND_FRACTION:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CMP_BOUND ce78ab5f": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if comfort_band <= 0 or days <= 0:",
@@ -155,72 +173,6 @@
     "owner": "debt:D3-s3",
     "run": "47454846151"
   },
-  "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._entry_from_context GUARD_OFF 3978d04b": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "            if entry.entry_id == entry_id:",
-    "owner": "debt:D3-s3",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow BOOLOP 3b6ebe92": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if row.step == \"entities_pump\" and row.default is _STORED",
-    "owner": "debt:D3-s3",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF 6cb8c31e": {
-    "head": "3f27f27d600a4427b574d282377658979ecb700f",
-    "old": "        if wood_furnace_on(merged):",
-    "owner": "debt:D3-s3",
-    "run": "47590023953"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_prefill_fits CMP_BOUND 4f9bb701": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    return bool(widget.config[\"min\"] <= value <= widget.config[\"max\"])",
-    "owner": "debt:D3-s3",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP 8bcd0660": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
-    "owner": "debt:D3-s3",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_same_setting RETURN_DEL 4b4b35b0": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    return False",
-    "owner": "debt:D3-s3",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit BOOLOP 26d4c6be": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    if low is None and high is None:",
-    "owner": "debt:D3-s3",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if fitted_high is not None and number_value > fitted_high:",
-    "owner": "debt:D3-s3",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 994e9389": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        if fitted_low is not None and number_value < fitted_low:",
-    "owner": "debt:D3-s3",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit GUARD_OFF 26d4c6be": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "    if low is None and high is None:",
-    "owner": "debt:D3-s3",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL ccab1713": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "            return \"cannot_connect\"",
-    "owner": "debt:D3-s3",
-    "run": "47242562693"
-  },
   "custom_components/heatpump_optimizer/const.py:buffer_cooling_rate_bounds GUARD_OFF b75bc590": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if area <= 0.0 or capacity <= 0.0:",
@@ -581,12 +533,24 @@
     "owner": "debt:D3-s3",
     "run": "47957158879"
   },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._rate CMP_BOUND eadff52f": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if dt_h < cfg.min_sample_hours or dt_h > cfg.max_sample_hours:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_activation RETURN_DEL 24bebf96": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "                return self.state",
     "owner": "debt:D3-s3",
     "run": "48199695425"
   },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement CMP_BOUND 66b67c4f": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 66b67c4f": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:",
@@ -629,6 +593,12 @@
     "owner": "debt:D3-s3",
     "run": "47957158879"
   },
+  "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe GUARD_OFF 336a6ca0": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if not np.isfinite(measured_supply) or not np.isfinite(curve_supply):",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/freq_control.py:<module> CONST a7f8a383": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "FREQ_DIVERGENCE_HZ = 5.0",
@@ -695,6 +665,12 @@
     "owner": "debt:D3-s3",
     "run": "48199695425"
   },
+  "custom_components/heatpump_optimizer/grid_fee.py:GridFeeSchedule.fee_vector GUARD_OFF 0949ca40": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if self.mode == MODE_NONE or n == 0:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/grid_fee.py:_parse_rule GUARD_OFF f8c4994a": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not sep:",
@@ -749,12 +725,6 @@
     "owner": "debt:D3-s2",
     "run": "47725304194"
   },
-  "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.is_expired CMP_BOUND 3514ea5b": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
-    "owner": "debt:D3-s3",
-    "run": "47803733511"
-  },
   "custom_components/heatpump_optimizer/mixing_valve.py:recommend_target CMP_BOUND ceef2c96": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
@@ -797,196 +767,28 @@
     "owner": "debt:D3-s3",
     "run": "47725304194"
   },
-  "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.snowfall_for RETURN_DEL 756e886c": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        return self._snowfall.mean_over(start, start + duration)",
-    "owner": "debt:D3-s3",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CLAMP_DROP d283bb4f": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        n_12h = min(int(12 / dt_hours), n)",
-    "owner": "debt:D3-s1",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND 384d6fb8": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if hi <= lo:",
-    "owner": "debt:D3-s1",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling GUARD_OFF cf0ef9fc": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if net(lo) <= 0.0:",
-    "owner": "debt:D3-s1",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF cf033f9b": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if n == 0 or len(prices) != n:",
-    "owner": "debt:D3-s1",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only CLAMP_DROP e50408a5": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        initial_power = np.clip(initial_power, p_min, p_max)",
-    "owner": "debt:D3-s1",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP 40f9510e": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "            filtered.append(round(float(np.clip(effective, d_min, d_max)), 1))",
-    "owner": "debt:D3-s1",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 36d40b7b": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "            out_t = outdoor_temps[i] if i < len(outdoor_temps) else outdoor_temps[-1]",
-    "owner": "debt:D3-s1",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports BOOLOP 02bb0a69": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "            if requirement is not None and dhw_trajectory:",
-    "owner": "debt:D3-s1",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 499eb4d6": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                steps = min(planned.size, req.size)",
-    "owner": "debt:D3-s1",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pv_surplus_list CMP_BOUND 45535842": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        if not np.any(self._pv_surplus > 1e-6):",
-    "owner": "debt:D3-s1",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 100f498e": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "                pin = float(space_pins[i]) if i < len(space_pins) else float(\"nan\")",
-    "owner": "debt:D3-s1",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 60d71c27": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                    if i < len(temp_min_bounds)",
-    "owner": "debt:D3-s1",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps GUARD_OFF 495d6b24": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        if p.two_tank_modelled:",
-    "owner": "debt:D3-s1",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._terminal_cost_batch.cost_batch CMP_BOUND a1e0230e": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                    (d := cap - traj[name][:, -1]) > 0.0, d, 0.0",
-    "owner": "debt:D3-s1",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._window_offset_steps GUARD_OFF 2295f470": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if phase == 0:",
-    "owner": "debt:D3-s1",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 3b62d281": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if not result.timestamps:",
-    "owner": "debt:D3-s1",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "                    and candidate.objective_value < fixed_objective - 1e-9",
-    "owner": "debt:D3-s1",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND de6d4fb9": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "                            if not _pin_is_free(value) and value < 0.5:",
-    "owner": "debt:D3-s1",
-    "run": "47725304194"
+  "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.async_refresh GUARD_OFF 0b1721c6": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "            if self._failures == 1:",
+    "run": "48909542871",
+    "since": "2026-12-12"
   },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 9d25ee00": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                if not rel_s and not rel_d:",
-    "owner": "debt:D3-s1",
-    "run": "47454846151"
+  "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.async_refresh GUARD_OFF f892c577": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if observed:",
+    "run": "48909542871",
+    "since": "2026-12-12"
   },
-  "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.baseline_load_array GUARD_OFF 19e7fefe": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if values.size >= n_steps:",
-    "owner": "debt:D3-s1",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CLAMP_DROP c87a208a": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    for i in range(min(len(out), len(pins))):",
-    "owner": "debt:D3-s1",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CMP_BOUND b5267853": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if pin >= 0.5:",
-    "owner": "debt:D3-s1",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 5e969940": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "    fitting = np.abs(h) <= np.maximum(lower_dist, upper_dist)",
-    "owner": "debt:D3-s1",
-    "run": "47242562693"
+  "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.matches CMP_BOUND 18544b1d": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "            abs(self.latitude - float(latitude)) < 1e-6",
+    "run": "48909542871",
+    "since": "2026-12-12"
   },
-  "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons CLAMP_DROP c87a208a": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "    for i in range(min(len(out), len(pins))):",
-    "owner": "debt:D3-s1",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:_solver_status GUARD_OFF 54840de4": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    if result.success:",
-    "owner": "debt:D3-s1",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP a8295e2d": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                    + buffer_deficit / max(cop_buffer, 1e-6)",
-    "owner": "debt:D3-s1",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps CMP_BOUND 43242c56": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if power[i] <= threshold:",
-    "owner": "debt:D3-s1",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps CMP_BOUND ac6d90d7": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        room = room_temps[i + 1] if i + 1 < len(room_temps) else room_temps[-1]",
-    "owner": "debt:D3-s1",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps GUARD_OFF 6db9f7d9": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    if n_steps == 0:",
-    "owner": "debt:D3-s1",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival CLAMP_DROP b145889a": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    return float(math.exp(-min(0.5 * ua * span / demand, 700.0)))",
-    "owner": "debt:D3-s1",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival GUARD_OFF ddd90b1f": {
+  "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.snowfall_for RETURN_DEL 756e886c": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "    if span <= 0.0:",
-    "owner": "debt:D3-s1",
+    "old": "        return self._snowfall.mean_over(start, start + duration)",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/power_guard.py:<module> CONST ea16c6a8": {
@@ -1067,6 +869,12 @@
     "owner": "debt:D3-s3",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/pump_schedule.py:space_pump_should_run CMP_BOUND 4b98e8f8": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    if float(outdoor_temp) < 0.0:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/pump_signals.py:read_electric_heat GUARD_OFF 7401de12": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if started:",
@@ -1085,18 +893,6 @@
     "owner": "debt:D3-s3",
     "run": "47725304194"
   },
-  "custom_components/heatpump_optimizer/repairs.py:DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if entity_id and value is not None:",
-    "owner": "debt:D3-s3",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/silent_mode.py:caps GUARD_OFF c6a6886c": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
-    "owner": "debt:D3-s3",
-    "run": "48199695425"
-  },
   "custom_components/heatpump_optimizer/tariff.py:_one_per_day CMP_BOUND b77e0794": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        elif day not in best or kw > best[day][0]:",
@@ -1139,6 +935,12 @@
     "owner": "debt:D3-s1",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_step GUARD_OFF b84c2568": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "            if n_sub == 1:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.clamp CMP_BOUND 55e7d0fb": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            if not np.isfinite(value) or value < THERMAL_MASS_FLOOR:",
@@ -1163,6 +965,12 @@
     "owner": "debt:D3-s1",
     "run": "47957158879"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:_holiday_dhw_windows GUARD_OFF 4893b0a8": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    if not spec:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 549bb130": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        elif available <= 0.0:",
@@ -1205,6 +1013,18 @@
     "owner": "debt:D3-s1",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction GUARD_OFF 356d41c6": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    if draw_kw <= 0.0:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
+  "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CLAMP_DROP 0a63a064": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    rh = min(max(indoor_rh_percent, 0.0), 100.0) / 100.0",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CLAMP_DROP 89ce35db": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    t_surface_min = dew_point_for_pressure(e / max(surface_rh_limit, 0.05))",
@@ -1229,6 +1049,12 @@
     "owner": "debt:D3-s1",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/wear.py:StartCounter.from_dict CMP_BOUND f420d422": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "                    if (starts := int(value)) >= 1:  # a month is written at its first start",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/wear.py:wear_price_per_start CMP_BOUND cbef328b": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not np.isfinite(replacement_cost) or replacement_cost <= 0:",
@@ -1241,12 +1067,24 @@
     "owner": "debt:D3-s3",
     "run": "48199695425"
   },
+  "custom_components/heatpump_optimizer/wood_fuel.py:_as_dt BOOLOP d40984cc": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    if ts.tzinfo is None and ref.tzinfo is not None:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:",
     "owner": "debt:D3-s3",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND e8dc0e61": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "        if when.date() > now.date() and margin < -0.05:",
+    "run": "48909542871",
+    "since": "2026-12-12"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:_wood_slots_error GUARD_OFF 27cbab5f": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if not isinstance(slots, list):",
@@ -1300,5 +1138,11 @@
     "old": "    return price > 0.0 and 10.0 <= eff <= 95.0",
     "owner": "debt:D3-s3",
     "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/wood_fuel.py:wood_tank_soc_from_probes CMP_BOUND f62b66eb": {
+    "head": "86376ab448247b5e178948834d01d488c32c617a",
+    "old": "    if span <= 1e-9:",
+    "run": "48909542871",
+    "since": "2026-12-12"
   }
 }
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index dea0b1c9e5..3e195a9600 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16964,
+ "class_excess_loc": 16947,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -13,10 +13,10 @@
  "in_function_copies": 10,
  "max_cc": 44,
  "max_class_loc": 7563,
- "max_method_loc": 373,
+ "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21553,
+ "module_excess_loc": 21592,
  "name_kept_members": 38,
  "recorded_at": "a5dbe3d3a034ea81adbedcbfd967bed407465dd1",
  "seam_cut_total": 415,
diff --git a/tools/pr/depgraph.py b/tools/pr/depgraph.py
index 251b8762c8..fc7f3d38db 100644
--- a/tools/pr/depgraph.py
+++ b/tools/pr/depgraph.py
@@ -210,6 +210,15 @@ def check(sbom: dict, alerts: list | None, root: Path) -> tuple[int, list[str]]:
     return code, lines
 
 
+WORKFLOW = ".github/workflows/dependency-graph.yml"
+
+
+def schedule_submits(text: str) -> bool:
+    """The workflow's submit job runs on the daily event, after check: a lost push re-submits within a day."""
+    m = re.search(r"^  submit:\n((?:    .*\n|\s*\n)*)", text, re.M)
+    return bool(m) and "needs: check" in m[1] and "event_name" not in m[1]
+
+
 def gh_json(path: str) -> object:
     out = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github+json", path],
                          capture_output=True, text=True)
@@ -297,6 +306,11 @@ def self_test() -> int:
         except ValueError:
             ok("a range refuses", "refused", "refused")
 
+    wf = (ROOT / WORKFLOW).read_text()
+    ok("workflow: the daily run submits after check (a lost push event, 084d325e)", schedule_submits(wf), True)
+    ok("  null control: a submit job gated off the schedule is refused",
+       schedule_submits(wf.replace("if: ${{ !cancelled() }}", "if: github.event_name != 'schedule'")), False)
+
     real = pip_pins(ROOT)
     ok("the tree's pip locks parse, every one non-empty", all(real.values()) and bool(real), True)
     ok("the tree's npm locks and actions parse", bool(npm_pins(ROOT)) and bool(action_pins(ROOT)), True)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
