# Review packet #4333
head: 5bd8d397842d095bf22fdb4a57b89703af808f35
base: 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=156477796740 success
arch-score / arch-score id=156511305761 success
budget-raise-gate / budget-raise-gate id=156511305471 failure
cancel-superseded id=156510839106 skipped
codeql id=156477503253 skipped
codeql / Analyze (actions) id=156511305519 success
codeql / Analyze (javascript-typescript) id=156511305517 success
codeql / Analyze (python) id=156511305472 success
gate id=156510037297 failure
governance id=156477504051 skipped
governance / env-matrix id=156511305794 in_progress
governance / instrument-self-tests id=156511305880 in_progress
governance / policy-docs id=156511305790 in_progress
governance / record id=156511308380 skipped
governance / wave-script id=156511305703 failure
hassfest id=156477503696 skipped
hassfest / hassfest id=156511305731 success
kernel-points id=156511306867 skipped
pr-contract id=156478319692 skipped
pr-contract / pr-contract id=156508855601 success
prelude id=156510837327 success
sweep-self id=156510554449 skipped
tests id=156477503983 skipped
tests / arch-instrument id=156511689826 in_progress
tests / briefs id=156511305698 success
tests / browser id=156511689798 in_progress
tests / ci-ratchet id=156497968196 skipped
tests / claims-autofix id=156485214722 skipped
tests / closure-scope id=156511305691 success
tests / closures id=156511689836 in_progress
tests / closures-autofix id=156497967554 skipped
tests / coverage id=156511689780 in_progress
tests / coverage-ratchet id=156497665287 success
tests / fast (3.14, 1/4) id=156511689857 in_progress
tests / fast (3.14, 2/4) id=156511689853 in_progress
tests / fast (3.14, 3/4) id=156511689869 in_progress
tests / fast (3.14, 4/4) id=156511689879 in_progress
tests / graders-head-copy id=156497665296 success
tests / lane-proofs id=156497665320 success
tests / mutation id=156511305556 in_progress
tests / mutation-autofix id=156508855904 skipped
tests / mutation-pins id=156508856910 skipped
tests / nightly-ha id=156511691449 skipped
tests / nightly-ha (floor) id=156478025938 failure
tests / nightly-ha (stable) id=156478025950 failure
tests / nightly-status id=156511307625 skipped
tests / replay id=156511692140 skipped
tests / typing id=156511689789 success
validate id=156477503281 skipped
validate / validate-hacs id=156511305607 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4333's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `governance / wave-script` is not named in ## Red checks
required-red: required context `gate` concluded failure at 5bd8d397842d095bf22fdb4a57b89703af808f35 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4333's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 156511305880: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE stale tree: 5bd8d397842d095bf22fdb4a57b89703af808f35 lacks origin/main 924c213a2d6e03600657d61062733cbbe2b3d385; roster read at origin/main
NOTE body item 7667dca2: R11-OWNER-TWO-TANK-COUPLING-COP: R11-OWNER-TWO-TANK-COUPLING-COP resolved on origin/handoff/audit-r11-roster
NOTE body item 39582f00: dismissed:closed in this PR
NOTE body item b18bb359: dismissed:closed in this PR
NOTE body item 80bde585: dismissed:the seat's own environment, no tree change
NOTE body item 2fa0faa4: dismissed:a leftover ref, no tree change
NOTE body item fb9e210e: dismissed:the standing ruling, no finding
NOTE body item 8436de5b: dismissed:a leftover ref, no tree change
NOTE body item 377c0194: dismissed:the seat's own environment, no tree change
NOTE body item 2ffff16c: dismissed:a session-environment guard, not a repository rule.
NOTE body item b658c7d5: dismissed:the standing ruling, no finding
NOTE body item 54ca3879: dismissed:the seat's own environment, no tree change
NOTE body item e8ded68e: dismissed:the seat's own environment, no tree change
NOTE body item fd5e33ae: dismissed:identity of the seat's commits only, the App authors the pull request
CARRY-AUDIT: 13 finding item(s): 13 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  unverified python3 $MERGE/tests/class_ratchet.py
             the path `$MERGE/tests/class_ratchet.py` is a template or an expansion, not a literal
  unverified git merge-tree --write-tree
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git commit-tree
             `git commit-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified python3 $MERGE/tools/audit/classes/n_stale_step_actuation.py
             the path `$MERGE/tools/audit/classes/n_stale_step_actuation.py` is a template or an expansion, not a literal
  ok         python3 tests/closure.py select --diff b48b40157b05
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         python3 tests/closure.py no-copies
             `tests/closure.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <body>
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff b48b40157b05
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 098328ac8d
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  unverified git merge-tree --write-tree origin/main 9b06298b68
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  unverified git merge-tree --write-tree origin/main HEAD
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         PYTHONPATH=tests/hastub python3 tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/env_drift.py
             `tests/env_drift.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  unverified git diff $(git merge-base origin/main 603a640fbd)...603a640fbd -- README.md docs/ | grep '^[+-].*]('
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py
             `dev/audit/rounds/round4/D6/claims.py` is in the tree at this head
  unverified git diff --quiet
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/replay.py --one tests/replay/synthetic-dhw-only.json
             `tests/replay.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/gate_lock.py take --label fixer-4333-e
             `tests/gate_lock.py` is in the tree at this head
  ok         GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  unverified git diff 603a640fbd -- tests/structure_budgets.json
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tools/audit/archscore/score.py --diff 603a640fbd1774da3c34dac1229704881acca919
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md
             `tools/pr/prepr.sh` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs --pr-body
             `tools/policy/policy_lint.mjs` is in the tree at this head
  unverified git diff e15d24e1ba -- tests/structure_budgets.json
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tools/audit/archscore/score.py --diff e15d24e1ba
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base e15d24e1ba --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree
  unverified git grep -n "_two_tank_rates\|two_tank_active(\|free_heat_kw\|wood_energy_kwh\|two_tank_coupling_kw\|coupling_flux_kw\|wood_coupling_kw" -- custom_components/
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -nwE "compute_cop|compute_cop_dhw|marginal_cop|_batch_cop|lift_factor|flow_lift_factor|_dhw_cop_profile|dhw_charge_kw|extend_dhw_temps|simulate_dhw_only|heat_per_cop_kw|power_for_heat_per_cop_kw|added_power_for_heat_per_cop_kw|delivered_heat_kw|dhw_power_thermal|refill_power_kwh|_refill_law|_bought_back|dhw_heat_kw|dhw_power_kw|dhw_added_power_kw|dhw_cap_per_cop_kw|charging_outlet_c|dhw_reference_temp" -- 'custom_components/*.py' | wc -l
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git diff origin/main -- tests/structure_budgets.json
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tools/audit/archscore/score.py --diff c85c64dcc1
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head <S> --base c85c64dcc1 --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 29 resolved, 15 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.0aa55e72.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.0aa55e72.json
new file mode 100644
index 0000000000..1eece4993a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.0aa55e72.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cop_reference_curve RETURN_DEL 0aa55e72",
+  "killed_by": "tests/features.py",
+  "old": "            return self._thermal_model.compute_cop_dhw(outdoor, at), True, at",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.2a059619.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.2a059619.json
deleted file mode 100644
index 1ff5a4a381..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.2a059619.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cop_reference_curve RETURN_DEL 2a059619",
-  "killed_by": "tests/features.py",
-  "old": "            return self._thermal_model.compute_cop_dhw(outdoor, tank), True, tank",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.3ce6b0fe.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.0aab88e2.json
similarity index 50%
rename from tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.3ce6b0fe.json
rename to tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.0aab88e2.json
index 5c3a6b5898..16e0451ab7 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.3ce6b0fe.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.0aab88e2.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 3ce6b0fe",
-  "killed_by": "tests/features_model.py",
-  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if split[0] + split[1] <= draw_range.power_floor_kw(coord._accuracy.draw, params):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 0aab88e2",
+  "killed_by": "tests/features.py",
+  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if split[0] + split[1] <= draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.2f3e2f1a.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.2f3e2f1a.json
deleted file mode 100644
index fd855658f4..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.2f3e2f1a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 2f3e2f1a",
-  "killed_by": "tests/features.py",
-  "old": "    if a.space + a.dhw <= 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if a.space + a.dhw < 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.468eb3b6.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.468eb3b6.json
new file mode 100644
index 0000000000..5d6c733a1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.468eb3b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 468eb3b6",
+  "killed_by": "tests/features.py",
+  "old": "    if a.space + a.dhw <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if a.space + a.dhw < 1e-6:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.d8dffacd.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.d8dffacd.json
new file mode 100644
index 0000000000..46dcb92a0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.d8dffacd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND d8dffacd",
+  "killed_by": "tests/features.py",
+  "old": "    if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if heat_energy.dhw_share(a) >= coord._COP_CURVE_SHARE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.0aab88e2.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.0aab88e2.json
new file mode 100644
index 0000000000..8ea1165b25
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.0aab88e2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 0aab88e2",
+  "killed_by": "tests/features.py",
+  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.3ce6b0fe.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.3ce6b0fe.json
deleted file mode 100644
index 9a9f66dec7..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.3ce6b0fe.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 3ce6b0fe",
-  "killed_by": "tests/features_model.py",
-  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.2f3e2f1a.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.468eb3b6.json
similarity index 60%
rename from tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.2f3e2f1a.json
rename to tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.468eb3b6.json
index 5975407562..eca4efadfc 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.2f3e2f1a.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.468eb3b6.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 2f3e2f1a",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 468eb3b6",
   "killed_by": "tests/features.py",
-  "old": "    if a.space + a.dhw <= 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "    if a.space + a.dhw <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d886443e.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d886443e.json
deleted file mode 100644
index 992c72502e..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d886443e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF d886443e",
-  "killed_by": "tests/features.py",
-  "old": "    if _cop_fold_blocked(coord):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d8dffacd.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d8dffacd.json
new file mode 100644
index 0000000000..a1a688c015
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d8dffacd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF d8dffacd",
+  "killed_by": "tests/features.py",
+  "old": "    if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._to_ceiling.RETURN_DEL.dd746161.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._to_ceiling.RETURN_DEL.dd746161.json
new file mode 100644
index 0000000000..f1bc0d46ae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._to_ceiling.RETURN_DEL.dd746161.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram._to_ceiling RETURN_DEL dd746161",
+  "killed_by": "tests/structure.py",
+  "old": "        return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * full), fills",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.41cffe03.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.41cffe03.json
deleted file mode 100644
index 927e3ae701..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.41cffe03.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 41cffe03",
-  "killed_by": "tests/features.py",
-  "old": "            np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp)), humidity",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(requirement), humidity`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.67323ca0.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.67323ca0.json
new file mode 100644
index 0000000000..7eb7603a94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.67323ca0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 67323ca0",
+  "killed_by": "tests/block_duty.py",
+  "old": "        cop_temps = np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cop_temps = (requirement)`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.CMP_BOUND.29180d8c.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.CMP_BOUND.29180d8c.json
new file mode 100644
index 0000000000..70a14d15c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.CMP_BOUND.29180d8c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict CMP_BOUND 29180d8c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if self.fire_share < 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if self.fire_share <= 1.0:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.GUARD_OFF.29180d8c.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.GUARD_OFF.29180d8c.json
new file mode 100644
index 0000000000..7db6aa11ee
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.GUARD_OFF.29180d8c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict GUARD_OFF 29180d8c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if self.fire_share < 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.CMP_BOUND.bc8a997c.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.CMP_BOUND.bc8a997c.json
new file mode 100644
index 0000000000..2d10d8b84f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.CMP_BOUND.bc8a997c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance CMP_BOUND bc8a997c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not 0.0 < dt_h <= 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not 0.0 <= dt_h <= 1.0:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.5ccf2fd7.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.5ccf2fd7.json
new file mode 100644
index 0000000000..bedc407cb7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.5ccf2fd7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance GUARD_OFF 5ccf2fd7",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if coupling is None or e is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.bc8a997c.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.bc8a997c.json
new file mode 100644
index 0000000000..e89e783822
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.bc8a997c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance GUARD_OFF bc8a997c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not 0.0 < dt_h <= 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.RETURN_DEL.c0102ff9.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.RETURN_DEL.c0102ff9.json
new file mode 100644
index 0000000000..814d4d4fba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.RETURN_DEL.c0102ff9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance RETURN_DEL c0102ff9",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return origin, fire_share_of(origin, e), anchor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CLAMP_DROP.34cf4ffd.json b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CLAMP_DROP.34cf4ffd.json
new file mode 100644
index 0000000000..9ff10a0bdc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CLAMP_DROP.34cf4ffd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:fire_share_of CLAMP_DROP 34cf4ffd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (max(1.0 - pump_origin_kwh / e, 0.0)) if e > 0.0 else 1.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CMP_BOUND.34cf4ffd.json b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CMP_BOUND.34cf4ffd.json
new file mode 100644
index 0000000000..0a28757645
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CMP_BOUND.34cf4ffd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:fire_share_of CMP_BOUND 34cf4ffd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e >= 0.0 else 1.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.RETURN_DEL.34cf4ffd.json b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.RETURN_DEL.34cf4ffd.json
new file mode 100644
index 0000000000..eed7033c8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.RETURN_DEL.34cf4ffd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:fire_share_of RETURN_DEL 34cf4ffd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CLAMP_DROP.000dce73.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CLAMP_DROP.000dce73.json
new file mode 100644
index 0000000000..2324ea5ede
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CLAMP_DROP.000dce73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after CLAMP_DROP 000dce73",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (max(prev_kwh + coupling_kw * dt_h, 0.0))`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CMP_BOUND.42bb8a81.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CMP_BOUND.42bb8a81.json
new file mode 100644
index 0000000000..cdb74dd112
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CMP_BOUND.42bb8a81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after CMP_BOUND 42bb8a81",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if prev_e is not None and 0.0 < prev_e and e < prev_e:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if prev_e is not None and 0.0 <= prev_e and e < prev_e:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.GUARD_OFF.42bb8a81.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.GUARD_OFF.42bb8a81.json
new file mode 100644
index 0000000000..f18b8bbf4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.GUARD_OFF.42bb8a81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after GUARD_OFF 42bb8a81",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if prev_e is not None and 0.0 < prev_e and e < prev_e:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.RETURN_DEL.000dce73.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.RETURN_DEL.000dce73.json
new file mode 100644
index 0000000000..9cb76f3915
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.RETURN_DEL.000dce73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after RETURN_DEL 000dce73",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2a384f22.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2a384f22.json
new file mode 100644
index 0000000000..2c33bd8e0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2a384f22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 2a384f22",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_SPACE_PRIOR_K = 5.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_SPACE_PRIOR_K = 10.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2fc9d1f4.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2fc9d1f4.json
new file mode 100644
index 0000000000..bde1416c86
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2fc9d1f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 2fc9d1f4",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_WINDOW = 96",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_WINDOW = 192`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.3483347c.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.3483347c.json
new file mode 100644
index 0000000000..edd02b52c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.3483347c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 3483347c",
+  "killed_by": "tests/features_model.py",
+  "old": "COUPLING_ANCHOR_MAX_H = 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`COUPLING_ANCHOR_MAX_H = 2.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.50a1926e.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.50a1926e.json
new file mode 100644
index 0000000000..39529f7b01
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.50a1926e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 50a1926e",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_SPACE_MAX_K = 15.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_SPACE_MAX_K = 30.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.662a8b79.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.662a8b79.json
new file mode 100644
index 0000000000..50e086c835
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.662a8b79.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 662a8b79",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_DHW_MAX_K = 25.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_DHW_MAX_K = 50.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.6ec61aa6.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.6ec61aa6.json
new file mode 100644
index 0000000000..c0b9bf80f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.6ec61aa6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 6ec61aa6",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_COIL_PRIOR_K = 10.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_COIL_PRIOR_K = 20.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.bba24300.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.bba24300.json
new file mode 100644
index 0000000000..7cf962ef23
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.bba24300.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST bba24300",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_CEILING_BAND_K = 2.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_CEILING_BAND_K = 4.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..282a9e7dae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> GUARD_OFF e1433e05",
+  "killed_by": "tests/structure.py",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.as_dict.RETURN_DEL.924ece17.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.as_dict.RETURN_DEL.924ece17.json
new file mode 100644
index 0000000000..809594a962
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.as_dict.RETURN_DEL.924ece17.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.as_dict RETURN_DEL 924ece17",
+  "killed_by": "tests/features_model.py",
+  "old": "        return [round(x, 3) for x in self.samples]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.1cec2376.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.1cec2376.json
new file mode 100644
index 0000000000..207a8d2ff2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.1cec2376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe BOOLOP 1cec2376",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if ceiling_c is not None or supply >= ceiling_c - CHARGE_CEILING_BAND_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.97844c07.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.97844c07.json
new file mode 100644
index 0000000000..58b87cfe50
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.97844c07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe BOOLOP 97844c07",
+  "killed_by": "tests/features_model.py",
+  "old": "        if returned is not None and not supply > returned:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if returned is not None or not supply > returned:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.1cec2376.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.1cec2376.json
new file mode 100644
index 0000000000..659879592d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.1cec2376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe CMP_BOUND 1cec2376",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if ceiling_c is not None and supply > ceiling_c - CHARGE_CEILING_BAND_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.97844c07.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.97844c07.json
new file mode 100644
index 0000000000..e61f39c7fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.97844c07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe CMP_BOUND 97844c07",
+  "killed_by": "tests/features_model.py",
+  "old": "        if returned is not None and not supply > returned:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if returned is not None and not supply >= returned:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.1cec2376.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.1cec2376.json
new file mode 100644
index 0000000000..fdba6d1d94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.1cec2376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe GUARD_OFF 1cec2376",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.363132d8.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.363132d8.json
new file mode 100644
index 0000000000..b00dda48ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.363132d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe GUARD_OFF 363132d8",
+  "killed_by": "tests/features_model.py",
+  "old": "        if supply is None or store is None or not np.isfinite(supply) or not np.isfinite(store):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.97844c07.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.97844c07.json
new file mode 100644
index 0000000000..a515f6983c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.97844c07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe GUARD_OFF 97844c07",
+  "killed_by": "tests/features_model.py",
+  "old": "        if returned is not None and not supply > returned:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CLAMP_DROP.7ae3e7e8.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CLAMP_DROP.7ae3e7e8.json
new file mode 100644
index 0000000000..fc8cb51393
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CLAMP_DROP.7ae3e7e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k CLAMP_DROP 7ae3e7e8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, self.max_k))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float((np.median(self.samples)))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CMP_BOUND.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CMP_BOUND.1938d3ae.json
new file mode 100644
index 0000000000..68dbc8fc9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CMP_BOUND.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k CMP_BOUND 1938d3ae",
+  "killed_by": "tests/features_model.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(self.samples) <= FLOW_BIAS_MIN_SAMPLES:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.GUARD_OFF.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.GUARD_OFF.1938d3ae.json
new file mode 100644
index 0000000000..edcab7fd99
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.GUARD_OFF.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k GUARD_OFF 1938d3ae",
+  "killed_by": "tests/features.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.RETURN_DEL.7ae3e7e8.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.RETURN_DEL.7ae3e7e8.json
new file mode 100644
index 0000000000..f3ac764200
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.RETURN_DEL.7ae3e7e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k RETURN_DEL 7ae3e7e8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, self.max_k))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.CMP_BOUND.666e753f.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.CMP_BOUND.666e753f.json
new file mode 100644
index 0000000000..b863fbd806
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.CMP_BOUND.666e753f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.restore CMP_BOUND 666e753f",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= FLOW_SUPPLY_MAX_C for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if all(0.0 < x <= FLOW_SUPPLY_MAX_C for x in got):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.GUARD_OFF.666e753f.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.GUARD_OFF.666e753f.json
new file mode 100644
index 0000000000..141e2d4284
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.GUARD_OFF.666e753f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.restore GUARD_OFF 666e753f",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= FLOW_SUPPLY_MAX_C for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.BOOLOP.aaab8620.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.BOOLOP.aaab8620.json
new file mode 100644
index 0000000000..9f160504f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.BOOLOP.aaab8620.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood BOOLOP aaab8620",
+  "killed_by": "tests/features_model.py",
+  "old": "        prev, self._anchor = self._anchor, (ts, float(wood_c)) if wood_c is not None and np.isfinite(wood_c) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`prev, self._anchor = self._anchor, (ts, float(wood_c)) if wood_c is not None or np.isfinite(wood_c) else None`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.CMP_BOUND.4e0d9754.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.CMP_BOUND.4e0d9754.json
new file mode 100644
index 0000000000..d9fd0ab33b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.CMP_BOUND.4e0d9754.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood CMP_BOUND 4e0d9754",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not 0.0 <= dt_h <= COUPLING_ANCHOR_MAX_H:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json
new file mode 100644
index 0000000000..ea6943cf4a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood GUARD_OFF 4e0d9754",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.b60b09bf.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.b60b09bf.json
new file mode 100644
index 0000000000..501fec9a24
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.b60b09bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood GUARD_OFF b60b09bf",
+  "killed_by": "tests/features_model.py",
+  "old": "        if prev is None or self._anchor is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.RETURN_DEL.bd069b62.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.RETURN_DEL.bd069b62.json
new file mode 100644
index 0000000000..e8325c5b26
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.RETURN_DEL.bd069b62.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood RETURN_DEL bd069b62",
+  "killed_by": "tests/features_model.py",
+  "old": "        return self.rate",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.as_dict.RETURN_DEL.217d9cc6.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.as_dict.RETURN_DEL.217d9cc6.json
new file mode 100644
index 0000000000..68ffabf7ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.as_dict.RETURN_DEL.217d9cc6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.as_dict RETURN_DEL 217d9cc6",
+  "killed_by": "tests/features_model.py",
+  "old": "        return [round(x, 4) for x in self.samples]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.BOOLOP.d88e572c.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.BOOLOP.d88e572c.json
new file mode 100644
index 0000000000..bf3dd173b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.BOOLOP.d88e572c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.observe_share BOOLOP d88e572c",
+  "killed_by": "tests/features_model.py",
+  "old": "        if sample is not None and np.isfinite(sample):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if sample is not None or np.isfinite(sample):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.CLAMP_DROP.6081f40f.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.CLAMP_DROP.6081f40f.json
new file mode 100644
index 0000000000..6faa8455c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.CLAMP_DROP.6081f40f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.observe_share CLAMP_DROP 6081f40f",
+  "killed_by": "tests/features_model.py",
+  "old": "            self.samples = (self.samples + [float(np.clip(sample, 0.0, 1.0))])[-CHARGE_OFFSET_WINDOW:]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.samples = (self.samples + [float((sample))])[-CHARGE_OFFSET_WINDOW:]`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.GUARD_OFF.d88e572c.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.GUARD_OFF.d88e572c.json
new file mode 100644
index 0000000000..c103b555bb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.GUARD_OFF.d88e572c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.observe_share GUARD_OFF d88e572c",
+  "killed_by": "tests/features_model.py",
+  "old": "        if sample is not None and np.isfinite(sample):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CLAMP_DROP.2bc43bb8.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CLAMP_DROP.2bc43bb8.json
new file mode 100644
index 0000000000..489f4db9dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CLAMP_DROP.2bc43bb8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi CLAMP_DROP 2bc43bb8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, 1.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float((np.median(self.samples)))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CMP_BOUND.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CMP_BOUND.1938d3ae.json
new file mode 100644
index 0000000000..defa3132f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CMP_BOUND.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi CMP_BOUND 1938d3ae",
+  "killed_by": "tests/features_model.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(self.samples) <= FLOW_BIAS_MIN_SAMPLES:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.GUARD_OFF.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.GUARD_OFF.1938d3ae.json
new file mode 100644
index 0000000000..7cfbbdfd66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.GUARD_OFF.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi GUARD_OFF 1938d3ae",
+  "killed_by": "tests/features_model.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.RETURN_DEL.2bc43bb8.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.RETURN_DEL.2bc43bb8.json
new file mode 100644
index 0000000000..ce88371099
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.RETURN_DEL.2bc43bb8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi RETURN_DEL 2bc43bb8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, 1.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.CMP_BOUND.fd15dc89.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.CMP_BOUND.fd15dc89.json
new file mode 100644
index 0000000000..368bb92869
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.CMP_BOUND.fd15dc89.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.restore CMP_BOUND fd15dc89",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= 1.0 for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if all(0.0 < x <= 1.0 for x in got):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.GUARD_OFF.fd15dc89.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.GUARD_OFF.fd15dc89.json
new file mode 100644
index 0000000000..fa07de751e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.GUARD_OFF.fd15dc89.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.restore GUARD_OFF fd15dc89",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= 1.0 for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.0c351b8f.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.0c351b8f.json
new file mode 100644
index 0000000000..607b7507b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.0c351b8f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict GUARD_OFF 0c351b8f",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.coupling.samples:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.157a6cce.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.157a6cce.json
new file mode 100644
index 0000000000..4b8e0864ca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.157a6cce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict GUARD_OFF 157a6cce",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.charge_space.samples:  # written only once sampled: an unsampled store keeps its document",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # written only once sampled: an unsampled store keeps its document`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.d095d7d5.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.d095d7d5.json
new file mode 100644
index 0000000000..f6c0e7bd29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.d095d7d5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict GUARD_OFF d095d7d5",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.charge_dhw.samples:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.RETURN_DEL.7edb83fa.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.RETURN_DEL.7edb83fa.json
new file mode 100644
index 0000000000..330cb2d79a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.RETURN_DEL.7edb83fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict RETURN_DEL 7edb83fa",
+  "killed_by": "tests/features_model.py",
+  "old": "        return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.BOOLOP.54f45d0e.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.BOOLOP.54f45d0e.json
new file mode 100644
index 0000000000..5a0d4d8f5f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.BOOLOP.54f45d0e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge BOOLOP 54f45d0e",
+  "killed_by": "tests/features_model.py",
+  "old": "            if buffer_c is not None and supply > buffer_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if buffer_c is not None or supply > buffer_c:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e.json
new file mode 100644
index 0000000000..3aa5f685d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge CMP_BOUND 54f45d0e",
+  "killed_by": "tests/features_model.py",
+  "old": "            if buffer_c is not None and supply > buffer_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if buffer_c is not None and supply >= buffer_c:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.571ff94a.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.571ff94a.json
new file mode 100644
index 0000000000..4625d866bd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.571ff94a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge CMP_BOUND 571ff94a",
+  "killed_by": "tests/features_model.py",
+  "old": "        elif dhw_share >= 1.0 - share_limit and tank_c is not None and supply > tank_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`elif dhw_share > 1.0 - share_limit and tank_c is not None and supply > tank_c:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.b9beedf3.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.b9beedf3.json
new file mode 100644
index 0000000000..500a76d4d2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.b9beedf3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge CMP_BOUND b9beedf3",
+  "killed_by": "tests/features_model.py",
+  "old": "        if dhw_share <= share_limit:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dhw_share < share_limit:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.54f45d0e.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.54f45d0e.json
new file mode 100644
index 0000000000..f83df1ebbb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.54f45d0e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF 54f45d0e",
+  "killed_by": "tests/features_model.py",
+  "old": "            if buffer_c is not None and supply > buffer_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.571ff94a.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.571ff94a.json
new file mode 100644
index 0000000000..cb2ec09c2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.571ff94a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF 571ff94a",
+  "killed_by": "tests/features_model.py",
+  "old": "        elif dhw_share >= 1.0 - share_limit and tank_c is not None and supply > tank_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.b9beedf3.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.b9beedf3.json
new file mode 100644
index 0000000000..0c62e84eff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.b9beedf3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF b9beedf3",
+  "killed_by": "tests/features_model.py",
+  "old": "        if dhw_share <= share_limit:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.c494a05c.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.c494a05c.json
new file mode 100644
index 0000000000..f48c75eb15
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.c494a05c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF c494a05c",
+  "killed_by": "tests/features_model.py",
+  "old": "        if supply is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.CMP_BOUND.d4bd13db.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.CMP_BOUND.d4bd13db.json
new file mode 100644
index 0000000000..1f3548abd7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.CMP_BOUND.d4bd13db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_coupling CMP_BOUND d4bd13db",
+  "killed_by": "tests/features_model.py",
+  "old": "        if rate is None or dhw_share > share_limit or power_kw is None or heat_kw is None or detector.heating():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if rate is None or dhw_share >= share_limit or power_kw is None or heat_kw is None or detector.heating():`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.GUARD_OFF.d4bd13db.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.GUARD_OFF.d4bd13db.json
new file mode 100644
index 0000000000..51ef8e00c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.GUARD_OFF.d4bd13db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_coupling GUARD_OFF d4bd13db",
+  "killed_by": "tests/features_model.py",
+  "old": "        if rate is None or dhw_share > share_limit or power_kw is None or heat_kw is None or detector.heating():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_temps.BOOLOP.677520f5.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_temps.BOOLOP.677520f5.json
new file mode 100644
index 0000000000..91b709b0f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_temps.BOOLOP.677520f5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe_temps BOOLOP 677520f5",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "        self.last_return_c = float(returned) if returned is not None and np.isfinite(returned) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`self.last_return_c = float(returned) if returned is not None or np.isfinite(returned) else None`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.BOOLOP.a72d98a2.json b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.BOOLOP.a72d98a2.json
new file mode 100644
index 0000000000..95c9a291a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.BOOLOP.a72d98a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:charge_offset_priors BOOLOP a72d98a2",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not supply and ceiling_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not supply or ceiling_c is None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.GUARD_OFF.a72d98a2.json b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.GUARD_OFF.a72d98a2.json
new file mode 100644
index 0000000000..617a375351
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.GUARD_OFF.a72d98a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:charge_offset_priors GUARD_OFF a72d98a2",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not supply and ceiling_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.RETURN_DEL.ecc54a28.json b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.RETURN_DEL.ecc54a28.json
new file mode 100644
index 0000000000..76844c2b66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.RETURN_DEL.ecc54a28.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:charge_offset_priors RETURN_DEL ecc54a28",
+  "killed_by": "tests/features_model.py",
+  "old": "    return space, CHARGE_OFFSET_SPACE_PRIOR_K if combi else CHARGE_OFFSET_COIL_PRIOR_K",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.CMP_BOUND.78779559.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.CMP_BOUND.78779559.json
new file mode 100644
index 0000000000..c5598a58cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.CMP_BOUND.78779559.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample CMP_BOUND 78779559",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not denom > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not denom >= 0.0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.0a47f4dd.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.0a47f4dd.json
new file mode 100644
index 0000000000..4868e3d054
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.0a47f4dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample GUARD_OFF 0a47f4dd",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not all(np.isfinite(args)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.78779559.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.78779559.json
new file mode 100644
index 0000000000..ed36e09ed4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.78779559.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample GUARD_OFF 78779559",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not denom > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.RETURN_DEL.9fcab69f.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.RETURN_DEL.9fcab69f.json
new file mode 100644
index 0000000000..9006a44632
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.RETURN_DEL.9fcab69f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample RETURN_DEL 9fcab69f",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float((c_w_kwh_k * d_wood_k_per_h + q_wood_loss_kw + wood_draw_kw) / denom)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.BOOLOP.3b4d6a66.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.BOOLOP.3b4d6a66.json
new file mode 100644
index 0000000000..a9608443ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.BOOLOP.3b4d6a66.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_sample BOOLOP 3b4d6a66",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (tanks_coupled(p) and p.two_tank_modelled) or state.wood_tank_temperature is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not (tanks_coupled(p) or p.two_tank_modelled) or state.wood_tank_temperature is None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.CMP_BOUND.ff069f6c.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.CMP_BOUND.ff069f6c.json
new file mode 100644
index 0000000000..2bd16ad159
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.CMP_BOUND.ff069f6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_sample CMP_BOUND ff069f6c",
+  "killed_by": "tests/features_model.py",
+  "old": "        offset if offset >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`offset if offset > CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.GUARD_OFF.3b4d6a66.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.GUARD_OFF.3b4d6a66.json
new file mode 100644
index 0000000000..3c01aa8af4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.GUARD_OFF.3b4d6a66.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_sample GUARD_OFF 3b4d6a66",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (tanks_coupled(p) and p.two_tank_modelled) or state.wood_tank_temperature is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.BOOLOP.0a1f4c88.json b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.BOOLOP.0a1f4c88.json
new file mode 100644
index 0000000000..26774ad734
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.BOOLOP.0a1f4c88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:dhw_reference_temp BOOLOP 0a1f4c88",
+  "killed_by": "tests/features_model.py",
+  "old": "    if observed and supply_c is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if observed or supply_c is not None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.GUARD_OFF.0a1f4c88.json b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.GUARD_OFF.0a1f4c88.json
new file mode 100644
index 0000000000..c89f11df87
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.GUARD_OFF.0a1f4c88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:dhw_reference_temp GUARD_OFF 0a1f4c88",
+  "killed_by": "tests/features_model.py",
+  "old": "    if observed and supply_c is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.RETURN_DEL.b28d4837.json b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.RETURN_DEL.b28d4837.json
new file mode 100644
index 0000000000..bae52d6707
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.RETURN_DEL.b28d4837.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:dhw_reference_temp RETURN_DEL b28d4837",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float(charging_outlet_c(tank_c, params.charge_offset_dhw_k, params.pump_max_outlet_c))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_reference_cop.RETURN_DEL.5d5d0e27.json b/tests/mutation_ledger/killed_by/optimizer.py/_reference_cop.RETURN_DEL.5d5d0e27.json
new file mode 100644
index 0000000000..83a9ca84dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_reference_cop.RETURN_DEL.5d5d0e27.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_reference_cop RETURN_DEL 5d5d0e27",
+  "killed_by": "tests/features_model.py",
+  "old": "    return model.marginal_cop(outdoor_temp, \"buffer\", state.buffer_tank_temperature if valved else None, humidity)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/process_plant.py/describe_plant.GUARD_OFF.4a3b1288.json b/tests/mutation_ledger/killed_by/process_plant.py/describe_plant.GUARD_OFF.4a3b1288.json
new file mode 100644
index 0000000000..440331c80d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/process_plant.py/describe_plant.GUARD_OFF.4a3b1288.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/process_plant.py:describe_plant GUARD_OFF 4a3b1288",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if p.pump_inlet is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.422679de.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.422679de.json
new file mode 100644
index 0000000000..2b677685c8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.422679de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_topology BOOLOP 422679de",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if plumbing and key != valve_store.PLUMBING_LAYOUT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if plumbing or key != valve_store.PLUMBING_LAYOUT:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.GUARD_OFF.422679de.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.GUARD_OFF.422679de.json
new file mode 100644
index 0000000000..f7e0b4a538
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.GUARD_OFF.422679de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_topology GUARD_OFF 422679de",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if plumbing and key != valve_store.PLUMBING_LAYOUT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._batch_cop.GUARD_OFF.142bbdca.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._batch_cop.GUARD_OFF.142bbdca.json
new file mode 100644
index 0000000000..43717c1208
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._batch_cop.GUARD_OFF.142bbdca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._batch_cop GUARD_OFF 142bbdca",
+  "killed_by": "tests/features_model.py",
+  "old": "        if flow_carnot_eligible:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.extend_dhw_temps.BOOLOP.f457c3bf.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.extend_dhw_temps.BOOLOP.f457c3bf.json
new file mode 100644
index 0000000000..dcf9a4961d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.extend_dhw_temps.BOOLOP.f457c3bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.extend_dhw_temps BOOLOP f457c3bf",
+  "killed_by": "tests/features_model.py",
+  "old": "        tank_law = p.pump_max_outlet_c is None and charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`tank_law = p.pump_max_outlet_c is None or charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.BOOLOP.c62dc56e.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.BOOLOP.c62dc56e.json
new file mode 100644
index 0000000000..86bf56112d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.BOOLOP.c62dc56e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.marginal_cop BOOLOP c62dc56e",
+  "killed_by": "tests/features_model.py",
+  "old": "        if store == \"buffer\" and store_temp is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if store == \"buffer\" or store_temp is not None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.add2cd77.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.add2cd77.json
deleted file mode 100644
index 759ec207a6..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.add2cd77.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.marginal_cop GUARD_OFF add2cd77",
-  "killed_by": "tests/features.py",
-  "old": "        if store == \"buffer\":",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.c62dc56e.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.c62dc56e.json
new file mode 100644
index 0000000000..1d1f5a24c8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.c62dc56e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.marginal_cop GUARD_OFF c62dc56e",
+  "killed_by": "tests/features_model.py",
+  "old": "        if store == \"buffer\" and store_temp is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.BOOLOP.46a7e2b6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.BOOLOP.46a7e2b6.json
new file mode 100644
index 0000000000..2d1f737dab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.BOOLOP.46a7e2b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step BOOLOP 46a7e2b6",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if ceiling is not None or dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.7d89b2c7.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.7d89b2c7.json
new file mode 100644
index 0000000000..a105685471
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.7d89b2c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step CLAMP_DROP 7d89b2c7",
+  "killed_by": "tests/features_model.py",
+  "old": "            dhw_power_thermal = min(dhw_power_thermal, max(ceiling - dhw_temp, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`dhw_power_thermal = min(dhw_power_thermal, (ceiling - dhw_temp)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.e330612f.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.e330612f.json
new file mode 100644
index 0000000000..eea30b24d9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.e330612f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step CLAMP_DROP e330612f",
+  "killed_by": "tests/features_model.py",
+  "old": "                                    * store.capacity_kwh_per_c / max(dt_hours, 1e-6))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* store.capacity_kwh_per_c / (dt_hours))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.GUARD_OFF.46a7e2b6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.GUARD_OFF.46a7e2b6.json
new file mode 100644
index 0000000000..1b2c7fd908
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.GUARD_OFF.46a7e2b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step GUARD_OFF 46a7e2b6",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # the pump never lifts the tank past its outlet`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.26911f45.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.26911f45.json
new file mode 100644
index 0000000000..51e9e22b09
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.26911f45.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 26911f45",
+  "killed_by": "tests/features_model.py",
+  "old": "        two_tank, coupled = throttled and two_tank_active(p, initial_state), tanks_coupled(p)  # coupled: asked once per batch",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank, coupled = throttled or two_tank_active(p, initial_state), tanks_coupled(p)  # coupled: asked once per batch`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
deleted file mode 100644
index 3004a3b86d..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 5f858782",
-  "killed_by": "tests/features_model.py",
-  "old": "        two_tank = throttled and two_tank_active(p, initial_state)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank = throttled or two_tank_active(p, initial_state)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_two_tank_rates.GUARD_OFF.57e724ef.json b/tests/mutation_ledger/killed_by/thermal_model.py/_two_tank_rates.GUARD_OFF.57e724ef.json
new file mode 100644
index 0000000000..fc04b75269
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_two_tank_rates.GUARD_OFF.57e724ef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_two_tank_rates GUARD_OFF 57e724ef",
+  "killed_by": "tests/features_model.py",
+  "old": "    if q_x is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.CLAMP_DROP.ff9a0099.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.CLAMP_DROP.ff9a0099.json
new file mode 100644
index 0000000000..e29b6c628d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.CLAMP_DROP.ff9a0099.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_added_power_kw CLAMP_DROP ff9a0099",
+  "killed_by": "tests/features_model.py",
+  "old": "        heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw(params, power_kw), 0.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`heat_per_cop = (heat_per_cop)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.GUARD_OFF.bdc7044a.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.GUARD_OFF.bdc7044a.json
new file mode 100644
index 0000000000..e7191460fe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.GUARD_OFF.bdc7044a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_added_power_kw GUARD_OFF bdc7044a",
+  "killed_by": "tests/features_model.py",
+  "old": "    if cap is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.RETURN_DEL.562e179c.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.RETURN_DEL.562e179c.json
new file mode 100644
index 0000000000..98fd1395b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.RETURN_DEL.562e179c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_added_power_kw RETURN_DEL 562e179c",
+  "killed_by": "tests/features_model.py",
+  "old": "    return added_power_for_heat_per_cop_kw(params, power_kw, heat_per_cop)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.16083bce.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.16083bce.json
new file mode 100644
index 0000000000..4890c038f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.16083bce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_charge_kw RETURN_DEL 16083bce",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float(dhw_heat_kw(model.params, cop, temp, heat_per_cop_kw(model.params, dhw_power_kw)))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.57a921d7.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.57a921d7.json
deleted file mode 100644
index 61d4f98970..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.57a921d7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_charge_kw RETURN_DEL 57a921d7",
-  "killed_by": "tests/features.py",
-  "old": "    return float(cop * heat_per_cop_kw(model.params, dhw_power_kw))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.CLAMP_DROP.adbb7b73.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.CLAMP_DROP.adbb7b73.json
new file mode 100644
index 0000000000..bbf46eb9b2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.CLAMP_DROP.adbb7b73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_heat_kw CLAMP_DROP adbb7b73",
+  "killed_by": "tests/features_model.py",
+  "old": "    return cop * (heat_per_cop if cap is None else np.minimum(heat_per_cop, cap))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return cop * (heat_per_cop if cap is None else (heat_per_cop))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.RETURN_DEL.adbb7b73.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.RETURN_DEL.adbb7b73.json
new file mode 100644
index 0000000000..86c7e0d379
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.RETURN_DEL.adbb7b73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_heat_kw RETURN_DEL adbb7b73",
+  "killed_by": "tests/features_model.py",
+  "old": "    return cop * (heat_per_cop if cap is None else np.minimum(heat_per_cop, cap))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_power_kw.RETURN_DEL.92dcfc1e.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_power_kw.RETURN_DEL.92dcfc1e.json
new file mode 100644
index 0000000000..f4dcad5154
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_power_kw.RETURN_DEL.92dcfc1e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_power_kw RETURN_DEL 92dcfc1e",
+  "killed_by": "tests/features_model.py",
+  "old": "    return dhw_added_power_kw(params, temp, 0.0, heat_per_cop)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.6d8505a1.json b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.6d8505a1.json
new file mode 100644
index 0000000000..bf02c05a83
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.6d8505a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:pump_heat_now_kw GUARD_OFF 6d8505a1",
+  "killed_by": "tests/features_model.py",
+  "old": "    if power_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.ee8c1f9e.json b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.ee8c1f9e.json
new file mode 100644
index 0000000000..f1fff3544c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.ee8c1f9e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:pump_heat_now_kw GUARD_OFF ee8c1f9e",
+  "killed_by": "tests/features_model.py",
+  "old": "    if measured_kw is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.31ff9984.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.31ff9984.json
new file mode 100644
index 0000000000..f0d6f85938
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.31ff9984.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST 31ff9984",
+  "killed_by": "tests/features_model.py",
+  "old": "COUPLING_SPREAD_PRIOR_K = 5.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`COUPLING_SPREAD_PRIOR_K = 10.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.da0adb43.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.da0adb43.json
new file mode 100644
index 0000000000..24624560cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.da0adb43.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST da0adb43",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_MIN_K = 0.5",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_MIN_K = 1.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CLAMP_DROP.e9a03af0.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CLAMP_DROP.e9a03af0.json
new file mode 100644
index 0000000000..022adced8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CLAMP_DROP.e9a03af0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c CLAMP_DROP e9a03af0",
+  "killed_by": "tests/features_model.py",
+  "old": "    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return outlet if ceiling_c is None else (outlet)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CMP_BOUND.cbf90922.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CMP_BOUND.cbf90922.json
new file mode 100644
index 0000000000..ed7025a02a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CMP_BOUND.cbf90922.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c CMP_BOUND cbf90922",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not offset_k > CHARGE_OFFSET_MIN_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.GUARD_OFF.cbf90922.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.GUARD_OFF.cbf90922.json
new file mode 100644
index 0000000000..5d32a37b7f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.GUARD_OFF.cbf90922.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c GUARD_OFF cbf90922",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.RETURN_DEL.e9a03af0.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.RETURN_DEL.e9a03af0.json
new file mode 100644
index 0000000000..1819b040e8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.RETURN_DEL.e9a03af0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c RETURN_DEL e9a03af0",
+  "killed_by": "tests/features_model.py",
+  "old": "    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.BOOLOP.84611142.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.BOOLOP.84611142.json
new file mode 100644
index 0000000000..2146a1f027
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.BOOLOP.84611142.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw BOOLOP 84611142",
+  "killed_by": "tests/features_model.py",
+  "old": "    if np.ndim(flux) == 0 and np.ndim(wood_c) == 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if np.ndim(flux) == 0 or np.ndim(wood_c) == 0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.14d53997.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.14d53997.json
new file mode 100644
index 0000000000..38c3a5a840
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.14d53997.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw CLAMP_DROP 14d53997",
+  "killed_by": "tests/features_model.py",
+  "old": "        return max(min(flux, bound, room), 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (min(flux, bound, room))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.b7d74722.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.b7d74722.json
new file mode 100644
index 0000000000..f4c8fd01b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.b7d74722.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw CLAMP_DROP b7d74722",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(np.minimum(np.minimum(flux, bound), room), 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (np.minimum(np.minimum(flux, bound), room))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 3 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CMP_BOUND.7c6f1db9.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CMP_BOUND.7c6f1db9.json
new file mode 100644
index 0000000000..10b3ff05e0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CMP_BOUND.7c6f1db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw CMP_BOUND 7c6f1db9",
+  "killed_by": "tests/features_model.py",
+  "old": "    spread = offset_k if offset_k >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`spread = offset_k if offset_k > CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.GUARD_OFF.84611142.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.GUARD_OFF.84611142.json
new file mode 100644
index 0000000000..5d1f1d8ab0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.GUARD_OFF.84611142.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw GUARD_OFF 84611142",
+  "killed_by": "tests/features_model.py",
+  "old": "    if np.ndim(flux) == 0 and np.ndim(wood_c) == 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.RETURN_DEL.b7d74722.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.RETURN_DEL.b7d74722.json
new file mode 100644
index 0000000000..99dbb1376b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.RETURN_DEL.b7d74722.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw RETURN_DEL b7d74722",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(np.minimum(np.minimum(flux, bound), room), 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_phi.RETURN_DEL.1709f06b.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_phi.RETURN_DEL.1709f06b.json
new file mode 100644
index 0000000000..f8c1f8a32f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_phi.RETURN_DEL.1709f06b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_phi RETURN_DEL 1709f06b",
+  "killed_by": "tests/features_model.py",
+  "old": "    return p.coupling_phi if p.coupling_phi is not None else c_w / (c_buf + c_w)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CLAMP_DROP.7839fc02.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CLAMP_DROP.7839fc02.json
new file mode 100644
index 0000000000..931dcb5ae7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CLAMP_DROP.7839fc02.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw CLAMP_DROP 7839fc02",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (full_kw * (ceiling_c - temp_c) / offset_k)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CMP_BOUND.44642470.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CMP_BOUND.44642470.json
new file mode 100644
index 0000000000..7113dd7554
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CMP_BOUND.44642470.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw CMP_BOUND 44642470",
+  "killed_by": "tests/features_model.py",
+  "old": "    if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if ceiling_c is None or not offset_k > CHARGE_OFFSET_MIN_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.GUARD_OFF.44642470.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.GUARD_OFF.44642470.json
new file mode 100644
index 0000000000..985b66aa90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.GUARD_OFF.44642470.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw GUARD_OFF 44642470",
+  "killed_by": "tests/features_model.py",
+  "old": "    if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.RETURN_DEL.7839fc02.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.RETURN_DEL.7839fc02.json
new file mode 100644
index 0000000000..16d17d32a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.RETURN_DEL.7839fc02.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw RETURN_DEL 7839fc02",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.BOOLOP.0b8b1121.json b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.BOOLOP.0b8b1121.json
new file mode 100644
index 0000000000..5b6500fb9b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.BOOLOP.0b8b1121.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:tanks_coupled BOOLOP 0b8b1121",
+  "killed_by": "tests/features_model.py",
+  "old": "    return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_inlet == PUMP_INLET_JOINING_PIPE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return p.tank_coupling == TANK_COUPLING_JOINED or p.pump_inlet == PUMP_INLET_JOINING_PIPE`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.RETURN_DEL.0b8b1121.json b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.RETURN_DEL.0b8b1121.json
new file mode 100644
index 0000000000..f10d292ecb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.RETURN_DEL.0b8b1121.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:tanks_coupled RETURN_DEL 0b8b1121",
+  "killed_by": "tests/features_model.py",
+  "old": "    return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_inlet == PUMP_INLET_JOINING_PIPE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_tank_coupling_kw.GUARD_OFF.323c4472.json b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_coupling_kw.GUARD_OFF.323c4472.json
new file mode 100644
index 0000000000..ce377b0631
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_coupling_kw.GUARD_OFF.323c4472.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_tank_coupling_kw GUARD_OFF 323c4472",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not tanks_coupled(p):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.BOOLOP.f0488aab.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.BOOLOP.f0488aab.json
new file mode 100644
index 0000000000..fe4bd2efab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.BOOLOP.f0488aab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw BOOLOP f0488aab",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if p is None or not (p.two_tank_modelled and tanks_coupled(p)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if p is None or not (p.two_tank_modelled or tanks_coupled(p)):`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.CLAMP_DROP.69a295c7.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.CLAMP_DROP.69a295c7.json
new file mode 100644
index 0000000000..4343d6d077
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.CLAMP_DROP.69a295c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw CLAMP_DROP 69a295c7",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        max(0.0, pump_heat_kw), buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *caps), caps, dt_hours,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0), buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *caps), caps, dt_hours,`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.589a4537.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.589a4537.json
new file mode 100644
index 0000000000..1a83ec7db1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.589a4537.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw GUARD_OFF 589a4537",
+  "killed_by": "tests/features_model.py",
+  "old": "    if pump_heat_kw is None or buf_c is None or wood_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.f0488aab.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.f0488aab.json
new file mode 100644
index 0000000000..96a42f9840
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.f0488aab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw GUARD_OFF f0488aab",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if p is None or not (p.two_tank_modelled and tanks_coupled(p)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json
new file mode 100644
index 0000000000..f3379e1c76
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP 06f3a28e",
+  "old": "            cop = max(float(self._thermal_model.marginal_cop(outdoor, \"dhw\", t)), 0.5)",
+  "reason": "Equivalent: `cop` is `ThermalModel.marginal_cop(outdoor, \"dhw\", t)`, whose every path returns `compute_cop_dhw` or `compute_cop`, both ending in `_cop_law`, which returns `max(cop, 1.0)` on the nameplate law and `np.maximum(cop, 1.0)` (cop_law.py, `priced`) on a COP map; the 0.5 floor can never bind on a finite COP, and on a NaN one `max(nan, 0.5)` is the NaN either way. Re-keyed from 67c35b2c (the same triage at main, over `compute_cop_dhw`): R11-OWNER-TWO-TANK-COUPLING-COP changed only the call to the charge-offset-aware `marginal_cop`; the clamp is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.67c35b2c.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.67c35b2c.json
deleted file mode 100644
index 73476e9036..0000000000
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.67c35b2c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP 67c35b2c",
-  "old": "            cop = max(float(self._thermal_model.compute_cop_dhw(outdoor, t)), 0.5)",
-  "reason": "Equivalent: `cop` is `compute_cop_dhw`, which returns `ThermalModel._cop_law`, whose last line is `return max(cop, 1.0)`; the 0.5 floor can never bind on a finite COP, and on a NaN one `max(nan, 0.5)` is the NaN either way. The line's text changed only because R10-COP-PARTLOAD part 2 joined its wrapped call onto one line; the clamp itself is the base's.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json
new file mode 100644
index 0000000000..15a26efaf8
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 1e27ea92",
+  "old": "            energy_max = np.maximum(dhw_heat_kw(params, cop, cop_temps, heat_per_cop_kw(params, p_dhw_max)) * dt, 1e-9)",
+  "reason": "Equivalent in output: `dhw_heat_kw(...) * dt` is `cop * min(heat_per_cop, cap) * dt` with `cop >= 1` and `dt > 0`, so the 1e-9 floor differs from no floor only where that product is 0: `p_dhw_max == 0` (the case triaged at main as 957b7a47), or a step whose `cop_temps` reach `pump_max_outlet_c`, where `dhw_cap_per_cop_kw` is 0. At such a step the LP's upper bound is 1e-9 kWh against 0, and the back-conversion `dhw_power_kw(params, cop_temps, energy / (cop * dt))` caps the heat at that same zero cap, so the step's power is 0 either way and is clipped to [0, p_dhw_max]; what the LP may shift to other steps is at most 1e-9 kWh, under HiGHS's default primal feasibility tolerance (1e-7), so the solver reads the two bounds as one feasible set. Re-keyed from 957b7a47: R11-OWNER-TWO-TANK-COUPLING-COP replaced the product's first factors with `dhw_heat_kw`; the floor is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.957b7a47.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.957b7a47.json
deleted file mode 100644
index 25e2ea96d1..0000000000
--- a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.957b7a47.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 957b7a47",
-  "old": "            energy_max = np.maximum(cop * heat_per_cop_kw(params, p_dhw_max) * dt, 1e-9)",
-  "reason": "Equivalent in output: the 1e-9 floor differs from no floor only where `cop * heat_per_cop_kw(params, p_dhw_max) * dt` is 0, i.e. `p_dhw_max == 0` (COP is at least 1 and dt positive). There the LP may place up to 1e-9 kWh, and the back-conversion clips every step to [0, p_dhw_max] = 0, so the plan, and the refine pass's simulation of it, are the same array. The floor is the base's; R10-COP-PARTLOAD part 2 changed only its product's first factor.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.19b8216c.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.19b8216c.json
deleted file mode 100644
index f4b3b5308d..0000000000
--- a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.19b8216c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 19b8216c",
-  "old": "                    params, plan[j], float(room_c[j_local]) * c_dhw / max(dt * cop_room, 1e-6))",
-  "reason": "Re-keyed from 21bb873a by R10-COP-PARTLOAD p2 round 2 (the quotient became `added_power_for_heat_per_cop_kw`'s argument). `cop_room = max(cop_j, compute_cop_dhw(...))` and `cop_j = max(marginal_cop(...), 0.5)`, so `dt * cop_room >= 0.5 * dt`, which exceeds 1e-6 for any step longer than 2e-6 h; the planner's step is 0.25 h. The max cannot select its second arm.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json
new file mode 100644
index 0000000000..ccba511e82
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 22eb9569",
+  "old": "                    params, float(temps[j]), plan[j], float(room_c[j_local]) * c_dhw / max(dt * cop_room, 1e-6))",
+  "reason": "Equivalent: `cop_room = max(cop_j, marginal_cop(...))` with `cop_j = max(marginal_cop(...), 0.5)` and `marginal_cop` at least 1.0 (`_cop_law`'s floor), so `dt * cop_room >= dt`, which exceeds 1e-6 for any step longer than 1e-6 h; the planner's step is 0.25 h. The max cannot select its second arm. Re-keyed from 19b8216c (the same triage at main): R11-OWNER-TWO-TANK-COUPLING-COP moved the quotient into `dhw_added_power_kw`'s argument; the clamp is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json
new file mode 100644
index 0000000000..f85e2e90c6
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 529a17a0",
+  "old": "                    params, float(temps[j]), plan[j], float(deficit[b]) * c_dhw / max(dt * cop_j, 1e-6))",
+  "reason": "Equivalent: `cop_j = max(marginal_cop(...), 0.5)` and `marginal_cop` is at least 1.0 (`_cop_law`'s `max(cop, 1.0)` floor), so `dt * cop_j >= dt`, which exceeds 1e-6 for any step longer than 1e-6 h; the planner's step is `time_step_minutes / 60` = 0.25 h. The max cannot select its second arm. Re-keyed from eb4ca0bc (the same triage at main): R11-OWNER-TWO-TANK-COUPLING-COP moved the quotient into `dhw_added_power_kw`'s argument; the clamp is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.eb4ca0bc.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.eb4ca0bc.json
deleted file mode 100644
index b2ca925f03..0000000000
--- a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.eb4ca0bc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP eb4ca0bc",
-  "old": "                    params, plan[j], float(deficit[b]) * c_dhw / max(dt * cop_j, 1e-6))",
-  "reason": "R10-COP-PARTLOAD p2 round 2 moved this quotient into `added_power_for_heat_per_cop_kw`'s argument. `cop_j = max(marginal_cop(...), 0.5)`, so `dt * cop_j >= 0.5 * dt`, which exceeds 1e-6 for any step longer than 2e-6 h; the planner's step is `time_step_minutes / 60` = 0.25 h. The max cannot select its second arm.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..4a4a4200c2
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:<module> GUARD_OFF e1433e05",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Equivalent: `typing.TYPE_CHECKING` is False at run time, so `if TYPE_CHECKING:` and `if False:` skip the same import on every run; only a type checker reads the arm, and the annotation it serves is a string (`from __future__ import annotations`).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_dhw_step.CMP_BOUND.46a7e2b6.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_dhw_step.CMP_BOUND.46a7e2b6.json
new file mode 100644
index 0000000000..7c40b818ce
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_dhw_step.CMP_BOUND.46a7e2b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step CMP_BOUND 46a7e2b6",
+  "old": "        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet",
+  "reason": "Equivalent (CMP_BOUND, `dhw_power_thermal > 0.0` -> `>= 0.0`): the arms differ only at dhw_power_thermal == 0.0, where the mutant's branch sets `dhw_power_thermal = min(0.0, max(ceiling - dhw_temp, 0.0) * capacity / max(dt_hours, 1e-6))`; the second operand is never negative (and NaN loses to 0.0 in Python's min, which returns the first argument unless the second compares smaller), so min returns the same 0.0 and `store_step` receives the head's argument bitwise.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/dhw_cap_per_cop_kw.GUARD_OFF.97b05f34.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/dhw_cap_per_cop_kw.GUARD_OFF.97b05f34.json
new file mode 100644
index 0000000000..d6b35460f5
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/dhw_cap_per_cop_kw.GUARD_OFF.97b05f34.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_cap_per_cop_kw GUARD_OFF 97b05f34",
+  "old": "    if params.pump_max_outlet_c is None:",
+  "reason": "Equivalent (GUARD_OFF, `if params.pump_max_outlet_c is None:` -> `if False:`): with no maximum outlet the mutant falls through to `dhw_heat_cap_kw(heat_per_cop_kw(params, params.max_electrical_power), temp, params.charge_offset_dhw_k, None)`, whose own first guard `if ceiling_c is None or ...: return None` returns the same None for every temp and offset; `heat_per_cop_kw` on the finite configured power is pure and cannot raise, so `dhw_cap_per_cop_kw` returns None on every input either way and the guard only spares a call.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 10c4758e40..3007882ec3 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -84,6 +84,7 @@ from .const import (
     CONF_DHW_TANK_VOLUME, CONF_DHW_SETPOINT, CONF_DHW_SETPOINT_ENTITY, CONF_DHW_MIN_TEMP,
     CONF_DHW_DAILY_CONSUMPTION, CONF_DHW_COOLING_RATE, CONF_DHW_SCHEDULE_ENABLED, CONF_DHW_WINDOWS,
     CONF_DHW_WINDOWS_BY_DAY, CONF_DHW_WINDOWS_DAY, CONF_DHW_IDLE_MIN_TEMP, CONF_DHW_LEGIONELLA_ENABLED,
+    CONF_HEAT_PUMP_MAX_OUTLET_TEMP,
     CONF_DHW_LEGIONELLA_TEMP,
     CONF_DHW_LEGIONELLA_INTERVAL_DAYS,
     CONF_DHW_INLET_TEMP,
@@ -1783,6 +1784,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("thermal_model", CONF_HEAT_PUMP_COP_NOMINAL, _SUGGESTED, _number(1.5, 6.0, 0.1)),
     _F("thermal_model", CONF_HEAT_PUMP_MAX_POWER, _SUGGESTED, _number(1, 20, 0.5, 'kW')),
     _F("thermal_model", CONF_HEAT_PUMP_MIN_POWER, _SUGGESTED, _number(0, 10, 0.5, 'kW')),
+    _F("thermal_model", CONF_HEAT_PUMP_MAX_OUTLET_TEMP, _SUGGESTED, _number(40, 85, 1, '°C')),
     _F("thermal_model", CONF_COMPRESSOR_MODULATION, _Suggested(COMPRESSOR_MODULATION_AUTO), _select(list(COMPRESSOR_MODULATIONS), 'compressor_modulation')),
     _F("thermal_model", CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, _SUGGESTED, _number(0, MAX_HEAT_PUMP_COP_PARTLOAD_DERATE, 0.01)),
     _F("thermal_model", CONF_COP_MAP, _Suggested(DEFAULT_COP_MAP), _multiline_text()),
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 7b8e8be740..19bc06b8fc 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -207,6 +207,8 @@ CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: Final = (
 # behind a buffer or a mixing valve it is different water entirely, and
 # filling the floor-return slot with it gives a wrong slab.
 CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: Final = "heat_pump_supply_temp_entity"
+#: The pump's maximum outlet temperature, degC (a machine rating); absent: no ceiling.
+CONF_HEAT_PUMP_MAX_OUTLET_TEMP: Final = "heat_pump_max_outlet_temp"
 CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: Final = "heat_pump_return_temp_entity"
 
 # Power units the optional entities may report in, normalised to kW. Assuming
@@ -445,6 +447,17 @@ CONF_TOPOLOGY_LAYOUT: Final = "topology_layout"
 # affects physics; free-form edges are never stored — snapping means the
 # drawn edge set is matched against the catalog and only the KEY is saved.
 CONF_TOPOLOGY_POSITIONS: Final = "topology_positions"
+# Two-tank plumbing answers from the setup tab (R11-OWNER-TWO-TANK-COUPLING-COP),
+# stored by apply_topology for two_tank_4way only; a missing answer is the
+# first value of each pair, separate tanks, today's model.
+CONF_TANK_COUPLING: Final = "tank_coupling"
+TANK_COUPLING_SEPARATE: Final = "separate"
+TANK_COUPLING_JOINED: Final = "joined"
+CONF_PUMP_INLET: Final = "pump_inlet"
+PUMP_INLET_BUFFER_BOTTOM: Final = "buffer_bottom"
+PUMP_INLET_JOINING_PIPE: Final = "joining_pipe"
+TANK_COUPLINGS: Final = (TANK_COUPLING_SEPARATE, TANK_COUPLING_JOINED)
+PUMP_INLETS: Final = (PUMP_INLET_BUFFER_BOTTOM, PUMP_INLET_JOINING_PIPE)
 
 
 def topology_layout_valid(
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index bf5c82deb3..a0aed708bc 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -347,8 +347,8 @@ from .freq_control import (
     defrost_interval,
     resolve_reading,
 )
-from .flow_lift import FlowCurveBias, curve_supply_temp
-from .flow_meter import cop_evidence, cop_scale_step, learns_cop, observe_water, replay_freeze, space_reference_cop
+from .flow_lift import FlowCurveBias, charge_offset_priors, curve_supply_temp
+from .flow_meter import cop_evidence, cop_scale_step, learns_cop, observe_water, replay_freeze, space_reference_cop, dhw_reference_temp
 from .power_guard import GuardState, has_lever, project_window_mean
 from .snapshots import BIAS_TRIP_DAYS, SnapshotRing
 from .learner_progress import HELD_BY, Freeze, FreezeRecord, LearnerInputs, log_skip, learner_progress, snapshot_rates
@@ -385,6 +385,7 @@ from .thermal_model import (
     flow_setpoint_driven, probe_install,
     partload_factor,
     power_for_heat_per_cop_kw,
+    pump_heat_now_kw,
 )
 from .dhw_schedule import (
     DHWWindowError,
@@ -958,36 +959,45 @@ def _fold_flow_lift(coord: Any, now: datetime, split: tuple[float, float]) -> No
       interval runs the supply at the tank's charge temperature;
     * no throttling valve on a single-zone house: its supply is the valve's tank charge.
 
-    ``now`` is unused and taken anyway: ``_record_accuracy``'s per-cycle block,
-    the one place a cycle's observations are booked, gives every observer the
-    cycle's timestamp so none can disagree about when "this cycle" was.
+    The charging offsets (R11-OWNER-TWO-TANK-COUPLING-COP) take this interval's
+    sample past the first, second and fourth gates and the attribution: a hot-water
+    interval and a valve's tank charge are the samples they learn from.
+
+    ``now`` is the cycle's timestamp (``_record_accuracy``'s per-cycle block gives it to
+    every observer): only the wood-tank rate of the coupling share is time-weighted.
 
     ``split``: the closed interval's plan split, which the supply describes, not the plan in force (#3760).
     """
-    del now  # the fold is not time-weighted; see the docstring
     ctx = getattr(coord, "_ctx", coord)
+    coord._flow_bias.advance_coupling(now, ctx._current_state.wood_tank_temperature)
     supply = coord._flow_bias.last_supply_c
     if supply is None:
         return
-    params = ctx._thermal_params
-    if mixing_valve.is_throttling(params.mixing_valve_mode) and not params.two_zone_enabled:
+    params, st, cfg = ctx._thermal_params, ctx._current_state, ctx._config
+    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):
         return
-    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params):
+    meter = heat_energy.meter_of(coord)
+    a = meter.attribution(split)
+    if a.space + a.dhw <= 1e-6:
+        return
+    share = heat_energy.dhw_share(a)
+    coord._flow_bias.fold_charge(
+        share, coord._COP_CURVE_SHARE,
+        st.buffer_tank_temperature if cfg.buffer_tank_temp_entity else None,
+        st.dhw_temperature if cfg.dhw_temp_entity else None, params.pump_max_outlet_c)
+    measured = meter.interval_space_heat_kw(coord._flow_bias.heat_output_kw, split)
+    heat = pump_heat_now_kw(coord._thermal_model, measured, st.outdoor_temperature, coord._measured_power)
+    coord._flow_bias.fold_coupling(share, coord._COP_CURVE_SHARE, (params, coord._thermal_model), st,
+                                   coord._measured_power, heat, coord._external_heat.state)
+    if mixing_valve.is_throttling(params.mixing_valve_mode) and not params.two_zone_enabled:
         return
     # An unplanned charge runs the supply at the tank's charge temperature (#3760).
     if coord._learning_frozen(CONF_OUTDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT,
                               evidence=_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)) is not None:
         return
-    if _cop_fold_blocked(coord):
-        return
-    a = heat_energy.meter_of(coord).attribution(split)
-    if a.space + a.dhw <= 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:
+    if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:
         return
-    curve = curve_supply_temp(
-        coord._thermal_model,
-        ctx._current_state.outdoor_temperature,
-        coord.target_temperature,
-    )
+    curve = curve_supply_temp(coord._thermal_model, st.outdoor_temperature, coord.target_temperature)
     if curve is None:
         return
     coord._flow_bias.observe(supply, curve)
@@ -4382,6 +4392,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             # #1067: what a direct plant's priced flow is read against (inert off).
             "flow_curve_bias": self._flow_bias.bias_k,
             "flow_curve_indoor_target": self.target_temperature,
+            **self._flow_bias.charge_fields(charge_offset_priors(bool(ctx._config.heat_pump_supply_temp_entity), ctx._thermal_params.dhw_store.combi, ctx._thermal_params.pump_max_outlet_c)),
         }
 
     def _dhw_plan_fields(self, now: datetime) -> dict[str, Any]:
@@ -4534,7 +4545,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                 * max(0.5 * (t + params.dhw_min_temp) - params.dhw_store.ambient_c, 0.0)
                 * 24.0
             )
-            cop = max(float(self._thermal_model.compute_cop_dhw(outdoor, t)), 0.5)
+            cop = max(float(self._thermal_model.marginal_cop(outdoor, "dhw", t)), 0.5)
             cost_day = mean_price * power_for_heat_per_cop_kw(
                 params, (standby_kwh + draw_day_kwh) / cop, hours=24.0)
             # Can a tank at this setpoint cover the heaviest window from
@@ -5255,7 +5266,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             wood_bottom=reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY).ok_value,
             hp_tank_temp=tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer, self._optimization_result
                                      if ctx._thermal_params.two_tank_modelled else None, now)[1],
-            space_demand_kw=self._space_demand_kw(),
+            space_demand_kw=self._space_demand_kw(), plant=ctx._thermal_params,
+            pump_heat_kw=pump_heat_now_kw(self._thermal_model, _interval_measured_heat_kw(self),
+                                          ctx._current_state.outdoor_temperature, self._measured_power),
             # The pump's own heat and a cooling mode move a tank with the compressor off (W6).
             **extheat.refused_rises(self._pump_signals, reader.read_bool(
                 CONF_DHW_DISINFECTION_SWITCH_ENTITY, max_age_minutes=UNBOUNDED).flag),
@@ -5320,16 +5333,17 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         outdoor = ctx._current_state.outdoor_temperature
         bias = self._flow_bias
         heat_kw, a = span or (bias.heat_output_kw, heat_energy.meter_of(self).attribution(self._commanded_split()))
-        space_ref = (space_reference_cop(self._thermal_model, outdoor, heat_kw is not None or bias.cop_reading is not None,
-                                         bias.last_supply_c), False, None)
+        observed = heat_kw is not None or bias.cop_reading is not None
+        space_ref = (space_reference_cop(self._thermal_model, outdoor, observed, bias.last_supply_c), False, None)
         if not self._pump_signals.mode_observed:
             return space_ref
         duty = heat_energy.cop_duty(a, self._COP_CURVE_SHARE)
         if duty == heat_energy.SPACE:
             return space_ref
         if duty == heat_energy.DHW:
-            tank = float(ctx._current_state.dhw_temperature)
-            return self._thermal_model.compute_cop_dhw(outdoor, tank), True, tank
+            at = dhw_reference_temp(self._thermal_model.params, float(ctx._current_state.dhw_temperature),
+                                    observed, bias.last_supply_c)
+            return self._thermal_model.compute_cop_dhw(outdoor, at), True, at
         return None, False, None
     def _learn_measured_cop(self, draw: draw_range.DrawRange | None = None) -> None:
         """Fold this interval into the COP learner (``draw``: the running-draw evidence), unless it is turned
diff --git a/custom_components/heatpump_optimizer/dhw_charges.py b/custom_components/heatpump_optimizer/dhw_charges.py
index 411a523ef2..a78d5ba652 100644
--- a/custom_components/heatpump_optimizer/dhw_charges.py
+++ b/custom_components/heatpump_optimizer/dhw_charges.py
@@ -20,7 +20,7 @@ import numpy as np
 
 from . import runs
 from .dhw_start import STARTABLE_ROUNDS, drop_unstartable, startable_steps
-from .thermal_model import heat_per_cop_kw, power_for_heat_per_cop_kw
+from .thermal_model import dhw_heat_kw, dhw_power_kw, heat_per_cop_kw
 
 if TYPE_CHECKING:
     from .dhw_planner import DhwPlanner, _DhwPlanContext
@@ -174,7 +174,7 @@ class _StoreProgram:
 
     def _rise(self, k: int, temp: Any, level: float) -> Any:
         """K a whole step ``k`` at ``level`` kW adds to a tank at ``temp``."""
-        heat = np.interp(temp, self.knots, self.cop[:, k]) * heat_per_cop_kw(self.params, level)
+        heat = dhw_heat_kw(self.params, np.interp(temp, self.knots, self.cop[:, k]), temp, heat_per_cop_kw(self.params, level))
         return heat * self.ctx.dt / self.ctx.c_dhw
 
     def _to_ceiling(self, k: int, temp: Any) -> tuple[Any, Any]:
@@ -184,8 +184,8 @@ class _StoreProgram:
         room = self.ceilings[k] - _STORE_MARGIN_K - self.ctx.coast(self.draws, k, temp)
         share = room / self._rise(k, temp, self.levels[-1])
         fills = (share > 0.0) & (share < 1.0)
-        return power_for_heat_per_cop_kw(
-            self.params, np.where(fills, share, 0.0) * heat_per_cop_kw(self.params, self.levels[-1])), fills
+        full = dhw_heat_kw(self.params, 1.0, temp, heat_per_cop_kw(self.params, self.levels[-1]))
+        return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * full), fills
 
     def _actions(self, k: int) -> tuple[list[runs.Action], list[runs.Action]]:
         """What step ``k`` may do in a run and in a pause. In a run: each
diff --git a/custom_components/heatpump_optimizer/dhw_planner.py b/custom_components/heatpump_optimizer/dhw_planner.py
index 3365f83273..c73c79fdcc 100644
--- a/custom_components/heatpump_optimizer/dhw_planner.py
+++ b/custom_components/heatpump_optimizer/dhw_planner.py
@@ -55,10 +55,10 @@ from .thermal_model import (
     _step_humidity,
     dhw_coil_draw_reduction,
     dhw_draw_scale,
-    added_power_for_heat_per_cop_kw,
-    delivered_heat_kw,
+    dhw_added_power_kw,
+    dhw_heat_kw,
+    dhw_power_kw,
     heat_per_cop_kw,
-    power_for_heat_per_cop_kw,
 )
 
 _LOGGER = logging.getLogger(__name__)
@@ -452,10 +452,8 @@ class DhwPlanner:
         # standby, the behaviour the demand time frames exist to avoid.
         p = self.model.params
         cop_dhw = max(
-            self.model.compute_cop_dhw(
-                float(np.mean(outdoor_temps)), dhw_setpoint,
-                humidity=_mean_humidity(humidity),
-            ),
+            self.model.marginal_cop(
+                float(np.mean(outdoor_temps)), "dhw", dhw_setpoint, _mean_humidity(humidity)),
             1e-3,
         )
         store = p.dhw_store
@@ -463,7 +461,7 @@ class DhwPlanner:
         # The reference house has no wood side, so no refill coil: whatever the
         # coil saves counts in the saving (owner ruling, 2026-11-04).
         baseline_dhw = np.full(
-            n_steps, power_for_heat_per_cop_kw(p, (p.dhw_draw_power + standby_loss) / cop_dhw))
+            n_steps, dhw_power_kw(p, dhw_setpoint, (p.dhw_draw_power + standby_loss) / cop_dhw))
         # All three figures are piecewise in the PV surplus, like the objective.
         # The baseline house would self-consume the same sun, so pricing only
         # the optimized plan that way would manufacture fictitious savings.
@@ -725,13 +723,11 @@ class DhwPlanner:
                 # m+1 is step m+1's own weather and draw, not step m's.
                 nxt = m + 1
                 cop = max(
-                    self.model.compute_cop_dhw(
-                        float(outdoor_temps[nxt]), need,
-                        humidity=_step_humidity(humidity, nxt),
-                    ),
+                    self.model.marginal_cop(
+                        float(outdoor_temps[nxt]), "dhw", need, _step_humidity(humidity, nxt)),
                     0.5,
                 )
-                rise = delivered_heat_kw(params, cop, p_dhw_run) * dt / c_dhw
+                rise = dhw_heat_kw(params, cop, need, heat_per_cop_kw(params, p_dhw_run)) * dt / c_dhw
                 drawn = (float(draw_rates[nxt]) - _exo_at(exo_kw, nxt)) * dt / c_dhw
                 need = (need + drawn - gain - rise) / max(decay, 1e-6)
                 if need > boost_top:
@@ -1327,10 +1323,8 @@ class DhwPlanner:
             [
                 max(
                     1.0,
-                    self.model.compute_cop_dhw(
-                        float(outdoor_temps[i]), float(tank_temps[i]),
-                        humidity=_step_humidity(humidity, i),
-                    ),
+                    self.model.marginal_cop(
+                        float(outdoor_temps[i]), "dhw", float(tank_temps[i]), _step_humidity(humidity, i)),
                 )
                 for i in range(len(outdoor_temps))
             ]
@@ -1418,10 +1412,8 @@ class DhwPlanner:
 
         # COP is temperature dependent; solve once against the requirement
         # level, then re-solve against the trajectory the first pass produced.
-        cop = self._dhw_cop_profile(
-            outdoor_temps,
-            np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp)), humidity
-        )
+        cop_temps = np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp))
+        cop = self._dhw_cop_profile(outdoor_temps, cop_temps, humidity)
 
         # --- Capacity contention with space heating -------------------------
         # Without this the DHW plan happily fills the cheapest hours right up
@@ -1458,7 +1450,7 @@ class DhwPlanner:
 
         best: np.ndarray | None = None
         for _ in range(2):
-            energy_max = np.maximum(cop * heat_per_cop_kw(params, p_dhw_max) * dt, 1e-9)
+            energy_max = np.maximum(dhw_heat_kw(params, cop, cop_temps, heat_per_cop_kw(params, p_dhw_max)) * dt, 1e-9)
             # Shortfall slack keeps the program feasible when the requirement
             # simply cannot be met (cold start, undersized pump).
             objective = np.concatenate(
@@ -1521,7 +1513,7 @@ class DhwPlanner:
                 return best
             energy = np.asarray(solution[:n_steps], dtype=float)
             best = np.clip(
-                power_for_heat_per_cop_kw(params, energy / (cop * dt)), 0.0, p_dhw_max
+                dhw_power_kw(params, cop_temps, energy / (cop * dt)), 0.0, p_dhw_max
             )
 
             # Refine the COP estimate against the tank temperatures this plan
@@ -1530,7 +1522,7 @@ class DhwPlanner:
             refined = self._dhw_cop_profile(outdoor_temps, temps[:-1], humidity)
             if np.allclose(refined, cop, rtol=0.02):
                 break
-            cop = refined
+            cop, cop_temps = refined, temps[:-1]
 
         return best
 
@@ -1749,8 +1741,8 @@ class DhwPlanner:
                     ),
                     0.5,
                 )
-                needed = added_power_for_heat_per_cop_kw(
-                    params, plan[j], float(deficit[b]) * c_dhw / max(dt * cop_j, 1e-6))
+                needed = dhw_added_power_kw(
+                    params, float(temps[j]), plan[j], float(deficit[b]) * c_dhw / max(dt * cop_j, 1e-6))
                 # The room bound is sized against the HIGHEST COP that could
                 # apply at this step, not the marginal one used to size the
                 # need: the simulation delivers `compute_cop_dhw` thermal kWh
@@ -1759,13 +1751,11 @@ class DhwPlanner:
                 # respect.
                 cop_room = max(
                     cop_j,
-                    self.model.compute_cop_dhw(
-                        float(outdoor_temps[j]), float(temps[j]),
-                        humidity=_step_humidity(humidity, j),
-                    ),
+                    self.model.marginal_cop(
+                        float(outdoor_temps[j]), "dhw", float(temps[j]), _step_humidity(humidity, j)),
                 )
-                room_kw = added_power_for_heat_per_cop_kw(
-                    params, plan[j], float(room_c[j_local]) * c_dhw / max(dt * cop_room, 1e-6))
+                room_kw = dhw_added_power_kw(
+                    params, float(temps[j]), plan[j], float(room_c[j_local]) * c_dhw / max(dt * cop_room, 1e-6))
                 add = min(
                     float(np.clip(needed, min_run_power, headroom[j_local])),
                     room_kw,
@@ -1855,10 +1845,7 @@ class DhwPlanner:
 
         for i in range(len(plan)):
             cop = max(
-                self.model.compute_cop_dhw(
-                    float(outdoor_temps[i]), temp,
-                    humidity=_step_humidity(humidity, i),
-                ),
+                self.model.marginal_cop(float(outdoor_temps[i]), "dhw", temp, _step_humidity(humidity, i)),
                 0.1,
             )
             # Headroom in kW electrical: how much may be delivered this step
@@ -1894,9 +1881,7 @@ class DhwPlanner:
             q_loss = ua * (temp - store.ambient_c)
             headroom_c = float(ceiling[i]) - temp
             exo_i = _exo_at(exo_kw, i)
-            allowed = power_for_heat_per_cop_kw(
-                params, (headroom_c * capacity / dt + q_draw + q_loss - exo_i) / cop
-            )
+            allowed = dhw_power_kw(params, temp, (headroom_c * capacity / dt + q_draw + q_loss - exo_i) / cop)
             plan[i] = float(np.clip(plan[i], 0.0, max(0.0, allowed)))
 
             # Stepped through the same simulation the planners use, so the
@@ -1904,7 +1889,7 @@ class DhwPlanner:
             temp = float(
                 self.model.simulate_dhw_step(
                     dhw_temp=temp,
-                    dhw_power_thermal=delivered_heat_kw(params, cop, plan[i]),
+                    dhw_power_thermal=dhw_heat_kw(params, cop, temp, heat_per_cop_kw(params, plan[i])),
                     hour_of_day=0.0,
                     dt_hours=dt,
                     draw_power=float(draw_rates[i]),
@@ -2157,14 +2142,12 @@ class DhwPlanner:
             for j in candidates:
                 cop = max(
                     1.0,
-                    self.model.compute_cop_dhw(
-                        float(outdoor_temps[j]), float(requirement[k]),
-                        humidity=_step_humidity(humidity, j),
-                    ),
+                    self.model.marginal_cop(
+                        float(outdoor_temps[j]), "dhw", float(requirement[k]), _step_humidity(humidity, j)),
                 )
-                spare_thermal_kwh = (
-                    heat_per_cop_kw(params, p_dhw_max) - heat_per_cop_kw(params, plan[j])
-                ) * cop * dt
+                full, now = (dhw_heat_kw(params, 1.0, float(temps[j]), heat_per_cop_kw(params, q))
+                             for q in (p_dhw_max, plan[j]))
+                spare_thermal_kwh = (full - now) * cop * dt
                 # Heat added at step j raises every later tank temperature, so
                 # the ceiling has to be respected across the whole stretch the
                 # heat is stored for — not just at step j. With a per-step
@@ -2183,7 +2166,7 @@ class DhwPlanner:
                 )
                 if take <= 1e-6:
                     continue
-                plan[j] += added_power_for_heat_per_cop_kw(params, plan[j], take / (cop * dt))
+                plan[j] += dhw_added_power_kw(params, float(temps[j]), plan[j], take / (cop * dt))
                 # Never plan a run below the pump's practical minimum: a
                 # fraction of a kW cannot be delivered by an on/off DHW valve.
                 if 0.0 < plan[j] < min_run_power:
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index bccff425a2..6f2f32cfbd 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -141,6 +141,7 @@ class EntryConfig(Mapping[str, Any]):
     away_presence_entity: str | None = _entity_slot()
     away_return_entity: str | None = _entity_slot()
     buffer_room_temp_entity: str | None = _entity_slot()
+    buffer_tank_temp_entity: str | None = _entity_slot()
     compressor_freq_entity: str | None = _entity_slot()
     compressor_freq_sensor: str | None = _entity_slot()
     dhw_disinfection_switch_entity: str | None = _entity_slot()
@@ -304,6 +305,7 @@ class EntryConfig(Mapping[str, Any]):
     heat_pump_cop_nominal: float = _key(const.DEFAULT_HEAT_PUMP_COP_NOMINAL, finite_float)
     heat_pump_cop_partload_derate: float = _key(const.DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE, finite_float)
     heat_pump_max_power: float = _key(const.DEFAULT_HEAT_PUMP_MAX_POWER, finite_float)
+    heat_pump_max_outlet_temp: float | None = _key(None, finite_float)
     heat_pump_min_power: float = _key(const.DEFAULT_HEAT_PUMP_MIN_POWER, finite_float)
     heated_area_m2: float = _key(const.DEFAULT_HEATED_AREA, finite_float)
     house_heat_loss_coefficient: float = _key(const.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT, finite_float)
diff --git a/custom_components/heatpump_optimizer/external_heat.py b/custom_components/heatpump_optimizer/external_heat.py
index 9cbc2620a9..347cff3312 100644
--- a/custom_components/heatpump_optimizer/external_heat.py
+++ b/custom_components/heatpump_optimizer/external_heat.py
@@ -26,7 +26,7 @@ from __future__ import annotations
 import logging
 from dataclasses import dataclass, field
 from datetime import datetime
-from typing import Any
+from typing import TYPE_CHECKING, Any
 
 from .drift import utc_elapsed_seconds
 from .const import (
@@ -38,6 +38,10 @@ from .const import (
 from .inputs import normalize_power_kw
 from .payload import ExternalHeat, ExternalHeatView
 from .pump_signals import PumpSignals
+from .valve_store import wood_coupling_kw
+
+if TYPE_CHECKING:
+    from .thermal_model import ThermalParameters
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -159,7 +163,24 @@ class ExternalHeatObservation:
     #: mode warms it with the compressor off. See :func:`refused_rises`.
     dhw_rise_refused: bool = False
     buffer_rise_refused: bool = False
+    #: The plant and the pump's heat now, kW, from which the joined tanks'
+    #: coupling into the wood tank is priced (``valve_store.wood_coupling_kw``);
+    #: ``None``: no plant given or no heat known, so no pump-origin heat.
+    plant: ThermalParameters | None = None
+    pump_heat_kw: float | None = None
+
+
+def pump_origin_after(prev_kwh: float, prev_e: float | None, e: float, coupling_kw: float, dt_h: float) -> float:
+    """The pump-origin share of the wood tank's energy: debited pro rata with
+    the tank's own energy, credited with the coupling heat, held to ``[0, e]``."""
+    if prev_e is not None and 0.0 < prev_e and e < prev_e:
+        prev_kwh *= e / prev_e
+    return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e)
+
 
+def fire_share_of(pump_origin_kwh: float, e: float) -> float:
+    """The fire's share of the wood tank's energy, ``[0, 1]``; 1 when empty."""
+    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0
 
 
 def refused_rises(signals: PumpSignals, disinfecting: bool | None) -> dict[str, bool]:
@@ -206,6 +227,10 @@ class ExternalHeatState:
     #: Sensible energy left in the wood tank above the useful floor, kWh.
     #: ``None`` when the tank pair is not sensed.
     wood_energy_kwh: float | None = None
+    #: Part of ``wood_energy_kwh`` that came from the pump, kWh, and the
+    #: fire's share of it; 0 and 1 unless the tanks are joined.
+    pump_origin_kwh: float = 0.0
+    fire_share: float = 1.0
 
     def heating(self) -> bool:
         """Whether the external source heats the house now: a fire active or
@@ -251,9 +276,30 @@ class ExternalHeatState:
             out["free_heat_kw"] = round(self.free_heat_kw, 2)
         if self.wood_energy_kwh is not None:
             out["wood_energy_kwh"] = round(self.wood_energy_kwh, 1)
+        if self.fire_share < 1.0:
+            out["fire_share"] = round(self.fire_share, 3)
+            out["pump_origin_kwh"] = round(self.pump_origin_kwh, 1)
         return out
 
 
+def account_provenance(
+    e: float | None, pump_origin_kwh: float, prev: tuple[datetime, float] | None, obs: ExternalHeatObservation
+) -> tuple[float, float, tuple[datetime, float] | None]:
+    """Split the wood tank's energy ``e`` into pump-origin and fire-origin
+    (R11-OWNER-TWO-TANK-COUPLING-COP): ``(pump-origin kWh, fire share, next
+    anchor)``. Separate tanks, or no tank energy: nothing pump-origin, share 1."""
+    anchor = None if e is None else (obs.now, e)
+    dt_h = 0.0 if prev is None else utc_elapsed_seconds(obs.now, prev[0]) / 3600.0
+    if not 0.0 < dt_h <= 1.0:
+        dt_h, prev = 0.0, None
+    coupling = wood_coupling_kw(obs.plant, obs.pump_heat_kw, obs.buffer_temp,
+                                wood_mean_temperature(obs.wood_top, obs.wood_bottom), dt_h or 1.0)
+    if coupling is None or e is None:
+        return 0.0, 1.0, anchor
+    origin = pump_origin_after(pump_origin_kwh, None if prev is None else prev[1], e, coupling, dt_h)
+    return origin, fire_share_of(origin, e), anchor
+
+
 class ExternalHeatDetector:
     """Hysteretic detector with a decay tail."""
 
@@ -264,6 +310,7 @@ class ExternalHeatDetector:
         self._releases = 0
         self._prev_dhw: tuple[datetime, float] | None = None
         self._prev_buffer: tuple[datetime, float] | None = None
+        self._prev_wood: tuple[datetime, float] | None = None
 
     # -- helpers ------------------------------------------------------------
 
@@ -421,6 +468,8 @@ class ExternalHeatDetector:
                 * WATER_SPECIFIC_HEAT
             )
 
+        state.pump_origin_kwh, state.fire_share, self._prev_wood = account_provenance(
+            state.wood_energy_kwh, state.pump_origin_kwh, self._prev_wood, obs)
         state.displacement = 0.0
         state.free_heat_kw = 0.0
         if not (state.active or state.fading):
@@ -444,7 +493,7 @@ class ExternalHeatDetector:
         if obs.space_demand_kw is not None:
             state.free_heat_kw = state.displacement * max(
                 0.0, obs.space_demand_kw
-            )
+            ) * state.fire_share
 
     def forecast_free_heat(
         self, n_steps: int, dt_hours: float, tank_modelled: bool = False
diff --git a/custom_components/heatpump_optimizer/flow_lift.py b/custom_components/heatpump_optimizer/flow_lift.py
index 57090e9f9a..1352cfa439 100644
--- a/custom_components/heatpump_optimizer/flow_lift.py
+++ b/custom_components/heatpump_optimizer/flow_lift.py
@@ -31,8 +31,9 @@ Kept free of Home Assistant imports so it can be unit-tested directly, like
 """
 from __future__ import annotations
 
+import copy
 from dataclasses import dataclass, field
-from typing import Any
+from typing import TYPE_CHECKING, Any
 
 import numpy as np
 
@@ -40,6 +41,13 @@ from .const import (
     CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
     CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
 )
+from .valve_store import CHARGE_OFFSET_MIN_K, COUPLING_SPREAD_PRIOR_K, charging_outlet_c, tanks_coupled
+
+if TYPE_CHECKING:
+    from datetime import datetime
+
+    from .external_heat import ExternalHeatState
+    from .thermal_model import ThermalModel, ThermalParameters, ThermalState
 
 #: Weeks-scale EWMA once the bias is seeded. The same alpha the kW-per-Hz map
 #: uses, for the same reason: a curve offset is a property of the
@@ -117,6 +125,168 @@ def curve_supply_temp(
     return curve if np.isfinite(curve) else None
 
 
+#: The space charging offset's prior, K: the outlet over the buffer it charges,
+#: where a supply probe exists but has not yet given FLOW_BIAS_MIN_SAMPLES samples.
+#: With no supply probe the offset is 0 (the owner's ruling OD1): an unmeasured
+#: spread is not priced.
+CHARGE_OFFSET_SPACE_PRIOR_K = 5.0
+#: Hot water through a jacket or coil (a separate tank, a wood coil): the usual
+#: exchanger approach at rated heat, K. A combi store is charged directly and takes
+#: the space prior.
+CHARGE_OFFSET_COIL_PRIOR_K = 10.0
+#: The learned offsets' bounds, K: the space and the hot-water median.
+CHARGE_OFFSET_SPACE_MAX_K = 15.0
+CHARGE_OFFSET_DHW_MAX_K = 25.0
+#: A hot-water sample with the supply this close to the pump's maximum outlet,
+#: K, is dropped: the outlet is held at the ceiling there, not at an offset.
+CHARGE_CEILING_BAND_K = 2.0
+#: How many recent samples the median is taken over: a day of 15-minute cycles.
+CHARGE_OFFSET_WINDOW = 96
+
+
+def charge_offset_priors(supply: bool, combi: bool, ceiling_c: float | None) -> tuple[float, float]:
+    """``(space, hot water)`` charging offsets, K, before any sample, for an
+    install with (``supply``) or without a supply probe and a combi store or not.
+
+    Both 0 with no supply probe, but a configured pump ceiling opts the hot
+    water into the taper at its documented default."""
+    space = CHARGE_OFFSET_SPACE_PRIOR_K if supply else 0.0
+    if not supply and ceiling_c is None:
+        return space, 0.0
+    return space, CHARGE_OFFSET_SPACE_PRIOR_K if combi else CHARGE_OFFSET_COIL_PRIOR_K
+
+
+@dataclass
+class ChargeOffset:
+    """The pump's outlet above the store it charges, learned as the median of
+    (supply - store) over charging samples; the prior below
+    FLOW_BIAS_MIN_SAMPLES of them."""
+
+    max_k: float
+    samples: list[float] = field(default_factory=list)
+
+    def observe(self, supply: float | None, store: float | None, returned: float | None = None,
+                ceiling_c: float | None = None) -> None:
+        """Fold one charging sample. Dropped: a missing or non-finite reading,
+        a supply not above the return (the pump is not delivering), and a
+        supply within CHARGE_CEILING_BAND_K of the pump's ceiling."""
+        if supply is None or store is None or not np.isfinite(supply) or not np.isfinite(store):
+            return
+        if returned is not None and not supply > returned:
+            return
+        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:
+            return
+        self.samples = (self.samples + [float(supply) - float(store)])[-CHARGE_OFFSET_WINDOW:]
+
+    def offset_k(self, prior_k: float) -> float:
+        """The learned median, clipped to [0, max_k]; ``prior_k`` until enough samples."""
+        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:
+            return prior_k
+        return float(np.clip(np.median(self.samples), 0.0, self.max_k))
+
+    def as_dict(self) -> list[float]:
+        """The sample window, rounded, for the learning store."""
+        return [round(x, 3) for x in self.samples]
+
+    def restore(self, data: Any) -> None:
+        """Load a stored window whole; one sample non-finite or outside
+        [0, FLOW_SUPPLY_MAX_C] leaves the learner empty, at its prior."""
+        try:
+            got = [float(x) for x in data][-CHARGE_OFFSET_WINDOW:]
+        except (TypeError, ValueError):
+            return
+        if all(0.0 <= x <= FLOW_SUPPLY_MAX_C for x in got):
+            self.samples = got
+
+
+def coupling_phi_sample(c_w_kwh_k: float, d_wood_k_per_h: float, q_wood_loss_kw: float, wood_draw_kw: float,
+                        pump_heat_kw: float, spread_k: float, outlet_c: float, wood_c: float) -> float | None:
+    """The share of the pump's flow crossing into the wood tank over one interval:
+    the heat the tank gained (stored, plus lost, plus drawn) over the pump's
+    heat per kelvin of spread times the outlet's lead over the tank.
+    ``None`` where that denominator is not positive or an input is non-finite."""
+    args = (c_w_kwh_k, d_wood_k_per_h, q_wood_loss_kw, wood_draw_kw, pump_heat_kw, spread_k, outlet_c, wood_c)
+    if not all(np.isfinite(args)):
+        return None
+    denom = pump_heat_kw / spread_k * (outlet_c - wood_c)
+    if not denom > 0.0:
+        return None
+    return float((c_w_kwh_k * d_wood_k_per_h + q_wood_loss_kw + wood_draw_kw) / denom)
+
+
+
+def coupling_sample(
+    p: ThermalParameters, model: ThermalModel, state: ThermalState, power_kw: float, heat_kw: float,
+    wood_rate: tuple[float, float],
+) -> float | None:
+    """This interval's ``coupling_phi_sample`` for joined tanks: the wood tank's
+    measured rate, its loss and the valve's draw from it as the model's own step
+    takes them at the measured state; None for separate tanks or no wood reading."""
+    if not (tanks_coupled(p) and p.two_tank_modelled) or state.wood_tank_temperature is None:
+        return None
+    dt_h, d_wood = wood_rate
+    probe = copy.copy(model)  # the step's scratch figures stay off the live model
+    probe.simulate_step(state, power_kw, state.outdoor_temperature, dt_hours=dt_h, measured_heat_kw=heat_kw)
+    offset = p.charge_offset_space_k
+    return coupling_phi_sample(
+        p.wood_tank_thermal_mass, d_wood, probe._step_wood_loss_kw, probe._step_wood_draw_kw, heat_kw,
+        offset if offset >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K,
+        charging_outlet_c(state.buffer_tank_temperature, offset, p.pump_max_outlet_c), state.wood_tank_temperature)
+
+#: A wood-tank reading older than this, hours, no longer anchors a rate.
+COUPLING_ANCHOR_MAX_H = 1.0
+
+
+@dataclass
+class CouplingShare:
+    """The share of the pump's flow that crosses into the wood tank, learned as
+    the median of the interval samples (clipped to [0, 1]); None below
+    FLOW_BIAS_MIN_SAMPLES of them, where the capacity share is the prior."""
+
+    samples: list[float] = field(default_factory=list)
+    #: The previous fold's ``(timestamp s, wood tank degC)``; not persisted.
+    _anchor: tuple[float, float] | None = field(default=None, repr=False)
+    #: The closing interval's ``(dt hours, wood K per hour)``, or None; not persisted.
+    rate: tuple[float, float] | None = None
+
+    def advance_wood(self, ts: float, wood_c: float | None) -> tuple[float, float] | None:
+        """Move the anchor to this reading; ``(dt hours, K per hour)`` since the
+        last, or None with no usable pair (a missing reading or a gap past the horizon drops it)."""
+        self.rate = None
+        prev, self._anchor = self._anchor, (ts, float(wood_c)) if wood_c is not None and np.isfinite(wood_c) else None
+        if prev is None or self._anchor is None:
+            return None
+        dt_h = (ts - prev[0]) / 3600.0
+        if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H:
+            return None
+        self.rate = (dt_h, (self._anchor[1] - prev[1]) / dt_h)
+        return self.rate
+
+    def observe_share(self, sample: float | None) -> None:
+        """Fold one sample, clipped to [0, 1] (the median of clipped is the clipped median)."""
+        if sample is not None and np.isfinite(sample):
+            self.samples = (self.samples + [float(np.clip(sample, 0.0, 1.0))])[-CHARGE_OFFSET_WINDOW:]
+
+    def phi(self) -> float | None:
+        """The windowed median in [0, 1], or None until enough samples."""
+        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:
+            return None
+        return float(np.clip(np.median(self.samples), 0.0, 1.0))
+
+    def as_dict(self) -> list[float]:
+        """The sample window, rounded, for the learning store."""
+        return [round(x, 4) for x in self.samples]
+
+    def restore(self, data: Any) -> None:
+        """Load a stored window whole; one sample non-finite or outside [0, 1] leaves it empty."""
+        try:
+            got = [float(x) for x in data][-CHARGE_OFFSET_WINDOW:]
+        except (TypeError, ValueError):
+            return
+        if all(0.0 <= x <= 1.0 for x in got):
+            self.samples = got
+
+
 @dataclass
 class FlowCurveBias:
     """The learned supply-vs-curve offset, and this cycle's readings.
@@ -159,12 +329,21 @@ class FlowCurveBias:
     #: This cycle's house-circuit heat in kW (``flow_meter.read_house_heat_kw``),
     #: or ``None``; the interval replay's emitter node. Not persisted.
     house_heat_kw: float | None = None
+    #: This cycle's return reading in degC, or ``None``; bounds the charging samples. Not persisted.
+    last_return_c: float | None = None
+    #: The pump's outlet over the buffer and over the hot-water tank it charges
+    #: (R11-OWNER-TWO-TANK-COUPLING-COP), persisted beside the bias.
+    charge_space: ChargeOffset = field(default_factory=lambda: ChargeOffset(CHARGE_OFFSET_SPACE_MAX_K))
+    charge_dhw: ChargeOffset = field(default_factory=lambda: ChargeOffset(CHARGE_OFFSET_DHW_MAX_K))
+    #: The pump's flow share crossing into the wood tank (joined tanks), persisted beside them.
+    coupling: CouplingShare = field(default_factory=CouplingShare)
 
     def observe_temps(
         self,
         supply: float | None,
         heat_output_kw: float | None = None,
         house_heat_kw: float | None = None,
+        returned: float | None = None,
     ) -> None:
         """Record this cycle's readings, or clear them: the supply
         water temperature and the flow meter's thermal output.
@@ -182,6 +361,7 @@ class FlowCurveBias:
         )
         self.heat_output_kw = heat_output_kw
         self.house_heat_kw = house_heat_kw
+        self.last_return_c = float(returned) if returned is not None and np.isfinite(returned) else None
 
     @property
     def observed(self) -> bool:
@@ -227,6 +407,43 @@ class FlowCurveBias:
         )
         self.samples += 1
 
+    def charge_fields(self, priors: tuple[float, float]) -> dict[str, float | None]:
+        """The two charging offsets the model prices at, the priors standing in below enough samples,
+        and the learned coupling share (None: the capacity prior)."""
+        return {"charge_offset_space_k": self.charge_space.offset_k(priors[0]),
+                "charge_offset_dhw_k": self.charge_dhw.offset_k(priors[1]),
+                "coupling_phi": self.coupling.phi()}
+
+    def fold_charge(self, dhw_share: float, share_limit: float, buffer_c: float | None,
+                    tank_c: float | None, ceiling_c: float | None) -> None:
+        """One running interval's charging sample: a space-dominant interval
+        samples supply over the buffer, a hot-water one supply over the tank
+        (``None`` where that probe is not configured). A supply not above the
+        store is no charge, so cooling and an approach not yet past the tank
+        give no sample."""
+        supply = self.last_supply_c
+        if supply is None:
+            return
+        if dhw_share <= share_limit:
+            if buffer_c is not None and supply > buffer_c:
+                self.charge_space.observe(supply, buffer_c, self.last_return_c)
+        elif dhw_share >= 1.0 - share_limit and tank_c is not None and supply > tank_c:
+            self.charge_dhw.observe(supply, tank_c, ceiling_c=ceiling_c)
+
+    def advance_coupling(self, now: datetime, wood_c: float | None) -> None:
+        """Move the coupling share's wood-tank anchor: every closing interval, whatever the gates."""
+        self.coupling.advance_wood(now.timestamp(), wood_c)
+
+    def fold_coupling(self, dhw_share: float, share_limit: float, plant: tuple[ThermalParameters, ThermalModel],
+                      state: ThermalState, power_kw: float | None, heat_kw: float | None,
+                      detector: ExternalHeatState) -> None:
+        """One space-dominant interval's coupling-share sample (``coupling_sample``); none while the
+        external-heat detector heats, or without the wood tank's rate, a draw or the pump's heat."""
+        rate = self.coupling.rate
+        if rate is None or dhw_share > share_limit or power_kw is None or heat_kw is None or detector.heating():
+            return
+        self.coupling.observe_share(coupling_sample(plant[0], plant[1], state, power_kw, heat_kw, rate))
+
     # -- persistence --------------------------------------------------------
 
     def as_dict(self) -> dict[str, Any]:
@@ -238,10 +455,14 @@ class FlowCurveBias:
         that is nothing of the kind -- the exact failure the horizons in
         ``INPUT_MAX_AGE_MINUTES`` exist to prevent.
         """
-        return {
-            "bias_k": round(float(self.bias_k), 4),
-            "samples": int(self.samples),
-        }
+        out: dict[str, Any] = {"bias_k": round(float(self.bias_k), 4), "samples": int(self.samples)}
+        if self.charge_space.samples:  # written only once sampled: an unsampled store keeps its document
+            out["charge_space"] = self.charge_space.as_dict()
+        if self.charge_dhw.samples:
+            out["charge_dhw"] = self.charge_dhw.as_dict()
+        if self.coupling.samples:
+            out["coupling"] = self.coupling.as_dict()
+        return out
 
     @classmethod
     def from_dict(cls, data: dict[str, Any] | None) -> "FlowCurveBias":
@@ -249,6 +470,9 @@ class FlowCurveBias:
         learner = cls()
         if not isinstance(data, dict):
             return learner
+        learner.charge_space.restore(data.get("charge_space", ()))
+        learner.charge_dhw.restore(data.get("charge_dhw", ()))
+        learner.coupling.restore(data.get("coupling", ()))
         try:
             bias = float(data.get("bias_k", 0.0))
             samples = int(data.get("samples", 0))
@@ -270,3 +494,4 @@ class FlowCurveBias:
         )
         learner.samples = samples
         return learner
+
diff --git a/custom_components/heatpump_optimizer/flow_meter.py b/custom_components/heatpump_optimizer/flow_meter.py
index 90d47a7bcd..a1a084ee04 100644
--- a/custom_components/heatpump_optimizer/flow_meter.py
+++ b/custom_components/heatpump_optimizer/flow_meter.py
@@ -30,6 +30,7 @@ from . import const, mixing_valve
 from .flow_lift import read_water_temps
 from .heat_energy import DHW, SPACE, observed_duty
 from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, ThermalParameters, probe_install
+from .valve_store import charging_outlet_c
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -343,6 +344,15 @@ def space_reference_cop(
     return float(model.compute_cop_dhw(outdoor_c, supply_c))
 
 
+def dhw_reference_temp(params: Any, tank_c: float, observed: bool, supply_c: float | None) -> float:
+    """The water temperature a hot-water interval's evidence is judged at, degC:
+    the supply it ran at when observed (as :func:`space_reference_cop`), else the
+    outlet the plan priced the charge at (``valve_store.charging_outlet_c``)."""
+    if observed and supply_c is not None:
+        return supply_c
+    return float(charging_outlet_c(tank_c, params.charge_offset_dhw_k, params.pump_max_outlet_c))
+
+
 def observe_water(
     bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None,
     meter: Any = None, power_kw: float | None = None, cooling: bool = False,
@@ -362,7 +372,7 @@ def observe_water(
     run = metered_run(running, duty, probe_install(config).heat_sees_dhw)
     bias.observe_temps(
         temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run),
-        house_heat_kw=read_house_heat_kw(reader, config, cooling),
+        house_heat_kw=read_house_heat_kw(reader, config, cooling), returned=temps[1],
     )
     counter = meter is not None and meter.counter
     bias.observe_cop(read_cop(reader, config), meter.cycle_elec_kwh(power_kw) if counter else None,
diff --git a/custom_components/heatpump_optimizer/heat_price.py b/custom_components/heatpump_optimizer/heat_price.py
index f7bab1a023..d41eb16b9e 100644
--- a/custom_components/heatpump_optimizer/heat_price.py
+++ b/custom_components/heatpump_optimizer/heat_price.py
@@ -44,6 +44,7 @@ def space_cops(
     planned tank temperature at the step's start (``buffer_temps[i]``), as
     ``_simulate_step_single`` and ``_simulate_step_two_zone`` do; where
     ``_substeps_and_loss`` splits a step, this is its first sub-step's COP.
+    ``marginal_cop`` reads the tank at its charging outlet, as both steps do.
     A throttled plan without a tank trajectory to read returns ``[]``.
     """
     n = len(outdoor_temps)
@@ -53,7 +54,7 @@ def space_cops(
             return []
         flows = [float(t) for t in buffer_temps[:n]]
     return [
-        float(model.compute_cop(float(outdoor_temps[i]), humidity=humidity[i], flow_temp=flows[i]))
+        float(model.marginal_cop(float(outdoor_temps[i]), "buffer", flows[i], humidity[i]))
         for i in range(n)
     ]
 
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index fac59cd394..cad44ba778 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -1241,10 +1241,7 @@ def _reference_cop(
     """The COP the reference's step prices its draw at, as the step does:
     behind a valve the tank is the flow temperature."""
     valved = mixing_valve.is_throttling(model.params.mixing_valve_mode)
-    return model.compute_cop(
-        outdoor_temp, humidity=humidity,
-        flow_temp=state.buffer_tank_temperature if valved else None,
-    )
+    return model.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if valved else None, humidity)
 
 
 def _thermostat_demand_two_zone(
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index 5034a35b86..9a42626773 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -611,6 +611,8 @@ class ExternalHeat(TypedDict, total=False):
     displacement: float
     free_heat_kw: float
     wood_energy_kwh: float
+    fire_share: float  # joined tanks only: the fire's share of the wood tank's energy
+    pump_origin_kwh: float
     block_ignored: bool
 
 
diff --git a/custom_components/heatpump_optimizer/process_plant.py b/custom_components/heatpump_optimizer/process_plant.py
index d43fc573f1..d7288a1af6 100644
--- a/custom_components/heatpump_optimizer/process_plant.py
+++ b/custom_components/heatpump_optimizer/process_plant.py
@@ -20,6 +20,7 @@ from typing import Any
 
 from . import hybrid_source, room_source
 from .const import (
+    TANK_COUPLING_SEPARATE,
     BUFFER_STORE_MIN_VOLUME,
     COMBI_TANK_CUSTOM,
     COMBI_TANK_PRESETS,
@@ -288,7 +289,11 @@ def describe_plant(
         "templates": {},
     }
     if p.topology_layout == TOPOLOGY_TWO_TANK_4WAY:
-        # No tank-coupling key exists yet (R11-OWNER-TWO-TANK-COUPLING-COP):
-        # a missing answer reads as separate tanks, and says it is typical.
-        plant["templates"]["coupling"] = {"tanks": "separate", "typical": True}
+        # The stored plumbing answers (R11-OWNER-TWO-TANK-COUPLING-COP): a
+        # missing answer reads as separate tanks, and says it is typical.
+        coupling: dict[str, Any] = {
+            "tanks": p.tank_coupling or TANK_COUPLING_SEPARATE, "typical": p.tank_coupling is None}
+        if p.pump_inlet is not None:
+            coupling["inlet"] = p.pump_inlet
+        plant["templates"]["coupling"] = coupling
     return plant
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index bf3744e85d..7c06ae2fc3 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -39,7 +39,7 @@ from . import mixing_valve
 from . import quiet_windows
 from . import settings_index
 from . import setup_slots
-from . import topology
+from . import topology, valve_store
 from .accuracy import REFIT_SETTLED_DAYS
 from .drift import utc_shift
 from .const import (
@@ -251,6 +251,7 @@ SERVICE_SCHEMA_ASSIGN_ENTITY = vol.Schema(
 # table, because keying them off a label map is what made a dragged Outside
 # box unsaveable (#546). Free-form edges are never accepted anywhere, which
 # is the whole design.
+_PLUMBING_FIELDS: dict[Any, Any] = {vol.Optional(k): vol.In(v) for k, v in valve_store.PLUMBING_ANSWERS.items()}
 SERVICE_SCHEMA_APPLY_TOPOLOGY = vol.Schema(
     {
         vol.Required("layout"): vol.In(
@@ -266,6 +267,7 @@ SERVICE_SCHEMA_APPLY_TOPOLOGY = vol.Schema(
         vol.Optional("entry_id"): cv.string,
         vol.Optional("dhw"): cv.boolean,
         vol.Optional("wood"): cv.boolean,
+        **_PLUMBING_FIELDS,
     }
 )
 
@@ -1154,6 +1156,17 @@ async def handle_apply_topology(hass: HomeAssistant, call: ServiceCall) -> dict[
 
     targets = _loaded_entries(hass, target_entry)
 
+    plumbing = {k: call.data[k] for k in valve_store.PLUMBING_ANSWERS if k in call.data}
+    if plumbing and key != valve_store.PLUMBING_LAYOUT:
+        # The joining pipes exist only between the two tanks of two_tank_4way.
+        raise ServiceValidationError(
+            f"How the tanks are joined applies only to the "
+            f"{topology.LAYOUTS[valve_store.PLUMBING_LAYOUT].label} layout",
+            translation_domain=DOMAIN,
+            translation_key="apply_topology_plumbing_layout",
+            translation_placeholders={"layout": topology.LAYOUTS[valve_store.PLUMBING_LAYOUT].label},
+        )
+
     for entry in targets:
         merged = {**entry.data, **entry.options}
         p = ThermalParameters.from_config(merged)
@@ -1176,7 +1189,7 @@ async def handle_apply_topology(hass: HomeAssistant, call: ServiceCall) -> dict[
             )
 
     for entry in targets:
-        options = {**dict(entry.options), CONF_TOPOLOGY_LAYOUT: key}
+        options = {**dict(entry.options), CONF_TOPOLOGY_LAYOUT: key, **plumbing}
         if positions is not None:
             options[CONF_TOPOLOGY_POSITIONS] = {
                 place: [float(x), float(y)]
diff --git a/custom_components/heatpump_optimizer/services.yaml b/custom_components/heatpump_optimizer/services.yaml
index ede5d165b7..bd71151277 100644
--- a/custom_components/heatpump_optimizer/services.yaml
+++ b/custom_components/heatpump_optimizer/services.yaml
@@ -487,6 +487,18 @@ apply_topology:
     wood:
       selector:
         boolean: null
+    tank_coupling:
+      selector:
+        select:
+          options:
+          - separate
+          - joined
+    pump_inlet:
+      selector:
+        select:
+          options:
+          - buffer_bottom
+          - joining_pipe
 apply_schedule:
   fields:
     day_start_hour:
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 9b78bfc53d..26531bdbf6 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -416,6 +416,8 @@ _BUCKET = "a bucket's value and its sample count are one entry: an unreadable ha
 _UNMEASURED = "an earlier release's COP watch, no sample of it measured: the loader reads only the _measured keys"
 _READING = "the measurement is one reading: an unreadable time, COP or tank temperature drops it whole"
 _FLOW_STATE = "the bias and its sample count are one estimator state: an unreadable half restarts the learner"
+_CHARGE_SAMPLE = Domain("real", 0.0, FLOW_SUPPLY_MAX_C,
+                        whole="a charging offset's window is one median: an unreadable sample empties it to the prior")
 #: ``debugger._repair`` keeps a stored cycle row whole or drops it: one bad
 #: cell leaves a row no single cycle wrote.
 _CYCLE_ROW = "a row with a cell outside its domain is dropped whole (debugger._repair)"
@@ -492,6 +494,11 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         # no estimate, so an unreadable half restarts the inert learner.
         "flow_bias/bias_k": Domain("real", -FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C, whole=_FLOW_STATE),
         "flow_bias/samples": _COUNT._replace(whole=_FLOW_STATE),
+        # The charging offsets' windows (supply over the store, K), written only once sampled.
+        "flow_bias/charge_space": _ABSENT, "flow_bias/charge_space/#": _CHARGE_SAMPLE,
+        "flow_bias/charge_dhw": _ABSENT, "flow_bias/charge_dhw/#": _CHARGE_SAMPLE,
+        "flow_bias/coupling": _ABSENT, "flow_bias/coupling/#": Domain(
+            "real", 0.0, 1.0, whole="the coupling share's window is one median: an unreadable sample empties it to the prior"),
         "updated_at": _AT,
     },
     "price_model": {
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 55b6357dfb..c75dab0ee4 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} is a {domain} entity; {key} accepts {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "How the tanks are joined applies only to the {layout} layout"
+    },
     "apply_topology_unsupported": {
       "message": "This system cannot use the {layout} layout: it needs {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Heat pump nominal COP",
           "heat_pump_max_power": "Heat pump max power (kW)",
           "heat_pump_min_power": "Heat pump min power (kW)",
+          "heat_pump_max_outlet_temp": "Heat pump maximum outlet temperature (°C)",
           "compressor_modulation": "Compressor runs below min power",
           "heat_pump_cop_partload_derate": "Heat pump COP loss at max power",
           "heat_pump_cop_map": "Heat pump performance map (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Units of heat produced per unit of electricity under normal conditions. Check the data sheet; 3 to 4 is typical for air-to-water, 4 to 5 for ground source.",
           "heat_pump_max_power": "Electrical input at full output. Caps how much cheap electricity can be stored per hour.",
           "heat_pump_min_power": "Lowest electrical input the pump can run at without cycling on and off.",
+          "heat_pump_max_outlet_temp": "The hottest water the pump delivers. A hot-water charge slows as the tank nears it and stops there; leave empty if unknown.",
           "compressor_modulation": "Whether the compressor can run below the min power above. On/off: every planned step is either off or between min and max power, with hot water and space heating sharing that one compressor. Modulating: a level below min power is planned as an average the pump reaches by running part of the step. Automatic decides from the mapped entities: a power switch plus a setpoint and no frequency entity counts as on/off, anything else as modulating.",
           "heat_pump_cop_partload_derate": "Share of efficiency lost running at max power rather than min power, as a fraction (0.1 = 10 %). Larger heat flows need larger temperature differences across the heat exchangers. 0 leaves power out of the COP; typical air-to-water units lose 0.05 to 0.15. A heat meter is not needed. Keep it below band / (band + max power), band being max minus min power, or heat would fall as power rises.",
           "heat_pump_cop_map": "Optional. Replaces the nominal COP curve with your heat pump's own figures. First line: outdoor temperatures in °C. Then one line per supply temperature: the supply °C, then the COP at each outdoor temperature. Separate with spaces, tabs or semicolons. Empty uses the nominal COP. Changing the map restarts the learned COP correction.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Wood tank",
           "description": "When set, switch the wood / external-heat tank on or off for this system: wood advice and external-heat detection run, and the tank is drawn in the system picture, only while it is on. Omit to leave the tank as it is."
+        },
+        "tank_coupling": {
+          "name": "Tank coupling",
+          "description": "How the two tanks of the two_tank_4way layout are joined: separate, or joined by a top and a bottom pipe. Omit to leave it as it is."
+        },
+        "pump_inlet": {
+          "name": "Heat pump inlet",
+          "description": "Where the heat pump draws its inlet water: the buffer tank's bottom, or the bottom joining pipe. Omit to leave it as it is."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 15089beb9e..d8b55a4ec5 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -48,7 +48,7 @@ from .valve_store import (
     MeteredStep, SecondSource, SourceStep, buffer_capacity, lift_delivery, metered_step, single_valve_rates,
     source_lifts, source_steps, source_track, two_tank_active, two_zone_flow_set, two_zone_lift,
     two_zone_uas, valve_flow_set,
-    valve_ua,
+    valve_ua, charging_outlet_c, dhw_heat_cap_kw, tanks_coupled, two_tank_coupling_kw, PLUMBING_ANSWERS,
 )
 from .mixing_valve import MODE_NONE as MIXING_VALVE_MODE_NONE
 from .const import (
@@ -116,7 +116,7 @@ from .const import (
     HEAT_LOSS_MAX_SOLAR_W_M2,
     topology_layout_valid,
 )
-from .flow_lift import FLOW_SUPPLY_MAX_C, curve_supply_temp
+from .flow_lift import FLOW_SUPPLY_MAX_C, charge_offset_priors, curve_supply_temp
 from .entry_config import EntryConfig
 from .const import finite_float
 from .wood_fuel import wood_furnace_on
@@ -451,6 +451,19 @@ class ThermalParameters:
     flow_curve_cop: bool = False
     flow_curve_bias: float = 0.0  # K, pushed per cycle by the coordinator
     flow_curve_indoor_target: float = 21.0  # °C, the curve's indoor target
+    #: The pump's outlet above the store it charges, K (``valve_store.charging_outlet_c``):
+    #: the space buffer's and the hot-water tank's, priors from ``flow_lift.charge_offset_priors``,
+    #: learned values pushed per cycle by the coordinator; 0 prices the store itself.
+    charge_offset_space_k: float = 0.0
+    charge_offset_dhw_k: float = 0.0
+    #: The pump's maximum outlet temperature, °C, a machine rating; None: no ceiling.
+    pump_max_outlet_c: float | None = None
+    #: Two-tank plumbing answers (``two_tank_4way``, R11-OWNER-TWO-TANK-COUPLING-COP), as
+    #: apply_topology stored them: ``CONF_TANK_COUPLING`` and ``CONF_PUMP_INLET``; None: unanswered.
+    tank_coupling: str | None = None
+    pump_inlet: str | None = None
+    #: The coupling's learned share of the pump's flow, 0-1; None: ``valve_store.coupling_phi``'s prior.
+    coupling_phi: float | None = None
     inter_zone_transfer: float = DEFAULT_INTER_ZONE_TRANSFER  # kW/°C
     radiator_power_fraction: float = DEFAULT_RADIATOR_POWER_FRACTION  # 0-1
     #: Share of the heated area on the upper floor; splits internal gains.
@@ -1120,6 +1133,12 @@ class ThermalParameters:
         )
 
         values["two_zone_enabled"] = two_zone_from_config(config)
+        for key, allowed in PLUMBING_ANSWERS.items():
+            values[key] = config.get(key) if config.get(key) in allowed else None
+        values["pump_max_outlet_c"] = finite_float(config.get(const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP))
+        values["charge_offset_space_k"], values["charge_offset_dhw_k"] = charge_offset_priors(
+            bool(config.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)),
+            bool(config.get(const.CONF_DHW_COMBI_TANK_ENABLED, False)), values["pump_max_outlet_c"])
         values["dhw_enabled"] = dhw_enabled_from_config(config)
 
         # Demand windows: fall back to the default schedule when the stored
@@ -2246,9 +2265,10 @@ def dhw_charge_kw(
     humidity: float | None = None,
 ) -> float:
     """The heat a DHW draw of ``dhw_power_kw`` puts into a store at ``temp``,
-    at the DHW COP: the charge term of the separate tank and the combi store."""
-    cop = model.compute_cop_dhw(outdoor_temp, temp, humidity=humidity)
-    return float(cop * heat_per_cop_kw(model.params, dhw_power_kw))
+    at the DHW COP at the pump's outlet, bounded by the taper (:func:`dhw_heat_kw`):
+    the charge term of the separate tank and the combi store."""
+    cop = model.marginal_cop(outdoor_temp, "dhw", temp, humidity)
+    return float(dhw_heat_kw(model.params, cop, temp, heat_per_cop_kw(model.params, dhw_power_kw)))
 
 
 def combi_dhw_net_series(
@@ -2502,14 +2522,21 @@ def _seeded_tracks(
 
 def _two_tank_rates(
     thermal_power: Any, q_rad: Any, q_floor: Any, q_buf_loss: Any, wood_draw: Any,
-    ext: Any, q_wood_loss: Any, C_buf: float, C_w: float,
+    ext: Any, q_wood_loss: Any, C_buf: float, C_w: float, q_x: Any = None,
 ) -> tuple[Any, Any]:
     """dT/dt of the buffer and the wood tank with the wood tank modelled, K/h.
 
     One expression for the scalar step and its batch twin: the wood draw
     joins the buffer's numerator before the division, never as a separate
-    add of quotients -- that re-association is a different float.
+    add of quotients -- that re-association is a different float. ``q_x``,
+    the joined tanks' coupling flux, moves from the buffer to the wood tank;
+    absent for separate tanks, so their floats are the ones before it.
     """
+    if q_x is not None:
+        return (
+            (thermal_power - q_rad - q_floor - q_buf_loss + wood_draw - q_x) / C_buf,
+            (ext + q_x - wood_draw - q_wood_loss) / C_w,
+        )
     return (
         (thermal_power - q_rad - q_floor - q_buf_loss + wood_draw) / C_buf,
         (ext - wood_draw - q_wood_loss) / C_w,
@@ -2581,6 +2608,19 @@ def heat_per_cop_kw(params: ThermalParameters, electrical_power: Any) -> Any:
     return electrical_power
 
 
+def pump_heat_now_kw(
+    model: ThermalModel, measured_kw: float | None, outdoor_c: float, power_kw: float | None,
+) -> float | None:
+    """The pump's heat now, kW: the meter's where one reads it, else the
+    model's at the measured draw; None with neither."""
+    if measured_kw is not None:
+        return measured_kw
+    if power_kw is None:
+        return None
+    return float(model.compute_cop(outdoor_c, humidity=model.params.ambient_humidity)
+                 * heat_per_cop_kw(model.params, power_kw))
+
+
 def power_for_heat_per_cop_kw(
     params: ThermalParameters, heat_per_cop: Any, hours: float = 1.0
 ) -> Any:
@@ -2646,6 +2686,41 @@ def added_power_for_heat_per_cop_kw(
         params, heat_per_cop_kw(params, power_kw) + heat_per_cop) - power_kw
 
 
+def dhw_cap_per_cop_kw(params: ThermalParameters, temp: Any) -> Any | None:
+    """The hot-water charge's taper at the pump's maximum outlet, as heat per
+    unit of COP (``valve_store.dhw_heat_cap_kw`` at the pump's full draw; the
+    COP cancels), or ``None`` where nothing tapers. Every hot-water power<->heat
+    conversion takes it through the three functions below and nowhere else."""
+    if params.pump_max_outlet_c is None:
+        return None
+    return dhw_heat_cap_kw(heat_per_cop_kw(params, params.max_electrical_power), temp,
+                           params.charge_offset_dhw_k, params.pump_max_outlet_c)
+
+
+def dhw_heat_kw(params: ThermalParameters, cop: Any, temp: Any, heat_per_cop: Any) -> Any:
+    """The forward hot-water charge law: the heat ``heat_per_cop`` puts into a
+    tank at ``temp`` at ``cop``, bounded by the taper; ``cop * heat_per_cop`` bit
+    for bit where nothing tapers."""
+    cap = dhw_cap_per_cop_kw(params, temp)
+    return cop * (heat_per_cop if cap is None else np.minimum(heat_per_cop, cap))
+
+
+def dhw_power_kw(params: ThermalParameters, temp: Any, heat_per_cop: Any) -> Any:
+    """The inverse: the draw for a heat per unit of COP at ``temp``; asking past
+    the taper buys only the taper, so no plan books a charge that ends short.
+    The top-up from zero power: ``heat_per_cop_kw`` of 0 is 0."""
+    return dhw_added_power_kw(params, temp, 0.0, heat_per_cop)
+
+
+def dhw_added_power_kw(params: ThermalParameters, temp: Any, power_kw: Any, heat_per_cop: Any) -> Any:
+    """The inverse for a top-up of a step already at ``power_kw``: the increment
+    buys only the room left under the taper."""
+    cap = dhw_cap_per_cop_kw(params, temp)
+    if cap is not None:
+        heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw(params, power_kw), 0.0))
+    return added_power_for_heat_per_cop_kw(params, power_kw, heat_per_cop)
+
+
 def delivered_heat_kw(params: ThermalParameters, cop: Any, electrical_power: Any) -> Any:
     """Heat the pump delivers at ``cop`` and ``electrical_power``, space or hot
     water: ``cop`` times :func:`heat_per_cop_kw`, the one association every
@@ -3130,6 +3205,9 @@ class ThermalModel:
     #: energy balance that cannot see the refused term reads the deleted heat
     #: as a conservation failure of the model itself.
     _step_wood_refused: float = 0.0
+    #: The wood tank's draw the last two-zone step used, kW (the coupling estimator's input).
+    _step_wood_draw_kw: float = 0.0
+    _step_wood_loss_kw: float = 0.0
     #: The priced second source's heat this step, kW, sub-step averaged like
     #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
     _step_source_kw: float = 0.0
@@ -3312,16 +3390,16 @@ class ThermalModel:
         a no-op whenever no valve throttles, so unthrottled paths return the
         plain curve bit for bit.
         """
+        p = self.params
         if store == "dhw":
+            tank = store_temp if store_temp is not None else p.dhw_setpoint
             return self.compute_cop_dhw(
-                outdoor_temp,
-                store_temp if store_temp is not None else self.params.dhw_setpoint,
+                outdoor_temp, charging_outlet_c(tank, p.charge_offset_dhw_k, p.pump_max_outlet_c),
                 humidity=humidity,
             )
-        if store == "buffer":
-            return self.compute_cop(
-                outdoor_temp, humidity=humidity, flow_temp=store_temp
-            )
+        if store == "buffer" and store_temp is not None:
+            return self.compute_cop(outdoor_temp, humidity=humidity, flow_temp=charging_outlet_c(
+                store_temp, p.charge_offset_space_k, p.pump_max_outlet_c))
         return self.compute_cop(outdoor_temp, humidity=humidity)
 
     def compute_cop_dhw(
@@ -3576,6 +3654,10 @@ class ThermalModel:
         """
         q_draw = self.dhw_draw_rate(hour_of_day) if draw_power is None else draw_power
         store = self.params.dhw_store if store is None else store
+        ceiling = self.params.pump_max_outlet_c
+        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet
+            dhw_power_thermal = min(dhw_power_thermal, max(ceiling - dhw_temp, 0.0)
+                                    * store.capacity_kwh_per_c / max(dt_hours, 1e-6))
         (new_temp, self._step_dhw_refused, self._step_dhw_floor_injected,
          self._step_dhw_draw_kw) = store_step(
             store, dhw_temp,
@@ -3601,8 +3683,7 @@ class ThermalModel:
         ``exo_kw`` the combi store's space-side flux, per step (``simulate_dhw_step``).
         """
         schedule = np.asarray(dhw_power_schedule, dtype=float)
-        n_steps = schedule.size
-        temps = np.empty(n_steps + 1)
+        temps = np.empty(schedule.size + 1)
         temps[0] = initial_temp
         return self.extend_dhw_temps(
             temps,
@@ -3630,17 +3711,15 @@ class ThermalModel:
         heat_per_cop = heat_per_cop_kw(self.params, np.asarray(dhw_power_schedule, dtype=float))
         outdoor = np.asarray(outdoor_temps, dtype=float)
         draws = np.asarray(draw_rates, dtype=float)
-        temp = float(temps[from_step])
-        compute_cop = self.compute_cop_dhw
-        simulate_step = self.simulate_dhw_step
-        store = self.params.dhw_store
+        temp, p = float(temps[from_step]), self.params  # tank_law: no ceiling or offset, the law's float 2 calls cheaper
+        store = p.dhw_store
+        tank_law = p.pump_max_outlet_c is None and charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0
         for i in range(from_step, heat_per_cop.size):
-            cop = compute_cop(
-                outdoor[i], temp, humidity=None if humidity is None else humidity[i]
-            )
-            temp = simulate_step(
+            h = None if humidity is None else humidity[i]
+            temp = self.simulate_dhw_step(
                 dhw_temp=temp,
-                dhw_power_thermal=cop * heat_per_cop[i],
+                dhw_power_thermal=(self.compute_cop_dhw(outdoor[i], temp, humidity=h) * heat_per_cop[i] if tank_law
+                                   else dhw_heat_kw(p, self.marginal_cop(outdoor[i], "dhw", temp, h), temp, heat_per_cop[i])),
                 hour_of_day=0.0,
                 dt_hours=dt_hours,
                 draw_power=draws[i],
@@ -3692,9 +3771,8 @@ class ThermalModel:
         # precomputed COP cannot stand in; unvalved it is the caller's.
         cop = _cop
         if throttled or cop is None:
-            cop = self.compute_cop(
-                outdoor_temp, humidity=humidity,
-                flow_temp=state.buffer_tank_temperature if throttled else None)
+            cop = (self.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature, humidity)
+                   if throttled else self.compute_cop(outdoor_temp, humidity=humidity))
         # Free thermal input (a wood furnace, item 28) joins the pump's output
         # at the hydronic mix. It is heat, not electricity, so it never touches
         # the COP and costs the plan nothing. The pump's own term is measured
@@ -3791,7 +3869,7 @@ class ThermalModel:
         # In the two-tank model this is the HP tank's own temperature — the
         # fix issue #40 exists for: a wood burn heats the *wood* tank, so it
         # can no longer penalize the modelled COP or eat cap headroom.
-        cop = self.compute_cop(outdoor_temp, humidity=humidity, flow_temp=state.buffer_tank_temperature if throttled else None)
+        cop = self.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if throttled else None, humidity)
         # Free thermal input (a wood furnace, item 28) joins the pump's output
         # at the hydronic mix — into the tank when a valve exists, straight to
         # the emitters when not, exactly like the pump's own heat. It is heat,
@@ -3848,8 +3926,9 @@ class ThermalModel:
         # Reset before the wood block rather than beside the buffer's below:
         # the booking at the block's end must not be wiped by it, and a step
         # without a wood reading must still clear a stale figure.
-        self._step_wood_refused = 0.0
+        self._step_wood_refused = self._step_wood_draw_kw = self._step_wood_loss_kw = 0.0
         if two_tank and wood_temp is not None:
+            self._step_wood_draw_kw, self._step_wood_loss_kw = wood_draw, q_wood_loss  # read by the coupling estimator
             # The HP tank supplies what the emitters received minus the wood
             # side's contribution — written as the single-tank expression
             # plus `wood_draw` so that at w == 0 the bits are identical, and
@@ -3865,9 +3944,10 @@ class ThermalModel:
             # One capacity per store, read once per step (D2-01): the raw
             # `C_buf`/`C_w` -- never a floor -- is what the rate, the
             # availability bounds above and `_substeps_and_loss` all use.
+            q_x = two_tank_coupling_kw(p, pump_heat_kw, T_buf, wood_temp, (C_buf, C_w), dt_hours)
             dT_buf, dT_wood = _two_tank_rates(
                 thermal_power, q_rad_from_buf, q_floor_from_buf, q_buf_loss,
-                wood_draw, ext, q_wood_loss, C_buf, C_w,
+                wood_draw, ext, q_wood_loss, C_buf, C_w, q_x,
             )
             dT_wood_cap = max(0.0, WOOD_TANK_MAX_TEMP - wood_temp) / max(
                 dt_hours, 1e-6
@@ -4301,6 +4381,8 @@ class ThermalModel:
         either scalar step passes the tank as its flow temperature.
         """
         p = self.params
+        if flow_carnot_eligible:
+            T_buf = charging_outlet_c(T_buf, p.charge_offset_space_k, p.pump_max_outlet_c)
         if p.cop_map is not None:
             tank = flow_carnot_eligible and p.cop_flow_carnot
             curve = self.curve_flow_temp(out_i) if p.flow_curve_cop and not p.cop_flow_carnot else None
@@ -4399,7 +4481,7 @@ class ThermalModel:
         throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
         # Uniform across the batch by construction: every row shares the
         # initial state, so the wood probe's presence cannot vary per row.
-        two_tank = throttled and two_tank_active(p, initial_state)
+        two_tank, coupled = throttled and two_tank_active(p, initial_state), tanks_coupled(p)  # coupled: asked once per batch
         gains_clock = step_hours if p.internal_gains_profile is not None else None
         lifts = lift is not None and source_lifts(p, throttled, two_tank)
         # Configuration constants hoisted out of the step (uniform per batch).
@@ -4493,9 +4575,10 @@ class ThermalModel:
 
                     if two_tank and T_wood is not None:
                         # The scalar step's own expression (_two_tank_rates).
+                        q_x = two_tank_coupling_kw(p, cop * heat_per_cop_i, T_buf, T_wood, (C_buf, C_w), dt) if coupled else None
                         dT_buf, dT_wood = _two_tank_rates(
                             thermal_power, q_rad, q_floor, q_buf_loss,
-                            wood_draw, ext, q_wood_loss, C_buf, C_w,
+                            wood_draw, ext, q_wood_loss, C_buf, C_w, q_x,
                         )
                         dT_wood_cap = np.maximum(0.0, WOOD_TANK_MAX_TEMP - T_wood) / max(dt, 1e-6)
                         T_wood = T_wood + np.minimum(dT_wood, dT_wood_cap) * dt
diff --git a/custom_components/heatpump_optimizer/translations/da.json b/custom_components/heatpump_optimizer/translations/da.json
index 9c9ed63265..ef0a6bcf16 100644
--- a/custom_components/heatpump_optimizer/translations/da.json
+++ b/custom_components/heatpump_optimizer/translations/da.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} er en {domain}-entitet; {key} accepterer {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "Tankenes forbindelse gælder kun for layoutet {layout}"
+    },
     "apply_topology_unsupported": {
       "message": "Dette system kan ikke bruge layoutet {layout}: det kræver {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Varmepumpens nominelle COP",
           "heat_pump_max_power": "Varmepumpens maks. effekt (kW)",
           "heat_pump_min_power": "Varmepumpens min. effekt (kW)",
+          "heat_pump_max_outlet_temp": "Varmepumpens maksimale fremløbstemperatur (°C)",
           "compressor_modulation": "Kompressoren kører under min. effekt",
           "heat_pump_cop_partload_derate": "Varmepumpens tab af COP ved maks. effekt",
           "heat_pump_cop_map": "Varmepumpens ydelseskort (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Mængde varme produceret pr. enhed el under normale forhold. Se databladet; 3 til 4 er typisk for luft/vand, 4 til 5 for jordvarme.",
           "heat_pump_max_power": "Elektrisk optagen effekt ved fuld ydelse. Begrænser, hvor meget billig el der kan lagres pr. time.",
           "heat_pump_min_power": "Laveste elektriske optagne effekt, pumpen kan køre med uden at starte og stoppe hele tiden.",
+          "heat_pump_max_outlet_temp": "Det varmeste vand pumpen leverer. En varmtvandsopvarmning går langsommere, når tanken nærmer sig den, og stopper der; lad stå tomt, hvis ukendt.",
           "compressor_modulation": "Om kompressoren kan køre under min. effekt ovenfor. Til/fra: hvert planlagt trin er enten slukket eller mellem min. og maks. effekt, hvor varmt vand og rumopvarmning deler den ene kompressor. Modulerende: et niveau under min. effekt planlægges som et gennemsnit, pumpen når ved at køre en del af trinnet. Automatisk afgør ud fra de tilknyttede entiteter: en effektkontakt plus et setpunkt og ingen frekvensentitet tæller som til/fra, alt andet som modulerende.",
           "heat_pump_cop_partload_derate": "Den andel af effektiviteten, der tabes ved at køre på maks. effekt frem for min. effekt, som en brøkdel (0,1 = 10 %). Større varmestrømme kræver større temperaturforskelle over varmevekslerne. 0 lader effekten ude af COP; typiske luft/vand-enheder taber 0,05 til 0,15. En varmemåler er ikke nødvendig. Hold den under bånd / (bånd + maks. effekt), hvor bånd er maks. minus min. effekt, ellers ville varmen falde, når effekten stiger.",
           "heat_pump_cop_map": "Valgfrit. Erstatter den nominelle COP-kurve med din varmepumpes egne tal. Første linje: udetemperaturer i °C. Derefter én linje pr. fremløbstemperatur: fremløbs-°C, derefter COP ved hver udetemperatur. Adskil med mellemrum, tabulatorer eller semikolon. Tomt bruger den nominelle COP. Hvis kortet ændres, genstartes den indlærte COP-korrektion.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Brændetank",
           "description": "Når den er sat, slås brænde-/eksternvarmetanken til eller fra for dette system: brænderåd og registrering af ekstern varme kører, og tanken tegnes i systembilledet, kun mens den er slået til. Udelad for at lade tanken være, som den er."
+        },
+        "tank_coupling": {
+          "name": "Tankforbindelse",
+          "description": "Hvordan de to tanke er forbundet: adskilte, eller forbundet med et top- og et bundrør."
+        },
+        "pump_inlet": {
+          "name": "Varmepumpens indløb",
+          "description": "Hvor varmepumpen trækker sit returvand fra: buffertankens bund eller det nederste forbindelsesrør."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 827b0bc4a2..0d1aca60ec 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} ist eine Entität der Domain {domain}; {key} akzeptiert {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "Die Verbindung der Speicher gilt nur für das Layout {layout}"
+    },
     "apply_topology_unsupported": {
       "message": "Dieses System kann das Layout {layout} nicht verwenden: Es benötigt {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Nenn-COP der Wärmepumpe",
           "heat_pump_max_power": "Maximale Leistung der Wärmepumpe (kW)",
           "heat_pump_min_power": "Mindestleistung der Wärmepumpe (kW)",
+          "heat_pump_max_outlet_temp": "Maximale Vorlauftemperatur der Wärmepumpe (°C)",
           "compressor_modulation": "Verdichter läuft unterhalb der Mindestleistung",
           "heat_pump_cop_partload_derate": "COP-Verlust der Wärmepumpe bei maximaler Leistung",
           "heat_pump_cop_map": "Leistungskennfeld der Wärmepumpe (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Erzeugte Wärme pro eingesetzter Einheit Strom unter Normalbedingungen. Prüfe das Datenblatt; 3 bis 4 ist typisch für Luft-Wasser, 4 bis 5 für Erdwärme.",
           "heat_pump_max_power": "Elektrische Leistungsaufnahme bei voller Leistung. Begrenzt, wie viel günstiger Strom pro Stunde gespeichert werden kann.",
           "heat_pump_min_power": "Niedrigste elektrische Leistungsaufnahme, bei der die Wärmepumpe laufen kann, ohne zu takten.",
+          "heat_pump_max_outlet_temp": "Das heißeste Wasser, das die Pumpe liefert. Eine Warmwasserladung wird langsamer, je näher der Speicher ihr kommt, und endet dort; leer lassen, wenn unbekannt.",
           "compressor_modulation": "Ob der Verdichter unterhalb der oben angegebenen Mindestleistung laufen kann. Ein/Aus: Jeder geplante Schritt ist entweder aus oder liegt zwischen Mindest- und Maximalleistung, wobei sich Warmwasser und Raumheizung diesen einen Verdichter teilen. Modulierend: Eine Stufe unterhalb der Mindestleistung wird als Mittelwert geplant, den die Wärmepumpe erreicht, indem sie nur während eines Teils des Schritts läuft. Automatisch entscheidet anhand der zugeordneten Entitäten: Ein Ein/Aus-Schalter plus ein Sollwert ohne Frequenz-Entität gilt als Ein/Aus, alles andere als modulierend.",
           "heat_pump_cop_partload_derate": "Anteil der Effizienz, der beim Betrieb mit maximaler statt minimaler Leistung verloren geht, als Bruchteil (0,1 = 10 %). Größere Wärmeströme erfordern größere Temperaturdifferenzen an den Wärmetauschern. 0 lässt die Leistung aus dem COP heraus; typische Luft-Wasser-Geräte verlieren 0,05 bis 0,15. Ein Wärmemengenzähler ist nicht nötig. Halte den Wert unter Spanne / (Spanne + maximale Leistung), wobei die Spanne maximale minus minimale Leistung ist, sonst würde die Wärme bei steigender Leistung sinken.",
           "heat_pump_cop_map": "Optional. Ersetzt die Kurve der Nenn-COP durch die eigenen Werte Ihrer Wärmepumpe. Erste Zeile: Außentemperaturen in °C. Danach eine Zeile je Vorlauftemperatur: die Vorlauftemperatur in °C, dann der COP bei jeder Außentemperatur. Trennen Sie mit Leerzeichen, Tabulatoren oder Semikolons. Leer verwendet die Nenn-COP. Eine Änderung des Kennfelds startet die gelernte COP-Korrektur neu.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Holzspeicher",
           "description": "Wenn gesetzt, wird der Holz-/Fremdwärmespeicher für diese Anlage ein- oder ausgeschaltet: Holzempfehlungen und Fremdwärmeerkennung laufen, und der Speicher wird im Anlagenbild gezeigt, nur im eingeschalteten Zustand. Weglassen, um den Speicher unverändert zu lassen."
+        },
+        "tank_coupling": {
+          "name": "Speicherverbindung",
+          "description": "Wie die beiden Speicher verbunden sind: getrennt oder über ein oberes und ein unteres Rohr verbunden."
+        },
+        "pump_inlet": {
+          "name": "Wärmepumpen-Rücklauf",
+          "description": "Woher die Wärmepumpe ihr Rücklaufwasser bezieht: vom Boden des Pufferspeichers oder aus dem unteren Verbindungsrohr."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 55b6357dfb..c75dab0ee4 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} is a {domain} entity; {key} accepts {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "How the tanks are joined applies only to the {layout} layout"
+    },
     "apply_topology_unsupported": {
       "message": "This system cannot use the {layout} layout: it needs {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Heat pump nominal COP",
           "heat_pump_max_power": "Heat pump max power (kW)",
           "heat_pump_min_power": "Heat pump min power (kW)",
+          "heat_pump_max_outlet_temp": "Heat pump maximum outlet temperature (°C)",
           "compressor_modulation": "Compressor runs below min power",
           "heat_pump_cop_partload_derate": "Heat pump COP loss at max power",
           "heat_pump_cop_map": "Heat pump performance map (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Units of heat produced per unit of electricity under normal conditions. Check the data sheet; 3 to 4 is typical for air-to-water, 4 to 5 for ground source.",
           "heat_pump_max_power": "Electrical input at full output. Caps how much cheap electricity can be stored per hour.",
           "heat_pump_min_power": "Lowest electrical input the pump can run at without cycling on and off.",
+          "heat_pump_max_outlet_temp": "The hottest water the pump delivers. A hot-water charge slows as the tank nears it and stops there; leave empty if unknown.",
           "compressor_modulation": "Whether the compressor can run below the min power above. On/off: every planned step is either off or between min and max power, with hot water and space heating sharing that one compressor. Modulating: a level below min power is planned as an average the pump reaches by running part of the step. Automatic decides from the mapped entities: a power switch plus a setpoint and no frequency entity counts as on/off, anything else as modulating.",
           "heat_pump_cop_partload_derate": "Share of efficiency lost running at max power rather than min power, as a fraction (0.1 = 10 %). Larger heat flows need larger temperature differences across the heat exchangers. 0 leaves power out of the COP; typical air-to-water units lose 0.05 to 0.15. A heat meter is not needed. Keep it below band / (band + max power), band being max minus min power, or heat would fall as power rises.",
           "heat_pump_cop_map": "Optional. Replaces the nominal COP curve with your heat pump's own figures. First line: outdoor temperatures in °C. Then one line per supply temperature: the supply °C, then the COP at each outdoor temperature. Separate with spaces, tabs or semicolons. Empty uses the nominal COP. Changing the map restarts the learned COP correction.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Wood tank",
           "description": "When set, switch the wood / external-heat tank on or off for this system: wood advice and external-heat detection run, and the tank is drawn in the system picture, only while it is on. Omit to leave the tank as it is."
+        },
+        "tank_coupling": {
+          "name": "Tank coupling",
+          "description": "How the two tanks of the two_tank_4way layout are joined: separate, or joined by a top and a bottom pipe. Omit to leave it as it is."
+        },
+        "pump_inlet": {
+          "name": "Heat pump inlet",
+          "description": "Where the heat pump draws its inlet water: the buffer tank's bottom, or the bottom joining pipe. Omit to leave it as it is."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/fi.json b/custom_components/heatpump_optimizer/translations/fi.json
index a837b572b9..1d5412ee98 100644
--- a/custom_components/heatpump_optimizer/translations/fi.json
+++ b/custom_components/heatpump_optimizer/translations/fi.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} on {domain}-entiteetti; {key} hyväksyy: {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "Säiliöiden kytkentä koskee vain asettelua {layout}"
+    },
     "apply_topology_unsupported": {
       "message": "Tämä järjestelmä ei voi käyttää asettelua {layout}: se vaatii {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Lämpöpumpun nimellis-COP",
           "heat_pump_max_power": "Lämpöpumpun enimmäisteho (kW)",
           "heat_pump_min_power": "Lämpöpumpun vähimmäisteho (kW)",
+          "heat_pump_max_outlet_temp": "Lämpöpumpun suurin menoveden lämpötila (°C)",
           "compressor_modulation": "Kompressori käy vähimmäistehon alla",
           "heat_pump_cop_partload_derate": "Lämpöpumpun COP-menetys enimmäisteholla",
           "heat_pump_cop_map": "Lämpöpumpun suorituskykykartta (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Tuotettu lämpö yhtä sähköyksikköä kohti normaaliolosuhteissa. Tarkista datalehdestä; ilma-vesilämpöpumpulle tyypillinen arvo on 3–4, maalämpöpumpulle 4–5.",
           "heat_pump_max_power": "Sähkön ottoteho täydellä teholla. Rajoittaa, kuinka paljon halpaa sähköä voidaan varastoida tunnissa.",
           "heat_pump_min_power": "Pienin sähköteho, jolla pumppu voi toimia ilman jatkuvaa päälle- ja poiskytkeytymistä.",
+          "heat_pump_max_outlet_temp": "Kuuminta vettä, jota pumppu tuottaa. Käyttövesilataus hidastuu säiliön lähestyessä sitä ja pysähtyy siihen; jätä tyhjäksi, jos ei tiedossa.",
           "compressor_modulation": "Voiko kompressori käydä yllä olevan vähimmäistehon alla. Päälle/pois: jokainen suunniteltu askel on joko pois tai vähimmäis- ja enimmäistehon välillä, ja lämmin vesi ja tilalämmitys jakavat saman kompressorin. Modulointi: vähimmäistehon alapuolinen taso suunnitellaan keskiarvona, jonka pumppu saavuttaa käymällä osan askeleesta. Automaattinen päättää yhdistetyistä entiteeteistä: virtakytkin sekä asetusarvo ilman taajuusentiteettiä lasketaan päälle/pois-tyypiksi, kaikki muu moduloivaksi.",
           "heat_pump_cop_partload_derate": "Osuus hyötysuhteesta, joka menetetään käytettäessä enimmäistehoa vähimmäistehon sijaan, osuutena (0,1 = 10 %). Suuremmat lämpövirrat vaativat suurempia lämpötilaeroja lämmönsiirtimissä. 0 jättää tehon COP:n ulkopuolelle; tyypilliset ilma-vesiyksiköt menettävät 0,05–0,15. Lämpömittaria ei tarvita. Pidä se alle arvon alue / (alue + enimmäisteho), jossa alue on enimmäis- miinus vähimmäisteho, tai lämpö putoaisi tehon noustessa.",
           "heat_pump_cop_map": "Valinnainen. Korvaa nimellis-COP-käyrän lämpöpumppusi omilla luvuilla. Ensimmäinen rivi: ulkolämpötilat °C:na. Sitten yksi rivi kutakin menoveden lämpötilaa kohti: menoveden °C, sitten COP kullakin ulkolämpötilalla. Erota välilyönneillä, sarkaimilla tai puolipisteillä. Tyhjänä käytetään nimellis-COP:ia. Kartan muuttaminen nollaa opitun COP-korjauksen.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Puuvaraaja",
           "description": "Kun asetettu, kytke puu-/ulkoisen lämmön varaaja päälle tai pois tälle järjestelmälle: puuneuvonta ja ulkoisen lämmön tunnistus toimivat, ja varaaja piirretään järjestelmäkuvaan, vain sen ollessa päällä. Jätä pois, jos haluat jättää varaajan ennalleen."
+        },
+        "tank_coupling": {
+          "name": "Säiliöiden kytkentä",
+          "description": "Miten kaksi säiliötä on kytketty: erilliset, tai yhdistetty ylä- ja alaputkella."
+        },
+        "pump_inlet": {
+          "name": "Lämpöpumpun paluuliitäntä",
+          "description": "Mistä lämpöpumppu ottaa paluuvetensä: puskurisäiliön pohjalta tai alemmasta yhdysputkesta."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/nb.json b/custom_components/heatpump_optimizer/translations/nb.json
index 4557ede3e3..2971e95573 100644
--- a/custom_components/heatpump_optimizer/translations/nb.json
+++ b/custom_components/heatpump_optimizer/translations/nb.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} er en {domain}-entitet; {key} godtar {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "Tankenes kobling gjelder bare for oppsettet {layout}"
+    },
     "apply_topology_unsupported": {
       "message": "Dette systemet kan ikke bruke oppsettet {layout}: det trenger {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Varmepumpens nominelle COP",
           "heat_pump_max_power": "Varmepumpens maks effekt (kW)",
           "heat_pump_min_power": "Varmepumpens min effekt (kW)",
+          "heat_pump_max_outlet_temp": "Varmepumpens maksimale turtemperatur (°C)",
           "compressor_modulation": "Kompressoren går under minste effekt",
           "heat_pump_cop_partload_derate": "Tap i varmepumpens COP ved maks effekt",
           "heat_pump_cop_map": "Ytelseskart for varmepumpen (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Enheter varme produsert per enhet strøm under normale forhold. Sjekk databladet; 3 til 4 er typisk for luft-til-vann, 4 til 5 for bergvarme.",
           "heat_pump_max_power": "Elektrisk tilførsel ved full ytelse. Begrenser hvor mye billig strøm som kan lagres per time.",
           "heat_pump_min_power": "Laveste elektriske tilførsel varmepumpen kan gå på uten å slå seg av og på hele tiden.",
+          "heat_pump_max_outlet_temp": "Det varmeste vannet pumpen leverer. En varmtvannslading går saktere når tanken nærmer seg den, og stopper der; la stå tomt hvis ukjent.",
           "compressor_modulation": "Om kompressoren kan gå under minste effekt ovenfor. På/av: hvert planlagte trinn er enten av eller mellom minste og største effekt, der varmtvann og romoppvarming deler den ene kompressoren. Modulerende: et nivå under minste effekt planlegges som et gjennomsnitt pumpen når ved å gå en del av trinnet. Automatisk avgjør ut fra de tilordnede entitetene: en strømbryter pluss et settpunkt og ingen frekvensentitet regnes som på/av, alt annet som modulerende.",
           "heat_pump_cop_partload_derate": "Andelen effektivitet som går tapt ved å kjøre på maks effekt i stedet for minste effekt, som en brøk (0,1 = 10 %). Større varmestrømmer krever større temperaturforskjeller over varmevekslerne. 0 holder effekt utenfor COP-en; typiske luft-til-vann-enheter taper 0,05 til 0,15. En varmemåler trengs ikke. Hold den under bånd / (bånd + maks effekt), der bånd er maks minus minste effekt, ellers ville varmen falle når effekten stiger.",
           "heat_pump_cop_map": "Valgfritt. Erstatter den nominelle COP-kurven med varmepumpens egne tall. Første linje: utetemperaturer i °C. Deretter én linje per turtemperatur: turtemperaturen i °C, så COP ved hver utetemperatur. Skill med mellomrom, tabulatorer eller semikolon. Tomt bruker nominell COP. Endring av kartet starter den lærte COP-korreksjonen på nytt.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Vedtank",
           "description": "Når den er satt, slå ved-/ekstern varme-tanken på eller av for dette systemet: vedråd og oppdagelse av ekstern varme kjører, og tanken tegnes i systembildet, bare mens det er på. Utelat for å la tanken stå som den er."
+        },
+        "tank_coupling": {
+          "name": "Tankforbindelse",
+          "description": "Hvordan de to tankene er koblet: separate, eller koblet med et topp- og et bunnrør."
+        },
+        "pump_inlet": {
+          "name": "Varmepumpens innløp",
+          "description": "Hvor varmepumpen henter returvannet sitt: bunnen av buffertanken eller det nederste forbindelsesrøret."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 6345d893a3..e152c2760a 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -492,6 +492,9 @@
     "assign_entity_wrong_domain": {
       "message": "{entity_id} är en {domain}-enhet; {key} accepterar {domains}"
     },
+    "apply_topology_plumbing_layout": {
+      "message": "Tankarnas koppling gäller bara layouten {layout}"
+    },
     "apply_topology_unsupported": {
       "message": "Det här systemet kan inte använda layouten \"{layout}\": den kräver {requirement}"
     },
@@ -1417,6 +1420,7 @@
           "heat_pump_cop_nominal": "Värmepumpens nominella COP",
           "heat_pump_max_power": "Värmepump max effekt (kW)",
           "heat_pump_min_power": "Värmepump min effekt (kW)",
+          "heat_pump_max_outlet_temp": "Värmepumpens maximala framledningstemperatur (°C)",
           "compressor_modulation": "Kompressorn går under min effekt",
           "heat_pump_cop_partload_derate": "Värmepumpens COP-förlust vid maxeffekt",
           "heat_pump_cop_map": "Värmepumpens prestandakarta (COP)",
@@ -1432,6 +1436,7 @@
           "heat_pump_cop_nominal": "Enheter värme per enhet el under normala förhållanden. Se databladet; 3 till 4 är vanligt för luft/vatten, 4 till 5 för bergvärme.",
           "heat_pump_max_power": "Eleffekt vid full drift. Sätter taket för hur mycket billig el som kan lagras per timme.",
           "heat_pump_min_power": "Lägsta eleffekt pumpen klarar utan att börja starta och stanna.",
+          "heat_pump_max_outlet_temp": "Det varmaste vatten pumpen levererar. En varmvattenladdning går långsammare när tanken närmar sig den och stannar där; lämna tomt om okänt.",
           "compressor_modulation": "Om kompressorn kan gå under min effekt ovan. Av/på: varje planerat steg är antingen avstängt eller mellan min- och maxeffekt, och varmvatten och rumsvärme delar den enda kompressorn. Modulerande: en nivå under min effekt planeras som ett medelvärde som pumpen når genom att gå en del av steget. Automatiskt avgör utifrån de kopplade entiteterna: en strömbrytare plus ett börvärde och ingen frekvensentitet räknas som av/på, allt annat som modulerande.",
           "heat_pump_cop_partload_derate": "Andel av verkningsgraden som går förlorad vid maxeffekt jämfört med mineffekt, som bråkdel (0,1 = 10 %). Större värmeflöden kräver större temperaturskillnad över värmeväxlarna. 0 låter effekten vara utan inverkan på COP; vanliga luft/vatten-pumpar förlorar 0,05 till 0,15. Ingen värmemätare behövs. Håll den under band / (band + maxeffekt), där bandet är max- minus mineffekt, annars sjunker värmen när effekten stiger.",
           "heat_pump_cop_map": "Valfritt. Ersätter kurvan för nominell COP med din värmepumps egna värden. Första raden: utetemperaturer i °C. Sedan en rad per framledningstemperatur: framledningstemperaturen i °C, sedan COP vid varje utetemperatur. Separera med mellanslag, tabbar eller semikolon. Tomt använder nominell COP. En ändrad karta startar om den inlärda COP-korrigeringen.",
@@ -3430,6 +3435,14 @@
         "wood": {
           "name": "Vedtank",
           "description": "När fältet anges, slå på eller av ved-/externvärmetanken för systemet: vedråd och detektering av extern värme körs, och tanken ritas i systembilden, bara när den är på. Utelämna för att lämna tanken som den är."
+        },
+        "tank_coupling": {
+          "name": "Tankkoppling",
+          "description": "Hur de två tankarna är kopplade: separata, eller förbundna med ett topp- och ett bottenrör."
+        },
+        "pump_inlet": {
+          "name": "Värmepumpens inlopp",
+          "description": "Var värmepumpen hämtar sitt returvatten: buffertankens botten eller det nedre förbindelseröret."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index 38c9a74a55..d87c28741f 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -16,6 +16,10 @@ from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast
 import numpy as np
 
 from . import mixing_valve
+from .const import (
+    CONF_PUMP_INLET, CONF_TANK_COUPLING, PUMP_INLET_JOINING_PIPE, PUMP_INLETS, TANK_COUPLING_JOINED, TANK_COUPLINGS,
+    TOPOLOGY_TWO_TANK_4WAY, WOOD_TANK_MAX_TEMP,
+)
 
 if TYPE_CHECKING:
     from .thermal_model import ThermalModel, ThermalParameters, ThermalState
@@ -28,6 +32,112 @@ def buffer_capacity(p: ThermalParameters) -> float:
 
 
 
+#: A charging offset below this, kelvin, prices the store itself: a learner
+#: with no evidence, or an install with no supply probe, reads 0 and every
+#: price is the one before the outlet law existed (R11-OWNER-TWO-TANK-COUPLING-COP).
+CHARGE_OFFSET_MIN_K = 0.5
+
+
+def charging_outlet_c(store_c: Any, offset_k: float, ceiling_c: float | None = None) -> Any:
+    """The pump's outlet while it charges a store at ``store_c``, degC:
+    the store plus the charging offset, never above the pump's maximum
+    outlet where one is configured. Elementwise, so the batch twin's rows
+    take the scalar step's own float."""
+    if not offset_k >= CHARGE_OFFSET_MIN_K:
+        return store_c
+    outlet = store_c + offset_k
+    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)
+
+
+#: The pump's charging spread, kelvin, where no offset is learned: the
+#: coupling flux's divisor while the tanks are joined, never 0 (the space
+#: offset's documented prior, ``flow_lift.charge_offset_priors``).
+COUPLING_SPREAD_PRIOR_K = 5.0
+
+
+def coupling_flux_kw(
+    pump_heat_kw: Any, buf_c: Any, wood_c: Any, offset_k: float, phi: float,
+    capacities_kwh_k: tuple[float, float], dt_hours: float, ceiling_c: float | None = None,
+) -> Any:
+    """Heat the pump's flow carries from the buffer side into the wood tank
+    through the joining pipes, kW (R11-OWNER-TWO-TANK-COUPLING-COP).
+
+    ``phi`` of the pump's flow, ``pump_heat_kw / spread``, crosses at the
+    outlet's lead over the wood tank. It is never negative and never above
+    the wood tank's ceiling. In one step it never passes the two tanks'
+    equilibrium (``C_eq = C_buf C_w / (C_buf + C_w)``). Elementwise for the batch twin."""
+    c_buf, c_w = capacities_kwh_k
+    spread = offset_k if offset_k >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K
+    lead = charging_outlet_c(buf_c, offset_k, ceiling_c) - wood_c
+    flux = phi * (pump_heat_kw / spread) * lead
+    bound = c_buf * c_w / (c_buf + c_w) * lead / dt_hours
+    room = (WOOD_TANK_MAX_TEMP - wood_c) * c_w / dt_hours
+    if np.ndim(flux) == 0 and np.ndim(wood_c) == 0:
+        return max(min(flux, bound, room), 0.0)
+    return np.maximum(np.minimum(np.minimum(flux, bound), room), 0.0)
+
+
+def coupling_phi(p: ThermalParameters, c_buf: float, c_w: float) -> float:
+    """The coupling's share: the learned one, else the wood tank's share of
+    the two tanks' capacity."""
+    return p.coupling_phi if p.coupling_phi is not None else c_w / (c_buf + c_w)
+
+
+#: The setup tab's two-tank plumbing answers: each option key apply_topology
+#: stores, with the values it accepts, for this one layout only.
+PLUMBING_LAYOUT = TOPOLOGY_TWO_TANK_4WAY
+PLUMBING_ANSWERS: dict[str, tuple[str, ...]] = {CONF_TANK_COUPLING: TANK_COUPLINGS, CONF_PUMP_INLET: PUMP_INLETS}
+
+
+def tanks_coupled(p: ThermalParameters) -> bool:
+    """The tanks joined top and bottom with the pump's inlet on the bottom
+    pipe, so its flow charges the wood tank too; any other answer, or none,
+    is separate tanks."""
+    return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_inlet == PUMP_INLET_JOINING_PIPE
+
+
+def two_tank_coupling_kw(
+    p: ThermalParameters, pump_heat_kw: Any, buf_c: Any, wood_c: Any,
+    capacities_kwh_k: tuple[float, float], dt_hours: float,
+) -> Any | None:
+    """This step's coupling flux for the configured plumbing, kW; None for
+    separate tanks, so their rates keep the floats from before the term."""
+    if not tanks_coupled(p):
+        return None
+    return coupling_flux_kw(
+        pump_heat_kw, buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *capacities_kwh_k),
+        capacities_kwh_k, dt_hours, p.pump_max_outlet_c)
+
+
+def wood_coupling_kw(
+    p: ThermalParameters | None, pump_heat_kw: float | None, buf_c: float | None, wood_c: float | None,
+    dt_hours: float,
+) -> float | None:
+    """The measured plant's coupling flux, kW, for the wood ledger: None
+    unless the two-tank model runs with joined tanks and every reading is known."""
+    if p is None or not (p.two_tank_modelled and tanks_coupled(p)):
+        return None
+    if pump_heat_kw is None or buf_c is None or wood_c is None:
+        return None
+    caps = (buffer_capacity(p), p.wood_tank_thermal_mass)
+    return float(coupling_flux_kw(
+        max(0.0, pump_heat_kw), buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *caps), caps, dt_hours,
+        p.pump_max_outlet_c))
+
+
+def dhw_heat_cap_kw(full_kw: Any, temp_c: Any, offset_k: float, ceiling_c: float | None) -> Any | None:
+    """The most heat a hot-water charge puts into a tank at ``temp_c``, kW.
+
+    A heat exchanger of conductance ``full_kw / offset_k`` (the pump's full
+    heat across its charging offset) between the tank and an outlet held at
+    the ceiling: the charge slows above ``ceiling - offset`` and stops at the
+    ceiling. ``full_kw`` may be the heat per unit of COP, which the taper
+    scales alike. ``None`` with no ceiling or no offset: nothing tapers."""
+    if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K:
+        return None
+    return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k, 0.0)
+
+
 def valve_ua(p: ThermalParameters) -> float:
     """Every emitter's conductance behind a valve, kW/K, backed out of the
     nameplate output at the design flow-to-zone difference."""
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index ce496f2856..b200e17c57 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -965,9 +965,9 @@
  {
   "id": "C108",
   "source": "README.md + docs/*.md",
-  "claim": "every relative link resolves (113 links)",
+  "claim": "every relative link resolves (114 links)",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "113 links, broken=[], of which removed-by-the-export=[]",
+  "result": "114 links, broken=[], of which removed-by-the-export=[]",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 75f0d25d21..e26dbbb5a9 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -111,7 +111,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C105 | `docs/automations.md` | the Power Headroom sensor appears once anything bounds the house -- a main fuse OR a capacity tariff -- and a tariff-only install reads 0.0 kW with limit_source='capacity tariff with no peak reference yet' until the month's first metering window closes; with neither it stays unavailable | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | no fuse + capacity tariff enabled -> {'available': True, 'limit_kw': 0.0, 'headroom_kw': 0.0, 'baseline_source': 'planned power only (no meter)', 'limit_source': 'capacity tariff with no peak reference yet'}; fuse only -> available=True; neither -> available=False | **true** |  |
 | C106 | `docs/automations.md` | Power Headroom is min(main fuse, capacity threshold) - current house draw, clamped at zero, in kW | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | fuse 20 A 3-phase -> limit_kw=13.8, headroom_kw=13.8, limit_source='main fuse' | **true** |  |
 | C107 | `README.md + docs/*.md + the card` | every entity id quoted in the documentation is an entity the platforms construct | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 9 distinct ids cited, not constructed=[] | **true** |  |
-| C108 | `README.md + docs/*.md` | every relative link resolves (113 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 113 links, broken=[], of which removed-by-the-export=[] | **true** |  |
+| C108 | `README.md + docs/*.md` | every relative link resolves (114 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 114 links, broken=[], of which removed-by-the-export=[] | **true** |  |
 | C109 | `README.md + docs/how-it-works.md` | the links to docs/audit-2026-08.md, docs/audit-2026-09.md and docs/backlog.md resolve | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | finder_wall in tools/audit/prepare_baseline.sh removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md; this tree cannot answer | **unverifiable** | not checkable in the export -- finder_wall removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md |
 | C110 | `README.md + docs/*.md` | every image the documentation embeds exists (21 images) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 21 images, missing=[] | **true** |  |
 | C111 | `README.md + docs/*.md` | every external link answers 200 to a HEAD request (22 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py --links` | not run: pass --links | **unverifiable** | re-run with --links |
diff --git a/dev/programme/delivery/4333.md b/dev/programme/delivery/4333.md
new file mode 100644
index 0000000000..3d7b7029ad
--- /dev/null
+++ b/dev/programme/delivery/4333.md
@@ -0,0 +1 @@
+- [#4333](https://github.com/tvofi/heatpump_optimizer/pull/4333) — **open**, two tanks: the coupling between the two tanks and its effect on the heat pump's efficiency (part 1) (R11-OWNER-TWO-TANK-COUPLING-COP)
diff --git a/docs/configuration.md b/docs/configuration.md
index 75aee0483b..f8e5d047a3 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1368,6 +1368,7 @@ the per-floor numbers live on **Two-zone model**.
 | Heat pump nominal COP | the setup value | 1.5–6.0 | Units of heat per unit of electricity under normal conditions. |
 | Heat pump max power | the setup value | 1–20 kW | Electrical input at full output. |
 | Heat pump min power | the setup value | 0–10 kW | The lowest input the pump can hold without cycling. |
+| Heat pump maximum outlet temperature | empty | 40–85 °C | The hottest water the pump delivers. Leave it empty if you do not know it. When set, a hot-water charge slows as the tank nears this temperature and stops there, in the plan and in every refresh. |
 | Compressor runs below min power | Automatic | Automatic, No: on/off, Yes: modulating | **No: on/off** plans every step at 0 or between min and max power, hot water and space heating together. **Yes: modulating** plans a level below min power as an average the pump reaches by running part of the step. **Automatic** counts a power switch plus a setpoint with no frequency entity as on/off, anything else as modulating. |
 | Heat pump COP loss at max power | zero (no loss) | 0–0.5, 0.01 steps | The share of efficiency lost running at max power rather than at min power, as a fraction (0.1 = 10 %). Larger heat flows need larger temperature differences across the heat exchangers, so the compressor's COP falls with its power; the model prices that as a linear fall across the modulation band, on the space-heating and the hot-water schedules alike. 0 leaves power out of the COP entirely, which is the default because no install without a heat meter can measure the slope; typical air-to-water units lose 0.05 to 0.15. The value must stay below band / (band + max power), band being max minus min power (0.44 for a 1–5 kW pump, 0.17 for a 4–5 kW one): at or above it more power would deliver less heat at the top of the band, so this page refuses it and a stored one is read as 0. |
 | Heat pump performance map (COP) | empty (off) | 2–16 outdoor × 2–16 supply points | Your heat pump's own COP figures, which replace the nominal COP curve. See [Performance map](#performance-map) below. |
@@ -1763,6 +1764,17 @@ feeding the buffer tank — its heat is folded in rather than stored separately.
 | Valve on the radiators, slab fed direct | Only the radiator circuit sits behind the valve; the slab drinks raw tank water | a throttling valve, two zones, and no wood-tank probe | yes |
 | Separate slab shunt | A second shunt on the slab circuit | — | **no** — recorded as a known layout, not selectable until physics exists for it |
 
+On **Two tanks, one 4-way valve**, the setup tab also asks how the tanks are
+plumbed, saved by the `apply_topology` service with the layout:
+
+| Answer | Values | Default | Effect |
+|---|---|---|---|
+| How the tanks are joined (`tank_coupling`) | `separate`, `joined` (a top and a bottom pipe) | separate | With `joined` and the inlet on the joining pipe, the pump's flow charges the wood tank too ([how it works](how-it-works.md)) |
+| Where the heat pump draws its inlet (`pump_inlet`) | `buffer_bottom`, `joining_pipe` | buffer bottom | Only the bottom joining pipe couples the tanks |
+
+Both are refused on every other layout. Unset, the two tanks are modelled as
+separate.
+
 ---
 
 ## Services
@@ -1803,7 +1815,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `simulate_plan` | 19 optional comfort, wood and quiet-window fields | always |
 | `apply_schedule` | 10 optional schedule fields + `entry_id` | optional |
 | `assign_entity` | `key`, `entity_id` (both required) + `manual_setpoint`, `entry_id` | optional |
-| `apply_topology` | `layout` (required), `positions`, `dhw`, `wood`, `entry_id` | optional |
+| `apply_topology` | `layout` (required), `positions`, `dhw`, `wood`, `tank_coupling`, `pump_inlet`, `entry_id` | optional |
 | `apply_manual_plan` | `space_slots`, `dhw_slots`, `expires_at`, `entry_id` | optional |
 | `clear_manual_plan` | `entry_id` | optional |
 | `restore_learned_snapshot` | `entry_id`, `source` (`snapshot` or `refit`, default `snapshot`) | optional |
@@ -1945,7 +1957,8 @@ write.
 `layout` is one of the four selectable catalog keys above, and `positions` is an
 optional `{place: [x, y]}` map of cosmetic box coordinates. `dhw` and `wood`
 are optional booleans that set the hot-water and wood-furnace toggles alongside
-the layout. Free-form edge sets
+the layout. `tank_coupling` and `pump_inlet` are the two-tank plumbing answers
+above, accepted with `two_tank_4way` only. Free-form edge sets
 are never stored — the editor matches a drawing against the catalog and saves
 only the key.
 
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index ea94932b8c..0f131d7cd4 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -244,6 +244,17 @@ under-charging: the solver would store heat only when the price spread also
 covered a COP gap the physics never charged. The buffer derate is gated on `cop_flow_carnot`, so installs with
 no throttling valve return the plain curve bit for bit.
 
+**The charging outlet.** The pump's outlet runs above the store it charges. The
+plan prices a charge at that outlet: the store's temperature plus a charging
+offset. With a supply temperature sensor, the optimizer learns the offset as the
+median of supply minus store over recent charging intervals. A buffer starts at
+5 K and a hot-water tank at 10 K, or 5 K for a combi store, until enough
+samples arrive. Without a supply sensor both offsets are 0 and the plan is
+unchanged, except that an entered maximum outlet gives the hot water its
+default. If you enter the pump's maximum outlet temperature, a hot-water
+charge slows as the tank nears it and stops there. Measured evidence is still
+judged at the supply the pump actually ran at.
+
 **Settlement caps** stop the reverse error — being paid for heat nobody needs:
 
 - **Room** is capped at the comfort *target*, not the ceiling. A house sitting
@@ -994,6 +1005,23 @@ model that reads high uncorrected. Without the probe, or
 while it is stale, the wood tank is not a store of its own: the model keeps the
 one buffer tank, and a burn is the bounded free heat described above.
 
+**Tanks joined by pipes.** Many installs join the two tanks with a top and a
+bottom pipe, and the heat pump draws its inlet water from the bottom pipe, so
+its flow charges the wood tank too. Tell the setup tab so (the tanks' plumbing
+on the two-tank layout), and the model moves heat from the buffer into the wood
+tank while the pump runs: a share of the pump's flow, times how far the pump's
+outlet is above the wood tank. That share is learned from the wood tank's own
+rise on runs with no fire, once five such intervals are in (a buffer
+temperature, a wood-tank probe and the pump's draw are needed); until then it
+is the wood tank's share of the two tanks' volume. The transfer never pushes the
+wood tank past the two tanks' common temperature in one step, and never above
+95 °C; it conserves energy, so the buffer charges more slowly than the pump's
+heat alone would say. Heat the pump puts into the wood tank this way is kept apart
+from the fire's: the wood heat the savings book is only the fire's share of what
+the wood tank delivers. An install that leaves the answer unset, or says the
+tanks are separate, plans with no transfer between them; after a restart the
+fire's share starts again at all of the wood tank.
+
 If your hot water tank refills **through a coil immersed in the wood tank**,
 enable that option on the **Heating system and heat storage** page: refill water then enters
 preheated whenever the modelled wood tank is warm, each draw costs less
diff --git a/tests/entities.py b/tests/entities.py
index 90b68580bb..2ed3e5b9e4 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -4065,6 +4065,8 @@ def _p2_registry(sources):
                      "probe presence, not the hot-water fact",
                  "coordinator.py::HeatPumpOptimizerCoordinator._dhw_probe_temperature":
                      "probe presence",
+                 "coordinator.py::_fold_flow_lift":
+                     "probe presence, not the hot-water fact: the charging sample needs a tank reading",
                  "topology.py::rank_sensor_gaps": "probe presence",
                  "services.py::handle_set_thermal_params": "service data write",
                  "services.py::handle_apply_topology": "service data write",
@@ -50239,6 +50241,13 @@ _R11_CL_REGISTRY = {
     ('fabric_learning.py', 'fold_internal_gains'): ('guarded', ('np.isfinite(y)', 'capacity <= 1e-06'), 'features.py', 'fold_internal_gains'),
     ('fabric_learning.py', 'learned_zone_temperature'): ('non_parameter', 'zone baseline temperature state selector; learns no parameter'),
     ('fault_log.py', '_save'): ('non_parameter', _R11_CL_WHY["sink"]),
+    ('flow_lift.py', 'ChargeOffset.observe'): ('guarded', ('np.isfinite(supply)', 'supply > returned', 'CHARGE_CEILING_BAND_K'), 'features_model.py', 'ChargeOffset'),
+    ('flow_lift.py', 'ChargeOffset.restore'): ('no_fold', _R11_CL_WHY["restore"]),
+    ('flow_lift.py', 'FlowCurveBias.fold_charge'): ('guarded', ('dhw_share <= share_limit', 'supply > buffer_c', 'supply > tank_c'), 'features_model.py', 'fold_charge'),
+    ('flow_lift.py', 'CouplingShare.advance_wood'): ('guarded', ('COUPLING_ANCHOR_MAX_H',), 'features_model.py', 'advance_wood'),
+    ('flow_lift.py', 'CouplingShare.observe_share'): ('guarded', ('np.isfinite(sample)',), 'features_model.py', 'observe_share'),
+    ('flow_lift.py', 'CouplingShare.restore'): ('no_fold', _R11_CL_WHY["restore"]),
+    ('flow_lift.py', 'FlowCurveBias.fold_coupling'): ('guarded', ('dhw_share > share_limit', 'detector.heating()'), 'features_model.py', 'fold_coupling'),
     ('flow_lift.py', 'FlowCurveBias.observe'): ('guarded', ('FLOW_SUPPLY_MAX_C', 'np.isfinite(measured_supply)'), 'features.py', 'FlowCurveBias'),
     ('flow_lift.py', 'FlowCurveBias.observe_cop'): ('guarded', ('elec_kwh',), 'features.py', 'observe_cop'),
     ('flow_lift.py', 'FlowCurveBias.observe_temps'): ('non_parameter', 'single-cycle supply/heat snapshot setter; bias learning is in FlowCurveBias.observe'),
diff --git a/tests/features.py b/tests/features.py
index 410bd4e36a..c0cdbd9608 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -10338,7 +10338,7 @@ declared = {
 }
 # Fields that are deliberately not user-configurable.
 runtime_only = {
-    "dhw_hourly_draw_pattern",  # learned from observed draws
+    "dhw_hourly_draw_pattern", "coupling_phi",  # learned from observed draws; from the wood tank's rise
     "defrost_derate",           # learned per temperature/humidity bucket
     "ambient_humidity",         # current conditions, set per update
     "dhw_inlet_current",        # resolved per solve: live sensor or season
@@ -10347,7 +10347,7 @@ runtime_only = {
     "dhw_legionella_price_ceiling",  # from the price prior, set per solve
     "dhw_ready_margin_c",       # #11 feedback, set per solve from events
     "solar_aperture_scale",     # #36 learned, set per solve when gated on
-    "flow_curve_bias",          # #1067 learned by flow_lift, set per solve
+    "flow_curve_bias", "charge_offset_space_k", "charge_offset_dhw_k",  # learned by flow_lift
     "internal_gains_profile",   # #53 learned per-hour, set per solve
     "cop_scale",                # learned from measured power
     "cop_reference_temp",       # a property of the COP curve, not the house
@@ -10366,7 +10366,7 @@ runtime_only = {
 # Fields that *are* configurable but cannot be probed by substituting a
 # sentinel, because the mapping validates them. They get an explicit check
 # below instead of being quietly exempted.
-validated_enums = {"mixing_valve_mode", "topology_layout_override", "cop_map"}  # cop_map: tests/features_model.py
+validated_enums = {"mixing_valve_mode", "topology_layout_override", "cop_map", "tank_coupling", "pump_inlet"}  # cop_map: tests/features_model.py
 
 def reachable(name: str) -> str | None:
     """Find a config key that actually changes ``name``, or None.
@@ -42619,7 +42619,7 @@ _ET_KEYS = {
     "set_thermal_params_zone_field_one_zone": {"field"},
     "assign_entity_missing": {"entity_id"},
     "assign_entity_wrong_domain": {"entity_id", "domain", "key", "domains"},
-    "apply_topology_unsupported": {"layout", "requirement"},
+    "apply_topology_unsupported": {"layout", "requirement"}, "apply_topology_plumbing_layout": {"layout"},
     # #3798: a window spec's refusal, one key per rule the text broke, filled with the part that broke it.
     **{f"windows_{r}": {"token"} for r in ("invalid_time", "invalid_minute", "invalid_hour",
                                            "selector_without_range", "invalid_range", "empty_range")},
@@ -48817,9 +48817,9 @@ def _tz_unchanged():
     _tz_carnot.flow_curve_bias = 5.0
     _tz_cases = {
         "direct_flow_carnot": _tz_carnot,
-        "install direct slab": _tz_install(
+        "install direct slab": dataclasses.replace(_tz_install(  # supply probe: 5 K prior off, the store's bits
             topology_layout="valve_upper_direct_slab",
-            wood_tank_top_entity=None, wood_tank_bottom_entity=None),
+            wood_tank_top_entity=None, wood_tank_bottom_entity=None), charge_offset_space_k=0.0),
     }
     _tz_out = {}
     for _tz_name, _tz_q in _tz_cases.items():
@@ -70776,7 +70776,7 @@ R.check(
 # DESIGN CHOICE, stated: the consult's presence is checked, not that it
 # dominates the write -- the per-learner behaviour checks own that.
 _P5_READS = {"as_dict", "summary", "recommend", "evidence_exhausted",
-             "get", "items", "values", "isoformat"}
+             "get", "items", "values", "isoformat", "charge_fields"}
 _P5_DISPOSED = {
     "_adopt_system_identification": "consumes the result of the experiment "
     "_run_system_identification gated; it records no evidence",
@@ -71800,7 +71800,7 @@ _P3_FILES = (
 )
 _P3_ALLOWED = {
     # (file, function, callee, first argument): why the current humidity
-    ("coordinator.py", "_dhw_setpoint_sweep", "compute_cop_dhw", "outdoor"):
+    ("coordinator.py", "_dhw_setpoint_sweep", "marginal_cop", "outdoor"):
         "ranks setpoints at the current outdoor temperature",
     ("coordinator.py", "_max_pump_rise", "compute_cop",
      "ctx._current_state.outdoor_temperature"): "the pump's rise right now",
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 8a7c4a432c..62b2877238 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -624,6 +624,112 @@ R.check(
 )
 
 
+# Wood provenance: with the tanks joined the pump's flow charges the wood tank, so part of its energy is not the fire's.
+from heatpump_optimizer.thermal_model import ThermalParameters as _WpTP  # noqa: E402
+
+_WP_JOINED = _WpTP(mixing_valve_mode="manual", two_zone_enabled=True, wood_tank_configured=True,
+                   topology_layout_override="two_tank_4way", wood_tank_volume=1000.0,
+                   tank_coupling="joined", pump_inlet="joining_pipe")
+
+
+def _wp_prov(plant, heat=6.0):
+    """A fire that ends (entity) and fades while the wood tank cools 1 K per 6 min, the pump charging an
+    80 C buffer at ``heat`` kW: (active, displacement, booked kW, fire share, as_dict) per update."""
+    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True, wood_tank_volume_l=1000.0, decay_minutes=90.0))
+    out = []
+    for i in range(6):
+        top = 75.0 - i
+        out.append(det.update(ExternalHeatObservation(
+            now=_WP_T0 + timedelta(minutes=6 * i), override=(i == 0), outlet_temp=60.0, wood_top=top, wood_bottom=top,
+            hp_tank_temp=45.0, space_demand_kw=4.0, buffer_temp=80.0, plant=plant, pump_heat_kw=heat)))
+    return [(st.fading or st.active, st.displacement, st.free_heat_kw, st.fire_share, st.as_dict()) for st in out]
+
+
+_wp_p, _wp_p0 = _wp_prov(_WP_JOINED), _wp_prov(None)
+_wp_want = sum(d * 4.0 * f for _, d, _, f, _ in _wp_p)
+R.check(
+    "wood provenance (d): fading, joined, pump heat into the wood tank while it is debited: the booking is below the "
+    "f = 1 one and sums to the fire-origin share of the draws",
+    all(a for a, *_ in _wp_p) and all(p[2] <= q[2] + 1e-12 for p, q in zip(_wp_p, _wp_p0, strict=True))
+    and _wp_p[-1][3] < 1.0 and _wp_p[-1][2] < _wp_p0[-1][2]
+    and abs(sum(x[2] for x in _wp_p) - _wp_want) < 1e-6 and sum(x[2] for x in _wp_p) < sum(x[2] for x in _wp_p0),
+    repr([(x[2], x[3]) for x in _wp_p]),
+)
+R.check(
+    "wood provenance (d) perturbation: with no plant (separate tanks alike) the booking is today's f = 1, no provenance keys",
+    all(x[3] == 1.0 and x[2] == x[1] * 4.0 and "fire_share" not in x[4] and "pump_origin_kwh" not in x[4]
+        for x in _wp_p0) and "fire_share" in _wp_p[-1][4],
+    repr(_wp_p0[-1]),
+)
+_wp_sep = _wp_prov(_WpTP(mixing_valve_mode="manual", two_zone_enabled=True, wood_tank_configured=True,
+                          topology_layout_override="two_tank_4way", wood_tank_volume=1000.0,
+                          tank_coupling="separate", pump_inlet="joining_pipe"))
+R.check(
+    "wood provenance null control: separate tanks book exactly as with no plant (f = 1, identical dicts)",
+    [x[2:] for x in _wp_sep] == [x[2:] for x in _wp_p0], repr(_wp_sep[-1]),
+)
+_wp_fresh = ExternalHeatDetector(ExternalHeatConfig(enabled=True)).update(ExternalHeatObservation(
+    now=_WP_T0, override=True, outlet_temp=60.0, wood_top=75.0, hp_tank_temp=45.0, space_demand_kw=4.0))
+R.check(
+    "wood provenance (j): a freshly constructed detector (a restart) books at fire_share 1.0, no fire_share key",
+    _wp_fresh.fire_share == 1.0 and _wp_fresh.free_heat_kw == 2.0 and "fire_share" not in _wp_fresh.as_dict(),
+    repr(_wp_fresh.as_dict()),
+)
+
+# The provenance arithmetic's own bounds, as values (mutation survivors of PR #4333 the detector runs above never reach).
+from heatpump_optimizer.external_heat import (  # noqa: E402
+    account_provenance as _wp_acc,
+    fire_share_of as _wp_fs,
+    pump_origin_after as _wp_poa,
+)
+
+_wp_after = {
+    "debit": _wp_poa(4.0, 10.0, 5.0, 0.0, 0.25), "cap": _wp_poa(4.0, None, 5.0, 8.0, 0.5),
+    "floor": _wp_poa(1.0, None, 5.0, -8.0, 0.5), "held": _wp_poa(1.0, float("inf"), float("inf"), 0.0, 0.25),
+}
+try:
+    _wp_after["zero basis"] = _wp_poa(1.0, 0.0, -1.0, 0.0, 0.25)
+except ZeroDivisionError as _wp_err:
+    _wp_after["zero basis"] = type(_wp_err).__name__
+R.check(
+    "wood provenance: pump_origin_after debits pro rata with the tank's own fall (4 of 10 kWh, the tank at 5: 2), holds "
+    "the result to [0, e], debits nothing for an energy that did not fall, and a zero previous energy is no debit basis",
+    _wp_after == {"debit": 2.0, "cap": 5.0, "floor": 0.0, "held": 1.0, "zero basis": -1.0}, repr(_wp_after),
+)
+R.check(
+    "wood provenance: fire_share_of is held to [0, 1] (a pump-origin figure above e or below 0); null: 1 of 4 kWh is 0.75",
+    (_wp_fs(6.0, 5.0), _wp_fs(-1.0, 5.0), _wp_fs(1.0, 4.0)) == (0.0, 1.0, 0.75),
+    repr((_wp_fs(6.0, 5.0), _wp_fs(-1.0, 5.0), _wp_fs(1.0, 4.0))),
+)
+try:
+    _wp_empty = (_wp_fs(0.0, 0.0), _wp_fs(0.0, -1.0), _wp_fs(0.0, 1e-9))
+except ZeroDivisionError as _wp_err:
+    _wp_empty = type(_wp_err).__name__
+R.check(
+    "wood provenance: fire_share_of reads an empty or negative tank as all fire (1.0), never a division by its zero "
+    "energy; null: a positive energy with no pump origin is 1.0 by the formula",
+    _wp_empty == (1.0, 1.0, 1.0), repr(_wp_empty),
+)
+
+
+def _wp_acc_at(prev_dt_h, prev_e):
+    """account_provenance's pump-origin kWh from 1 kWh at e = 20, the previous anchor ``prev_dt_h`` hours back."""
+    obs = ExternalHeatObservation(now=_WP_T0, outlet_temp=60.0, wood_top=70.0, wood_bottom=70.0, hp_tank_temp=45.0,
+                                  buffer_temp=80.0, plant=_WP_JOINED, pump_heat_kw=6.0)
+    return _wp_acc(20.0, 1.0, (_WP_T0 - timedelta(hours=prev_dt_h), prev_e), obs)[0]
+
+
+_wp_win = {"same instant": _wp_acc_at(0.0, 40.0), "half hour": _wp_acc_at(0.5, 20.0),
+           "the horizon": _wp_acc_at(1.0, 20.0), "past it": _wp_acc_at(2.0, 20.0)}
+R.check(
+    "wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself "
+    "inside; an anchor at the same instant or past the hour neither credits nor debits (the 1 kWh is kept)",
+    _wp_win["same instant"] == 1.0 and _wp_win["past it"] == 1.0
+    and 1.0 < _wp_win["half hour"] <= 20.0 and 1.0 < _wp_win["the horizon"] <= 20.0,
+    repr(_wp_win),
+)
+
+
 def _wp_cycle(*, dhw_rise=0.0, buffer_rise=0.0, heat=None, cooling=False, disinfect=None, steps=3):
     """A wood house's detector through the coordinator's own wiring: (active per step, last observation).
 
@@ -896,7 +1002,7 @@ from heatpump_optimizer.thermal_model import InstallCapability as _InCap  # noqa
 
 
 class _InBias:
-    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None):
+    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None, returned=None):
         self.seen = (supply, heat_output_kw)
 
     def observe_cop(self, cop, elec_kwh, turned=False):
@@ -927,6 +1033,25 @@ R.check(
     and _in_obs("0.3", None, _IN_HEAT) == ((45.0, _in_hi), None),
     f"{_in_obs('0.3', True, _IN_DHWM)}",
 )
+class _InRet(_InBias):
+    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None, returned=None):
+        self.seen = (supply, returned)
+
+
+def _in_ret(ret):
+    """The (supply, return) observe_water hands the flow-bias holder: the charging fold's return bound."""
+    r, cfg = _in_reader({}, "0.3", ret=ret)
+    bias = _InRet()
+    _in.observe_water(bias, r, cfg, True)
+    return bias.seen
+
+
+R.check(
+    "R11-OWNER-TWO-TANK-COUPLING-COP: observe_water hands the return probe to the flow-bias holder beside the "
+    "supply, the bound a space-charging sample is judged against; null: an unreadable return hands None",
+    _in_ret("46.0") == (45.0, 46.0) and _in_ret("unavailable") == (45.0, None),
+    f"{_in_ret('46.0')} {_in_ret('unavailable')}",
+)
 _in_role = {d: _in_obs("0.3", True, _IN_HEAT, duty=d) for d in ("dhw", "space", "idle", "defrost", None)}
 R.check(
     "carry 886c2ffb (#4243): the flow meter's run reads the actual-duty role before the mode select: a "
diff --git a/tests/features_model.py b/tests/features_model.py
index 391c32e309..64ffa1bcca 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -350,6 +350,12 @@ R.check("under a map the batch twin prices the 35 degC reference for a plant tha
         and float(_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), False)) == 2.0
         and float(_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), True)[0]) == 1.5,
         f"{_cm_unthrottled._batch_cop(-7.0, None, np.array([55.0]), True)!r} {_cm_flagged._batch_cop(-7.0, None, np.array([55.0]), False)!r}")
+# The scalar twin: unvalved, the single-zone step's own COP is the plain one, never the tank's outlet.
+_cm_us = _cm_model(_cm_low_text, cop_flow_carnot=True, charge_offset_space_k=5.0)
+_cm_ust = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0, buffer_tank_temperature=55.0)
+R.check("an unvalved single-zone step prices the plain COP, as handed it, not the tank's outlet",
+        _cm_us._simulate_step_single(_cm_ust, 2.0, -7.0)
+        == _cm_us._simulate_step_single(_cm_ust, 2.0, -7.0, _cop=_cm_us.compute_cop(-7.0)))
 
 
 class _CmHumidity:
@@ -4928,6 +4934,36 @@ R.check(
     f"wl=({_p3c_wl0}, {_p3c_wl1}) samples=({_p3c_wl_c[False]._flow_bias.samples}, {_p3c_wl_c[True]._flow_bias.samples})",
 )
 
+# #3764, R11-OWNER-TWO-TANK-COUPLING-COP: the coupling fold's measured heat is the closing
+# interval's, on its split, never the step the last solve cut (here a hot-water step).
+_sx_c = _hy_coord_of(heat_pump_supply_temp_entity="sensor.sup")
+_sx_c._flow_bias.last_supply_c, _sx_c._flow_bias.heat_output_kw = 38.0, 6.0
+_sx_c._current_action = {"power": 0.0, "dhw_power": 3.0, "dhw_heating": True}
+_sx_seen, _sx_real = [], _hy_cm.pump_heat_now_kw
+with mock.patch.object(_hy_cm, "pump_heat_now_kw", lambda m, kw, *a: _sx_seen.append(kw) or _sx_real(m, kw, *a)):
+    _p3c_fold(_sx_c, _HB_NEW, (3.0, 0.0))
+_sx_meter = _hy_cm.heat_energy.meter_of(_sx_c)
+R.check(
+    "_fold_flow_lift: the coupling fold reads the closing interval's measured heat on its split, not the current step's",
+    _sx_seen == [_sx_meter.interval_space_heat_kw(6.0, (3.0, 0.0))] == [6.0]
+    and _sx_meter.interval_space_heat_kw(6.0, _sx_c._commanded_split()) is None,
+    f"seen={_sx_seen} commanded={_sx_c._commanded_split()}",
+)
+
+# The curve sample's hot-water gate is strict: an interval at exactly the reference share folds.
+_sx_at = {}
+for _sx_d in (_hy_cm.HeatPumpOptimizerCoordinator._COP_CURVE_SHARE, _hy_cm.HeatPumpOptimizerCoordinator._COP_CURVE_SHARE + 0.01):
+    _sx_k = _hy_coord_of(heat_pump_supply_temp_entity="sensor.sup")
+    _sx_k._flow_bias.last_supply_c = 38.0
+    _sx_sp = (3.0 * (1.0 - _sx_d), 3.0 * _sx_d)
+    _p3c_fold(_sx_k, _HB_NEW, _sx_sp)
+    _sx_at[_sx_d] = (_hy_cm.heat_energy.dhw_share(_hy_cm.heat_energy.meter_of(_sx_k).attribution(_sx_sp)), _sx_k._flow_bias.samples)
+R.check(
+    "_fold_flow_lift: a curve sample at exactly the reference hot-water share folds, one above it does not",
+    [v for v in _sx_at.values()] == [(_hy_cm.HeatPumpOptimizerCoordinator._COP_CURVE_SHARE, 1), (_hy_cm.HeatPumpOptimizerCoordinator._COP_CURVE_SHARE + 0.01, 0)],
+    f"{_sx_at}",
+)
+
 def _p3c_unit_edges() -> bool:
     """Exercise hybrid_source helper boundaries, guards, and extractors."""
     from types import SimpleNamespace as _NS
@@ -5235,6 +5271,239 @@ R.check("emitter floor: a fired room source moves the unsensed slab estimate, a
             and abs(_ef[(lay, "fired")] - _ef[(lay, "removed")]) > 1e-6
             for lay in ("slab_shunt", "valve_upper_direct_slab")), f"{_ef}")
 
+# R11-OWNER-TWO-TANK-COUPLING-COP part 1 (owner order 2026-12-15, design 62a8dc6759): one charging law
+# at the pump outlet. A store is priced at store + charging offset, capped at the pump's maximum outlet.
+# Every hot-water power<->heat conversion runs through one forward/inverse pair bounded by the taper.
+R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the charging law at the pump outlet")
+from heatpump_optimizer import flow_lift as _tt_fl, thermal_model as _tt_tm  # noqa: E402
+from heatpump_optimizer import valve_store as _tt_vs  # noqa: E402
+
+
+def _tt_model(**over):
+    p = _tt_tm.ThermalParameters()
+    for k, v in over.items():
+        setattr(p, k, v)
+    return _tt_tm.ThermalModel(p)
+
+
+# (b) the COP of a throttled buffer falls as the charging offset rises; perturbation: price at the tank.
+_tt_b = [_tt_model(cop_flow_carnot=True, charge_offset_space_k=k).marginal_cop(-3.0, "buffer", 45.0)
+         for k in (0.0, 4.1, 10.0)]
+R.check("(b) a throttled buffer's COP falls as the measured supply-over-tank offset rises",
+        _tt_b[0] > _tt_b[1] > _tt_b[2], f"{_tt_b}")
+_tt_bm = _tt_model(cop_flow_carnot=True, charge_offset_space_k=7.0, pump_max_outlet_c=50.0)
+_tt_bt = np.array([30.0, 41.0, 45.0, 60.0])
+R.check("(b) the batch twin prices each tank at the scalar step's outlet, bit for bit, the ceiling included",
+        [float(x) for x in _tt_bm._batch_cop(-3.0, None, _tt_bt, True)]
+        == [_tt_bm.marginal_cop(-3.0, "buffer", float(t)) for t in _tt_bt],
+        f"{_tt_bm._batch_cop(-3.0, None, _tt_bt, True)}")
+R.check("(b) the outlet: store plus offset, capped at the ceiling; under 0.5 K the store itself",
+        (_tt_vs.charging_outlet_c(45.0, 4.1), _tt_vs.charging_outlet_c(45.0, 4.1, 47.0),
+         _tt_vs.charging_outlet_c(45.0, 0.4, 40.0)) == (49.1, 47.0, 45.0))
+# OD1 (ruled): no supply probe prices the store; a probe takes the 5 K prior, and the hot water its own.
+_tt_pr = {name: _tt_tm.ThermalParameters.from_config(cfg) for name, cfg in (
+    ("none", {}), ("supply", {"heat_pump_supply_temp_entity": "sensor.s"}),
+    ("ceiling", {"heat_pump_max_outlet_temp": 61.0}),
+    ("combi", {"dhw_combi_tank_enabled": True, "heat_pump_max_outlet_temp": 61.0}))}
+_tt_pr = {name: (p.charge_offset_space_k, p.charge_offset_dhw_k) for name, p in _tt_pr.items()}
+R.check("priors: no probe and no ceiling 0/0; a probe 5/10; a ceiling alone 0/10; a combi store 0/5",
+        _tt_pr == {"none": (0.0, 0.0), "supply": (5.0, 10.0), "ceiling": (0.0, 10.0), "combi": (0.0, 5.0)},
+        f"{_tt_pr}")
+_tt_lo = _tt_fl.ChargeOffset(max_k=25.0)
+for _tt_s in (55.0, 56.0, 50.0, 60.5, 57.0, 58.0, 59.0):  # tank 46; the 60.5 sits in the ceiling band
+    _tt_lo.observe(_tt_s, 46.0, ceiling_c=62.0)
+_tt_lo.observe(52.0, 46.0, returned=53.0)  # supply not above the return: dropped
+R.check("learner: the median of supply - tank, the ceiling band and a supply below its return dropped, prior below 5",
+        (_tt_fl.ChargeOffset(max_k=25.0).offset_k(10.0), len(_tt_lo.samples), _tt_lo.offset_k(10.0)) == (10.0, 6, 10.5),
+        f"{_tt_lo.samples}")
+# The window is a day of 15-minute cycles, 96 samples.
+# Fed 96 at 1 K then 96 at 9 K, it keeps only the 9 K day.
+# A wider window keeps both days and reads 5 K (a mutation survivor of PR #4333).
+_tt_win = _tt_fl.ChargeOffset(max_k=25.0)
+for _tt_s in [47.0] * 96 + [55.0] * 96:
+    _tt_win.observe(_tt_s, 46.0)
+R.check("learner: the window keeps the last 96 samples, the older day dropped; null: one day alone reads its own median",
+        (len(_tt_win.samples), _tt_win.offset_k(10.0)) == (96, 9.0), f"{len(_tt_win.samples)} {_tt_win.offset_k(10.0)}")
+
+# (c) a jacket tank with a ceiling: the rise slows above ceiling - offset and stops at the ceiling.
+_tt_kw = dict(dhw_enabled=True, max_electrical_power=2.0, charge_offset_dhw_k=10.0)
+_tt_n = 48
+_tt_sched, _tt_out, _tt_draw = np.full(_tt_n, 2.0), np.full(_tt_n, -3.0), np.zeros(_tt_n)
+_tt_cap = _tt_model(pump_max_outlet_c=55.0, **_tt_kw)  # below the 60 C rating
+_tt_free = _tt_model(**_tt_kw)
+_tt_ct = _tt_cap.simulate_dhw_only(30.0, _tt_sched, _tt_out, _tt_draw)
+_tt_ft = _tt_free.simulate_dhw_only(30.0, _tt_sched, _tt_out, _tt_draw)
+_tt_rise = np.diff(_tt_ct)
+_tt_knee = int(np.argmax(_tt_ct[:-1] > 45.0))
+R.check("(c) below the knee the capped tank rises as the uncapped one; above it the rise slows and stops under the ceiling",
+        np.allclose(_tt_ct[:_tt_knee + 1], _tt_ft[:_tt_knee + 1]) and _tt_rise[_tt_knee + 1] < _tt_rise[_tt_knee - 1]
+        and float(np.max(_tt_ct)) <= 55.0 + 1e-9 and float(np.max(_tt_ft)) > 55.0 and _tt_rise[-1] < 0.25,
+        f"knee={_tt_knee} temps={np.round(_tt_ct, 2)}")
+_tt_k = _tt_knee - 2
+_tt_ref = _tt_ct.copy()
+_tt_ref[_tt_k + 1:] = 0.0
+_tt_cap.extend_dhw_temps(_tt_ref, _tt_k, _tt_sched, _tt_out, _tt_draw)
+_tt_walk = [30.0]
+for _i in range(_tt_n):  # the forward law step by step, as the plan's clamp steps it
+    _tt_walk.append(_tt_cap.simulate_dhw_step(
+        _tt_walk[-1], _tt_tm.dhw_charge_kw(_tt_cap, _tt_walk[-1], 2.0, -3.0), 0.0, draw_power=0.0))
+R.check("(c) refresh leg: the refresh from mid-horizon and the published trajectory equal the forward law's walk",
+        float(np.max(np.abs(_tt_ref - np.array(_tt_walk)))) < 1e-9 and float(np.max(np.abs(_tt_ct - np.array(_tt_walk)))) < 1e-9,
+        f"{np.max(np.abs(_tt_ref - np.array(_tt_walk)))}")
+_tt_cop = _tt_cap.marginal_cop(-3.0, "dhw", 52.0)
+_tt_capc = _tt_tm.dhw_cap_per_cop_kw(_tt_cap.params, 52.0)
+_tt_pw = _tt_tm.dhw_power_kw(_tt_cap.params, 52.0, 2.0 * _tt_capc)
+R.check("(c) inverse leg: asking past the taper buys the power that delivers exactly the taper",
+        abs(float(_tt_tm.dhw_heat_kw(_tt_cap.params, _tt_cop, 52.0, _tt_tm.heat_per_cop_kw(_tt_cap.params, _tt_pw)))
+            - _tt_cop * _tt_capc) < 1e-12 and _tt_pw < 2.0
+        and _tt_pw == _tt_tm.power_for_heat_per_cop_kw(_tt_cap.params, _tt_capc)
+        and _tt_tm.dhw_added_power_kw(_tt_cap.params, 52.0, 0.1, 2.0 * _tt_capc)
+        == _tt_tm.added_power_for_heat_per_cop_kw(_tt_cap.params, 0.1, _tt_capc - _tt_tm.heat_per_cop_kw(_tt_cap.params, 0.1)),
+        f"{_tt_pw}")
+
+# (h) null controls HW-N1/N2/N3 (design section 8).
+_tt_n1 = _tt_tm.ThermalModel(_tt_tm.ThermalParameters.from_config({}))
+_tt_n1t = _tt_n1.simulate_dhw_only(30.0, _tt_sched, _tt_out, _tt_draw)
+_tt_old = [30.0]
+for _i in range(_tt_n):  # the law before this change: the tank's own COP at full pump heat
+    _tt_old.append(_tt_n1.simulate_dhw_step(_tt_old[-1], _tt_n1.compute_cop_dhw(-3.0, _tt_old[-1])
+                                            * _tt_tm.heat_per_cop_kw(_tt_n1.params, 2.0), 0.0, draw_power=0.0))
+R.check("HW-N1: no supply probe and no ceiling -- offsets 0, no taper, the trajectory bit for bit the old law's",
+        (_tt_n1.params.charge_offset_dhw_k, _tt_n1.params.charge_offset_space_k, _tt_n1.params.pump_max_outlet_c,
+         _tt_tm.dhw_cap_per_cop_kw(_tt_n1.params, 50.0)) == (0.0, 0.0, None, None)
+        and [float(x) for x in _tt_n1t] == _tt_old, f"{_tt_n1t[:4]} {_tt_old[:4]}")
+_tt_n2 = _tt_model(pump_max_outlet_c=61.0, **_tt_kw)
+R.check("HW-N2: with a ceiling, a tank at or below ceiling - offset charges at full pump heat (the cap never binds)",
+        all(float(_tt_tm.dhw_heat_kw(_tt_n2.params, 2.5, t, 2.0)) == 2.5 * 2.0 for t in (30.0, 45.0, 51.0)))
+_tt_n3 = _tt_model(**_tt_kw)
+R.check("HW-N3: a supply probe and no ceiling -- no taper; the COP moves to tank + offset (OD2)",
+        _tt_tm.dhw_cap_per_cop_kw(_tt_n3.params, 58.0) is None
+        and _tt_n3.marginal_cop(-3.0, "dhw", 45.0) == _tt_n3.compute_cop_dhw(-3.0, 55.0)
+        and _tt_n3.marginal_cop(-3.0, "dhw", 45.0) < _tt_n3.compute_cop_dhw(-3.0, 45.0))
+
+# (f) evidence is judged at the supply it ran at: the learned offset never enters a known water temperature.
+from heatpump_optimizer import flow_meter as _tt_fm  # noqa: E402
+_tt_fmod = _tt_model(charge_offset_dhw_k=7.0, charge_offset_space_k=6.0, pump_max_outlet_c=60.0)
+R.check("(f) a measured supply S: the space reference is compute_cop_dhw(S), the hot-water reference temperature is S",
+        _tt_fm.space_reference_cop(_tt_fmod, -3.0, True, 52.0) == _tt_fmod.compute_cop_dhw(-3.0, 52.0)
+        == _tt_model().compute_cop_dhw(-3.0, 52.0)
+        and _tt_fm.dhw_reference_temp(_tt_fmod.params, 48.0, True, 52.0) == 52.0)
+R.check("(f) unobserved, or no fresh supply: the hot-water reference is the outlet the plan priced, ceiling included",
+        (_tt_fm.dhw_reference_temp(_tt_fmod.params, 48.0, False, 52.0),
+         _tt_fm.dhw_reference_temp(_tt_fmod.params, 48.0, True, None),
+         _tt_fm.dhw_reference_temp(_tt_fmod.params, 57.0, False, None),
+         _tt_fm.dhw_reference_temp(_tt_model().params, 48.0, False, None)) == (55.0, 55.0, 60.0, 48.0))
+
+
+# r3-n2: a disinfection above the pump's ceiling. The taper stops the pump's charge at the ceiling.
+# Standby loss still runs there, so no pump ramp reaches the top, and the walk demands none.
+# The cycle keeps its top for the disinfection element; without a ceiling the ramp is unchanged.
+def _tt_runup(ceiling):
+    params = replace(_tr_params(None, dhw_enabled=True), charge_offset_dhw_k=10.0, pump_max_outlet_c=ceiling)
+    planner = _tr_dp.DhwPlanner(_CmTM(params), _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
+    horizon = SimpleNamespace(n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
+    res = planner._dhw_legionella_ceilings(
+        horizon, params=params, draw_rates=np.zeros(96), floor_temps=np.full(96, 40.0), p_dhw_run=2.0,
+        legionella_due=True, legionella_hour=12.0, legionella_step=48)
+    return np.asarray(res.runup_temps[:48], dtype=float), float(res.max_temp[48])
+
+
+_tt_ru55, _tt_ru = _tt_runup(55.0), _tt_runup(None)
+R.check("r3-n2: a ceiling under the disinfection top demands no pump run-up; the cycle keeps its top; no ceiling ramps",
+        not np.any(_tt_ru55[0]) and _tt_ru55[1] == _tt_ru[1] > 55.0 and float(_tt_ru[0][47]) > 55.0,
+        f"ceil {_tt_ru55[0][40:48]} free {_tt_ru[0][40:48]} top {_tt_ru55[1]}")
+R.check("r3-n2: the pump adds no heat to a tank at or above its ceiling (only the pump's share is clipped)",
+        _tt_cap.simulate_dhw_step(56.0, 2.0, 0.0, draw_power=0.0)
+        == _tt_cap.simulate_dhw_step(56.0, 0.0, 0.0, draw_power=0.0)
+        < _tt_free.simulate_dhw_step(56.0, 2.0, 0.0, draw_power=0.0))
+
+# r3-n3: a long approach (supply still under the tank) and cooling give no sample; only a charge past the tank does.
+_tt_ap = _tt_fl.FlowCurveBias()
+for _tt_sup in (30.0, 35.0, 40.0, 44.0, 45.9, 47.0, 52.0, 56.0, 57.0, 58.0, 58.0):
+    _tt_ap.observe_temps(_tt_sup)
+    _tt_ap.fold_charge(1.0, 0.25, None, 46.0, None)
+_tt_ap.observe_temps(20.0)
+_tt_ap.fold_charge(0.0, 0.25, 24.0, None, None)  # cooling: supply under the buffer
+R.check("r3-n3: approach samples under the tank and a cooling interval are dropped; the median is the charge's",
+        (_tt_ap.charge_dhw.samples, _tt_ap.charge_space.samples, _tt_ap.charge_dhw.offset_k(10.0))
+        == ([1.0, 6.0, 10.0, 11.0, 12.0, 12.0], [], 10.5), f"{_tt_ap.charge_dhw.samples}")
+
+# The cycle's return reading reaches fold_charge's space sample: a supply not above it is no delivery.
+_tt_rt = _tt_fl.FlowCurveBias()
+for _tt_sup, _tt_ret in ((45.0, 46.0), (45.0, 45.0), (45.0, 40.0), (47.0, None)):
+    _tt_rt.observe_temps(_tt_sup, returned=_tt_ret)
+    _tt_rt.fold_charge(0.0, 0.25, 40.0, None, None)
+R.check("observe_temps' return bounds fold_charge's space sample; a cycle with no return reading still samples",
+        _tt_rt.charge_space.samples == [5.0, 7.0], f"{_tt_rt.charge_space.samples}")
+
+# Both scalar steps price the throttled tank at its outlet: a larger offset leaves the tank cooler.
+def _tt_step(two_zone, k):
+    m = _tt_model(cop_flow_carnot=True, charge_offset_space_k=k, mixing_valve_mode="manual", two_zone_enabled=two_zone)
+    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-3.0,
+                      dhw_temperature=48.0, buffer_tank_temperature=45.0)
+    return float(m.simulate_step(st, 2.0, -3.0).buffer_tank_temperature)
+
+
+_tt_steps = {(z, k): _tt_step(z, k) for z in (False, True) for k in (0.0, 10.0)}
+R.check("single- and two-zone steps: a throttled tank charged at a higher outlet ends cooler",
+        _tt_steps[(False, 0.0)] > _tt_steps[(False, 10.0)] and _tt_steps[(True, 0.0)] > _tt_steps[(True, 10.0)],
+        f"{_tt_steps}")
+
+# The learning store: an unsampled holder writes the pre-change document; a window round-trips; one bad sample empties it.
+_tt_fb = _tt_fl.FlowCurveBias()
+_tt_doc0 = _tt_fb.as_dict()
+_tt_fb.charge_dhw.samples = [9.5, 10.5]
+_tt_back = _tt_fl.FlowCurveBias.from_dict(_tt_fb.as_dict())
+_tt_bad = _tt_fl.FlowCurveBias.from_dict({**_tt_fb.as_dict(), "charge_dhw": [9.5, -0.001]})
+R.check("store: no charge keys until sampled; a window round-trips; an out-of-domain sample empties it to the prior",
+        set(_tt_doc0) == {"bias_k", "samples"} and _tt_back.charge_dhw.samples == [9.5, 10.5]
+        and _tt_back.charge_space.samples == [] and _tt_bad.charge_dhw.samples == [], f"{_tt_fb.as_dict()}")
+
+# The setpoint sweep ranks hot water at the outlet it charges through: an entered ceiling's 10 K prior costs more.
+def _tt_sweep(**options):
+    coord = _tr_coord(None, f"ttsw{len(options)}", **options)
+    coord._thermal_params.dhw_enabled = True
+    coord._prices = [{"total": 1.0}] * 24
+    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]
+
+
+_tt_sw0, _tt_sw1 = _tt_sweep(), _tt_sweep(heat_pump_max_outlet_temp=61.0)
+R.check("setpoint sweep: each setpoint's daily cost is priced at tank + the charging offset",
+        len(_tt_sw0) == len(_tt_sw1) > 0 and all(b > a for a, b in zip(_tt_sw0, _tt_sw1)), f"{_tt_sw0} {_tt_sw1}")
+
+# The min-cost hot-water plan re-reads the taper at the trajectory it produces, not at its first guess.
+from plants import _dhw_ctx as _tt_ctx  # noqa: E402
+_tt_mcm = _tt_model(dhw_enabled=True, max_electrical_power=3.0, charge_offset_dhw_k=10.0, pump_max_outlet_c=55.0)
+_tt_mcp = _tr_dp.DhwPlanner(_tt_mcm, _tr_opt.OptimizationConfig())
+_tt_mcc = _tt_ctx(prices=np.full(12, 1.0), outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_tt_mcm.params,
+                  c_dhw=0.2, p_dhw_max=3.0)
+_tt_mcplan = _tt_mcp._plan_dhw_min_cost(_tt_mcc, 45.0, np.full(12, 60.0), np.zeros(12), np.full(12, 60.0))
+_tt_mct = _tt_mcp._ctx_temps(_tt_mcc, 45.0, np.zeros(12), _tt_mcplan)
+_tt_mclim = _tt_tm.dhw_power_kw(_tt_mcm.params, _tt_mct[:-1], np.full(12, 1e3))
+R.check("min-cost plan: no step buys more than the taper at the tank temperature the plan itself reaches",
+        _tt_mcplan is not None and bool(np.all(np.asarray(_tt_mcplan) <= _tt_mclim + 1e-9)),
+        f"plan {np.round(_tt_mcplan, 3)} limit {np.round(_tt_mclim, 3)} temps {np.round(_tt_mct, 2)}")
+# Falling prices, a 40 C floor and one end target: above the 45 C knee the cheapest step alone cannot
+# carry it (its taper binds), below it the cheapest step does, priced at the COP of the refined trajectory.
+_tt_mcf = np.linspace(1.0, 0.2, 12)
+
+
+def _tt_mcend(end_c):
+    c = _tt_ctx(prices=_tt_mcf, outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_tt_mcm.params, c_dhw=0.2, p_dhw_max=3.0)
+    return np.asarray(_tt_mcp._plan_dhw_min_cost(c, 45.0, np.r_[np.full(11, 40.0), end_c], np.zeros(12), np.full(12, 60.0)))
+
+
+_tt_mc54, _tt_mc53 = _tt_mcend(54.5), _tt_mcend(53.0)
+R.check("min-cost plan: an end target past the knee spreads the charge over the last two steps; one under it "
+        "is one buy in the cheapest step, at the refined trajectory's COP",
+        bool(np.all(_tt_mc54[:10] == 0.0) and np.all(_tt_mc54[10:] > 0.1)
+             and np.all(_tt_mc53[:11] == 0.0) and _tt_mc53[11] > 1.0),
+        f"54.5: {np.round(_tt_mc54, 4)} 53.0: {np.round(_tt_mc53, 4)}")
+
+# D12: no throttling valve -- the space COP ignores the buffer, so the offset changes nothing.
+R.check("D12 valve absent: the unthrottled space COP is the same at every charging offset",
+        len({_tt_model(charge_offset_space_k=k).marginal_cop(-3.0, "buffer", 45.0) for k in (0.0, 5.0, 12.0)}) == 1)
+
 R.section("R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the walks and the valve laws")
 # The batch twin keeps the scalar step's ceilings: a wood tank charged hard at
 # or above its ceiling walks as the scalar walk does, and a zero step moves nothing.
@@ -5289,4 +5558,380 @@ _rh_sp = _tr_params(None, **_TR_PLANTS["one zone, valve"])
 _rh_q = [_tr_vs.single_valve_rates(_rh_sp, 50.0, 24.0, 3.0, -5.0, 0.3, None, 0.25, room_heat_kw=rk)[0] for rk in (None, (0.8, 0.8))]
 R.check("the single-zone valve law draws less from the tank once room heat lowers its curve", _rh_q[1] < _rh_q[0] - 1e-6, f"{_rh_q}")
 
+R.section("R11-OWNER-TWO-TANK-COUPLING-COP P2: the joined tanks' coupling flux")
+from heatpump_optimizer import valve_store as _tc_vs  # noqa: E402
+
+
+def _tc_step(coupled, dt=0.05, **over):
+    """One single-substep two-tank step, pump heat measured at 6 kW, no fire."""
+    p = _hm_tm.ThermalParameters(
+        mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
+        topology_layout_override="two_tank_4way", wood_tank_volume=500.0,
+        tank_coupling="joined" if coupled else None, pump_inlet="joining_pipe", **over)
+    m = _hm_tm.ThermalModel(p)
+    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=30.0)
+    o = m.simulate_step(s, 2.0, 0.0, dt_hours=dt, measured_heat_kw=6.0)
+    c_buf, c_w = _tc_vs.buffer_capacity(p), p.wood_tank_thermal_mass
+    d_e = c_buf * (o.buffer_tank_temperature - 45.0) + c_w * (o.wood_tank_temperature - 30.0)
+    loss = (p.buffer_tank_heat_loss_coefficient * (45.0 - p.buffer_room_temp)
+            + p.wood_tank_heat_loss_coefficient * (30.0 - p.tank_room_temp)) * dt
+    return o, d_e - (6.0 * dt - m._step_emitter_kwh - loss)
+
+
+_tc_sep, _tc_sep_res = _tc_step(False)
+_tc_join, _tc_join_res = _tc_step(True)
+R.check("(a) joined, pump on, no fire: the wood tank warms where separate tanks let it only cool",
+        _tc_join.wood_tank_temperature > 30.0 > _tc_sep.wood_tank_temperature
+        and _tc_join.buffer_tank_temperature < _tc_sep.buffer_tank_temperature,
+        f"wood {_tc_sep.wood_tank_temperature:.4f} -> {_tc_join.wood_tank_temperature:.4f}")
+R.check("(a) joined: stored energy changes by pump heat minus delivery minus losses, to 1e-6",
+        abs(_tc_join_res) < 1e-6 and abs(_tc_sep_res) < 1e-6, f"{_tc_join_res!r} {_tc_sep_res!r}")
+_tc_q = _tc_vs.coupling_flux_kw(6.0, 45.0, 30.0, 0.0, 0.5, (0.2, 0.6), 0.25)
+R.check("coupling flux: phi of the pump's flow across the outlet's lead, capped at the tanks' equilibrium; "
+        "none against a hotter wood tank or with no pump heat (cooling, off)",
+        _tc_q == min(0.5 * 6.0 / _tc_vs.COUPLING_SPREAD_PRIOR_K * 15.0, 0.2 * 0.6 / 0.8 * 15.0 / 0.25)
+        and _tc_vs.coupling_flux_kw(6.0, 45.0, 30.0, 0.0, 1.0, (0.2, 0.6), 1.0) == 0.2 * 0.6 / 0.8 * 15.0
+        and _tc_vs.coupling_flux_kw(6.0, 45.0, 50.0, 0.0, 1.0, (0.2, 0.6), 1.0) == 0.0
+        and _tc_vs.coupling_flux_kw(-6.0, 45.0, 30.0, 0.0, 1.0, (0.2, 0.6), 1.0) == 0.0
+        and _tc_vs.coupling_flux_kw(6.0, 96.0, 94.9, 0.0, 1.0, (0.2, 0.6), 1.0) < 0.6 * 0.2,
+        f"{_tc_q}")
+
+_cp_p = _hm_tm.ThermalParameters(
+    mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
+    topology_layout_override="two_tank_4way", wood_tank_volume=500.0, tank_coupling="joined",
+    pump_inlet="joining_pipe", coupling_phi=0.3, charge_offset_space_k=20.0)
+_cp_m = _hm_tm.ThermalModel(_cp_p)
+_cp_s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
+_cp_o = _cp_m.simulate_step(_cp_s, 2.0, 0.0, dt_hours=0.05, measured_heat_kw=6.0)
+_cp_args = (_cp_p.wood_tank_thermal_mass, (_cp_o.wood_tank_temperature - 60.0) / 0.05,
+            _cp_p.wood_tank_heat_loss_coefficient * (60.0 - _cp_p.tank_room_temp))
+_cp_tail = (6.0, _tc_vs.COUPLING_SPREAD_PRIOR_K if _cp_p.charge_offset_space_k < _tc_vs.CHARGE_OFFSET_MIN_K
+            else _cp_p.charge_offset_space_k,
+            _tc_vs.charging_outlet_c(45.0, _cp_p.charge_offset_space_k, _cp_p.pump_max_outlet_c), 60.0)
+_cp_hit = _tt_fl.coupling_phi_sample(*_cp_args, _cp_m._step_wood_draw_kw, *_cp_tail)
+_cp_no = _tt_fl.coupling_phi_sample(*_cp_args, 0.0, *_cp_tail)
+R.check("the phi estimator is unbiased on a wood-first fixture",
+        _cp_m._step_wood_draw_kw > 0.0 and _cp_hit is not None and abs(_cp_hit - 0.3) < 1e-9,
+        f"draw {_cp_m._step_wood_draw_kw} sample {_cp_hit}")
+R.check("perturbation: without the wood draw the same sample is off by more than 0.01",
+        _cp_no is not None and abs(_cp_no - 0.3) > 0.01, f"{_cp_no}")
+_cp_sh = _tt_fl.CouplingShare()
+for _cp_x in (0.2, 1.4, 0.3, 0.25):
+    _cp_sh.observe_share(_cp_x)
+_cp_four = _cp_sh.phi()
+_cp_sh.observe_share(0.35)
+_cp_hi = _tt_fl.CouplingShare()
+for _cp_x in (1.5,) * 5:
+    _cp_hi.observe_share(_cp_x)
+_cp_re = _tt_fl.CouplingShare()
+_cp_re.restore(_cp_sh.as_dict())
+_cp_fb = _tt_fl.FlowCurveBias()
+_cp_fb.coupling = _cp_sh
+R.check("CouplingShare: None below 5 samples, the clipped median from 5, and it round-trips",
+        _cp_four is None and abs(_cp_sh.phi() - 0.3) < 1e-9 and _cp_hi.phi() == 1.0
+        and _cp_re.phi() == _cp_sh.phi()
+        and _tt_fl.FlowCurveBias.from_dict(_cp_fb.as_dict()).coupling.phi() == _cp_sh.phi()
+        and _cp_fb.charge_fields((5.0, 5.0))["coupling_phi"] == _cp_sh.phi()
+        and _tt_fl.FlowCurveBias.from_dict({"bias_k": 0.0, "samples": 0}).coupling.phi() is None,
+        f"{_cp_four} {_cp_sh.phi()} {_cp_hi.phi()}")
+_cp_aw = _tt_fl.CouplingShare()
+_cp_aw_first = _cp_aw.advance_wood(0.0, 60.0)
+_cp_aw_in = _cp_aw.advance_wood(1800.0, 61.0)
+_cp_aw_gap = _cp_aw.advance_wood(1800.0 + 3600.0 * _tt_fl.COUPLING_ANCHOR_MAX_H + 1.0, 62.0)
+_cp_aw_edge = _cp_aw.advance_wood(1800.0 + 3600.0 * (2.0 * _tt_fl.COUPLING_ANCHOR_MAX_H) + 1.0, 63.0)
+_cp_aw_none = _cp_aw.advance_wood(1800.0 + 3600.0 * (2.0 * _tt_fl.COUPLING_ANCHOR_MAX_H) + 60.0, None)
+R.check("CouplingShare.advance_wood: a rate within COUPLING_ANCHOR_MAX_H, None on the first reading, past the horizon, "
+        "or on a missing reading; the horizon itself is inside",
+        _cp_aw_first is None and _cp_aw_in == (0.5, 2.0) and _cp_aw_gap is None and _cp_aw.rate is None
+        and _cp_aw_edge is not None and abs(_cp_aw_edge[0] - _tt_fl.COUPLING_ANCHOR_MAX_H) < 1e-9
+        and _cp_aw_none is None and _cp_aw._anchor is None,
+        f"{_cp_aw_first} {_cp_aw_in} {_cp_aw_gap} {_cp_aw_edge} {_cp_aw_none}")
+
+# Each learner's refusal branch, driven: a refused input leaves its holder as it was, never a raise or a guess.
+def _cv_try(fn):
+    """fn()'s value, or the name of the exception it raised (a refusal that raises fails as a value)."""
+    try:
+        return fn()
+    except Exception as err:  # noqa: BLE001 -- the check reports the raise rather than dying on it
+        return type(err).__name__
+
+
+_cv_lo = _tt_fl.ChargeOffset(max_k=25.0)
+for _cv_pair in ((float("nan"), 46.0), (55.0, float("inf")), (None, 46.0), (55.0, None)):
+    _cv_try(lambda pair=_cv_pair: _cv_lo.observe(*pair))
+R.check("ChargeOffset.observe: a missing or non-finite supply or store is no sample",
+        _cv_lo.samples == [], f"{_cv_lo.samples}")
+_cv_rs = {repr(bad): (_tt_fl.ChargeOffset(max_k=25.0), _tt_fl.CouplingShare()) for bad in (None, 3.0, ["x"], [0.2, "y"])}
+for _cv_bad, (_cv_co, _cv_cs) in zip((None, 3.0, ["x"], [0.2, "y"]), _cv_rs.values(), strict=True):
+    _cv_rs[repr(_cv_bad)] = (_cv_try(lambda co=_cv_co, b=_cv_bad: co.restore(b)), _cv_co.samples,
+                             _cv_try(lambda cs=_cv_cs, b=_cv_bad: cs.restore(b)), _cv_cs.samples)
+R.check("ChargeOffset.restore and CouplingShare.restore: a non-iterable or non-numeric stored window loads nothing, "
+        "and does not raise",
+        all(v == (None, [], None, []) for v in _cv_rs.values())
+        and _tt_fl.FlowCurveBias.from_dict({"bias_k": 0.0, "samples": 0, "charge_space": 7, "coupling": ["z"]})
+        .charge_fields((5.0, 10.0)) == {"charge_offset_space_k": 5.0, "charge_offset_dhw_k": 10.0, "coupling_phi": None},
+        f"{_cv_rs}")
+# The learners' bounds, as values: a mutation-survivor set (PR #4333) that the checks above, all written against
+# the module's own constants, could not see.
+_cv_fb = _tt_fl.FlowCurveBias()
+for _cv_i in range(5):
+    _cv_fb.charge_space.observe(70.0, 50.0)
+    _cv_fb.charge_dhw.observe(85.0, 50.0)
+_cv_neg = _tt_fl.ChargeOffset(max_k=25.0)
+for _cv_i in range(5):
+    _cv_neg.observe(47.0, 50.0)
+R.check("ChargeOffset.offset_k: a learned space offset is held at 15 K and a hot-water one at 25 K (a 20 K and a "
+        "35 K median), and a supply under its store learns 0, never a negative offset",
+        _cv_fb.charge_fields((5.0, 10.0))["charge_offset_space_k"] == 15.0
+        and _cv_fb.charge_fields((5.0, 10.0))["charge_offset_dhw_k"] == 25.0 and _cv_neg.offset_k(5.0) == 0.0,
+        f"{_cv_fb.charge_fields((5.0, 10.0))} {_cv_neg.offset_k(5.0)}")
+_cv_band = _tt_fl.ChargeOffset(max_k=25.0)
+_cv_band.observe(58.0, 50.0, ceiling_c=60.0)
+_cv_band_in = _tt_fl.ChargeOffset(max_k=25.0)
+_cv_band_in.observe(57.9, 50.0, ceiling_c=60.0)
+R.check("ChargeOffset.observe: a supply exactly CHARGE_CEILING_BAND_K under the ceiling is held there, no sample; "
+        "null: 0.1 K further under is one",
+        _cv_band.samples == [] and len(_cv_band_in.samples) == 1, f"{_cv_band.samples} {_cv_band_in.samples}")
+_cv_aw = _tt_fl.CouplingShare()
+_cv_aw.advance_wood(0.0, 60.0)
+_cv_aw_same = _cv_try(lambda: _cv_aw.advance_wood(0.0, 61.0))
+_cv_aw.advance_wood(600.0, 61.0)
+_cv_aw_90 = _cv_aw.advance_wood(600.0 + 5400.0, 62.0)
+_cv_aw.advance_wood(7200.0, 62.0)
+_cv_aw_45 = _cv_aw.advance_wood(7200.0 + 2700.0, 63.0)
+R.check("CouplingShare.advance_wood: a second reading at the same instant is no rate (no division by a zero "
+        "interval), and a 90-minute gap anchors none; null: a 45-minute gap does",
+        _cv_aw_same is None and _cv_aw_90 is None and _cv_aw_45 == (0.75, 4.0 / 3.0),
+        f"{_cv_aw_same} {_cv_aw_90} {_cv_aw_45}")
+_cv_os = _tt_fl.CouplingShare()
+_cv_os_r = [_cv_try(lambda x=x: _cv_os.observe_share(x)) for x in (float("nan"), None, float("inf"))]
+_cv_os.observe_share(0.4)
+R.check("CouplingShare.observe_share: a missing or non-finite sample is none and does not raise; null: 0.4 is one",
+        _cv_os_r == [None, None, None] and _cv_os.samples == [0.4], f"{_cv_os_r} {_cv_os.samples}")
+_cv_ok = (_cp_p.wood_tank_thermal_mass, 2.0, 0.1, 0.0, 6.0, 5.0, 50.0, 40.0)
+_cv_phi = {name: _cv_try(lambda a=args: _tt_fl.coupling_phi_sample(*a)) for name, args in (
+    ("ok", _cv_ok), ("nan rate", _cv_ok[:1] + (float("nan"),) + _cv_ok[2:]),
+    ("inf store", (float("inf"),) + _cv_ok[1:]), ("outlet under wood", _cv_ok[:6] + (38.0, 40.0)),
+    ("outlet at wood", _cv_ok[:6] + (40.0, 40.0)), ("no pump heat", _cv_ok[:4] + (0.0,) + _cv_ok[5:]))}
+R.check("coupling_phi_sample: a non-finite input, an outlet not above the wood tank and no pump heat give None; "
+        "a sound interval its share",
+        _cv_phi["ok"] == (_cp_p.wood_tank_thermal_mass * 2.0 + 0.1) / (6.0 / 5.0 * 10.0)
+        and all(_cv_phi[k] is None for k in ("nan rate", "inf store", "outlet under wood", "outlet at wood",
+                                             "no pump heat")), f"{_cv_phi}")
+_cv_rate = (0.05, (_cp_o.wood_tank_temperature - 60.0) / 0.05)
+_cv_cs = {name: _cv_try(lambda p=p, s=s: _tt_fl.coupling_sample(p, _hm_tm.ThermalModel(p), s, 2.0, 6.0, _cv_rate))
+          for name, p, s in (("joined", _cp_p, _cp_s), ("separate", replace(_cp_p, tank_coupling="separate"), _cp_s),
+                             ("no wood reading", _cp_p, replace(_cp_s, wood_tank_temperature=None)))}
+R.check("coupling_sample: separate tanks or no wood-tank reading give None; joined tanks with a reading sample",
+        isinstance(_cv_cs["joined"], float) and np.isfinite(_cv_cs["joined"])
+        and _cv_cs["separate"] is None and _cv_cs["no wood reading"] is None, f"{_cv_cs}")
+_cv_fb = _tt_fl.FlowCurveBias()
+_cv_fold = _cv_try(lambda: _cv_fb.fold_charge(0.0, 0.25, 40.0, None, None))
+_cv_fb.observe(float("nan"), 40.0)
+_cv_fb.observe(45.0, float("inf"))
+R.check("fold_charge with no supply reading this cycle, and a non-finite bias pair, fold nothing",
+        (_cv_fold, _cv_fb.charge_space.samples, _cv_fb.samples, _cv_fb.bias_k) == (None, [], 0, 0.0),
+        f"{_cv_fold} {_cv_fb.charge_space.samples} {_cv_fb.samples} {_cv_fb.bias_k}")
+_cv_st = _tt_fl.FlowCurveBias()
+_cv_st.charge_space.samples = [4.5, 5.25]
+R.check("store: a sampled space offset is written under charge_space and reads back",
+        _cv_st.as_dict() == {"bias_k": 0.0, "samples": 0, "charge_space": [4.5, 5.25]}
+        and _tt_fl.FlowCurveBias.from_dict(_cv_st.as_dict()).charge_space.samples == [4.5, 5.25],
+        f"{_cv_st.as_dict()}")
+
+R.section("R11-OWNER-TWO-TANK-COUPLING-COP P2: D12 rows of the coupling (layout, plumbing, pump off, fire, batch twin)")
+
+
+def _tc_traj(layout, answers, ext=None, batch=False):
+    """A 12-step two-zone trajectory: (buffer, wood) rows, the scalar path or the batch twin's three rows."""
+    p = _hm_tm.ThermalParameters(
+        mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True,
+        wood_tank_configured=layout == "two_tank_4way", topology_layout_override=layout,
+        wood_tank_volume=500.0, charge_offset_space_k=4.0, **answers)
+    m = _hm_tm.ThermalModel(p)
+    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0,
+                            wood_tank_temperature=30.0 if layout == "two_tank_4way" else None)
+    w = _hm_tm.WeatherSeries(outdoor_temps=np.full(12, -3.0), external_heat_kw=ext)
+    rows = np.array([[2.0, 0.0, 3.0, 1.5] * 3, [1.0] * 12, [0.0] * 12])
+    if batch:
+        b = m.simulate_trajectory_batch(s, rows, w)
+        return [(b["buffer"][r], b["wood"][r] if b.get("wood") is not None else None) for r in range(3)]
+    return [(t[4], t[6]) for t in (m.simulate_trajectory(s, rows[r], w) for r in range(3))]
+
+
+def _tc_same(a, b):
+    return all(np.array_equal(x[0], y[0]) and (x[1] is None and y[1] is None or np.array_equal(x[1], y[1]))
+               for x, y in zip(a, b, strict=True))
+
+
+_TC_J = {"tank_coupling": "joined", "pump_inlet": "joining_pipe"}
+for _tc_lay in ("single_tank_valve", "valve_upper_direct_slab"):
+    R.check(f"D12 layout {_tc_lay}: joined answers move nothing (no wood tank, no coupling)",
+            _tc_same(_tc_traj(_tc_lay, _TC_J), _tc_traj(_tc_lay, {})))
+R.check("D12 two_tank_4way, separate tanks or the inlet at the buffer's bottom: bit for bit the unanswered plan",
+        _tc_same(_tc_traj("two_tank_4way", {"tank_coupling": "separate", "pump_inlet": "joining_pipe"}),
+                 _tc_traj("two_tank_4way", {}))
+        and _tc_same(_tc_traj("two_tank_4way", {"tank_coupling": "joined", "pump_inlet": "buffer_bottom"}),
+                     _tc_traj("two_tank_4way", {})))
+_tc_jt, _tc_jb = _tc_traj("two_tank_4way", _TC_J), _tc_traj("two_tank_4way", _TC_J, batch=True)
+_tc_un = _tc_traj("two_tank_4way", {})
+R.check("D12 joined: the pump-on rows warm the wood tank, the pump-off row is the unanswered plan bit for bit",
+        _tc_jt[0][1][-1] > _tc_un[0][1][-1] and _tc_jt[1][1][-1] > _tc_un[1][1][-1] and _tc_same(_tc_jt[2:], _tc_un[2:]),
+        f"{_tc_jt[0][1][-1]:.3f} vs {_tc_un[0][1][-1]:.3f}")
+R.check("D12 joined: the batch twin is the scalar step bit for bit, every row", _tc_same(_tc_jt, _tc_jb))
+_tc_fire = np.array([0, 0, 0, 0, 5, 5, 5, 0, 0, 0, 0, 0.0])
+R.check("D12 joined with a fire: the batch twin still equals the scalar step, and the fire adds to the coupling",
+        _tc_same(_tc_traj("two_tank_4way", _TC_J, _tc_fire), _tc_traj("two_tank_4way", _TC_J, _tc_fire, batch=True))
+        and _tc_traj("two_tank_4way", _TC_J, _tc_fire)[0][1][-1] > _tc_jt[0][1][-1])
+
+
+_tc_pm = _hm_tm.ThermalModel(_hm_tm.ThermalParameters(
+    mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
+    topology_layout_override="two_tank_4way", wood_tank_volume=500.0))
+_tc_ps = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                             buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
+_tc_pm.simulate_step(_tc_ps, 2.0, 0.0, dt_hours=0.05)
+_tc_d1 = (_tc_pm._step_wood_draw_kw, _tc_pm._step_wood_loss_kw)
+_tc_pm.simulate_step(_hm_tm.replace(_tc_ps, wood_tank_temperature=None), 2.0, 0.0, dt_hours=0.05)
+R.check("the step's wood draw and loss (the coupling estimator's inputs) clear on a step without the wood tank",
+        _tc_d1[0] > 0.0 and _tc_d1[1] > 0.0 and (_tc_pm._step_wood_draw_kw, _tc_pm._step_wood_loss_kw) == (0.0, 0.0),
+        f"{_tc_d1}")
+
+
+_tc_bad = _hm_tm.ThermalParameters.from_config({"tank_coupling": "bogus", "pump_inlet": 1.0})
+R.check("an unknown plumbing answer is dropped to None (unanswered: separate tanks), never carried",
+        (_tc_bad.tank_coupling, _tc_bad.pump_inlet) == (None, None))
+
+
+from heatpump_optimizer import flow_lift as _tc_fl  # noqa: E402
+from types import SimpleNamespace as _TcNs  # noqa: E402
+
+
+def _tc_fold(heating, share=0.0):
+    """fold_coupling on a joined wood-first plant with a closed interval's rate: the samples it took."""
+    b = _tc_fl.FlowCurveBias()
+    b.coupling.rate = (0.05, 1.0)
+    p = _hm_tm.ThermalParameters(
+        mixing_valve_mode="manual", buffer_tank_volume=200.0, two_zone_enabled=True, wood_tank_configured=True,
+        topology_layout_override="two_tank_4way", wood_tank_volume=500.0, tank_coupling="joined",
+        pump_inlet="joining_pipe", charge_offset_space_k=20.0)
+    st = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                             buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
+    b.fold_coupling(share, 0.2, (p, _hm_tm.ThermalModel(p)), st, 2.0, 6.0, _TcNs(heating=lambda: heating))
+    return b.coupling.samples
+
+
+R.check("fold_coupling samples a space interval with the detector idle, and nothing while it heats or past the share",
+        len(_tc_fold(False)) == 1 and _tc_fold(True) == [] and _tc_fold(False, share=0.5) == [],
+        f"{_tc_fold(False)}")
+
+
+R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the published heat price at the charging outlet")
+import numpy as _hpo_np  # noqa: E402
+from heatpump_optimizer import dhw_planner as _hpo_dp, heat_price as _hpo_hp  # noqa: E402
+from heatpump_optimizer import optimizer as _hpo_opt, thermal_model as _hpo_tm  # noqa: E402
+
+
+def _hpo_model(**over):
+    p = _hpo_tm.ThermalParameters()
+    for k, v in over.items():
+        setattr(p, k, v)
+    return _hpo_tm.ThermalModel(p)
+
+
+# (h) r2-n2: the published hot-water heat price follows the planner's profile, at tank + offset.
+_hpo_hpm = _hpo_model(dhw_enabled=True, charge_offset_dhw_k=8.0)
+_hpo_hpt = _hpo_np.array([40.0, 45.0, 50.0, 55.0])
+_hpo_dpl = _hpo_dp.DhwPlanner(_hpo_hpm, _hpo_opt.OptimizationConfig(horizon_hours=1, time_step_minutes=15))
+_hpo_hpc = _hpo_hp.dhw_cops(_hpo_dpl, _hpo_np.full(4, -3.0), None, _hpo_hpt, None)
+R.check("(h) r2-n2: heat_price.dhw_cops equals marginal_cop('dhw', T) at each step's tank temperature",
+        _hpo_hpc == [float(_hpo_hpm.marginal_cop(-3.0, "dhw", float(t))) for t in _hpo_hpt]
+        and _hpo_hpc[0] < float(_hpo_hpm.compute_cop_dhw(-3.0, 40.0)), f"{_hpo_hpc}")
+_hpo_spm = _hpo_model(cop_flow_carnot=True, charge_offset_space_k=6.0, mixing_valve_mode="manual")
+_hpo_spc = _hpo_hp.space_cops(_hpo_spm, _hpo_np.full(3, -3.0), [None] * 3, _hpo_np.array([35.0, 40.0, 45.0]))
+R.check("heat price: the published space COP behind a throttling valve is the steps' marginal_cop('buffer', tank)",
+        _hpo_spc == [_hpo_spm.marginal_cop(-3.0, "buffer", t) for t in (35.0, 40.0, 45.0)]
+        and _hpo_spc[1] < _hpo_spm.compute_cop(-3.0, flow_temp=40.0), f"{_hpo_spc}")
+R.check("marginal_cop: a building-mass store with a temperature, or the buffer with none, prices at the plain curve",
+        _hpo_spm.marginal_cop(-3.0, "slab", 45.0) == _hpo_spm.compute_cop(-3.0)
+        == _hpo_spm.marginal_cop(-3.0, "buffer", None) != _hpo_spm.marginal_cop(-3.0, "buffer", 45.0))
+
+
+R.section("R11-OWNER-TWO-TANK-COUPLING-COP: the coupling and charge laws at their bounds")
+# The offset's floor is 0.5 K inclusive; the spread prior where none is learned is 5 K.
+_kb_q = _tc_vs.coupling_flux_kw(1.0, 45.0, 30.0, 0.5, 0.1, (100.0, 100.0), 1.0)
+_kb_p = _tc_vs.coupling_flux_kw(1.0, 45.0, 30.0, 0.0, 0.1, (100.0, 100.0), 1.0)
+R.check("charging offset: 0.5 K charges at store + 0.5 with that spread; under it the store and the 5 K prior",
+        (_tc_vs.charging_outlet_c(45.0, 0.5), _tc_vs.charging_outlet_c(45.0, 0.49)) == (45.5, 45.0)
+        and abs(_kb_q - 0.1 * 1.0 / 0.5 * 15.5) < 1e-12 and abs(_kb_p - 0.1 * 1.0 / 5.0 * 15.0) < 1e-12,
+        f"{_kb_q} {_kb_p}")
+# Scalar and batch paths of the coupling flux agree row by row, each bound binding on some row.
+_kb_rows = ((6.0, 45.0, 30.0, 1.0), (6.0, 45.0, 50.0, 1.0), (6.0, 96.0, 94.9, 1.0), (60.0, 45.0, 30.0, 0.05),
+            (0.5, 45.0, 30.0, 1.0))
+_kb_one = [_tc_vs.coupling_flux_kw(q, b, w, 0.0, 1.0, (0.2, 0.6), dt) for q, b, w, dt in _kb_rows]
+_kb_arr = [_tc_vs.coupling_flux_kw(_hpo_np.array([q]), _hpo_np.array([b]), _hpo_np.array([w]), 0.0, 1.0,
+                                   (0.2, 0.6), dt)[0] for q, b, w, dt in _kb_rows]
+_kb_mix = _tc_vs.coupling_flux_kw(_hpo_np.array([6.0, 0.5]), 45.0, 30.0, 0.0, 1.0, (0.2, 0.6), 1.0)
+R.check("coupling flux: the batch rows equal the scalar step's builtin floats (none, room, equilibrium, flux bound); "
+        "an array of pump heat against one wood reading stays elementwise",
+        all(type(x) is float for x in _kb_one) and _kb_arr == _kb_one and _kb_one[1] == 0.0
+        and len(set(_kb_one)) == len(_kb_one) and list(_kb_mix) == [_kb_one[0], _kb_one[4]], f"{_kb_one} {_kb_arr}")
+R.check("wood_coupling_kw: a missing pump heat, buffer or wood reading gives None on a joined two-tank plant",
+        isinstance(_tc_vs.wood_coupling_kw(_cp_p, 6.0, 45.0, 30.0, 0.25), float)
+        and all(_tc_vs.wood_coupling_kw(_cp_p, *a, 0.25) is None
+                for a in ((None, 45.0, 30.0), (6.0, None, 30.0), (6.0, 45.0, None))))
+R.check("dhw_heat_cap_kw: an offset of 0.5 K tapers, no ceiling tapers nothing, a tank above the ceiling takes 0",
+        _tc_vs.dhw_heat_cap_kw(4.0, 50.0, 0.5, 55.0) == 40.0 and _tc_vs.dhw_heat_cap_kw(4.0, 50.0, 5.0, None) is None
+        and _tc_vs.dhw_heat_cap_kw(4.0, 60.0, 5.0, 55.0) == 0.0)
+# The persisted windows' inclusive bounds, and the share's [0, 1] on its own field.
+_kb_co = _tt_fl.ChargeOffset(10.0)
+_kb_co.restore([0.0, _tt_fl.FLOW_SUPPLY_MAX_C])
+_kb_cs = _tt_fl.CouplingShare()
+_kb_cs.restore([0.0, 1.0])
+R.check("restore keeps samples on the inclusive bounds; a share window above 1 reads its clip",
+        _kb_co.samples == [0.0, 75.0] and _kb_cs.samples == [0.0, 1.0]
+        and _tt_fl.CouplingShare(samples=[1.4] * 5).phi() == 1.0, f"{_kb_co.samples} {_kb_cs.samples}")
+
+
+def _kb_fold(share, limit, buffer_c, tank_c, supply=45.0):
+    """fold_charge at one supply: the (space, hot-water) samples it took."""
+    b = _tt_fl.FlowCurveBias()
+    b.observe_temps(supply)
+    b.fold_charge(share, limit, buffer_c, tank_c, None)
+    return b.charge_space.samples, b.charge_dhw.samples
+
+
+R.check("fold_charge: a share at the limit samples space, at 1 - limit hot water; a supply equal to the store none",
+        _kb_fold(0.25, 0.25, 40.0, None) == ([5.0], []) and _kb_fold(0.75, 0.25, None, 40.0) == ([], [5.0])
+        and _kb_fold(0.0, 0.25, 45.0, None) == ([], []) and _kb_fold(1.0, 0.25, None, 45.0) == ([], []))
+R.check("fold_coupling: a share at the limit is a space interval and samples", len(_tc_fold(False, share=0.2)) == 1)
+from copy import copy as _kb_copy  # noqa: E402
+_kb_cp = replace(_cp_p, charge_offset_space_k=0.5)
+_kb_m = _hm_tm.ThermalModel(_kb_cp)
+_kb_pr = _kb_copy(_kb_m)
+_kb_st = replace(_cp_s, wood_tank_temperature=40.0)
+_kb_pr.simulate_step(_kb_st, 2.0, _kb_st.outdoor_temperature, dt_hours=0.05, measured_heat_kw=6.0)
+_kb_smp = _tt_fl.coupling_sample(_kb_cp, _kb_m, _kb_st, 2.0, 6.0, _cv_rate)
+R.check("coupling_sample: an offset of exactly 0.5 K is the learned spread, not the prior",
+        isinstance(_kb_smp, float) and _kb_smp == _tt_fl.coupling_phi_sample(
+            _kb_cp.wood_tank_thermal_mass, _cv_rate[1], _kb_pr._step_wood_loss_kw, _kb_pr._step_wood_draw_kw, 6.0,
+            0.5, 45.5, 40.0), f"{_kb_smp}")
+# The hot-water taper and the pump's heat now.
+_kb_tp = _hm_tm.ThermalParameters(dhw_enabled=True, pump_max_outlet_c=55.0, charge_offset_dhw_k=5.0)
+_kb_tm = _hm_tm.ThermalModel(_kb_tp)
+_kb_cap = _hm_tm.dhw_cap_per_cop_kw(_kb_tp, 54.0)
+R.check("dhw_added_power_kw: asking past the taper buys the taper; a step already past it buys nothing",
+        _hm_tm.dhw_added_power_kw(_kb_tp, 54.0, 0.0, 100.0) == _hm_tm.dhw_added_power_kw(_kb_tp, 54.0, 0.0, _kb_cap)
+        > _hm_tm.dhw_added_power_kw(_kb_tp, 54.0, 0.0, 0.5 * _kb_cap)
+        and abs(_hm_tm.dhw_added_power_kw(_kb_tp, 54.0, _kb_tp.max_electrical_power, 1.0)) < 1e-9)
+R.check("pump_heat_now_kw: the meter's reading wins; neither reading is None",
+        _hm_tm.pump_heat_now_kw(_kb_tm, 7.0, 0.0, 2.0) == 7.0 and _hm_tm.pump_heat_now_kw(_kb_tm, None, 0.0, None) is None
+        and _hm_tm.pump_heat_now_kw(_kb_tm, None, 0.0, 2.0) != 7.0)
+R.check("simulate_dhw_step: a zero-length step under the outlet ceiling does not raise and leaves the tank",
+        _kb_tm.simulate_dhw_step(50.0, 2.0, 0.0, dt_hours=0.0, draw_power=0.0) == 50.0)
+
+
 sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 5d5d13c81e..42a1b84797 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -1923,6 +1923,18 @@ R.check(
     and _hdr_start_price(True)[0] == 0.0 and _hdr_start_price(True)[1] == 2.0,
     f"{_hdr_start_price(False)[:14]}",
 )
+_hdr_cap_rig = _hdr_rig(start=2.0)
+_hdr_cap_rig.planner.model.params.pump_max_outlet_c = 55.0  # R11-OWNER-TWO-TANK-COUPLING-COP: knee 45 C at the 10 K prior
+_hdr_cap_rig.planner.model.params.charge_offset_dhw_k = 10.0
+_hdr_cap = _hdr_dc._StoreProgram(_hdr_cap_rig.planner, _hdr_cap_rig.ctx, _hdr_p_plan, _hdr_cap_rig.tank,
+                                 (np.full(_HDR_N, 45.0), np.full(_HDR_N, 55.0)), None, _hdr_q_space)
+_hdr_cap_r = [float(_hdr_cap._rise(0, t, 4.8)) for t in (40.0, 50.0, 55.0)]
+R.check(
+    "R11-OWNER-TWO-TANK-COUPLING-COP: the store program's step rises through the charging law: full below "
+    "the knee, tapered past it, nothing at the pump's ceiling",
+    _hdr_cap_r[0] > _hdr_cap_r[1] > 0.0 == _hdr_cap_r[2],
+    f"{_hdr_cap_r}",
+)
 # A tank that starts over its ceiling coasts: the ceiling binds a charging
 # step only. A fill needs room: a tank already at its mark is not filled.
 _hdr_h_plan = np.zeros(_HDR_N)
diff --git a/tests/features_surface.py b/tests/features_surface.py
index aac5d57e30..82bd613b46 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -6877,6 +6877,58 @@ R.check(
 )
 
 
+R.section("R11-OWNER-TWO-TANK-COUPLING-COP P2: apply_topology stores the two-tank plumbing answers")
+from heatpump_optimizer import thermal_model as _tc_tm, valve_store as _tc_vs  # noqa: E402
+
+
+def _tc_apply(layout, extra, options=None):
+    """Run handle_apply_topology on one fake entry; return (written options, refusal or None)."""
+    import asyncio as _aio
+    from types import SimpleNamespace as _Ns
+    from heatpump_optimizer import services as _svc
+    from homeassistant.exceptions import ServiceValidationError as _SVE
+    entry = _Ns(entry_id="tc", data={"mixing_valve_mode": "manual", "two_zone_mode": "on",
+                                     "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wt"},
+                options=dict(options or {}))
+    written = []
+    hass = _Ns(config_entries=_Ns(async_update_entry=lambda e, options: written.append(dict(options))))
+    saved = _svc._loaded_entries
+    _svc._loaded_entries = lambda h, target_entry=None: [entry]
+    try:
+        _aio.run(_svc.handle_apply_topology(hass, _Ns(data={"layout": layout, **extra})))
+    except _SVE as err:
+        return written, err
+    finally:
+        _svc._loaded_entries = saved
+    return written, None
+
+
+_tc_w, _tc_err = _tc_apply("two_tank_4way", {"tank_coupling": "joined", "pump_inlet": "joining_pipe"})
+R.check("(g) apply_topology stores both answers in the entry options, and the model reads them back",
+        _tc_err is None and _tc_w and _tc_w[-1].get("tank_coupling") == "joined"
+        and _tc_w[-1].get("pump_inlet") == "joining_pipe"
+        and _tc_vs.tanks_coupled(_tc_tm.ThermalParameters.from_config(_tc_w[-1])), f"{_tc_w} {_tc_err!r}")
+_tc_w2, _tc_err2 = _tc_apply("single_tank_valve", {"tank_coupling": "joined"})
+R.check("(g) the plumbing answers are refused outside two_tank_4way, and nothing is written",
+        _tc_err2 is not None and getattr(_tc_err2, "translation_key", None) == "apply_topology_plumbing_layout"
+        and not _tc_w2, f"{_tc_w2} {_tc_err2!r}")
+_tc_w3, _tc_err3 = _tc_apply("two_tank_4way", {}, options={"topology_layout": "two_tank_4way"})
+R.check("(g) null control: a save naming no plumbing answer writes no plumbing key; the model reads separate tanks",
+        _tc_err3 is None and _tc_w3 and "tank_coupling" not in _tc_w3[-1] and "pump_inlet" not in _tc_w3[-1]
+        and not _tc_vs.tanks_coupled(_tc_tm.ThermalParameters.from_config(_tc_w3[-1])), f"{_tc_w3} {_tc_err3!r}")
+from heatpump_optimizer import topology as _tc_topo  # noqa: E402
+
+_TC_CFG = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_furnace_enabled": True,
+           "wood_tank_top_entity": "sensor.wt", "topology_layout": "two_tank_4way"}
+R.check("process view: the coupling template reads the stored answers; unanswered it is P1's typical separate tanks",
+        _tc_topo.describe_setup(_TC_CFG)["plant"]["templates"]["coupling"] == {"tanks": "separate", "typical": True}
+        and _tc_topo.describe_setup({**_TC_CFG, "tank_coupling": "joined", "pump_inlet": "joining_pipe"})["plant"][
+            "templates"]["coupling"] == {"tanks": "joined", "typical": False, "inlet": "joining_pipe"})
+_tc_half = _tc_tm.ThermalParameters.from_config({"tank_coupling": "joined", "pump_inlet": "buffer_bottom"})
+R.check("joined tanks with the inlet at the buffer's bottom: no coupling (the inlet gate)",
+        _tc_half.tank_coupling == "joined" and not _tc_vs.tanks_coupled(_tc_half), f"{_tc_half.pump_inlet}")
+
+
 R.section("R11-ROOM-SOURCE-ROLE-SLOTS: room-source roles as setup slots")
 from heatpump_optimizer import topology as _rss_topo  # noqa: E402
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 8a8f2d639f..ce59b86d35 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -70,6 +70,7 @@
 # v10.4.22: masonry heater learns its surface coefficient and decay time. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+config_flow  # R11-OWNER-TWO-TANK-COUPLING-COP P1: thermal_model page gains heat_pump_max_outlet_temp (ADD-ONLY)
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index 2a27783b63..7a5094dbda 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -2852,7 +2852,7 @@
     "config": {
      "custom_value": "True",
      "mode": "'dropdown'",
-     "options": "[{'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_mon', 'label': 'dhw_windows_mon, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_tue', 'label': 'dhw_windows_tue, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_wed', 'label': 'dhw_windows_wed, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_thu', 'label': 'dhw_windows_thu, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_fri', 'label': 'dhw_windows_fri, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sat', 'label': 'dhw_windows_sat, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sun', 'label': 'dhw_windows_sun, Hot water, by_day'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_enabled', 'label': 'peak_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_margin_kw', 'label': 'peak_guard_margin_kw, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'solar_pv/pv_forecast_entities', 'label': 'pv_forecast_entities, Solar panels'}, {'value': 'scenario_savings/scenario_savings_enabled', 'label': 'scenario_savings_enabled, Scenario savings'}, {'value': 'scenario_savings/scenario_source', 'label': 'scenario_source, Scenario savings'}, {'value': 'scenario_savings/scenario_template', 'label': 'scenario_template, Scenario savings'}, {'value': 'scenario_savings/scenario_flat_price', 'label': 'scenario_flat_price, Scenario savings'}, {'value': 'scenario_savings/scenario_scale', 'label': 'scenario_scale, Scenario savings'}, {'value': 'scenario_savings/scenario_offset', 'label': 'scenario_offset, Scenario savings'}, {'value': 'scenario_savings/scenario_entity', 'label': 'scenario_entity, Scenario savings'}, {'value': 'scenario_savings/scenario_currency_factor', 'label': 'scenario_currency_factor, Scenario savings'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/valve_outlet_temp_entity', 'label': 'valve_outlet_temp_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_top_entity', 'label': 'wood_tank_top_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_bottom_entity', 'label': 'wood_tank_bottom_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_volume', 'label': 'wood_tank_volume, Heating system and heat storage, wood'}, {'value': 'building/dhw_wood_coil_enabled', 'label': 'dhw_wood_coil_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_detection_enabled', 'label': 'external_heat_detection_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_entity', 'label': 'external_heat_entity, Heating system and heat storage, wood'}, {'value': 'building/external_heat_min_rise', 'label': 'external_heat_min_rise, Heating system and heat storage, wood'}, {'value': 'building/external_heat_decay_minutes', 'label': 'external_heat_decay_minutes, Heating system and heat storage, wood'}, {'value': 'building/wood_type', 'label': 'wood_type, Heating system and heat storage, wood'}, {'value': 'building/wood_packing', 'label': 'wood_packing, Heating system and heat storage, wood'}, {'value': 'building/wood_price_sek_m3', 'label': 'wood_price_sek_m3, Heating system and heat storage, wood'}, {'value': 'building/wood_furnace_efficiency', 'label': 'wood_furnace_efficiency, Heating system and heat storage, wood'}, {'value': 'building/wood_lighting_lead_minutes', 'label': 'wood_lighting_lead_minutes, Heating system and heat storage, wood'}, {'value': 'building/hybrid_source_enabled', 'label': 'hybrid_source_enabled, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_cost', 'label': 'hybrid_source_cost, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_cost_entity', 'label': 'hybrid_source_cost_entity, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_availability_entity', 'label': 'hybrid_source_availability_entity, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_capacity_kw', 'label': 'hybrid_source_capacity_kw, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_hold_temp', 'label': 'hybrid_source_hold_temp, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_design_spread', 'label': 'hybrid_source_design_spread, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_owns_dhw', 'label': 'hybrid_source_owns_dhw, Heating system and heat storage, hybrid'}, {'value': 'building/room_source_a_kind', 'label': 'room_source_a_kind, Heating system and heat storage, room_source'}, {'value': 'building/room_source_b_kind', 'label': 'room_source_b_kind, Heating system and heat storage, room_source'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model/cop_learning_enabled', 'label': 'cop_learning_enabled, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/frost_hold', 'label': 'frost_hold, Sensors and entities, indoor'}, {'value': 'entities/frost_hold_below_c', 'label': 'frost_hold_below_c, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_entity', 'label': 'heat_pump_cop_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_source', 'label': 'heat_pump_cop_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_sees_dhw', 'label': 'heat_pump_cop_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/no_cooling_circuit', 'label': 'no_cooling_circuit, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/curve_learning_enabled', 'label': 'curve_learning_enabled, Advanced learning features, model'}]"
+     "options": "[{'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_mon', 'label': 'dhw_windows_mon, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_tue', 'label': 'dhw_windows_tue, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_wed', 'label': 'dhw_windows_wed, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_thu', 'label': 'dhw_windows_thu, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_fri', 'label': 'dhw_windows_fri, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sat', 'label': 'dhw_windows_sat, Hot water, by_day'}, {'value': 'hot_water/dhw_windows_sun', 'label': 'dhw_windows_sun, Hot water, by_day'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_enabled', 'label': 'peak_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/peak_guard_margin_kw', 'label': 'peak_guard_margin_kw, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'solar_pv/pv_forecast_entities', 'label': 'pv_forecast_entities, Solar panels'}, {'value': 'scenario_savings/scenario_savings_enabled', 'label': 'scenario_savings_enabled, Scenario savings'}, {'value': 'scenario_savings/scenario_source', 'label': 'scenario_source, Scenario savings'}, {'value': 'scenario_savings/scenario_template', 'label': 'scenario_template, Scenario savings'}, {'value': 'scenario_savings/scenario_flat_price', 'label': 'scenario_flat_price, Scenario savings'}, {'value': 'scenario_savings/scenario_scale', 'label': 'scenario_scale, Scenario savings'}, {'value': 'scenario_savings/scenario_offset', 'label': 'scenario_offset, Scenario savings'}, {'value': 'scenario_savings/scenario_entity', 'label': 'scenario_entity, Scenario savings'}, {'value': 'scenario_savings/scenario_currency_factor', 'label': 'scenario_currency_factor, Scenario savings'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/valve_outlet_temp_entity', 'label': 'valve_outlet_temp_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_top_entity', 'label': 'wood_tank_top_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_bottom_entity', 'label': 'wood_tank_bottom_entity, Heating system and heat storage, wood'}, {'value': 'building/wood_tank_volume', 'label': 'wood_tank_volume, Heating system and heat storage, wood'}, {'value': 'building/dhw_wood_coil_enabled', 'label': 'dhw_wood_coil_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_detection_enabled', 'label': 'external_heat_detection_enabled, Heating system and heat storage, wood'}, {'value': 'building/external_heat_entity', 'label': 'external_heat_entity, Heating system and heat storage, wood'}, {'value': 'building/external_heat_min_rise', 'label': 'external_heat_min_rise, Heating system and heat storage, wood'}, {'value': 'building/external_heat_decay_minutes', 'label': 'external_heat_decay_minutes, Heating system and heat storage, wood'}, {'value': 'building/wood_type', 'label': 'wood_type, Heating system and heat storage, wood'}, {'value': 'building/wood_packing', 'label': 'wood_packing, Heating system and heat storage, wood'}, {'value': 'building/wood_price_sek_m3', 'label': 'wood_price_sek_m3, Heating system and heat storage, wood'}, {'value': 'building/wood_furnace_efficiency', 'label': 'wood_furnace_efficiency, Heating system and heat storage, wood'}, {'value': 'building/wood_lighting_lead_minutes', 'label': 'wood_lighting_lead_minutes, Heating system and heat storage, wood'}, {'value': 'building/hybrid_source_enabled', 'label': 'hybrid_source_enabled, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_cost', 'label': 'hybrid_source_cost, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_cost_entity', 'label': 'hybrid_source_cost_entity, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_availability_entity', 'label': 'hybrid_source_availability_entity, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_capacity_kw', 'label': 'hybrid_source_capacity_kw, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_hold_temp', 'label': 'hybrid_source_hold_temp, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_design_spread', 'label': 'hybrid_source_design_spread, Heating system and heat storage, hybrid'}, {'value': 'building/hybrid_source_owns_dhw', 'label': 'hybrid_source_owns_dhw, Heating system and heat storage, hybrid'}, {'value': 'building/room_source_a_kind', 'label': 'room_source_a_kind, Heating system and heat storage, room_source'}, {'value': 'building/room_source_b_kind', 'label': 'room_source_b_kind, Heating system and heat storage, room_source'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_outlet_temp', 'label': 'heat_pump_max_outlet_temp, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model/cop_learning_enabled', 'label': 'cop_learning_enabled, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/frost_hold', 'label': 'frost_hold, Sensors and entities, indoor'}, {'value': 'entities/frost_hold_below_c', 'label': 'frost_hold_below_c, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_entity', 'label': 'heat_pump_cop_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_source', 'label': 'heat_pump_cop_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_sees_dhw', 'label': 'heat_pump_cop_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/no_cooling_circuit', 'label': 'no_cooling_circuit, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/curve_learning_enabled', 'label': 'curve_learning_enabled, Advanced learning features, model'}]"
     },
     "default": null,
     "required": "Optional",
@@ -4207,6 +4207,18 @@
     "required": "Optional",
     "selector": "NumberSelector"
    },
+   "heat_pump_max_outlet_temp": {
+    "config": {
+     "max": "85",
+     "min": "40",
+     "mode": "'box'",
+     "step": "'any'",
+     "unit_of_measurement": "'\u00b0C'"
+    },
+    "default": null,
+    "required": "Optional",
+    "selector": "NumberSelector"
+   },
    "heat_pump_max_power": {
     "config": {
      "max": "20",
@@ -5908,7 +5920,7 @@
    "config": {
     "custom_value": "True",
     "mode": "'dropdown'",
-    "options": "[{'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'solar_pv/pv_forecast_entities', 'label': 'pv_forecast_entities, Solar panels'}, {'value': 'scenario_savings/scenario_savings_enabled', 'label': 'scenario_savings_enabled, Scenario savings'}, {'value': 'scenario_savings/scenario_source', 'label': 'scenario_source, Scenario savings'}, {'value': 'scenario_savings/scenario_template', 'label': 'scenario_template, Scenario savings'}, {'value': 'scenario_savings/scenario_flat_price', 'label': 'scenario_flat_price, Scenario savings'}, {'value': 'scenario_savings/scenario_scale', 'label': 'scenario_scale, Scenario savings'}, {'value': 'scenario_savings/scenario_offset', 'label': 'scenario_offset, Scenario savings'}, {'value': 'scenario_savings/scenario_entity', 'label': 'scenario_entity, Scenario savings'}, {'value': 'scenario_savings/scenario_currency_factor', 'label': 'scenario_currency_factor, Scenario savings'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/hybrid_source_enabled', 'label': 'hybrid_source_enabled, Heating system and heat storage, hybrid'}, {'value': 'building/room_source_a_kind', 'label': 'room_source_a_kind, Heating system and heat storage, room_source'}, {'value': 'building/room_source_b_kind', 'label': 'room_source_b_kind, Heating system and heat storage, room_source'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model/cop_learning_enabled', 'label': 'cop_learning_enabled, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_entity', 'label': 'heat_pump_cop_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}]"
+    "options": "[{'value': 'modbus_prefill/modbus_prefill_prefix', 'label': 'modbus_prefill_prefix, Pre-fill from a heat pump device'}, {'value': 'modbus_prefill/prefill_offer', 'label': 'prefill_offer, Pre-fill from a heat pump device'}, {'value': 'comfort/target_temperature', 'label': 'target_temperature, Comfort and temperatures, band'}, {'value': 'comfort/min_temperature', 'label': 'min_temperature, Comfort and temperatures, band'}, {'value': 'comfort/max_temperature', 'label': 'max_temperature, Comfort and temperatures, band'}, {'value': 'comfort/comfort_temp_day', 'label': 'comfort_temp_day, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_night', 'label': 'comfort_temp_night, Comfort and temperatures, schedule'}, {'value': 'comfort/day_start_hour', 'label': 'day_start_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/day_end_hour', 'label': 'day_end_hour, Comfort and temperatures, schedule'}, {'value': 'comfort/comfort_temp_day_weekend', 'label': 'comfort_temp_day_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/comfort_temp_night_weekend', 'label': 'comfort_temp_night_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_start_hour_weekend', 'label': 'day_start_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/day_end_hour_weekend', 'label': 'day_end_hour_weekend, Comfort and temperatures, weekend'}, {'value': 'comfort/holiday_comfort_temp_day', 'label': 'holiday_comfort_temp_day, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_comfort_temp_night', 'label': 'holiday_comfort_temp_night, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_start_hour', 'label': 'holiday_day_start_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/holiday_day_end_hour', 'label': 'holiday_day_end_hour, Comfort and temperatures, holiday'}, {'value': 'comfort/mold_guard_enabled', 'label': 'mold_guard_enabled, Comfort and temperatures, mold'}, {'value': 'comfort/indoor_humidity_entity', 'label': 'indoor_humidity_entity, Comfort and temperatures, mold'}, {'value': 'comfort/thermal_bridge_frsi', 'label': 'thermal_bridge_frsi, Comfort and temperatures, mold'}, {'value': 'comfort/mold_floor_breach_margin', 'label': 'mold_floor_breach_margin, Comfort and temperatures, mold'}, {'value': 'away/away_presence_entity', 'label': 'away_presence_entity, Away and holiday mode'}, {'value': 'away/holiday_calendar_entity', 'label': 'holiday_calendar_entity, Away and holiday mode'}, {'value': 'away/away_temperature', 'label': 'away_temperature, Away and holiday mode'}, {'value': 'away/away_dhw_min_temperature', 'label': 'away_dhw_min_temperature, Away and holiday mode'}, {'value': 'rooms/room_temperature_entities', 'label': 'room_temperature_entities, Room thermometers'}, {'value': 'rooms/room_lift_enabled', 'label': 'room_lift_enabled, Room thermometers'}, {'value': 'hot_water/dhw_schedule_enabled', 'label': 'dhw_schedule_enabled, Hot water, schedule'}, {'value': 'hot_water/dhw_windows', 'label': 'dhw_windows, Hot water, schedule'}, {'value': 'hot_water/holiday_dhw_windows', 'label': 'holiday_dhw_windows, Hot water, schedule'}, {'value': 'hot_water/dhw_windows_by_day', 'label': 'dhw_windows_by_day, Hot water, schedule'}, {'value': 'hot_water/dhw_min_temperature', 'label': 'dhw_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_idle_min_temperature', 'label': 'dhw_idle_min_temperature, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint', 'label': 'dhw_setpoint, Hot water, temperatures'}, {'value': 'hot_water/dhw_setpoint_entity', 'label': 'dhw_setpoint_entity, Hot water, temperatures'}, {'value': 'hot_water/dhw_legionella_enabled', 'label': 'dhw_legionella_enabled, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_temperature', 'label': 'dhw_legionella_temperature, Hot water, legionella'}, {'value': 'hot_water/dhw_legionella_interval_days', 'label': 'dhw_legionella_interval_days, Hot water, legionella'}, {'value': 'hot_water_tank/dhw_tank_volume', 'label': 'dhw_tank_volume, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_daily_consumption', 'label': 'dhw_daily_consumption, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_cooling_rate', 'label': 'dhw_cooling_rate, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/shower_flow_lpm', 'label': 'shower_flow_lpm, Hot water tank and inlet, tank'}, {'value': 'hot_water_tank/dhw_inlet_temp', 'label': 'dhw_inlet_temp, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_seasonal_amplitude', 'label': 'dhw_inlet_seasonal_amplitude, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/dhw_inlet_entity', 'label': 'dhw_inlet_entity, Hot water tank and inlet, inlet'}, {'value': 'hot_water_tank/greywater_recovery_effectiveness', 'label': 'greywater_recovery_effectiveness, Hot water tank and inlet, recovery'}, {'value': 'hot_water_tank/dhw_quantile_targets_enabled', 'label': 'dhw_quantile_targets_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_free_disinfection_enabled', 'label': 'dhw_free_disinfection_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_elastic_legionella_enabled', 'label': 'dhw_elastic_legionella_enabled, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_legionella_min_interval_days', 'label': 'dhw_legionella_min_interval_days, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_switch_entity', 'label': 'dhw_disinfection_switch_entity, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_tank/dhw_disinfection_mode', 'label': 'dhw_disinfection_mode, Hot water tank and inlet, disinfection'}, {'value': 'hot_water_pumps/vvc_pump_entity', 'label': 'vvc_pump_entity, Hot water circulation'}, {'value': 'hot_water_pumps/vvc_lead_minutes', 'label': 'vvc_lead_minutes, Hot water circulation'}, {'value': 'tuning/price_weight', 'label': 'price_weight, Savings vs comfort, weights'}, {'value': 'tuning/comfort_weight', 'label': 'comfort_weight, Savings vs comfort, weights'}, {'value': 'tuning/optimization_interval', 'label': 'optimization_interval, Savings vs comfort, weights'}, {'value': 'tuning/compressor_cycling_cost', 'label': 'compressor_cycling_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_replacement_cost', 'label': 'compressor_replacement_cost, Savings vs comfort, wear'}, {'value': 'tuning/compressor_rated_starts', 'label': 'compressor_rated_starts, Savings vs comfort, wear'}, {'value': 'tuning/wear_autotune_enabled', 'label': 'wear_autotune_enabled, Savings vs comfort, wear'}, {'value': 'tuning/price_risk_lambda', 'label': 'price_risk_lambda, Savings vs comfort, risk'}, {'value': 'tuning/confidence_margins_enabled', 'label': 'confidence_margins_enabled, Savings vs comfort, risk'}, {'value': 'tuning/price_tiles_enabled', 'label': 'price_tiles_enabled, Savings vs comfort, risk'}, {'value': 'grid/peak_tariff_enabled', 'label': 'peak_tariff_enabled, Grid peak tariff'}, {'value': 'grid/peak_tariff_price_per_kw', 'label': 'peak_tariff_price_per_kw, Grid peak tariff'}, {'value': 'grid/peak_tariff_peaks_averaged', 'label': 'peak_tariff_peaks_averaged, Grid peak tariff'}, {'value': 'grid/peak_tariff_window_minutes', 'label': 'peak_tariff_window_minutes, Grid peak tariff'}, {'value': 'grid/peak_tariff_months', 'label': 'peak_tariff_months, Grid peak tariff'}, {'value': 'grid/peak_tariff_hours', 'label': 'peak_tariff_hours, Grid peak tariff'}, {'value': 'grid/peak_tariff_weekdays_only', 'label': 'peak_tariff_weekdays_only, Grid peak tariff'}, {'value': 'grid/peak_tariff_offpeak_factor', 'label': 'peak_tariff_offpeak_factor, Grid peak tariff'}, {'value': 'grid/peak_tariff_distinct_days', 'label': 'peak_tariff_distinct_days, Grid peak tariff'}, {'value': 'grid_fees/dso_product', 'label': 'dso_product, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_mode', 'label': 'grid_fee_mode, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_fixed', 'label': 'grid_fee_fixed, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_rules', 'label': 'grid_fee_rules, Transfer fees and contract'}, {'value': 'grid_fees/grid_fee_entity', 'label': 'grid_fee_entity, Transfer fees and contract'}, {'value': 'grid_fees/contract_fixed_price', 'label': 'contract_fixed_price, Transfer fees and contract'}, {'value': 'grid_connection/main_fuse_amperes', 'label': 'main_fuse_amperes, Fuse and peak guards'}, {'value': 'grid_connection/main_fuse_phases', 'label': 'main_fuse_phases, Fuse and peak guards'}, {'value': 'grid_connection/fuse_guard_enabled', 'label': 'fuse_guard_enabled, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_windows', 'label': 'silent_mode_windows, Fuse and peak guards'}, {'value': 'grid_connection/silent_mode_power_fraction', 'label': 'silent_mode_power_fraction, Fuse and peak guards'}, {'value': 'solar_pv/pv_enabled', 'label': 'pv_enabled, Solar panels'}, {'value': 'solar_pv/pv_peak_kw', 'label': 'pv_peak_kw, Solar panels'}, {'value': 'solar_pv/pv_system_efficiency', 'label': 'pv_system_efficiency, Solar panels'}, {'value': 'solar_pv/pv_export_price', 'label': 'pv_export_price, Solar panels'}, {'value': 'solar_pv/pv_export_price_entity', 'label': 'pv_export_price_entity, Solar panels'}, {'value': 'solar_pv/pv_production_entity', 'label': 'pv_production_entity, Solar panels'}, {'value': 'solar_pv/pv_forecast_entities', 'label': 'pv_forecast_entities, Solar panels'}, {'value': 'scenario_savings/scenario_savings_enabled', 'label': 'scenario_savings_enabled, Scenario savings'}, {'value': 'scenario_savings/scenario_source', 'label': 'scenario_source, Scenario savings'}, {'value': 'scenario_savings/scenario_template', 'label': 'scenario_template, Scenario savings'}, {'value': 'scenario_savings/scenario_flat_price', 'label': 'scenario_flat_price, Scenario savings'}, {'value': 'scenario_savings/scenario_scale', 'label': 'scenario_scale, Scenario savings'}, {'value': 'scenario_savings/scenario_offset', 'label': 'scenario_offset, Scenario savings'}, {'value': 'scenario_savings/scenario_entity', 'label': 'scenario_entity, Scenario savings'}, {'value': 'scenario_savings/scenario_currency_factor', 'label': 'scenario_currency_factor, Scenario savings'}, {'value': 'building/mixing_valve_mode', 'label': 'mixing_valve_mode, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target', 'label': 'mixing_valve_target, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_target_entity', 'label': 'mixing_valve_target_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_entity', 'label': 'mixing_valve_write_entity, Heating system and heat storage, valve'}, {'value': 'building/mixing_valve_write_target_kind', 'label': 'mixing_valve_write_target_kind, Heating system and heat storage, valve'}, {'value': 'building/flow_curve_cop_enabled', 'label': 'flow_curve_cop_enabled, Heating system and heat storage, valve'}, {'value': 'building/buffer_tank_volume', 'label': 'buffer_tank_volume, Heating system and heat storage, buffer'}, {'value': 'building/buffer_max_temperature', 'label': 'buffer_max_temperature, Heating system and heat storage, buffer'}, {'value': 'building/tank_room_temperature', 'label': 'tank_room_temperature, Heating system and heat storage, plant_room'}, {'value': 'building/buffer_room_temp_entity', 'label': 'buffer_room_temp_entity, Heating system and heat storage, plant_room'}, {'value': 'building/dhw_combi_tank_enabled', 'label': 'dhw_combi_tank_enabled, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_tank_type', 'label': 'dhw_combi_tank_type, Heating system and heat storage, combi'}, {'value': 'building/combi_dhw_effectiveness', 'label': 'combi_dhw_effectiveness, Heating system and heat storage, combi'}, {'value': 'building/combi_potable_volume_l', 'label': 'combi_potable_volume_l, Heating system and heat storage, combi'}, {'value': 'building/dhw_combi_legionella_force', 'label': 'dhw_combi_legionella_force, Heating system and heat storage, combi'}, {'value': 'building/wood_furnace_enabled', 'label': 'wood_furnace_enabled, Heating system and heat storage, wood'}, {'value': 'building/hybrid_source_enabled', 'label': 'hybrid_source_enabled, Heating system and heat storage, hybrid'}, {'value': 'building/room_source_a_kind', 'label': 'room_source_a_kind, Heating system and heat storage, room_source'}, {'value': 'building/room_source_b_kind', 'label': 'room_source_b_kind, Heating system and heat storage, room_source'}, {'value': 'building/space_circulation_pump_entity', 'label': 'space_circulation_pump_entity, Heating system and heat storage, circulation'}, {'value': 'building_preset/building_structure', 'label': 'building_structure, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_era', 'label': 'building_era, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_foundation', 'label': 'building_foundation, Building type and emitters, questionnaire'}, {'value': 'building_preset/heated_area_m2', 'label': 'heated_area_m2, Building type and emitters, questionnaire'}, {'value': 'building_preset/upper_floor_emitter', 'label': 'upper_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/lower_floor_emitter', 'label': 'lower_floor_emitter, Building type and emitters, questionnaire'}, {'value': 'building_preset/building_preset_enabled', 'label': 'building_preset_enabled, Building type and emitters, derivation'}, {'value': 'building_preset/window_area', 'label': 'window_area, Building type and emitters, climate'}, {'value': 'building_preset/solar_heat_gain_coefficient', 'label': 'solar_heat_gain_coefficient, Building type and emitters, climate'}, {'value': 'building_preset/wind_sensitivity_factor', 'label': 'wind_sensitivity_factor, Building type and emitters, climate'}, {'value': 'building_preset/rain_heat_loss_multiplier', 'label': 'rain_heat_loss_multiplier, Building type and emitters, climate'}, {'value': 'heat_curve/ecl110_displace_set_topic', 'label': 'ecl110_displace_set_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_command_topic', 'label': 'ecl110_command_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_state_topic', 'label': 'ecl110_state_topic, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_qos', 'label': 'ecl110_mqtt_qos, Heat curve control'}, {'value': 'heat_curve/ecl110_mqtt_retain', 'label': 'ecl110_mqtt_retain, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_min', 'label': 'ecl110_displace_min, Heat curve control'}, {'value': 'heat_curve/ecl110_displace_max', 'label': 'ecl110_displace_max, Heat curve control'}, {'value': 'heat_curve/ecl110_pid_time_constant_hours', 'label': 'ecl110_pid_time_constant_hours, Heat curve control'}, {'value': 'heat_curve/heat_curve_displace_entity', 'label': 'heat_curve_displace_entity, Heat curve control'}, {'value': 'heat_curve/heat_curve_target_kind', 'label': 'heat_curve_target_kind, Heat curve control'}, {'value': 'heat_curve/heat_curve_offset_band_k', 'label': 'heat_curve_offset_band_k, Heat curve control'}, {'value': 'thermal_model/house_thermal_mass', 'label': 'house_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/house_heat_loss_coefficient', 'label': 'house_heat_loss_coefficient, Thermal model (expert)'}, {'value': 'thermal_model/slab_thermal_mass', 'label': 'slab_thermal_mass, Thermal model (expert)'}, {'value': 'thermal_model/slab_heat_transfer', 'label': 'slab_heat_transfer, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_nominal', 'label': 'heat_pump_cop_nominal, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_power', 'label': 'heat_pump_max_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_min_power', 'label': 'heat_pump_min_power, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_max_outlet_temp', 'label': 'heat_pump_max_outlet_temp, Thermal model (expert)'}, {'value': 'thermal_model/compressor_modulation', 'label': 'compressor_modulation, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_partload_derate', 'label': 'heat_pump_cop_partload_derate, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map', 'label': 'heat_pump_cop_map, Thermal model (expert)'}, {'value': 'thermal_model/heat_pump_cop_map_includes_defrost', 'label': 'heat_pump_cop_map_includes_defrost, Thermal model (expert)'}, {'value': 'thermal_model/cop_learning_enabled', 'label': 'cop_learning_enabled, Thermal model (expert)'}, {'value': 'thermal_model_zones/two_zone_mode', 'label': 'two_zone_mode, Two-zone model, mode'}, {'value': 'thermal_model_zones/upper_floor_thermal_mass', 'label': 'upper_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_thermal_mass', 'label': 'lower_floor_thermal_mass, Two-zone model, zones'}, {'value': 'thermal_model_zones/upper_floor_heat_loss', 'label': 'upper_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/lower_floor_heat_loss', 'label': 'lower_floor_heat_loss, Two-zone model, zones'}, {'value': 'thermal_model_zones/inter_zone_heat_transfer', 'label': 'inter_zone_heat_transfer, Two-zone model, zones'}, {'value': 'thermal_model_zones/radiator_power_fraction', 'label': 'radiator_power_fraction, Two-zone model, split'}, {'value': 'thermal_model_zones/upper_floor_area_ratio', 'label': 'upper_floor_area_ratio, Two-zone model, split'}, {'value': 'thermal_model_zones/solar_orientation_factor', 'label': 'solar_orientation_factor, Two-zone model, split'}, {'value': 'entities/price_source', 'label': 'price_source, Sensors and entities, credentials'}, {'value': 'entities/tibber_token', 'label': 'tibber_token, Sensors and entities, credentials'}, {'value': 'entities/price_entity', 'label': 'price_entity, Sensors and entities, credentials'}, {'value': 'entities/price_vat', 'label': 'price_vat, Sensors and entities, credentials'}, {'value': 'entities/price_surcharge', 'label': 'price_surcharge, Sensors and entities, credentials'}, {'value': 'entities/weather_entity', 'label': 'weather_entity, Sensors and entities, credentials'}, {'value': 'entities/indoor_temp_entity', 'label': 'indoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/outdoor_temp_entity', 'label': 'outdoor_temp_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_entity', 'label': 'space_setpoint_entity, Sensors and entities, indoor'}, {'value': 'entities/space_setpoint_unit', 'label': 'space_setpoint_unit, Sensors and entities, indoor'}, {'value': 'entities/heat_pump_switch_entity', 'label': 'heat_pump_switch_entity, Sensors and entities, plant'}, {'value': 'entities/dhw_temp_entity', 'label': 'dhw_temp_entity, Sensors and entities, plant'}, {'value': 'entities/buffer_tank_temp_entity', 'label': 'buffer_tank_temp_entity, Sensors and entities, plant'}, {'value': 'entities/floor_return_temp_entity', 'label': 'floor_return_temp_entity, Sensors and entities, plant'}, {'value': 'entities/lower_floor_temp_entity', 'label': 'lower_floor_temp_entity, Sensors and entities, plant'}, {'value': 'entities_metering/solar_radiation_entity', 'label': 'solar_radiation_entity, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_forecast_source', 'label': 'solar_forecast_source, Power and solar sensors, solar'}, {'value': 'entities_metering/solar_location', 'label': 'solar_location, Power and solar sensors, solar'}, {'value': 'entities_metering/heat_pump_power_entity', 'label': 'heat_pump_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_power_source', 'label': 'heat_pump_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_entity', 'label': 'heat_pump_thermal_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_thermal_power_source', 'label': 'heat_pump_thermal_power_source, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_energy_entity', 'label': 'heat_pump_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_heat_energy_entity', 'label': 'heat_pump_heat_energy_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_meter_sees_dhw', 'label': 'heat_meter_sees_dhw, Power and solar sensors, meters'}, {'value': 'entities_metering/heat_pump_cop_entity', 'label': 'heat_pump_cop_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/house_power_entity', 'label': 'house_power_entity, Power and solar sensors, meters'}, {'value': 'entities_metering/compressor_freq_entity', 'label': 'compressor_freq_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_sensor', 'label': 'compressor_freq_sensor, Power and solar sensors, compressor'}, {'value': 'entities_metering/flow_meter_entity', 'label': 'flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_flow_meter_entity', 'label': 'house_flow_meter_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_supply_temp_entity', 'label': 'house_supply_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/house_return_temp_entity', 'label': 'house_return_temp_entity, Power and solar sensors, compressor'}, {'value': 'entities_metering/freq_control_mode', 'label': 'freq_control_mode, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_min_hz', 'label': 'compressor_freq_min_hz, Power and solar sensors, compressor'}, {'value': 'entities_metering/compressor_freq_max_hz', 'label': 'compressor_freq_max_hz, Power and solar sensors, compressor'}, {'value': 'entities_pump/heat_pump_mode_entity', 'label': 'heat_pump_mode_entity, Heat pump telemetry'}, {'value': 'entities_pump/pump_duty_mode', 'label': 'pump_duty_mode, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_heat_min_minutes', 'label': 'mode_leg_heat_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/mode_leg_dhw_min_minutes', 'label': 'mode_leg_dhw_min_minutes, Heat pump telemetry'}, {'value': 'entities_pump/space_hysteresis_entity', 'label': 'space_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/dhw_hysteresis_entity', 'label': 'dhw_hysteresis_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_defrost_entity', 'label': 'heat_pump_defrost_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_online_entity', 'label': 'heat_pump_online_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_entity', 'label': 'heat_pump_fault_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_fault_text_entities', 'label': 'heat_pump_fault_text_entities, Heat pump telemetry'}, {'value': 'entities_pump/fault_hold', 'label': 'fault_hold, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_backup_heater_entity', 'label': 'heat_pump_backup_heater_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_duty_entity', 'label': 'heat_pump_duty_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_dhw_booster_entity', 'label': 'heat_pump_dhw_booster_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_capacity_limited_entity', 'label': 'heat_pump_capacity_limited_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_supply_temp_entity', 'label': 'heat_pump_supply_temp_entity, Heat pump telemetry'}, {'value': 'entities_pump/heat_pump_return_temp_entity', 'label': 'heat_pump_return_temp_entity, Heat pump telemetry'}, {'value': 'learning/staleness_watchdog_enabled', 'label': 'staleness_watchdog_enabled, Self-learning and diagnostics'}, {'value': 'learning/staleness_max_age_scale', 'label': 'staleness_max_age_scale, Self-learning and diagnostics'}, {'value': 'learning/comfort_learning_enabled', 'label': 'comfort_learning_enabled, Self-learning and diagnostics'}, {'value': 'learning/system_identification_enabled', 'label': 'system_identification_enabled, Self-learning and diagnostics'}, {'value': 'learning/price_prior_enabled', 'label': 'price_prior_enabled, Self-learning and diagnostics'}, {'value': 'learning/debug_collect_enabled', 'label': 'debug_collect_enabled, Self-learning and diagnostics'}, {'value': 'learning_features/outage_recovery_enabled', 'label': 'outage_recovery_enabled, Advanced learning features, weather'}, {'value': 'learning_features/open_window_relax_enabled', 'label': 'open_window_relax_enabled, Advanced learning features, weather'}, {'value': 'learning_features/precip_type_enabled', 'label': 'precip_type_enabled, Advanced learning features, weather'}, {'value': 'learning_features/snow_roof_factor_enabled', 'label': 'snow_roof_factor_enabled, Advanced learning features, weather'}, {'value': 'learning_features/immersion_feedback_enabled', 'label': 'immersion_feedback_enabled, Advanced learning features, plant'}, {'value': 'learning_features/capacity_curve_enabled', 'label': 'capacity_curve_enabled, Advanced learning features, model'}, {'value': 'learning_features/solar_aperture_learning_enabled', 'label': 'solar_aperture_learning_enabled, Advanced learning features, model'}, {'value': 'learning_features/internal_gains_learning_enabled', 'label': 'internal_gains_learning_enabled, Advanced learning features, model'}]"
    },
    "default": null,
    "required": "Optional",
@@ -7173,6 +7185,18 @@
    "required": "Optional",
    "selector": "NumberSelector"
   },
+  "heat_pump_max_outlet_temp": {
+   "config": {
+    "max": "85",
+    "min": "40",
+    "mode": "'box'",
+    "step": "'any'",
+    "unit_of_measurement": "'\u00b0C'"
+   },
+   "default": null,
+   "required": "Optional",
+   "selector": "NumberSelector"
+  },
   "heat_pump_max_power": {
    "config": {
     "max": "20",
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index cf824de191..0371af67d0 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -3682,7 +3682,7 @@ def _lrn_pin_738102c9():
              mock.patch.object(c, "_learning_frozen", lambda *a, **k: None), \
              mock.patch.object(coordinator_mod.draw_range, "power_floor_kw", lambda draw, params: 0.0), \
              mock.patch.object(coordinator_mod, "_cop_fold_blocked", lambda coord: False):
-            coordinator_mod._fold_flow_lift(c, None, c._commanded_split())
+            coordinator_mod._fold_flow_lift(c, coordinator_mod.dt_util.utcnow(), c._commanded_split())
         return c._flow_bias.samples
     return fold(float("nan")) == 0 and fold(-5.0) == 1
 
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.0aa55e72.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.0aa55e72.json
new file mode 100644
index 0000000000..1eece4993a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.0aa55e72.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cop_reference_curve RETURN_DEL 0aa55e72",
+  "killed_by": "tests/features.py",
+  "old": "            return self._thermal_model.compute_cop_dhw(outdoor, at), True, at",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.2a059619.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.2a059619.json
deleted file mode 100644
index 1ff5a4a381..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cop_reference_curve.RETURN_DEL.2a059619.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cop_reference_curve RETURN_DEL 2a059619",
-  "killed_by": "tests/features.py",
-  "old": "            return self._thermal_model.compute_cop_dhw(outdoor, tank), True, tank",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.3ce6b0fe.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.0aab88e2.json
similarity index 50%
rename from tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.3ce6b0fe.json
rename to tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.0aab88e2.json
index 5c3a6b5898..16e0451ab7 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.3ce6b0fe.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.0aab88e2.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 3ce6b0fe",
-  "killed_by": "tests/features_model.py",
-  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if split[0] + split[1] <= draw_range.power_floor_kw(coord._accuracy.draw, params):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 0aab88e2",
+  "killed_by": "tests/features.py",
+  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if split[0] + split[1] <= draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.2f3e2f1a.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.2f3e2f1a.json
deleted file mode 100644
index fd855658f4..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.2f3e2f1a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 2f3e2f1a",
-  "killed_by": "tests/features.py",
-  "old": "    if a.space + a.dhw <= 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if a.space + a.dhw < 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.468eb3b6.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.468eb3b6.json
new file mode 100644
index 0000000000..5d6c733a1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.468eb3b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 468eb3b6",
+  "killed_by": "tests/features.py",
+  "old": "    if a.space + a.dhw <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if a.space + a.dhw < 1e-6:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.d8dffacd.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.d8dffacd.json
new file mode 100644
index 0000000000..46dcb92a0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.CMP_BOUND.d8dffacd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND d8dffacd",
+  "killed_by": "tests/features.py",
+  "old": "    if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if heat_energy.dhw_share(a) >= coord._COP_CURVE_SHARE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.0aab88e2.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.0aab88e2.json
new file mode 100644
index 0000000000..8ea1165b25
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.0aab88e2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 0aab88e2",
+  "killed_by": "tests/features.py",
+  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params) or _cop_fold_blocked(coord):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.3ce6b0fe.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.3ce6b0fe.json
deleted file mode 100644
index 9a9f66dec7..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.3ce6b0fe.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 3ce6b0fe",
-  "killed_by": "tests/features_model.py",
-  "old": "    if split[0] + split[1] < draw_range.power_floor_kw(coord._accuracy.draw, params):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.2f3e2f1a.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.468eb3b6.json
similarity index 60%
rename from tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.2f3e2f1a.json
rename to tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.468eb3b6.json
index 5975407562..eca4efadfc 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.2f3e2f1a.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.468eb3b6.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 2f3e2f1a",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 468eb3b6",
   "killed_by": "tests/features.py",
-  "old": "    if a.space + a.dhw <= 1e-6 or heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "    if a.space + a.dhw <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d886443e.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d886443e.json
deleted file mode 100644
index 992c72502e..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d886443e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF d886443e",
-  "killed_by": "tests/features.py",
-  "old": "    if _cop_fold_blocked(coord):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d8dffacd.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d8dffacd.json
new file mode 100644
index 0000000000..a1a688c015
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.d8dffacd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF d8dffacd",
+  "killed_by": "tests/features.py",
+  "old": "    if heat_energy.dhw_share(a) > coord._COP_CURVE_SHARE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._to_ceiling.RETURN_DEL.dd746161.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._to_ceiling.RETURN_DEL.dd746161.json
new file mode 100644
index 0000000000..f1bc0d46ae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._to_ceiling.RETURN_DEL.dd746161.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram._to_ceiling RETURN_DEL dd746161",
+  "killed_by": "tests/structure.py",
+  "old": "        return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * full), fills",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.41cffe03.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.41cffe03.json
deleted file mode 100644
index 927e3ae701..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.41cffe03.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 41cffe03",
-  "killed_by": "tests/features.py",
-  "old": "            np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp)), humidity",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(requirement), humidity`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.67323ca0.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.67323ca0.json
new file mode 100644
index 0000000000..7eb7603a94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.67323ca0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 67323ca0",
+  "killed_by": "tests/block_duty.py",
+  "old": "        cop_temps = np.maximum(requirement, ctx.store.store_temp_for_tap(params.dhw_min_temp))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cop_temps = (requirement)`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.CMP_BOUND.29180d8c.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.CMP_BOUND.29180d8c.json
new file mode 100644
index 0000000000..70a14d15c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.CMP_BOUND.29180d8c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict CMP_BOUND 29180d8c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if self.fire_share < 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if self.fire_share <= 1.0:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.GUARD_OFF.29180d8c.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.GUARD_OFF.29180d8c.json
new file mode 100644
index 0000000000..7db6aa11ee
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatState._displacement_dict.GUARD_OFF.29180d8c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict GUARD_OFF 29180d8c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if self.fire_share < 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.CMP_BOUND.bc8a997c.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.CMP_BOUND.bc8a997c.json
new file mode 100644
index 0000000000..2d10d8b84f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.CMP_BOUND.bc8a997c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance CMP_BOUND bc8a997c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not 0.0 < dt_h <= 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not 0.0 <= dt_h <= 1.0:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.5ccf2fd7.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.5ccf2fd7.json
new file mode 100644
index 0000000000..bedc407cb7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.5ccf2fd7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance GUARD_OFF 5ccf2fd7",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if coupling is None or e is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.bc8a997c.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.bc8a997c.json
new file mode 100644
index 0000000000..e89e783822
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.GUARD_OFF.bc8a997c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance GUARD_OFF bc8a997c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not 0.0 < dt_h <= 1.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.RETURN_DEL.c0102ff9.json b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.RETURN_DEL.c0102ff9.json
new file mode 100644
index 0000000000..814d4d4fba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/account_provenance.RETURN_DEL.c0102ff9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:account_provenance RETURN_DEL c0102ff9",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return origin, fire_share_of(origin, e), anchor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CLAMP_DROP.34cf4ffd.json b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CLAMP_DROP.34cf4ffd.json
new file mode 100644
index 0000000000..9ff10a0bdc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CLAMP_DROP.34cf4ffd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:fire_share_of CLAMP_DROP 34cf4ffd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (max(1.0 - pump_origin_kwh / e, 0.0)) if e > 0.0 else 1.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CMP_BOUND.34cf4ffd.json b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CMP_BOUND.34cf4ffd.json
new file mode 100644
index 0000000000..0a28757645
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.CMP_BOUND.34cf4ffd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:fire_share_of CMP_BOUND 34cf4ffd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e >= 0.0 else 1.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.RETURN_DEL.34cf4ffd.json b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.RETURN_DEL.34cf4ffd.json
new file mode 100644
index 0000000000..eed7033c8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/fire_share_of.RETURN_DEL.34cf4ffd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:fire_share_of RETURN_DEL 34cf4ffd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(1.0 - pump_origin_kwh / e, 0.0), 1.0) if e > 0.0 else 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CLAMP_DROP.000dce73.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CLAMP_DROP.000dce73.json
new file mode 100644
index 0000000000..2324ea5ede
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CLAMP_DROP.000dce73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after CLAMP_DROP 000dce73",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (max(prev_kwh + coupling_kw * dt_h, 0.0))`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CMP_BOUND.42bb8a81.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CMP_BOUND.42bb8a81.json
new file mode 100644
index 0000000000..cdb74dd112
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.CMP_BOUND.42bb8a81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after CMP_BOUND 42bb8a81",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if prev_e is not None and 0.0 < prev_e and e < prev_e:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if prev_e is not None and 0.0 <= prev_e and e < prev_e:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.GUARD_OFF.42bb8a81.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.GUARD_OFF.42bb8a81.json
new file mode 100644
index 0000000000..f18b8bbf4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.GUARD_OFF.42bb8a81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after GUARD_OFF 42bb8a81",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if prev_e is not None and 0.0 < prev_e and e < prev_e:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.RETURN_DEL.000dce73.json b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.RETURN_DEL.000dce73.json
new file mode 100644
index 0000000000..9cb76f3915
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/pump_origin_after.RETURN_DEL.000dce73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:pump_origin_after RETURN_DEL 000dce73",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return min(max(prev_kwh + coupling_kw * dt_h, 0.0), e)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2a384f22.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2a384f22.json
new file mode 100644
index 0000000000..2c33bd8e0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2a384f22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 2a384f22",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_SPACE_PRIOR_K = 5.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_SPACE_PRIOR_K = 10.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2fc9d1f4.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2fc9d1f4.json
new file mode 100644
index 0000000000..bde1416c86
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.2fc9d1f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 2fc9d1f4",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_WINDOW = 96",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_WINDOW = 192`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.3483347c.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.3483347c.json
new file mode 100644
index 0000000000..edd02b52c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.3483347c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 3483347c",
+  "killed_by": "tests/features_model.py",
+  "old": "COUPLING_ANCHOR_MAX_H = 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`COUPLING_ANCHOR_MAX_H = 2.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.50a1926e.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.50a1926e.json
new file mode 100644
index 0000000000..39529f7b01
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.50a1926e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 50a1926e",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_SPACE_MAX_K = 15.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_SPACE_MAX_K = 30.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.662a8b79.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.662a8b79.json
new file mode 100644
index 0000000000..50e086c835
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.662a8b79.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 662a8b79",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_DHW_MAX_K = 25.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_DHW_MAX_K = 50.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.6ec61aa6.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.6ec61aa6.json
new file mode 100644
index 0000000000..c0b9bf80f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.6ec61aa6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 6ec61aa6",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_COIL_PRIOR_K = 10.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_COIL_PRIOR_K = 20.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.bba24300.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.bba24300.json
new file mode 100644
index 0000000000..7cf962ef23
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.bba24300.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST bba24300",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_CEILING_BAND_K = 2.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_CEILING_BAND_K = 4.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..282a9e7dae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> GUARD_OFF e1433e05",
+  "killed_by": "tests/structure.py",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.as_dict.RETURN_DEL.924ece17.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.as_dict.RETURN_DEL.924ece17.json
new file mode 100644
index 0000000000..809594a962
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.as_dict.RETURN_DEL.924ece17.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.as_dict RETURN_DEL 924ece17",
+  "killed_by": "tests/features_model.py",
+  "old": "        return [round(x, 3) for x in self.samples]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.1cec2376.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.1cec2376.json
new file mode 100644
index 0000000000..207a8d2ff2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.1cec2376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe BOOLOP 1cec2376",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if ceiling_c is not None or supply >= ceiling_c - CHARGE_CEILING_BAND_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.97844c07.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.97844c07.json
new file mode 100644
index 0000000000..58b87cfe50
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.BOOLOP.97844c07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe BOOLOP 97844c07",
+  "killed_by": "tests/features_model.py",
+  "old": "        if returned is not None and not supply > returned:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if returned is not None or not supply > returned:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.1cec2376.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.1cec2376.json
new file mode 100644
index 0000000000..659879592d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.1cec2376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe CMP_BOUND 1cec2376",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if ceiling_c is not None and supply > ceiling_c - CHARGE_CEILING_BAND_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.97844c07.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.97844c07.json
new file mode 100644
index 0000000000..e61f39c7fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.CMP_BOUND.97844c07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe CMP_BOUND 97844c07",
+  "killed_by": "tests/features_model.py",
+  "old": "        if returned is not None and not supply > returned:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if returned is not None and not supply >= returned:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.1cec2376.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.1cec2376.json
new file mode 100644
index 0000000000..fdba6d1d94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.1cec2376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe GUARD_OFF 1cec2376",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling_c is not None and supply >= ceiling_c - CHARGE_CEILING_BAND_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.363132d8.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.363132d8.json
new file mode 100644
index 0000000000..b00dda48ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.363132d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe GUARD_OFF 363132d8",
+  "killed_by": "tests/features_model.py",
+  "old": "        if supply is None or store is None or not np.isfinite(supply) or not np.isfinite(store):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.97844c07.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.97844c07.json
new file mode 100644
index 0000000000..a515f6983c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.observe.GUARD_OFF.97844c07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.observe GUARD_OFF 97844c07",
+  "killed_by": "tests/features_model.py",
+  "old": "        if returned is not None and not supply > returned:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CLAMP_DROP.7ae3e7e8.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CLAMP_DROP.7ae3e7e8.json
new file mode 100644
index 0000000000..fc8cb51393
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CLAMP_DROP.7ae3e7e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k CLAMP_DROP 7ae3e7e8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, self.max_k))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float((np.median(self.samples)))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CMP_BOUND.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CMP_BOUND.1938d3ae.json
new file mode 100644
index 0000000000..68dbc8fc9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.CMP_BOUND.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k CMP_BOUND 1938d3ae",
+  "killed_by": "tests/features_model.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(self.samples) <= FLOW_BIAS_MIN_SAMPLES:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.GUARD_OFF.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.GUARD_OFF.1938d3ae.json
new file mode 100644
index 0000000000..edcab7fd99
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.GUARD_OFF.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k GUARD_OFF 1938d3ae",
+  "killed_by": "tests/features.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.RETURN_DEL.7ae3e7e8.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.RETURN_DEL.7ae3e7e8.json
new file mode 100644
index 0000000000..f3ac764200
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.offset_k.RETURN_DEL.7ae3e7e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.offset_k RETURN_DEL 7ae3e7e8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, self.max_k))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.CMP_BOUND.666e753f.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.CMP_BOUND.666e753f.json
new file mode 100644
index 0000000000..b863fbd806
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.CMP_BOUND.666e753f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.restore CMP_BOUND 666e753f",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= FLOW_SUPPLY_MAX_C for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if all(0.0 < x <= FLOW_SUPPLY_MAX_C for x in got):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.GUARD_OFF.666e753f.json b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.GUARD_OFF.666e753f.json
new file mode 100644
index 0000000000..141e2d4284
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/ChargeOffset.restore.GUARD_OFF.666e753f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:ChargeOffset.restore GUARD_OFF 666e753f",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= FLOW_SUPPLY_MAX_C for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.BOOLOP.aaab8620.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.BOOLOP.aaab8620.json
new file mode 100644
index 0000000000..9f160504f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.BOOLOP.aaab8620.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood BOOLOP aaab8620",
+  "killed_by": "tests/features_model.py",
+  "old": "        prev, self._anchor = self._anchor, (ts, float(wood_c)) if wood_c is not None and np.isfinite(wood_c) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`prev, self._anchor = self._anchor, (ts, float(wood_c)) if wood_c is not None or np.isfinite(wood_c) else None`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.CMP_BOUND.4e0d9754.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.CMP_BOUND.4e0d9754.json
new file mode 100644
index 0000000000..d9fd0ab33b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.CMP_BOUND.4e0d9754.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood CMP_BOUND 4e0d9754",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not 0.0 <= dt_h <= COUPLING_ANCHOR_MAX_H:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json
new file mode 100644
index 0000000000..ea6943cf4a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.4e0d9754.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood GUARD_OFF 4e0d9754",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not 0.0 < dt_h <= COUPLING_ANCHOR_MAX_H:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.b60b09bf.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.b60b09bf.json
new file mode 100644
index 0000000000..501fec9a24
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.GUARD_OFF.b60b09bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood GUARD_OFF b60b09bf",
+  "killed_by": "tests/features_model.py",
+  "old": "        if prev is None or self._anchor is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.RETURN_DEL.bd069b62.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.RETURN_DEL.bd069b62.json
new file mode 100644
index 0000000000..e8325c5b26
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.advance_wood.RETURN_DEL.bd069b62.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.advance_wood RETURN_DEL bd069b62",
+  "killed_by": "tests/features_model.py",
+  "old": "        return self.rate",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.as_dict.RETURN_DEL.217d9cc6.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.as_dict.RETURN_DEL.217d9cc6.json
new file mode 100644
index 0000000000..68ffabf7ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.as_dict.RETURN_DEL.217d9cc6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.as_dict RETURN_DEL 217d9cc6",
+  "killed_by": "tests/features_model.py",
+  "old": "        return [round(x, 4) for x in self.samples]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.BOOLOP.d88e572c.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.BOOLOP.d88e572c.json
new file mode 100644
index 0000000000..bf3dd173b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.BOOLOP.d88e572c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.observe_share BOOLOP d88e572c",
+  "killed_by": "tests/features_model.py",
+  "old": "        if sample is not None and np.isfinite(sample):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if sample is not None or np.isfinite(sample):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.CLAMP_DROP.6081f40f.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.CLAMP_DROP.6081f40f.json
new file mode 100644
index 0000000000..6faa8455c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.CLAMP_DROP.6081f40f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.observe_share CLAMP_DROP 6081f40f",
+  "killed_by": "tests/features_model.py",
+  "old": "            self.samples = (self.samples + [float(np.clip(sample, 0.0, 1.0))])[-CHARGE_OFFSET_WINDOW:]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.samples = (self.samples + [float((sample))])[-CHARGE_OFFSET_WINDOW:]`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.GUARD_OFF.d88e572c.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.GUARD_OFF.d88e572c.json
new file mode 100644
index 0000000000..c103b555bb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.observe_share.GUARD_OFF.d88e572c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.observe_share GUARD_OFF d88e572c",
+  "killed_by": "tests/features_model.py",
+  "old": "        if sample is not None and np.isfinite(sample):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CLAMP_DROP.2bc43bb8.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CLAMP_DROP.2bc43bb8.json
new file mode 100644
index 0000000000..489f4db9dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CLAMP_DROP.2bc43bb8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi CLAMP_DROP 2bc43bb8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, 1.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float((np.median(self.samples)))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CMP_BOUND.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CMP_BOUND.1938d3ae.json
new file mode 100644
index 0000000000..defa3132f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.CMP_BOUND.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi CMP_BOUND 1938d3ae",
+  "killed_by": "tests/features_model.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(self.samples) <= FLOW_BIAS_MIN_SAMPLES:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.GUARD_OFF.1938d3ae.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.GUARD_OFF.1938d3ae.json
new file mode 100644
index 0000000000..7cfbbdfd66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.GUARD_OFF.1938d3ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi GUARD_OFF 1938d3ae",
+  "killed_by": "tests/features_model.py",
+  "old": "        if len(self.samples) < FLOW_BIAS_MIN_SAMPLES:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.RETURN_DEL.2bc43bb8.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.RETURN_DEL.2bc43bb8.json
new file mode 100644
index 0000000000..ce88371099
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.phi.RETURN_DEL.2bc43bb8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.phi RETURN_DEL 2bc43bb8",
+  "killed_by": "tests/features_model.py",
+  "old": "        return float(np.clip(np.median(self.samples), 0.0, 1.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.CMP_BOUND.fd15dc89.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.CMP_BOUND.fd15dc89.json
new file mode 100644
index 0000000000..368bb92869
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.CMP_BOUND.fd15dc89.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.restore CMP_BOUND fd15dc89",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= 1.0 for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if all(0.0 < x <= 1.0 for x in got):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.GUARD_OFF.fd15dc89.json b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.GUARD_OFF.fd15dc89.json
new file mode 100644
index 0000000000..fa07de751e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/CouplingShare.restore.GUARD_OFF.fd15dc89.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:CouplingShare.restore GUARD_OFF fd15dc89",
+  "killed_by": "tests/features_model.py",
+  "old": "        if all(0.0 <= x <= 1.0 for x in got):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.0c351b8f.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.0c351b8f.json
new file mode 100644
index 0000000000..607b7507b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.0c351b8f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict GUARD_OFF 0c351b8f",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.coupling.samples:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.157a6cce.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.157a6cce.json
new file mode 100644
index 0000000000..4b8e0864ca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.157a6cce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict GUARD_OFF 157a6cce",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.charge_space.samples:  # written only once sampled: an unsampled store keeps its document",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # written only once sampled: an unsampled store keeps its document`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.d095d7d5.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.d095d7d5.json
new file mode 100644
index 0000000000..f6c0e7bd29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.GUARD_OFF.d095d7d5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict GUARD_OFF d095d7d5",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.charge_dhw.samples:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.RETURN_DEL.7edb83fa.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.RETURN_DEL.7edb83fa.json
new file mode 100644
index 0000000000..330cb2d79a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.as_dict.RETURN_DEL.7edb83fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.as_dict RETURN_DEL 7edb83fa",
+  "killed_by": "tests/features_model.py",
+  "old": "        return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.BOOLOP.54f45d0e.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.BOOLOP.54f45d0e.json
new file mode 100644
index 0000000000..5a0d4d8f5f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.BOOLOP.54f45d0e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge BOOLOP 54f45d0e",
+  "killed_by": "tests/features_model.py",
+  "old": "            if buffer_c is not None and supply > buffer_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if buffer_c is not None or supply > buffer_c:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e.json
new file mode 100644
index 0000000000..3aa5f685d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.54f45d0e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge CMP_BOUND 54f45d0e",
+  "killed_by": "tests/features_model.py",
+  "old": "            if buffer_c is not None and supply > buffer_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if buffer_c is not None and supply >= buffer_c:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.571ff94a.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.571ff94a.json
new file mode 100644
index 0000000000..4625d866bd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.571ff94a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge CMP_BOUND 571ff94a",
+  "killed_by": "tests/features_model.py",
+  "old": "        elif dhw_share >= 1.0 - share_limit and tank_c is not None and supply > tank_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`elif dhw_share > 1.0 - share_limit and tank_c is not None and supply > tank_c:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.b9beedf3.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.b9beedf3.json
new file mode 100644
index 0000000000..500a76d4d2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.CMP_BOUND.b9beedf3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge CMP_BOUND b9beedf3",
+  "killed_by": "tests/features_model.py",
+  "old": "        if dhw_share <= share_limit:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dhw_share < share_limit:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.54f45d0e.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.54f45d0e.json
new file mode 100644
index 0000000000..f83df1ebbb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.54f45d0e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF 54f45d0e",
+  "killed_by": "tests/features_model.py",
+  "old": "            if buffer_c is not None and supply > buffer_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.571ff94a.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.571ff94a.json
new file mode 100644
index 0000000000..cb2ec09c2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.571ff94a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF 571ff94a",
+  "killed_by": "tests/features_model.py",
+  "old": "        elif dhw_share >= 1.0 - share_limit and tank_c is not None and supply > tank_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.b9beedf3.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.b9beedf3.json
new file mode 100644
index 0000000000..0c62e84eff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.b9beedf3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF b9beedf3",
+  "killed_by": "tests/features_model.py",
+  "old": "        if dhw_share <= share_limit:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.c494a05c.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.c494a05c.json
new file mode 100644
index 0000000000..f48c75eb15
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_charge.GUARD_OFF.c494a05c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_charge GUARD_OFF c494a05c",
+  "killed_by": "tests/features_model.py",
+  "old": "        if supply is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.CMP_BOUND.d4bd13db.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.CMP_BOUND.d4bd13db.json
new file mode 100644
index 0000000000..1f3548abd7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.CMP_BOUND.d4bd13db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_coupling CMP_BOUND d4bd13db",
+  "killed_by": "tests/features_model.py",
+  "old": "        if rate is None or dhw_share > share_limit or power_kw is None or heat_kw is None or detector.heating():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if rate is None or dhw_share >= share_limit or power_kw is None or heat_kw is None or detector.heating():`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.GUARD_OFF.d4bd13db.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.GUARD_OFF.d4bd13db.json
new file mode 100644
index 0000000000..51ef8e00c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.fold_coupling.GUARD_OFF.d4bd13db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.fold_coupling GUARD_OFF d4bd13db",
+  "killed_by": "tests/features_model.py",
+  "old": "        if rate is None or dhw_share > share_limit or power_kw is None or heat_kw is None or detector.heating():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_temps.BOOLOP.677520f5.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_temps.BOOLOP.677520f5.json
new file mode 100644
index 0000000000..91b709b0f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_temps.BOOLOP.677520f5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe_temps BOOLOP 677520f5",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "        self.last_return_c = float(returned) if returned is not None and np.isfinite(returned) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`self.last_return_c = float(returned) if returned is not None or np.isfinite(returned) else None`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.BOOLOP.a72d98a2.json b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.BOOLOP.a72d98a2.json
new file mode 100644
index 0000000000..95c9a291a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.BOOLOP.a72d98a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:charge_offset_priors BOOLOP a72d98a2",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not supply and ceiling_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not supply or ceiling_c is None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.GUARD_OFF.a72d98a2.json b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.GUARD_OFF.a72d98a2.json
new file mode 100644
index 0000000000..617a375351
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.GUARD_OFF.a72d98a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:charge_offset_priors GUARD_OFF a72d98a2",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not supply and ceiling_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.RETURN_DEL.ecc54a28.json b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.RETURN_DEL.ecc54a28.json
new file mode 100644
index 0000000000..76844c2b66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/charge_offset_priors.RETURN_DEL.ecc54a28.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:charge_offset_priors RETURN_DEL ecc54a28",
+  "killed_by": "tests/features_model.py",
+  "old": "    return space, CHARGE_OFFSET_SPACE_PRIOR_K if combi else CHARGE_OFFSET_COIL_PRIOR_K",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.CMP_BOUND.78779559.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.CMP_BOUND.78779559.json
new file mode 100644
index 0000000000..c5598a58cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.CMP_BOUND.78779559.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample CMP_BOUND 78779559",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not denom > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not denom >= 0.0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.0a47f4dd.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.0a47f4dd.json
new file mode 100644
index 0000000000..4868e3d054
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.0a47f4dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample GUARD_OFF 0a47f4dd",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not all(np.isfinite(args)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.78779559.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.78779559.json
new file mode 100644
index 0000000000..ed36e09ed4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.GUARD_OFF.78779559.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample GUARD_OFF 78779559",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not denom > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.RETURN_DEL.9fcab69f.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.RETURN_DEL.9fcab69f.json
new file mode 100644
index 0000000000..9006a44632
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_phi_sample.RETURN_DEL.9fcab69f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_phi_sample RETURN_DEL 9fcab69f",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float((c_w_kwh_k * d_wood_k_per_h + q_wood_loss_kw + wood_draw_kw) / denom)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.BOOLOP.3b4d6a66.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.BOOLOP.3b4d6a66.json
new file mode 100644
index 0000000000..a9608443ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.BOOLOP.3b4d6a66.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_sample BOOLOP 3b4d6a66",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (tanks_coupled(p) and p.two_tank_modelled) or state.wood_tank_temperature is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not (tanks_coupled(p) or p.two_tank_modelled) or state.wood_tank_temperature is None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.CMP_BOUND.ff069f6c.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.CMP_BOUND.ff069f6c.json
new file mode 100644
index 0000000000..2bd16ad159
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.CMP_BOUND.ff069f6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_sample CMP_BOUND ff069f6c",
+  "killed_by": "tests/features_model.py",
+  "old": "        offset if offset >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`offset if offset > CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.GUARD_OFF.3b4d6a66.json b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.GUARD_OFF.3b4d6a66.json
new file mode 100644
index 0000000000..3c01aa8af4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/coupling_sample.GUARD_OFF.3b4d6a66.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:coupling_sample GUARD_OFF 3b4d6a66",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (tanks_coupled(p) and p.two_tank_modelled) or state.wood_tank_temperature is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.BOOLOP.0a1f4c88.json b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.BOOLOP.0a1f4c88.json
new file mode 100644
index 0000000000..26774ad734
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.BOOLOP.0a1f4c88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:dhw_reference_temp BOOLOP 0a1f4c88",
+  "killed_by": "tests/features_model.py",
+  "old": "    if observed and supply_c is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if observed or supply_c is not None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.GUARD_OFF.0a1f4c88.json b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.GUARD_OFF.0a1f4c88.json
new file mode 100644
index 0000000000..c89f11df87
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.GUARD_OFF.0a1f4c88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:dhw_reference_temp GUARD_OFF 0a1f4c88",
+  "killed_by": "tests/features_model.py",
+  "old": "    if observed and supply_c is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.RETURN_DEL.b28d4837.json b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.RETURN_DEL.b28d4837.json
new file mode 100644
index 0000000000..bae52d6707
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/dhw_reference_temp.RETURN_DEL.b28d4837.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:dhw_reference_temp RETURN_DEL b28d4837",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float(charging_outlet_c(tank_c, params.charge_offset_dhw_k, params.pump_max_outlet_c))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_reference_cop.RETURN_DEL.5d5d0e27.json b/tests/mutation_ledger/killed_by/optimizer.py/_reference_cop.RETURN_DEL.5d5d0e27.json
new file mode 100644
index 0000000000..83a9ca84dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_reference_cop.RETURN_DEL.5d5d0e27.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_reference_cop RETURN_DEL 5d5d0e27",
+  "killed_by": "tests/features_model.py",
+  "old": "    return model.marginal_cop(outdoor_temp, \"buffer\", state.buffer_tank_temperature if valved else None, humidity)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/process_plant.py/describe_plant.GUARD_OFF.4a3b1288.json b/tests/mutation_ledger/killed_by/process_plant.py/describe_plant.GUARD_OFF.4a3b1288.json
new file mode 100644
index 0000000000..440331c80d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/process_plant.py/describe_plant.GUARD_OFF.4a3b1288.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/process_plant.py:describe_plant GUARD_OFF 4a3b1288",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if p.pump_inlet is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.422679de.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.422679de.json
new file mode 100644
index 0000000000..2b677685c8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.422679de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_topology BOOLOP 422679de",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if plumbing and key != valve_store.PLUMBING_LAYOUT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if plumbing or key != valve_store.PLUMBING_LAYOUT:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.GUARD_OFF.422679de.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.GUARD_OFF.422679de.json
new file mode 100644
index 0000000000..f7e0b4a538
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.GUARD_OFF.422679de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_topology GUARD_OFF 422679de",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if plumbing and key != valve_store.PLUMBING_LAYOUT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._batch_cop.GUARD_OFF.142bbdca.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._batch_cop.GUARD_OFF.142bbdca.json
new file mode 100644
index 0000000000..43717c1208
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._batch_cop.GUARD_OFF.142bbdca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._batch_cop GUARD_OFF 142bbdca",
+  "killed_by": "tests/features_model.py",
+  "old": "        if flow_carnot_eligible:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.extend_dhw_temps.BOOLOP.f457c3bf.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.extend_dhw_temps.BOOLOP.f457c3bf.json
new file mode 100644
index 0000000000..dcf9a4961d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.extend_dhw_temps.BOOLOP.f457c3bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.extend_dhw_temps BOOLOP f457c3bf",
+  "killed_by": "tests/features_model.py",
+  "old": "        tank_law = p.pump_max_outlet_c is None and charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`tank_law = p.pump_max_outlet_c is None or charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.BOOLOP.c62dc56e.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.BOOLOP.c62dc56e.json
new file mode 100644
index 0000000000..86bf56112d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.BOOLOP.c62dc56e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.marginal_cop BOOLOP c62dc56e",
+  "killed_by": "tests/features_model.py",
+  "old": "        if store == \"buffer\" and store_temp is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if store == \"buffer\" or store_temp is not None:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.add2cd77.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.add2cd77.json
deleted file mode 100644
index 759ec207a6..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.add2cd77.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.marginal_cop GUARD_OFF add2cd77",
-  "killed_by": "tests/features.py",
-  "old": "        if store == \"buffer\":",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.c62dc56e.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.c62dc56e.json
new file mode 100644
index 0000000000..1d1f5a24c8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.marginal_cop.GUARD_OFF.c62dc56e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.marginal_cop GUARD_OFF c62dc56e",
+  "killed_by": "tests/features_model.py",
+  "old": "        if store == \"buffer\" and store_temp is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.BOOLOP.46a7e2b6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.BOOLOP.46a7e2b6.json
new file mode 100644
index 0000000000..2d1f737dab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.BOOLOP.46a7e2b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step BOOLOP 46a7e2b6",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if ceiling is not None or dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.7d89b2c7.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.7d89b2c7.json
new file mode 100644
index 0000000000..a105685471
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.7d89b2c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step CLAMP_DROP 7d89b2c7",
+  "killed_by": "tests/features_model.py",
+  "old": "            dhw_power_thermal = min(dhw_power_thermal, max(ceiling - dhw_temp, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`dhw_power_thermal = min(dhw_power_thermal, (ceiling - dhw_temp)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.e330612f.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.e330612f.json
new file mode 100644
index 0000000000..eea30b24d9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.CLAMP_DROP.e330612f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step CLAMP_DROP e330612f",
+  "killed_by": "tests/features_model.py",
+  "old": "                                    * store.capacity_kwh_per_c / max(dt_hours, 1e-6))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* store.capacity_kwh_per_c / (dt_hours))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.GUARD_OFF.46a7e2b6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.GUARD_OFF.46a7e2b6.json
new file mode 100644
index 0000000000..1b2c7fd908
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_dhw_step.GUARD_OFF.46a7e2b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step GUARD_OFF 46a7e2b6",
+  "killed_by": "tests/features_model.py",
+  "old": "        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # the pump never lifts the tank past its outlet`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.26911f45.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.26911f45.json
new file mode 100644
index 0000000000..51e9e22b09
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.26911f45.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 26911f45",
+  "killed_by": "tests/features_model.py",
+  "old": "        two_tank, coupled = throttled and two_tank_active(p, initial_state), tanks_coupled(p)  # coupled: asked once per batch",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank, coupled = throttled or two_tank_active(p, initial_state), tanks_coupled(p)  # coupled: asked once per batch`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
deleted file mode 100644
index 3004a3b86d..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 5f858782",
-  "killed_by": "tests/features_model.py",
-  "old": "        two_tank = throttled and two_tank_active(p, initial_state)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank = throttled or two_tank_active(p, initial_state)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_two_tank_rates.GUARD_OFF.57e724ef.json b/tests/mutation_ledger/killed_by/thermal_model.py/_two_tank_rates.GUARD_OFF.57e724ef.json
new file mode 100644
index 0000000000..fc04b75269
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_two_tank_rates.GUARD_OFF.57e724ef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_two_tank_rates GUARD_OFF 57e724ef",
+  "killed_by": "tests/features_model.py",
+  "old": "    if q_x is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.CLAMP_DROP.ff9a0099.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.CLAMP_DROP.ff9a0099.json
new file mode 100644
index 0000000000..e29b6c628d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.CLAMP_DROP.ff9a0099.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_added_power_kw CLAMP_DROP ff9a0099",
+  "killed_by": "tests/features_model.py",
+  "old": "        heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw(params, power_kw), 0.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`heat_per_cop = (heat_per_cop)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.GUARD_OFF.bdc7044a.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.GUARD_OFF.bdc7044a.json
new file mode 100644
index 0000000000..e7191460fe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.GUARD_OFF.bdc7044a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_added_power_kw GUARD_OFF bdc7044a",
+  "killed_by": "tests/features_model.py",
+  "old": "    if cap is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.RETURN_DEL.562e179c.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.RETURN_DEL.562e179c.json
new file mode 100644
index 0000000000..98fd1395b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_added_power_kw.RETURN_DEL.562e179c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_added_power_kw RETURN_DEL 562e179c",
+  "killed_by": "tests/features_model.py",
+  "old": "    return added_power_for_heat_per_cop_kw(params, power_kw, heat_per_cop)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.16083bce.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.16083bce.json
new file mode 100644
index 0000000000..4890c038f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.16083bce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_charge_kw RETURN_DEL 16083bce",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float(dhw_heat_kw(model.params, cop, temp, heat_per_cop_kw(model.params, dhw_power_kw)))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.57a921d7.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.57a921d7.json
deleted file mode 100644
index 61d4f98970..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_charge_kw.RETURN_DEL.57a921d7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_charge_kw RETURN_DEL 57a921d7",
-  "killed_by": "tests/features.py",
-  "old": "    return float(cop * heat_per_cop_kw(model.params, dhw_power_kw))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.CLAMP_DROP.adbb7b73.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.CLAMP_DROP.adbb7b73.json
new file mode 100644
index 0000000000..bbf46eb9b2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.CLAMP_DROP.adbb7b73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_heat_kw CLAMP_DROP adbb7b73",
+  "killed_by": "tests/features_model.py",
+  "old": "    return cop * (heat_per_cop if cap is None else np.minimum(heat_per_cop, cap))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return cop * (heat_per_cop if cap is None else (heat_per_cop))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.RETURN_DEL.adbb7b73.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.RETURN_DEL.adbb7b73.json
new file mode 100644
index 0000000000..86c7e0d379
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_heat_kw.RETURN_DEL.adbb7b73.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_heat_kw RETURN_DEL adbb7b73",
+  "killed_by": "tests/features_model.py",
+  "old": "    return cop * (heat_per_cop if cap is None else np.minimum(heat_per_cop, cap))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/dhw_power_kw.RETURN_DEL.92dcfc1e.json b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_power_kw.RETURN_DEL.92dcfc1e.json
new file mode 100644
index 0000000000..f4dcad5154
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/dhw_power_kw.RETURN_DEL.92dcfc1e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_power_kw RETURN_DEL 92dcfc1e",
+  "killed_by": "tests/features_model.py",
+  "old": "    return dhw_added_power_kw(params, temp, 0.0, heat_per_cop)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.6d8505a1.json b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.6d8505a1.json
new file mode 100644
index 0000000000..bf02c05a83
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.6d8505a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:pump_heat_now_kw GUARD_OFF 6d8505a1",
+  "killed_by": "tests/features_model.py",
+  "old": "    if power_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.ee8c1f9e.json b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.ee8c1f9e.json
new file mode 100644
index 0000000000..f1fff3544c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/pump_heat_now_kw.GUARD_OFF.ee8c1f9e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:pump_heat_now_kw GUARD_OFF ee8c1f9e",
+  "killed_by": "tests/features_model.py",
+  "old": "    if measured_kw is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.31ff9984.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.31ff9984.json
new file mode 100644
index 0000000000..f0d6f85938
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.31ff9984.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST 31ff9984",
+  "killed_by": "tests/features_model.py",
+  "old": "COUPLING_SPREAD_PRIOR_K = 5.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`COUPLING_SPREAD_PRIOR_K = 10.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.da0adb43.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.da0adb43.json
new file mode 100644
index 0000000000..24624560cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.da0adb43.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST da0adb43",
+  "killed_by": "tests/features_model.py",
+  "old": "CHARGE_OFFSET_MIN_K = 0.5",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`CHARGE_OFFSET_MIN_K = 1.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CLAMP_DROP.e9a03af0.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CLAMP_DROP.e9a03af0.json
new file mode 100644
index 0000000000..022adced8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CLAMP_DROP.e9a03af0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c CLAMP_DROP e9a03af0",
+  "killed_by": "tests/features_model.py",
+  "old": "    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return outlet if ceiling_c is None else (outlet)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CMP_BOUND.cbf90922.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CMP_BOUND.cbf90922.json
new file mode 100644
index 0000000000..ed7025a02a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.CMP_BOUND.cbf90922.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c CMP_BOUND cbf90922",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not offset_k > CHARGE_OFFSET_MIN_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.GUARD_OFF.cbf90922.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.GUARD_OFF.cbf90922.json
new file mode 100644
index 0000000000..5d32a37b7f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.GUARD_OFF.cbf90922.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c GUARD_OFF cbf90922",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.RETURN_DEL.e9a03af0.json b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.RETURN_DEL.e9a03af0.json
new file mode 100644
index 0000000000..1819b040e8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/charging_outlet_c.RETURN_DEL.e9a03af0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:charging_outlet_c RETURN_DEL e9a03af0",
+  "killed_by": "tests/features_model.py",
+  "old": "    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.BOOLOP.84611142.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.BOOLOP.84611142.json
new file mode 100644
index 0000000000..2146a1f027
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.BOOLOP.84611142.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw BOOLOP 84611142",
+  "killed_by": "tests/features_model.py",
+  "old": "    if np.ndim(flux) == 0 and np.ndim(wood_c) == 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if np.ndim(flux) == 0 or np.ndim(wood_c) == 0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.14d53997.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.14d53997.json
new file mode 100644
index 0000000000..38c3a5a840
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.14d53997.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw CLAMP_DROP 14d53997",
+  "killed_by": "tests/features_model.py",
+  "old": "        return max(min(flux, bound, room), 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (min(flux, bound, room))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.b7d74722.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.b7d74722.json
new file mode 100644
index 0000000000..f4c8fd01b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CLAMP_DROP.b7d74722.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw CLAMP_DROP b7d74722",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(np.minimum(np.minimum(flux, bound), room), 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (np.minimum(np.minimum(flux, bound), room))`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 3 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CMP_BOUND.7c6f1db9.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CMP_BOUND.7c6f1db9.json
new file mode 100644
index 0000000000..10b3ff05e0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.CMP_BOUND.7c6f1db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw CMP_BOUND 7c6f1db9",
+  "killed_by": "tests/features_model.py",
+  "old": "    spread = offset_k if offset_k >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`spread = offset_k if offset_k > CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.GUARD_OFF.84611142.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.GUARD_OFF.84611142.json
new file mode 100644
index 0000000000..5d1f1d8ab0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.GUARD_OFF.84611142.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw GUARD_OFF 84611142",
+  "killed_by": "tests/features_model.py",
+  "old": "    if np.ndim(flux) == 0 and np.ndim(wood_c) == 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.RETURN_DEL.b7d74722.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.RETURN_DEL.b7d74722.json
new file mode 100644
index 0000000000..99dbb1376b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_flux_kw.RETURN_DEL.b7d74722.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_flux_kw RETURN_DEL b7d74722",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(np.minimum(np.minimum(flux, bound), room), 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/coupling_phi.RETURN_DEL.1709f06b.json b/tests/mutation_ledger/killed_by/valve_store.py/coupling_phi.RETURN_DEL.1709f06b.json
new file mode 100644
index 0000000000..f8c1f8a32f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/coupling_phi.RETURN_DEL.1709f06b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:coupling_phi RETURN_DEL 1709f06b",
+  "killed_by": "tests/features_model.py",
+  "old": "    return p.coupling_phi if p.coupling_phi is not None else c_w / (c_buf + c_w)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CLAMP_DROP.7839fc02.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CLAMP_DROP.7839fc02.json
new file mode 100644
index 0000000000..931dcb5ae7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CLAMP_DROP.7839fc02.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw CLAMP_DROP 7839fc02",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (full_kw * (ceiling_c - temp_c) / offset_k)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CMP_BOUND.44642470.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CMP_BOUND.44642470.json
new file mode 100644
index 0000000000..7113dd7554
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.CMP_BOUND.44642470.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw CMP_BOUND 44642470",
+  "killed_by": "tests/features_model.py",
+  "old": "    if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if ceiling_c is None or not offset_k > CHARGE_OFFSET_MIN_K:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.GUARD_OFF.44642470.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.GUARD_OFF.44642470.json
new file mode 100644
index 0000000000..985b66aa90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.GUARD_OFF.44642470.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw GUARD_OFF 44642470",
+  "killed_by": "tests/features_model.py",
+  "old": "    if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.RETURN_DEL.7839fc02.json b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.RETURN_DEL.7839fc02.json
new file mode 100644
index 0000000000..16d17d32a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/dhw_heat_cap_kw.RETURN_DEL.7839fc02.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:dhw_heat_cap_kw RETURN_DEL 7839fc02",
+  "killed_by": "tests/features_model.py",
+  "old": "    return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.BOOLOP.0b8b1121.json b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.BOOLOP.0b8b1121.json
new file mode 100644
index 0000000000..5b6500fb9b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.BOOLOP.0b8b1121.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:tanks_coupled BOOLOP 0b8b1121",
+  "killed_by": "tests/features_model.py",
+  "old": "    return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_inlet == PUMP_INLET_JOINING_PIPE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return p.tank_coupling == TANK_COUPLING_JOINED or p.pump_inlet == PUMP_INLET_JOINING_PIPE`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.RETURN_DEL.0b8b1121.json b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.RETURN_DEL.0b8b1121.json
new file mode 100644
index 0000000000..f10d292ecb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/tanks_coupled.RETURN_DEL.0b8b1121.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:tanks_coupled RETURN_DEL 0b8b1121",
+  "killed_by": "tests/features_model.py",
+  "old": "    return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_inlet == PUMP_INLET_JOINING_PIPE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_tank_coupling_kw.GUARD_OFF.323c4472.json b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_coupling_kw.GUARD_OFF.323c4472.json
new file mode 100644
index 0000000000..ce377b0631
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_coupling_kw.GUARD_OFF.323c4472.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_tank_coupling_kw GUARD_OFF 323c4472",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not tanks_coupled(p):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.BOOLOP.f0488aab.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.BOOLOP.f0488aab.json
new file mode 100644
index 0000000000..fe4bd2efab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.BOOLOP.f0488aab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw BOOLOP f0488aab",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if p is None or not (p.two_tank_modelled and tanks_coupled(p)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if p is None or not (p.two_tank_modelled or tanks_coupled(p)):`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.CLAMP_DROP.69a295c7.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.CLAMP_DROP.69a295c7.json
new file mode 100644
index 0000000000..4343d6d077
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.CLAMP_DROP.69a295c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw CLAMP_DROP 69a295c7",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        max(0.0, pump_heat_kw), buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *caps), caps, dt_hours,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0), buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *caps), caps, dt_hours,`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.589a4537.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.589a4537.json
new file mode 100644
index 0000000000..1a83ec7db1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.589a4537.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw GUARD_OFF 589a4537",
+  "killed_by": "tests/features_model.py",
+  "old": "    if pump_heat_kw is None or buf_c is None or wood_c is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.f0488aab.json b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.f0488aab.json
new file mode 100644
index 0000000000..96a42f9840
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/wood_coupling_kw.GUARD_OFF.f0488aab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:wood_coupling_kw GUARD_OFF f0488aab",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if p is None or not (p.two_tank_modelled and tanks_coupled(p)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json
new file mode 100644
index 0000000000..f3379e1c76
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.06f3a28e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP 06f3a28e",
+  "old": "            cop = max(float(self._thermal_model.marginal_cop(outdoor, \"dhw\", t)), 0.5)",
+  "reason": "Equivalent: `cop` is `ThermalModel.marginal_cop(outdoor, \"dhw\", t)`, whose every path returns `compute_cop_dhw` or `compute_cop`, both ending in `_cop_law`, which returns `max(cop, 1.0)` on the nameplate law and `np.maximum(cop, 1.0)` (cop_law.py, `priced`) on a COP map; the 0.5 floor can never bind on a finite COP, and on a NaN one `max(nan, 0.5)` is the NaN either way. Re-keyed from 67c35b2c (the same triage at main, over `compute_cop_dhw`): R11-OWNER-TWO-TANK-COUPLING-COP changed only the call to the charge-offset-aware `marginal_cop`; the clamp is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.67c35b2c.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.67c35b2c.json
deleted file mode 100644
index 73476e9036..0000000000
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.67c35b2c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP 67c35b2c",
-  "old": "            cop = max(float(self._thermal_model.compute_cop_dhw(outdoor, t)), 0.5)",
-  "reason": "Equivalent: `cop` is `compute_cop_dhw`, which returns `ThermalModel._cop_law`, whose last line is `return max(cop, 1.0)`; the 0.5 floor can never bind on a finite COP, and on a NaN one `max(nan, 0.5)` is the NaN either way. The line's text changed only because R10-COP-PARTLOAD part 2 joined its wrapped call onto one line; the clamp itself is the base's.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json
new file mode 100644
index 0000000000..15a26efaf8
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.1e27ea92.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 1e27ea92",
+  "old": "            energy_max = np.maximum(dhw_heat_kw(params, cop, cop_temps, heat_per_cop_kw(params, p_dhw_max)) * dt, 1e-9)",
+  "reason": "Equivalent in output: `dhw_heat_kw(...) * dt` is `cop * min(heat_per_cop, cap) * dt` with `cop >= 1` and `dt > 0`, so the 1e-9 floor differs from no floor only where that product is 0: `p_dhw_max == 0` (the case triaged at main as 957b7a47), or a step whose `cop_temps` reach `pump_max_outlet_c`, where `dhw_cap_per_cop_kw` is 0. At such a step the LP's upper bound is 1e-9 kWh against 0, and the back-conversion `dhw_power_kw(params, cop_temps, energy / (cop * dt))` caps the heat at that same zero cap, so the step's power is 0 either way and is clipped to [0, p_dhw_max]; what the LP may shift to other steps is at most 1e-9 kWh, under HiGHS's default primal feasibility tolerance (1e-7), so the solver reads the two bounds as one feasible set. Re-keyed from 957b7a47: R11-OWNER-TWO-TANK-COUPLING-COP replaced the product's first factors with `dhw_heat_kw`; the floor is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.957b7a47.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.957b7a47.json
deleted file mode 100644
index 25e2ea96d1..0000000000
--- a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.CLAMP_DROP.957b7a47.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 957b7a47",
-  "old": "            energy_max = np.maximum(cop * heat_per_cop_kw(params, p_dhw_max) * dt, 1e-9)",
-  "reason": "Equivalent in output: the 1e-9 floor differs from no floor only where `cop * heat_per_cop_kw(params, p_dhw_max) * dt` is 0, i.e. `p_dhw_max == 0` (COP is at least 1 and dt positive). There the LP may place up to 1e-9 kWh, and the back-conversion clips every step to [0, p_dhw_max] = 0, so the plan, and the refine pass's simulation of it, are the same array. The floor is the base's; R10-COP-PARTLOAD part 2 changed only its product's first factor.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.19b8216c.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.19b8216c.json
deleted file mode 100644
index f4b3b5308d..0000000000
--- a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.19b8216c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 19b8216c",
-  "old": "                    params, plan[j], float(room_c[j_local]) * c_dhw / max(dt * cop_room, 1e-6))",
-  "reason": "Re-keyed from 21bb873a by R10-COP-PARTLOAD p2 round 2 (the quotient became `added_power_for_heat_per_cop_kw`'s argument). `cop_room = max(cop_j, compute_cop_dhw(...))` and `cop_j = max(marginal_cop(...), 0.5)`, so `dt * cop_room >= 0.5 * dt`, which exceeds 1e-6 for any step longer than 2e-6 h; the planner's step is 0.25 h. The max cannot select its second arm.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json
new file mode 100644
index 0000000000..ccba511e82
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.22eb9569.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 22eb9569",
+  "old": "                    params, float(temps[j]), plan[j], float(room_c[j_local]) * c_dhw / max(dt * cop_room, 1e-6))",
+  "reason": "Equivalent: `cop_room = max(cop_j, marginal_cop(...))` with `cop_j = max(marginal_cop(...), 0.5)` and `marginal_cop` at least 1.0 (`_cop_law`'s floor), so `dt * cop_room >= dt`, which exceeds 1e-6 for any step longer than 1e-6 h; the planner's step is 0.25 h. The max cannot select its second arm. Re-keyed from 19b8216c (the same triage at main): R11-OWNER-TWO-TANK-COUPLING-COP moved the quotient into `dhw_added_power_kw`'s argument; the clamp is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json
new file mode 100644
index 0000000000..f85e2e90c6
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.529a17a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 529a17a0",
+  "old": "                    params, float(temps[j]), plan[j], float(deficit[b]) * c_dhw / max(dt * cop_j, 1e-6))",
+  "reason": "Equivalent: `cop_j = max(marginal_cop(...), 0.5)` and `marginal_cop` is at least 1.0 (`_cop_law`'s `max(cop, 1.0)` floor), so `dt * cop_j >= dt`, which exceeds 1e-6 for any step longer than 1e-6 h; the planner's step is `time_step_minutes / 60` = 0.25 h. The max cannot select its second arm. Re-keyed from eb4ca0bc (the same triage at main): R11-OWNER-TWO-TANK-COUPLING-COP moved the quotient into `dhw_added_power_kw`'s argument; the clamp is the base's.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.eb4ca0bc.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.eb4ca0bc.json
deleted file mode 100644
index b2ca925f03..0000000000
--- a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._repair_dhw_floor.CLAMP_DROP.eb4ca0bc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP eb4ca0bc",
-  "old": "                    params, plan[j], float(deficit[b]) * c_dhw / max(dt * cop_j, 1e-6))",
-  "reason": "R10-COP-PARTLOAD p2 round 2 moved this quotient into `added_power_for_heat_per_cop_kw`'s argument. `cop_j = max(marginal_cop(...), 0.5)`, so `dt * cop_j >= 0.5 * dt`, which exceeds 1e-6 for any step longer than 2e-6 h; the planner's step is `time_step_minutes / 60` = 0.25 h. The max cannot select its second arm.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..4a4a4200c2
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/external_heat.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:<module> GUARD_OFF e1433e05",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Equivalent: `typing.TYPE_CHECKING` is False at run time, so `if TYPE_CHECKING:` and `if False:` skip the same import on every run; only a type checker reads the arm, and the annotation it serves is a string (`from __future__ import annotations`).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_dhw_step.CMP_BOUND.46a7e2b6.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_dhw_step.CMP_BOUND.46a7e2b6.json
new file mode 100644
index 0000000000..7c40b818ce
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_dhw_step.CMP_BOUND.46a7e2b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_dhw_step CMP_BOUND 46a7e2b6",
+  "old": "        if ceiling is not None and dhw_power_thermal > 0.0:  # the pump never lifts the tank past its outlet",
+  "reason": "Equivalent (CMP_BOUND, `dhw_power_thermal > 0.0` -> `>= 0.0`): the arms differ only at dhw_power_thermal == 0.0, where the mutant's branch sets `dhw_power_thermal = min(0.0, max(ceiling - dhw_temp, 0.0) * capacity / max(dt_hours, 1e-6))`; the second operand is never negative (and NaN loses to 0.0 in Python's min, which returns the first argument unless the second compares smaller), so min returns the same 0.0 and `store_step` receives the head's argument bitwise.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/dhw_cap_per_cop_kw.GUARD_OFF.97b05f34.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/dhw_cap_per_cop_kw.GUARD_OFF.97b05f34.json
new file mode 100644
index 0000000000..d6b35460f5
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/dhw_cap_per_cop_kw.GUARD_OFF.97b05f34.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:dhw_cap_per_cop_kw GUARD_OFF 97b05f34",
+  "old": "    if params.pump_max_outlet_c is None:",
+  "reason": "Equivalent (GUARD_OFF, `if params.pump_max_outlet_c is None:` -> `if False:`): with no maximum outlet the mutant falls through to `dhw_heat_cap_kw(heat_per_cop_kw(params, params.max_electrical_power), temp, params.charge_offset_dhw_k, None)`, whose own first guard `if ceiling_c is None or ...: return None` returns the same None for every temp and offset; `heat_per_cop_kw` on the finite configured power is pure and cannot raise, so `dhw_cap_per_cop_kw` returns None on every input either way and the guard only spares a call.",
+  "verdict": "equivalent"
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 4cd13798d2..2e67a529b8 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16409,
+ "class_excess_loc": 16437,
  "const_modules_over_50": 4,
  "coordinator_attrs": 132,
  "coordinator_multiassigned_attrs": 99,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7439,
+ "max_class_loc": 7443,
  "max_method_loc": 361,
  "methods_over_150": 13,
  "methods_over_200": 6,
- "module_excess_loc": 21492,
+ "module_excess_loc": 21584,
  "name_kept_members": 37,
- "recorded_at": "82fd691f54742ebb498b9e79363e1ec14a6a2eda",
+ "recorded_at": "346ae68de9e2cdf7ddaffe199717bb5b7afb1b34",
  "seam_cut_total": 416,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
