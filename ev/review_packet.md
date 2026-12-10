# Review packet #4202
head: f5915d2e5271a24b86e3adce2a1c6e7bd562e974
base: f4452b3e903349c98acbe4c13248e30957e79303

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149177119762 success
arch-score / arch-score id=149401639779 success
budget-raise-gate / budget-raise-gate id=149401639982 failure
cancel-superseded id=149401637735 success
codeql id=149396554881 skipped
codeql / Analyze (actions) id=149401639974 success
codeql / Analyze (javascript-typescript) id=149401639015 success
codeql / Analyze (python) id=149401640988 success
gate id=149401644746 failure
governance id=149396554891 skipped
governance / env-matrix id=149401639777 success
governance / instrument-self-tests id=149401639303 success
governance / policy-docs id=149401640454 success
governance / record id=149401640475 skipped
governance / wave-script id=149401639946 success
hassfest id=149396555249 skipped
hassfest / hassfest id=149401639343 success
kernel-points id=149401712655 skipped
pr-contract / pr-contract id=149401647661 failure
prelude id=149401738289 success
sweep-self id=149402819780 success
tests id=149396555622 skipped
tests / arch-instrument id=149401642189 success
tests / briefs id=149401709337 success
tests / browser id=149401642055 success
tests / ci-ratchet id=149401645671 skipped
tests / claims-autofix id=149401645103 skipped
tests / closure-scope id=149401639611 success
tests / closures id=149401642215 failure
tests / closures-autofix id=149401643673 failure
tests / coverage id=149401641852 success
tests / coverage-ratchet id=149401644618 success
tests / fast (3.14, 1/4) id=149401642988 success
tests / fast (3.14, 2/4) id=149401643287 success
tests / fast (3.14, 3/4) id=149401642520 success
tests / fast (3.14, 4/4) id=149401643918 success
tests / graders-head-copy id=149401643761 success
tests / lane-proofs id=149401645619 success
tests / mutation id=149401639163 success
tests / mutation-autofix id=149401645476 skipped
tests / mutation-pins id=149401643052 skipped
tests / nightly-ha id=149401643899 skipped
tests / nightly-status id=149401640048 failure
tests / replay id=149401642291 failure
tests / typing id=149401643649 success
validate id=149396555028 skipped
validate / validate-hacs id=149401639521 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4202's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
structure: tests/structure.py refuses the head merged with main: head does not merge cleanly with origin/main: ['100644 4c5ef72bcc58ffa5392cff21bd6254eef3290b68 1\ttests/features_plan.py', '100644 cc15a4677b7fdaabd51d6a431f82abeda7b7acd2 2\ttests/features_plan.py']
required-red: required context `gate` concluded failure at f5915d2e5271a24b86e3adce2a1c6e7bd562e974 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4202's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 9c9c21e3: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 2b6ab7c0: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 17e604f4: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item cd1dfe98: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 142fcc22: dismissed:built in this pull request, the rest already on the roster
NOTE body item 2acc8dde: R11-OUTSIDE-HYBRID-SOURCE-P4: R11-OUTSIDE-HYBRID-SOURCE-P4 resolved on origin/handoff/audit-r11-roster
NOTE body item eb3c7eae: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item ee78bfbf: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 6c34322b: R11-OUTSIDE-HYBRID-SOURCE-P4: R11-OUTSIDE-HYBRID-SOURCE-P4 resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 9 finding item(s): 9 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_outside_hybrid_source.py
             `dev/audit/harnesses/r11_outside_hybrid_source.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 53a7d0b2c4
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 2 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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


## Review scope: delta (later round over the reviewed head f7ec56a116eec36fc7e80807b02c06ae17e5bb66)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at f7ec56a116eec36fc7e80807b02c06ae17e5bb66
Fix review: blocked f7ec56a116eec36fc7e80807b02c06ae17e5bb66 ci-red-inherited: instrument-self-tests red at the head via main 8203feae05, green on the head merged with main d30c3c1c4c

bus-nonce: 9dead937d025803ece4bc4243a0a8817

## Block

- `governance / instrument-self-tests` (job 148884572048) is red, and `merge_train.py classify f7ec56a116 --pr 4202` exits 1 with `RED ... introduced: 2`. The two INTRODUCED steps are `Show a planted owner-only canary reaching no public path of the audit pipeline` and `Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (`ev/classify_final.txt`). CI checked out the head itself (`git log -1` in the job log prints f7ec56a116..., `ev/instrument_self_tests_148884572048.log`). The head is the bot's `ci: merge main` of 8203feae05 into 524bdb66af, so these steps are red at the head under defect-root-cause.md's last paragraph, and C8 refuses a merge verdict at a RED classify.
- The cause is main, not this diff. I re-ran each check in its own worktree:
  - `python3 -I dev/audit/harnesses/owner_only_channel.py`: rc 1 `OWNER-ONLY CHANNEL BROKEN: SCOPES null ...` at the head and at main 8203feae05 alone. rc 0 `OWNER-ONLY CHANNEL HELD` at origin/main d30c3c1c4c (hotfix #4209) and at the head merged locally with d30c3c1c4c (7f5f983ebe, clean merge) (`ev/owner_only_{head,main8203fe,main,merge}.log`).
  - `python3 -I tools/audit/check_scopes.py --self-test --repo .`: rc 1 `SELF-TEST FAILED` at the head. rc 0 `SELF-TEST passed` at d30c3c1c4c and at the local merge (`ev/check_scopes_{head,main,merge}.log`).
- Remedy: merge origin/main at or after d30c3c1c4c into the head, as the `ci: merge main` bot does, and let the job re-run. The PR's own code needs no change. On the code, tests and harness this round finds no defect (`## Evidence`). This verdict's evidence supports `merge` at a head whose own diff carries from f7ec56a116 (`review_carry.py`) once its classify reads GREEN or APPROVAL-OWED.

## Findings

- pending owner confirmation: the orchestrator's comms NOTE (CMD 1) relays an owner ruling dated about 2026-12-09T22:45Z: "a red governance / instrument-self-tests never blocks a merge or a review, and it is not C8 ... If nothing else is red, the verdict is merge". That ruling is not in `dev/programme/RULINGS.md` on origin/main d30c3c1c4c. It would change defect-root-cause.md: "An `instrument-self-tests` step red at the head that the diff's scope selects (all if unread) is the pull request's finding, a block (`fix-review.md` step 11)". It would also change the same file's "a head still red takes no merge verdict (card C8)". This seat therefore did not act on it. If the owner confirms it, this verdict's evidence reads `merge`, because no other owed red is introduced. Carry: dismissed: a contract question for the owner, recorded here as pending owner confirmation, not a defect of this pull request

Round: 3 (a later round over the reviewed head ba7039eb5e; the packet's scope is `delta`. Round 2's verdict at 524bdb66af, probe/rev-4202-f487ce6c, blocked on the same inherited red.)

## Evidence

- Head measured: f7ec56a116eec36fc7e80807b02c06ae17e5bb66 (`ev/HEAD.txt`). It equals the PR head read through the REST API at the verdict. `git merge-tree --write-tree origin/main f7ec56a116` exits 0 (origin/main d30c3c1c4c). `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Delta: 524bdb66af..f7ec56a116 is the one bot commit `ci: merge main` (parents 524bdb66af, 8203feae05). `review_carry.py 524bdb66af f7ec56a116` prints `CARRY`. The three-dot diff against main over `custom_components/`, `tests/features_plan.py` and `tests/features_inputs.py` is byte-identical to round 2's once index and hunk lines are set aside. Ba7039eb..524bdb66 was reviewed in round 2.
- Production delta from main (manifest, services.py, services.yaml, strings/translations, topology.py and the card) touches no file of the PR's production diff (const, coordinator, external_heat, inputs, optimizer, thermal_model, valve_store). It also calls none of the PR's code paths. topology.py's change is layout description text (`_layouts_for`, `_positional`, `_slot_labels`). So nothing widens the scope.
- Round 1's block is resolved at this head. M10 (`priced = np.isfinite(cost)`, valve_store.py:352) and M12 (clip dropped, :353) each fail `tests/features_plan.py` with rc 1 and `1 of 174 FEATURE CHECKS (PLAN SEAM) FAILED`. The failing check is `part 2: ... a cost below zero carries no capacity and no fuel ...` (`ev/mutant_M10.diff`, `ev/run_M10.log`, `ev/mutant_M12.diff`, `ev/run_M12.log`). The unmutated head prints `ALL 174 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/run_head.log`).
- vacuous_probe (proto/vacuous-probe) at the head: `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.log`).
- Budgets: the three-dot `tests/structure_budgets.json` diff reads class_excess_loc 16928 -> 16943 and module_excess_loc 21478 -> 21529 (`ev/budget_diff.txt`). That is +15 and +51, the same raise the body states against base 53a7d0b2c4 (16929 -> 16944, 21479 -> 21530). `python3 tests/structure.py` at the head prints both at zero headroom and `STRUCTURE RATCHET PASSED` (`ev/structure.log`). The raise is unchanged since round 1, so I hunted no new payment (step 12).
- VERSION, the manifest version, the RELEASE_NOTES heading and both claim files are untouched in the three-dot diff. The manifest moved only through main's stamp.
- The body's `## Head` names 524bdb66af. The head f7ec56a116 carries to it (review_carry `CARRY`), which satisfies step 7.
- CI at the verdict (`ev/check_runs_final.txt`, `ev/classify_poll.log`): classify printed WAIT from 04:41 UTC and RED (rc 1) from 04:49 UTC. It is RED because of instrument-self-tests alone, with `gate red: none` among the owed reds. `budget-raise-gate` red is the raise's approval, which follows a merge verdict. The `tests / fast (3.14, 3/4)` and `tests / replay` failures are on superseded runs (148841134470, 148841134327); fresh runs were in progress. `tests / closures`, `tests / coverage` and `tests / fast (3.14, 1/4)` and `(3/4)` were still running when I stopped at classify's RED, so their result is unread here. `tests / nightly-status` is outside `merge_train.py owed-reds` (`ev/owed_reds.txt`). The body answers its owed reds (`tests / mutation`, `tests / fast`, `budget-raise-gate`, `pr-contract`); I checked only that they are answered.
- Comms CMD 2 (carry base recheck for a carry moved from R11-SEAM-product-text) concerns the body's carries. This delta-scoped round does not build or judge carries, so it reads none.
- Finder's harness: none (outside request #4001), as in rounds 1 and 2.

## Delta diff: git diff f7ec56a116eec36fc7e80807b02c06ae17e5bb66 f5915d2e5271a24b86e3adce2a1c6e7bd562e974
diff --git a/.claude/rules/ci-autofix.md b/.claude/rules/ci-autofix.md
index 6a5c8c6ac8..b154fa3776 100644
--- a/.claude/rules/ci-autofix.md
+++ b/.claude/rules/ci-autofix.md
@@ -76,8 +76,8 @@ a `GITHUB_TOKEN` push's `pull_request` runs are held `action_required`, so the r
 until approved: all three jobs approve them (kept until M-3), fail-soft without their
 secrets, when an App push or body edit cures it. Absent is not green (`orchestrator.md` section 11).
 
-When `mutation-autofix` goes red, run `--pin-killed` yourself. If `mutation-pins` has not concluded by `tests / mutation`'s conclusion, the pin is owed by the handoff and the body says `unmeasured`;
-`pinned` only if `--pin-killed` ran on this head. A pin stales the body's `## Red checks` `mutation` line; the reviewer re-checks it. Do not automate survivor triage,
+When `mutation-autofix` goes red, run `--pin-killed` yourself. The handoff runs `--pin-killed` on its own head and the body says `pinned`, never `unmeasured`;
+a site the diff adds or edits merges only pinned or triaged. A pin stales the body's `## Red checks` `mutation` line; the reviewer re-checks it. Do not automate survivor triage,
 golden drift, structure budgets, `no-copies`, orphan → `INERT`, or briefs lint. A new selectable script with **no** recording is
 not UNDER-SCOPED — add it to a derive lane or `--single` it; autofix cannot invent a trace.
 
diff --git a/.cursor/rules/ci-autofix.mdc b/.cursor/rules/ci-autofix.mdc
index 5191b1a3f9..1ea010c642 100644
--- a/.cursor/rules/ci-autofix.mdc
+++ b/.cursor/rules/ci-autofix.mdc
@@ -71,8 +71,8 @@ a `GITHUB_TOKEN` push's `pull_request` runs are held `action_required`, so the r
 until approved: all three jobs approve them (kept until M-3), fail-soft without their
 secrets, when an App push or body edit cures it. Absent is not green (`orchestrator.md` section 11).
 
-When `mutation-autofix` goes red, run `--pin-killed` yourself. If `mutation-pins` has not concluded by `tests / mutation`'s conclusion, the pin is owed by the handoff and the body says `unmeasured`;
-`pinned` only if `--pin-killed` ran on this head. A pin stales the body's `## Red checks` `mutation` line; the reviewer re-checks it. Do not automate survivor triage,
+When `mutation-autofix` goes red, run `--pin-killed` yourself. The handoff runs `--pin-killed` on its own head and the body says `pinned`, never `unmeasured`;
+a site the diff adds or edits merges only pinned or triaged. A pin stales the body's `## Red checks` `mutation` line; the reviewer re-checks it. Do not automate survivor triage,
 golden drift, structure budgets, `no-copies`, orphan → `INERT`, or briefs lint. A new selectable script with **no** recording is
 not UNDER-SCOPED — add it to a derive lane or `--single` it; autofix cannot invent a trace.
 
diff --git a/.github/actions/nightly-ha/action.yml b/.github/actions/nightly-ha/action.yml
index a422d7ccec..515f7eedc4 100644
--- a/.github/actions/nightly-ha/action.yml
+++ b/.github/actions/nightly-ha/action.yml
@@ -11,10 +11,26 @@ inputs:
       The Home Assistant image tag (the caller's matrix arm), or `floor` for
       the release hacs.json declares as the minimum.
     required: true
+  resolve-only:
+    description: >-
+      `true` resolves the image's tag and Home Assistant version and stops:
+      nightly.yml's change gate keys a night on the version `stable` resolves
+      to here, so the gate and the lane share this one resolver.
+    default: "false"
+outputs:
+  tag:
+    description: The image tag the arm runs.
+    value: ${{ steps.tag.outputs.tag }}
+  version:
+    description: >-
+      The Home Assistant version that tag carries (the image's io.hass.version
+      label), empty when it could not be read.
+    value: ${{ steps.tag.outputs.version }}
 runs:
   using: composite
   steps:
     - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
+      if: inputs.resolve-only != 'true'
       with:
         python-version: "3.13"
         cache: pip
@@ -37,6 +53,7 @@ runs:
     # Plus py-spy (#1758), which the driver stages into the A15 heartbeat
     # container: the Home Assistant image ships none.
     - name: Install pinned test dependencies
+      if: inputs.resolve-only != 'true'
       shell: bash
       run: >-
         pip install --require-hashes
@@ -54,20 +71,35 @@ runs:
         IMAGE: ${{ inputs.image }}
       run: |
         if [ "$IMAGE" = floor ]; then
-          tag=$(python -c 'import json; print(json.load(open("hacs.json"))["homeassistant"])')
+          tag=$(python3 -c 'import json; print(json.load(open("hacs.json"))["homeassistant"])')
+          version=$tag
         else
-          tag=$IMAGE
+          # A moving tag is pinned to the release it carries now, so the run
+          # tests the version the change gate recorded; unreadable, the arm
+          # runs the moving tag and the gate reads the version as unresolved.
+          version=$(docker buildx imagetools inspect \
+            "homeassistant/home-assistant:$IMAGE" --format '{{json .Image}}' \
+            2>/dev/null | python3 -c '
+        import json, sys
+        img = json.load(sys.stdin)
+        img = img.get("linux/amd64", img) if "config" not in img else img
+        print((img.get("config") or {}).get("Labels", {}).get("io.hass.version", ""))
+        ' 2>/dev/null || true)
+          tag=${version:-$IMAGE}
         fi
         echo "tag=$tag" >> "$GITHUB_OUTPUT"
-        echo "Home Assistant image for the $IMAGE arm: $tag"
+        echo "version=$version" >> "$GITHUB_OUTPUT"
+        echo "Home Assistant image for the $IMAGE arm: $tag (version ${version:-unresolved})"
 
     # Its own step so a registry failure is an unmistakable red here,
     # rather than a timeout somewhere inside the lane.
     - name: Pull the Home Assistant image
+      if: inputs.resolve-only != 'true'
       shell: bash
       run: docker pull "homeassistant/home-assistant:${{ steps.tag.outputs.tag }}"
 
     - name: Run the integration inside Home Assistant
+      if: inputs.resolve-only != 'true'
       shell: bash
       run: |
         python tests/nightly_ha.py \
@@ -80,7 +112,7 @@ runs:
     # red within a night. After the lane, and whatever it concluded, so
     # neither hides the other.
     - name: Verify the floor-names snapshot in Home Assistant itself
-      if: ${{ !cancelled() && inputs.image == 'floor' }}
+      if: ${{ !cancelled() && inputs.image == 'floor' && inputs.resolve-only != 'true' }}
       shell: bash
       run: >-
         python tests/ha_floor.py verify
diff --git a/.github/workflows/nightly.yml b/.github/workflows/nightly.yml
index 037215fe83..ae9bff1162 100644
--- a/.github/workflows/nightly.yml
+++ b/.github/workflows/nightly.yml
@@ -53,6 +53,70 @@ concurrency:
   cancel-in-progress: false
 
 jobs:
+  # The change gate (owner order, tvofi 2026-12-05): a night runs a lane only
+  # when something it can break on moved since that lane's last green run.
+  # It keys the night on main's sha and the Home Assistant release the
+  # `stable` arm resolves to -- through the lane's own composite action, the
+  # one resolver -- and tools/ci/nightly_gate.py decides per lane from the
+  # last green night's record: both keys equal skips every lane
+  # (`NIGHTLY UNCHANGED`), an HA-only move runs the stable arm alone, a main
+  # move runs the lanes whose input closures the diff meets. No record, an
+  # unreadable one, or a last sha off main's ancestry runs every lane. A
+  # dispatch (lanes=all) or the repository variable NIGHTLY_GATE=off forces a
+  # full run. Each skipped lane's satisfying run is published as the job's
+  # `NIGHTLY GATE` notice, which tests/nightly_status.py reads back.
+  #
+  # The record is the actions/cache entry `nightly-gate-<run id>` (restored by
+  # prefix, newest first; a cache unread for 7 days is evicted, and an evicted
+  # or absent one runs every lane), written only by nightly-gate-record below,
+  # on a run whose lanes all concluded green or were skipped here.
+  nightly-gate:
+    if: github.event_name != 'push' && inputs.lanes != 'beat'
+    runs-on: ubuntu-latest
+    timeout-minutes: 10
+    outputs:
+      mutation_nightly: ${{ steps.decide.outputs.mutation_nightly }}
+      mutation_ledger: ${{ steps.decide.outputs.mutation_ledger }}
+      slow: ${{ steps.decide.outputs.slow }}
+      ha: ${{ steps.decide.outputs.ha }}
+      ha_images: ${{ steps.decide.outputs.ha_images }}
+      ha_version: ${{ steps.ha.outputs.version }}
+    steps:
+      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
+        with:
+          fetch-depth: 0
+          persist-credentials: false
+
+      - name: Restore the last green night's record
+        uses: actions/cache/restore@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
+        with:
+          path: ${{ runner.temp }}/nightly-gate
+          key: nightly-gate-${{ github.run_id }}
+          restore-keys: nightly-gate-
+
+      - name: Resolve the Home Assistant release the stable arm runs
+        id: ha
+        uses: ./.github/actions/nightly-ha
+        with:
+          image: stable
+          resolve-only: "true"
+
+      - name: Decide the lanes
+        id: decide
+        env:
+          FORCED: ${{ github.event_name != 'schedule' || vars.NIGHTLY_GATE == 'off' }}
+          HA_VERSION: ${{ steps.ha.outputs.version }}
+        run: |
+          python3 tools/ci/nightly_gate.py decide \
+            --record "$RUNNER_TEMP/nightly-gate/record.json" \
+            --sha "$GITHUB_SHA" --ha "$HA_VERSION" \
+            $([ "$FORCED" = true ] && echo --forced) \
+            --github-output "$GITHUB_OUTPUT" | tee "$RUNNER_TEMP/gate.txt"
+          grep '^satisfied=' "$GITHUB_OUTPUT" | tail -1 | cut -d= -f2- \
+            | sed 's/^/::notice title=NIGHTLY GATE::/'
+          { echo '### nightly-gate'; echo '```'; cat "$RUNNER_TEMP/gate.txt"; echo '```'; } \
+            >> "$GITHUB_STEP_SUMMARY"
+
   # The same instrument over the whole package, which only the nightly can
   # afford. A pull request cannot see this lane at all, so it is registered in
   # `tests/nightly_status.py`'s REQUIRED_LANES and `tests/entities.py` derives
@@ -63,7 +127,10 @@ jobs:
   # of one pool, so two half-runs would each judge their own half against a
   # cap measured over the whole.
   mutation-nightly:
-    if: github.event_name != 'push' && inputs.lanes != 'beat'
+    needs: [nightly-gate]
+    if: >-
+      github.event_name != 'push' && inputs.lanes != 'beat'
+      && needs.nightly-gate.outputs.mutation_nightly == 'true'
     runs-on: ubuntu-latest
     timeout-minutes: 330
     steps:
@@ -181,14 +248,95 @@ jobs:
   # disjoint; the seed is printed in each DRAIN SHARD header, so a night's
   # draw replays as before.
   #
-  # --budget-minutes 270, mutation-nightly's sizing under the same 330-minute
-  # timeout (R10-HOTFIX-NIGHTLY-PIN-THROUGHPUT): at 240, 185 of the 320 sites
-  # run 42139479636 drew were never started, while its longest shard ended
-  # 225 minutes into its 330 (nightly_drain_breakdown.py; the jobs API's
-  # started_at and completed_at). The 60 minutes left cover the runs in
-  # flight, each under its scaled timeout.
+  # The 330-minute timeout over a 200-minute budget covers the runs in
+  # flight, each under its scaled timeout; a shard with no plan pays its own
+  # baselines out of those 200, as every shard did before the plan.
+  #
+  # THE PLAN (owner order, 2026-12-02). Each shard ran every driver's baseline
+  # and the null control before its first mutant -- 69 of its 270 minutes on
+  # run 47457229117 -- and drew 80 sites, of which 51 to 55 of the night's 320
+  # were evaluated on runs 47457229117 and 47242562693
+  # (dev/audit/harnesses/nightly_drain_breakdown.py). mutation-ledger-plan
+  # now pays those runs once and deals the night's whole anchors to the four
+  # shards by the sweep drive_pool charges (`plan_slices`), within each
+  # shard's 200 minutes on 4 workers; a shard with the plan starts driving at
+  # once. Four, not more: the runner minutes stay where they were, and each
+  # further shard spends its setup and its last admission's slack out of the
+  # same total. A missing or failed plan leaves each shard drawing and
+  # baselining exactly as before (`load_plan`).
+  mutation-ledger-plan:
+    needs: [nightly-gate]
+    if: >-
+      github.ref == 'refs/heads/main' && github.event_name != 'push' && inputs.lanes != 'beat'
+      && needs.nightly-gate.outputs.mutation_ledger == 'true'
+    runs-on: ubuntu-latest
+    timeout-minutes: 150
+    steps:
+      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
+        with:
+          fetch-depth: 0
+          persist-credentials: false
+
+      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
+        with:
+          python-version: "3.13"
+          cache: pip
+          cache-dependency-path: tests/requirements-*.txt
+
+      - name: Install pinned test dependencies
+        run: >-
+          pip install --require-hashes
+          --build-constraint tests/requirements-build.txt
+          -r tests/requirements-ci.txt
+
+      - name: Restore the prior pool measurement
+        uses: actions/cache/restore@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
+        with:
+          path: ${{ runner.temp }}/pool-seed
+          key: pool-seconds-${{ github.run_id }}
+          restore-keys: pool-seconds-
+
+      - name: Baseline every drain driver once and deal the shards
+        run: |
+          set -o pipefail
+          python3 tests/mutation_table.py \
+            --scope full --make-plan "$RUNNER_TEMP/drain-plan" --shards 4 \
+            --jobs 4 --seed "${{ github.run_id }}" --budget-minutes 200 \
+            --pool-seconds "$RUNNER_TEMP/pool-seed/pool_seconds.json" \
+            | tee "$RUNNER_TEMP/drain-plan.txt"
+          { echo '### mutation-ledger-plan'; echo '```'
+            grep -E '^DRAIN PLAN' "$RUNNER_TEMP/drain-plan.txt" || true; echo '```'
+          } >> "$GITHUB_STEP_SUMMARY"
+
+      # This job measured every driver's pool cost, so it carries the seed
+      # forward (RCA-1565), whatever the plan concluded.
+      - name: Save the pool measurement for the next nightly
+        if: always()
+        run: |
+          mkdir -p "$RUNNER_TEMP/pool-seed"
+          cp "$RUNNER_TEMP/drain-plan/pool_seconds.json" \
+             "$RUNNER_TEMP/pool-seed/pool_seconds.json" 2>/dev/null \
+            && echo "staged the pool measurement for the cache" \
+            || echo "no pool_seconds.json measured this run; the prior seed stays"
+
+      - uses: actions/cache/save@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
+        if: always()
+        continue-on-error: true
+        with:
+          path: ${{ runner.temp }}/pool-seed
+          key: pool-seconds-${{ github.run_id }}
+
+      - uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 # v7.0.2
+        with:
+          name: drain-plan
+          path: ${{ runner.temp }}/drain-plan/plan.json
+          if-no-files-found: ignore
+
   mutation-ledger:
-    if: github.ref == 'refs/heads/main' && github.event_name != 'push' && inputs.lanes != 'beat'
+    needs: [nightly-gate, mutation-ledger-plan]
+    if: >-
+      !cancelled() && github.ref == 'refs/heads/main' && github.event_name != 'push'
+      && inputs.lanes != 'beat' && needs.nightly-gate.outputs.mutation_ledger == 'true'
     runs-on: ubuntu-latest
     timeout-minutes: 330
     strategy:
@@ -226,6 +374,14 @@ jobs:
           key: pool-seconds-${{ github.run_id }}
           restore-keys: pool-seconds-
 
+      - name: Download the night's drain plan
+        id: plan
+        uses: actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333 # v8.0.2
+        continue-on-error: true
+        with:
+          name: drain-plan
+          path: ${{ runner.temp }}/drain-plan
+
       # Survivors are listed for a human verdict, never triaged here
       # (ci-autofix.md); the step is green on them, and red only when the
       # run itself refused or crashed, which leaves no status behind.
@@ -237,7 +393,8 @@ jobs:
           python3 tests/mutation_table.py \
             --scope full --drain "$out" --shard ${{ matrix.shard }}/4 \
             --max 80 --jobs 4 \
-            --seed "${{ github.run_id }}" --budget-minutes 270 \
+            --seed "${{ github.run_id }}" --budget-minutes 200 \
+            --plan "$RUNNER_TEMP/drain-plan/plan.json" \
             --pool-seconds "$RUNNER_TEMP/pool-seed/pool_seconds.json" \
             | tee "$RUNNER_TEMP/mutation-ledger.txt"
           test -s "$out/status"
@@ -265,7 +422,7 @@ jobs:
       # second saver would collide): shard 1's file is its own measurement
       # merged over the prior seed, which every shard restored alike.
       - name: Save the pool measurement for the next nightly
-        if: always() && matrix.shard == 1
+        if: always() && matrix.shard == 1 && steps.plan.outcome != 'success'
         run: |
           mkdir -p "$RUNNER_TEMP/pool-seed"
           cp "$RUNNER_TEMP/mutation-ledger/pool_seconds.json" \
@@ -274,7 +431,7 @@ jobs:
             || echo "no pool_seconds.json measured this run; the prior seed stays"
 
       - uses: actions/cache/save@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
-        if: always() && matrix.shard == 1
+        if: always() && matrix.shard == 1 && steps.plan.outcome != 'success'
         # Fail-soft: a cache key is immutable, so a RE-RUN of this job (same
         # run_id) would collide on the key. The seed is a bound cover, not a
         # verdict -- a missed save only means the next nightly restores an older
@@ -460,7 +617,10 @@ jobs:
             "${{ steps.record.outputs.status }}"
 
   slow:
-    if: github.event_name != 'push' && inputs.lanes != 'beat'
+    needs: [nightly-gate]
+    if: >-
+      github.event_name != 'push' && inputs.lanes != 'beat'
+      && needs.nightly-gate.outputs.slow == 'true'
     runs-on: ubuntu-latest
     timeout-minutes: 150
     steps:
@@ -567,7 +727,10 @@ jobs:
   # the two cannot drift. tests.yml's own comment on that job carries the
   # lane's history (#511, #2056, #533). Not a required context.
   nightly-ha:
-    if: github.event_name != 'push' && inputs.lanes != 'beat'
+    needs: [nightly-gate]
+    if: >-
+      github.event_name != 'push' && inputs.lanes != 'beat'
+      && needs.nightly-gate.outputs.ha == 'true'
     runs-on: ubuntu-latest
     timeout-minutes: 45
     # Unrequired, and on a pull request its verdict is about the pull
@@ -582,8 +745,10 @@ jobs:
       matrix:
         # The floor the integration supports (#514), and whatever is current.
         # `floor` is resolved by the composite action from hacs.json, so the
-        # lane follows the declared floor rather than a second literal.
-        image: ["floor", "stable"]
+        # lane follows the declared floor rather than a second literal. The
+        # change gate names the arms tonight's inputs reach (both unless one
+        # is unchanged since its last green run).
+        image: ${{ fromJSON(needs.nightly-gate.outputs.ha_images) }}
     steps:
       - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
 
@@ -591,6 +756,74 @@ jobs:
         with:
           image: ${{ matrix.image }}
 
+  # Writes the change gate's record for the next night (nightly-gate above),
+  # only when every lane concluded green or was skipped by the gate, so a red
+  # lane is never recorded and the next night reruns it. A lane that ran now
+  # rests on this run; a skipped one keeps its last green run.
+  nightly-gate-record:
+    needs: [nightly-gate, mutation-nightly, mutation-ledger-plan,
+            mutation-ledger, mutation-ledger-push, slow, nightly-ha]
+    if: >-
+      !cancelled() && github.ref == 'refs/heads/main' && github.event_name != 'push'
+      && inputs.lanes != 'beat'
+    runs-on: ubuntu-latest
+    timeout-minutes: 10
+    steps:
+      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
+        with:
+          persist-credentials: false
+
+      - name: Restore the last green night's record
+        uses: actions/cache/restore@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
+        with:
+          path: ${{ runner.temp }}/nightly-gate
+          key: nightly-gate-${{ github.run_id }}
+          restore-keys: nightly-gate-
+
+      - name: Record the lanes this run proved green
+        id: record
+        env:
+          NEEDS: ${{ toJSON(needs) }}
+          HA_VERSION: ${{ needs.nightly-gate.outputs.ha_version }}
+          HA_IMAGES: ${{ needs.nightly-gate.outputs.ha_images }}
+        run: |
+          ran=$(python3 - <<'PY'
+          import json, os
+          needs = json.loads(os.environ["NEEDS"])
+          res = {k: v.get("result") for k, v in needs.items()}
+          if any(r not in ("success", "skipped") for r in res.values()):
+              print("RED")
+          else:
+              lanes = [k for k in ("mutation-nightly", "slow") if res[k] == "success"]
+              if res["mutation-ledger"] == "success" and res["mutation-ledger-push"] == "success":
+                  lanes.append("mutation-ledger")
+              if res["nightly-ha"] == "success":
+                  lanes += [f"nightly-ha ({a})" for a in json.loads(os.environ["HA_IMAGES"] or "[]")]
+              print(" ".join(json.dumps(x) for x in lanes))
+          PY
+          )
+          if [ "$ran" = RED ]; then
+            echo "a lane did not conclude green: no record written; the next night reruns it" \
+              | tee -a "$GITHUB_STEP_SUMMARY"
+            exit 0
+          fi
+          eval "set -- $ran"
+          python3 tools/ci/nightly_gate.py record \
+            --record "$RUNNER_TEMP/nightly-gate/record.json" \
+            --out "$RUNNER_TEMP/nightly-gate-new/record.json" \
+            --sha "$GITHUB_SHA" --ha "$HA_VERSION" --run "$GITHUB_RUN_ID" --ran "$@" \
+            | tee -a "$GITHUB_STEP_SUMMARY"
+          echo "save=true" >> "$GITHUB_OUTPUT"
+
+      - uses: actions/cache/save@55cc8345863c7cc4c66a329aec7e433d2d1c52a9 # v6.1.0
+        if: steps.record.outputs.save == 'true'
+        # A re-run of this job collides on the run's key: the record it would
+        # write is the one already saved, so a missed save is never a wrong one.
+        continue-on-error: true
+        with:
+          path: ${{ runner.temp }}/nightly-gate-new
+          key: nightly-gate-${{ github.run_id }}
+
   # record-autofix — the record beat for rowless merges, mechanical (R9-FR-10,
   # issue #1952, owner-approved 2026-10-04). `record` (governance.yml) reddens
   # on main after every rowless merge, and clearing it was fully manual: a seat
diff --git a/blueprints/automation/notifications.yaml b/blueprints/automation/notifications.yaml
index d6eeaaee75..8e45bc8777 100644
--- a/blueprints/automation/notifications.yaml
+++ b/blueprints/automation/notifications.yaml
@@ -121,8 +121,10 @@ action:
                 {% if data.saving_pct is not none
                 %}({{ data.saving_pct | round(0) }} %) {% endif
                 %}less than a plain thermostat would have{% endif %}.
-                {%- if data.saving_sek is not none and data.saving_includes_wood %}
-                The saving includes heat from wood. Firewood's cost is not counted.
+                {%- if data.saving_sek is not none and data.saving_wood_cost == 'estimated' %}
+                The saving subtracts an estimated firewood cost.
+                {%- elif data.saving_sek is not none and data.saving_includes_wood %}
+                The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.
                 {%- endif %}
                 {%- if data.saving_below_meter_floor %}
                 No saving is stated for a month whose baseline used under half the energy the meter recorded: a baseline that low is a fault, not a saving.
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 4d332934a5..de18a99f5a 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -410,6 +410,9 @@ from .const import (
     CONF_COMPRESSOR_FREQ_ENTITY,
     CONF_COMPRESSOR_FREQ_SENSOR,
     CONF_FLOW_METER_ENTITY,
+    CONF_HOUSE_FLOW_METER_ENTITY,
+    CONF_HOUSE_SUPPLY_TEMP_ENTITY,
+    CONF_HOUSE_RETURN_TEMP_ENTITY,
     CONF_THERMAL_POWER_ENTITY,
     CONF_THERMAL_POWER_SOURCE,
     CONF_POWER_SOURCE,
@@ -502,7 +505,7 @@ from . import (
 from .wood_fuel import wood_furnace_on
 from .entry_config import placed
 from . import cop_law
-from .flow_meter import needs_probes
+from .flow_meter import house_meter_page, house_meter_refusal, house_probe_suggestions, needs_probes
 from .thermal_model import (
     ThermalParameters,
     dhw_enabled_from_config,
@@ -1708,6 +1711,10 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities_metering", CONF_COMPRESSOR_FREQ_ENTITY, _STORED, _entity_of('number'), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_SENSOR, _STORED, _entity_of('sensor', 'frequency'), group="compressor"),
     _F("entities_metering", CONF_FLOW_METER_ENTITY, _STORED, _entity_of('sensor'), group="compressor"),
+    # The house circuit's meter, on the emitters' water; its probes pre-fill from that water's (flow_meter).
+    _F("entities_metering", CONF_HOUSE_FLOW_METER_ENTITY, _STORED, _entity_of('sensor'), group="compressor"),
+    _F("entities_metering", CONF_HOUSE_SUPPLY_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="compressor"),
+    _F("entities_metering", CONF_HOUSE_RETURN_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="compressor"),
     # Two words, not a toggle: "control" is the moment actuation begins (T7 #61).
     _F("entities_metering", CONF_FREQ_CONTROL_MODE, DEFAULT_FREQ_CONTROL_MODE, _select([FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL], "freq_control_mode"), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MIN_HZ, _number(1, 250, 1, 'Hz'), group="compressor"),
@@ -1990,14 +1997,10 @@ def _field_marker(row: _F, current: dict[str, Any], hass: HomeAssistant) -> Any:
             return vol.Optional(
                 row.key, description={"suggested_value": existing}
             )
-        if row.key == CONF_HOUSE_POWER_ENTITY:
-            suggestion = topology.suggest_house_power_entity(
-                None, _house_power_candidates(hass)
-            )
-            if suggestion:
-                return vol.Optional(
-                    row.key, description={"suggested_value": suggestion}
-                )
+        suggestion = (topology.suggest_house_power_entity(None, _house_power_candidates(hass))
+                      if row.key == CONF_HOUSE_POWER_ENTITY else house_probe_suggestions(current).get(row.key))
+        if suggestion:
+            return vol.Optional(row.key, description={"suggested_value": suggestion})
         return vol.Optional(row.key)
     if default is _SUGGESTED:
         return _suggested_optional(current, row.key)
@@ -3518,10 +3521,11 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             cleaned = _clear_absent(flat, step_id, merged) if clear else flat
             if check is not None:
                 errors = await check(cleaned, current)
-            errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current)
+            errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current) or house_meter_refusal(
+                cleaned, current)
             if not errors:
                 return await self._save_or_menu(
-                    finish(cleaned, merged) if finish is not None else cleaned
+                    house_meter_page(finish(cleaned, merged) if finish is not None else cleaned, current)
                 )
             current = {**current, **cleaned}
         return self.async_show_form(
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 5f14640f6b..41bee22766 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1337,6 +1337,11 @@ CONF_COMPRESSOR_FREQ_SENSOR: Final = "compressor_freq_sensor"
 #: source; past a DHW diverter on the space side, or before it with
 #: ``CONF_HEAT_METER_SEES_DHW`` on. Measured heat (``flow_meter``).
 CONF_FLOW_METER_ENTITY: Final = "flow_meter_entity"
+# Optional house-circuit meter on the emitters' water, after any valve or buffer:
+# the heat they received (``flow_meter.read_house_heat_kw``), never the pump's.
+CONF_HOUSE_FLOW_METER_ENTITY: Final = "house_flow_meter_entity"
+CONF_HOUSE_SUPPLY_TEMP_ENTITY: Final = "house_supply_temp_entity"
+CONF_HOUSE_RETURN_TEMP_ENTITY: Final = "house_return_temp_entity"
 #: Optional sensor carrying the heat the pump delivers, in W or kW (#1955
 #: fold e). The direct reading of what the flow meter estimates, so it
 #: outranks the meter whenever it is configured, and with a power entity it
@@ -1903,6 +1908,8 @@ INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = 30.0
 INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = 30.0
 # Flow is read with those two temperatures, so it shares their horizon.
 INPUT_MAX_AGE_MINUTES[CONF_FLOW_METER_ENTITY] = 30.0
+INPUT_MAX_AGE_MINUTES.update(dict.fromkeys(  # the house circuit's three, on the pump loop's horizon
+    (CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), 30.0))
 # A thermal meter is read with the electrical one it is divided by.
 INPUT_MAX_AGE_MINUTES[CONF_THERMAL_POWER_ENTITY] = 30.0
 
@@ -1931,6 +1938,7 @@ INPUT_ON_CHANGE_MAX_AGE_MINUTES: Final = {
     CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: math.inf,
     CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: math.inf,
     CONF_FLOW_METER_ENTITY: math.inf,
+    **dict.fromkeys((CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), math.inf),
     # Heat holds 0 kW while the pump idles, as electricity does.
     CONF_THERMAL_POWER_ENTITY: math.inf,
     # The room probe's own humidity channel: the room's quiet-store bound.
@@ -1968,6 +1976,7 @@ INPUT_PLAUSIBLE_RANGE_C: Final = {
     CONF_WOOD_TANK_TOP_ENTITY: WATER_RANGE_C,
     CONF_WOOD_TANK_BOTTOM_ENTITY: WATER_RANGE_C,
     CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: WATER_RANGE_C,
+    **dict.fromkeys((CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), WATER_RANGE_C),
     CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: WATER_RANGE_C,
     CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY: WATER_RANGE_C,
     CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: WATER_RANGE_C,
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 2e11f7af56..8114e426ba 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -348,9 +348,13 @@ from . import pump_schedule
 from homeassistant.helpers import issue_registry as ir
 from .open_meteo import OpenMeteoSolar
 from .wood_fuel import (
+    WOOD_SOURCE,
     simulate_wood_slots,
     wood_furnace_on,
     wood_fuel_from_parts,
+    wood_fuel_price,
+    wood_fuel_sek_per_kwh,
+    wood_settlement,
 )
 from .thermal_model import (
     ThermalModel,
@@ -370,7 +374,7 @@ from .thermal_model import (
     immersion_over,
     plan_step_runs,
     planned_draw_runs,
-    probe_install,
+    flow_setpoint_driven, probe_install,
     partload_factor,
     power_for_heat_per_cop_kw,
 )
@@ -1023,8 +1027,12 @@ def _replay_step(
     dt_h: float,
     hour_of_day: float,
     measured_heat_kw: float | None,
+    house_heat_kw: float | None = None,
 ) -> ThermalState:
-    """The interval replay's model step: the worker's job, shipped by name (P10)."""
+    """The interval replay's model step: the worker's job, shipped by name (P10).
+
+    ``house_heat_kw`` is the house circuit's metered heat, the emitter node's
+    delivery on a valved step (``ThermalModel.simulate_step``)."""
     wind_speed, precipitation = weather
     return model.simulate_step(
         state,
@@ -1041,6 +1049,7 @@ def _replay_step(
         # byte-inert.
         hour_of_day=hour_of_day,
         measured_heat_kw=measured_heat_kw,
+        house_heat_kw=house_heat_kw,
     )
 
 
@@ -1077,7 +1086,7 @@ async def _replay_interval(
     temperature they read off the prediction, so the replay is one function;
     ``heat_kw`` is what the interval delivered (:func:`_interval_measured_heat_kw`,
     or a counter span's), and ``label`` names the learner in the debug line a
-    failed simulation leaves. The inputs are read here, on the loop;
+    failed simulation leaves. The inputs, the house meter among them, are read here, on the loop;
     :func:`_replay_step` runs in the process worker.
     """
     try:
@@ -1085,7 +1094,7 @@ async def _replay_interval(
             coord.hass, _replay_step, coord._thermal_model, previous_state,
             previous_power, outdoor, coord._current_weather(), dt_h,
             previous_time.hour + previous_time.minute / 60.0,
-            heat_kw,
+            heat_kw, coord._flow_bias.house_heat_kw,
         )
     except Exception as err:  # noqa: BLE001
         _LOGGER.debug("%s learning simulation failed: %s", label, err)
@@ -1609,7 +1618,7 @@ class ForecastArrays(NamedTuple):
             blank,
         )
 
-    def series(self, external_heat_kw: np.ndarray | None) -> ForecastSeries:
+    def series(self, external_heat_kw: np.ndarray | None, fuel_sek_per_kwh: Mapping[str, float | None] | None = None) -> ForecastSeries:
         """The solve's forecast; the live plan and the what-if it is differenced
         against build it alike, the price sigma (#34) and humidity (#21) included."""
         return ForecastSeries(
@@ -1617,6 +1626,7 @@ class ForecastArrays(NamedTuple):
             precipitation=self.precipitation, solar_radiation=self.solar_radiation,
             price_known=self.price_known, pv_surplus=self.pv_surplus, price_sigma=self.price_sigma,
             humidity=_humidity_with_data(self.humidity), external_heat_kw=external_heat_kw,
+            fuel_sek_per_kwh=fuel_sek_per_kwh,
         )
 
 
@@ -6180,7 +6190,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             **duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action),
             start_time=solve_now,
             approach=draw_range.solve_approach(self._accuracy.draw, params, solve_now.timestamp()),
-            forecast=horizon.series(self._external_heat_forecast(n)),
+            forecast=horizon.series(self._external_heat_forecast(n), {WOOD_SOURCE: wood_fuel_sek_per_kwh(ctx._config)}),
             limits=SolveLimits(
                 space_pins=space_pins,
                 dhw_pins=dhw_pins,
@@ -6628,7 +6638,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # The pump's own water (#1067; ``flow_meter.observe_water``), after the
         # mode read its run state reads. Written every cycle INCLUDING the
         # unreadable case: ``observe_temps`` clears what it is not given.
-        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals)
+        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
         self._check_pump_mode_expired()
         # The arbiter's own gate, wired here: the coordinator owns both
         # sides of the seam, so setpoint_check needs no import-time hook
@@ -8046,6 +8056,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             local_tz=dt_util.DEFAULT_TIME_ZONE,
             partload_at=partload_factor,
         )
+        data.update(wood_fuel_price(ctx._config))
         # Only surface the manual-plan key while an override is actually active,
         # so a plan-free solve (the golden fixtures included) is byte-for-byte
         # unchanged from before this feature existed.
@@ -8495,8 +8506,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         horizon's job is to expire the per-cycle *level*, which is the reading
         that can go quietly out of date.
         """
-        new_state = getattr(event, "data", {}).get("new_state")
-        raw = getattr(new_state, "state", None) if new_state is not None else None
+        raw = getattr(getattr(event, "data", {}).get("new_state"), "state", None)
         flag = None
         if raw is not None and str(raw).lower() not in ("unknown", "unavailable"):
             flag = parse_bool(raw)
@@ -9768,7 +9778,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         if pending is not None and pending.get("split") is not None and pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0):
             # An unplanned charge is no running space sample (#3760): the pending split's own evidence.
             space_frozen = self._learning_frozen(CONF_POWER_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT, evidence=_space_evidence(self, pending["split"]))
-            draw_range.fold(self._accuracy.draw, self._measured_power, pending["split"], ctx._thermal_params, frozen=space_frozen is not None, distorted=_cop_fold_blocked(self), defrost=defrost_window.any_defrost, command=pending.get("flow_command"), ceiling_frozen=_ceiling_frozen(self), span=draw_range.Span(pending["when"].timestamp(), now.timestamp(), heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending["split"])), pending.get("mode") == "system_identification"))
+            draw_range.fold(self._accuracy.draw, self._measured_power, pending["split"], ctx._thermal_params, frozen=space_frozen is not None, distorted=_cop_fold_blocked(self), defrost=defrost_window.any_defrost, command=pending.get("flow_command"), ceiling_frozen=_ceiling_frozen(self), span=draw_range.Span(pending["when"].timestamp(), now.timestamp(), heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending["split"])), pending.get("mode") == "system_identification", not flow_setpoint_driven(ctx._config)))
 
         # T5 #16: settle every matured lead-time promise against the same
         # measured temperature the one-step sample below uses. The window
@@ -9884,8 +9894,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             # T6 #52: the assumptions this interval starts under, for the
             # diagnosis re-run when it settles.
             "diag": self._capture_diagnosis_inputs(), **{k: self._current_action.get(k) for k in SETTLEMENT_KEYS},
-            # On a wood house, whether wood heats it: the ledger calibrates from those it does not.
-            "wood_heated": self._external_heat.state.heating() if wood_furnace_on(ctx._config) else None,
+            # On a wood house, whether wood heats it and, where it does, its fuel.
+            **wood_settlement(ctx._config, self._external_heat.state.heating(), self._external_heat.state.free_heat_kw),
         }
     def _dhw_probe_temperature(self) -> float | None:
         """The tank's MEASURED temperature, or ``None`` when there is none.
@@ -10824,9 +10834,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             learner_samples=self._house_heat_loss_samples,
             max_power_kw=params.max_electrical_power,
             cop=self._thermal_model.compute_cop(state.outdoor_temperature),
-            plan_power_kw=float(self._current_action.get("power", 0.0)),
-            # The slab pair must be the configured house's own (#943).
-            house=HousePlant.of_params(params),
+            plan_power_kw=float(self._current_action.get("power", 0.0)), interval_start=heat_energy.meter_of(self).cycle[0],
+            # The slab pair must be the configured house's own (#943); the heat's interval is the meter's cycle.
+            house=HousePlant.of_params(params), measured_heat_kw=_interval_measured_heat_kw(self),
         )
         if override is None:
             return
diff --git a/custom_components/heatpump_optimizer/draw_range.py b/custom_components/heatpump_optimizer/draw_range.py
index f6b1c6a86e..3446678257 100644
--- a/custom_components/heatpump_optimizer/draw_range.py
+++ b/custom_components/heatpump_optimizer/draw_range.py
@@ -82,10 +82,12 @@ ASK_FOLLOWS = "follows"
 ASK_IGNORED = "does_not_follow"
 ASK_UNOBTAINABLE = "unobtainable"
 ASK_PENDING = "pending"
-#: Idle draws kept: a day of the default cycle. An install the arbiter
-#: commands through a flow set-point (``command``) is idle while the held
-#: set-point is the gate, and its meter then reads the circulation pump and
-#: the controller, which on some pumps sit above ``RUNNING_FLOOR_KW``.
+#: Idle draws kept: a day of the default cycle. The meter of an idle pump
+#: reads the circulation pump, a crankcase heater and the controller, which on
+#: some pumps sit above ``RUNNING_FLOOR_KW``. An install the arbiter commands
+#: through a flow set-point (``command``) is idle while the held set-point is
+#: the gate (``is_idle_reading``); every other surface while the plan asks
+#: nothing (``is_plan_idle_reading``).
 IDLE_WINDOW = 48
 #: The idle draw is the median of at least this many idle readings ...
 MIN_IDLE = 12
@@ -656,7 +658,7 @@ class DrawRange:
             self.engaged = True
 
     def observe_idle(self, drawn_kw: float) -> None:
-        """Fold one reading taken while the held set-point was the gate."""
+        """Fold one idle reading (``is_idle_reading``, ``is_plan_idle_reading``)."""
         self.idle.append(float(drawn_kw))
 
     def planned(
@@ -1018,6 +1020,20 @@ def is_idle_reading(dhw_kw: float, command: Any, *, blocked: bool) -> bool:
     )
 
 
+def is_plan_idle_reading(drawn_kw: float, split: tuple[float, float], min_kw: float, *, blocked: bool) -> bool:
+    """One interval's meter reading is an idle reading on a surface no flow
+    set-point commands: the plan asked neither circuit to run, nothing is
+    ``blocked`` on the meter, and ``IDLE_MARGIN`` times the reading is under
+    the configured minimum ``min_kw``. A reading reaching it may be the
+    compressor at its modulation floor, or a pump that runs on its own whatever
+    the plan asks, so the learned floor never refuses a draw at the minimum."""
+    return (
+        not blocked
+        and not planned_draw_runs(*split)
+        and IDLE_MARGIN * drawn_kw < min_kw
+    )
+
+
 def fold(
     draw: DrawRange,
     drawn_kw: float | None,
@@ -1038,7 +1054,9 @@ def fold(
     keyed to. ``command`` is the flow set-point the arbiter holds
     (``pump_arbiter.flow_command``: ``written_c``, ``gate_c``,
     ``ceiling_c``), or ``None`` where nothing commands the draw. An interval
-    held at the gate with no hot water asked is an idle reading.
+    held at the gate with no hot water asked is an idle reading; with
+    ``span.plan_idle`` (an install no flow set-point drives), one
+    :func:`is_plan_idle_reading` names is.
 
     ``span.experiment``: the system-identification experiment commanded the
     interval -- the mode the interval's own action carried, captured beside
@@ -1078,8 +1096,14 @@ def fold(
     running = is_running_space(drawn_kw, *split, frozen=frozen, distorted=distorted, defrost=defrost)
     kind = None if span is None else note_approach(
         draw, drawn_kw, split, params, span, sample=not sweep and (running or not blocked))
+    reading = None if kind else drawn_kw
+    if span is not None and span.plan_idle:
+        idle = reading is not None and is_plan_idle_reading(
+            reading, split, float(params.min_electrical_power), blocked=blocked)
+    else:
+        idle = is_idle_reading(split[1], command, blocked=blocked)
     _fold_window(
-        draw, None if kind else drawn_kw, split, params, blocked=blocked, running=running,
+        draw, reading, split, params, idle=idle, running=running,
         command=command, experiment_s=experiment_s, ceiling_frozen=ceiling_frozen, sweep=sweep)
 
 
@@ -1089,7 +1113,7 @@ def _fold_window(
     split: tuple[float, float],
     params: Any,
     *,
-    blocked: bool,
+    idle: bool,
     running: bool,
     command: Any = None,
     experiment_s: float | None = None,
@@ -1098,14 +1122,14 @@ def _fold_window(
 ) -> None:
     """:func:`fold`'s window, idle and ceiling arms, the map rows already
     committed: the interval as a running sample (``running``,
-    :func:`is_running_space`), an idle reading (nothing ``blocked`` on the
-    meter), or a ceiling-store sample. ``drawn_kw`` is ``None`` after the
+    :func:`is_running_space`), an idle reading (``idle``, which :func:`fold`
+    decided), or a ceiling-store sample. ``drawn_kw`` is ``None`` after the
     approach took the interval; ``sweep`` marks a sweep's interval.
     """
-    space, dhw = split
+    space = split[0]
     if drawn_kw is None:
         return
-    if not sweep and is_idle_reading(dhw, command, blocked=blocked):
+    if not sweep and idle:
         draw.observe_idle(drawn_kw)
     if not running:
         return
@@ -1128,6 +1152,10 @@ class Span(NamedTuple):
     charged: bool = False
     #: The system-identification experiment commanded it (``fold``'s ceiling arm).
     experiment: bool = False
+    #: No flow set-point drives the install (``thermal_model.flow_setpoint_driven``
+    #: false): an interval the plan asked nothing of is an idle reading
+    #: (``is_plan_idle_reading``), not only one held at the gate.
+    plan_idle: bool = False
 
 
 def inside_approach(draw: DrawRange | None) -> float | None:
diff --git a/custom_components/heatpump_optimizer/duty_legs.py b/custom_components/heatpump_optimizer/duty_legs.py
index 1883e7b6dd..92526d3841 100644
--- a/custom_components/heatpump_optimizer/duty_legs.py
+++ b/custom_components/heatpump_optimizer/duty_legs.py
@@ -162,8 +162,10 @@ def _mode_runs(
     the tank flat). An entry is a step's first leg after an idle step, or
     step 0's when the plan starts ``stopped``. The cut run starts at the last
     entry at or before the slot and is joined to ``before`` only from a
-    running start. It ends where the run does, so an idle step right of it
-    still continues it.
+    running start. It ends where the run does or before the first idle step
+    right of it, which stops the compressor: a hot-water share entered from
+    running heating and ended by a stop delivered nothing on Bankaifan's
+    recording (#3529, comment 7556716141).
     """
     codes = np.stack([first, np.where(two, last, IDLE)], axis=-1).reshape(*first.shape[:-1], -1)
     minutes = np.stack([first_min, step_minutes - first_min], axis=-1).reshape(codes.shape)
@@ -181,7 +183,10 @@ def _mode_runs(
     entry = np.zeros(codes.shape, dtype=bool)
     entry[..., ::2] = (first != IDLE) & np.roll(first == IDLE, 1, axis=-1)
     cut = np.maximum(s_idx, np.maximum.accumulate(np.where(entry, idx, 0), axis=-1))
-    cut_run = np.take_along_axis(cum, e_idx + 1, axis=-1) - np.take_along_axis(cum, cut, axis=-1)
+    stop = np.repeat(first == IDLE, 2, axis=-1)
+    next_stop = np.flip(np.minimum.accumulate(np.flip(np.where(stop, idx, idx[-1] + 1), -1), axis=-1), -1)
+    cut_end = np.minimum(e_idx, next_stop - 1)
+    cut_run = np.take_along_axis(cum, cut_end + 1, axis=-1) - np.take_along_axis(cum, cut, axis=-1)
     cut_run = np.where((cut == 0) & (codes == before) & (not stopped), math.inf, cut_run)
     left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)
     right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)
@@ -193,9 +198,9 @@ def _with_minimums(
 ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
     """The legs after the minimum-leg rule, to a fixed point.
 
-    R1: a hot-water run, cut at its entry from a stop, shorter than
-    ``dhw_min`` in a split step is lengthened to it, the heating leg
-    shrinking; a heating leg left under
+    R1: a hot-water run shorter than ``dhw_min`` in a split step is
+    lengthened to it, the heating leg shrinking; the run is cut at its entry
+    from a stop and at its exit into one. A heating leg left under
     :data:`SPLIT_MIN_MINUTES` serves the step whole hot water. R2: a heating
     run with hot water on both sides and shorter than ``heat_min`` serves its
     step whole hot water. Both only turn legs into hot water or lengthen it,
diff --git a/custom_components/heatpump_optimizer/flow_lift.py b/custom_components/heatpump_optimizer/flow_lift.py
index 25b8e27b09..98cc4c8c9d 100644
--- a/custom_components/heatpump_optimizer/flow_lift.py
+++ b/custom_components/heatpump_optimizer/flow_lift.py
@@ -148,11 +148,15 @@ class FlowCurveBias:
     #: This cycle's thermal output in kW read off the flow meter, or
     #: ``None`` (#2016). Set by ``observe_temps``; not persisted.
     heat_output_kw: float | None = None
+    #: This cycle's house-circuit heat in kW (``flow_meter.read_house_heat_kw``),
+    #: or ``None``; the interval replay's emitter node. Not persisted.
+    house_heat_kw: float | None = None
 
     def observe_temps(
         self,
         supply: float | None,
         heat_output_kw: float | None = None,
+        house_heat_kw: float | None = None,
     ) -> None:
         """Record this cycle's readings, or clear them: the supply
         water temperature and the flow meter's thermal output.
@@ -169,6 +173,7 @@ class FlowCurveBias:
             else None
         )
         self.heat_output_kw = heat_output_kw
+        self.house_heat_kw = house_heat_kw
 
     def observe(self, measured_supply: float, curve_supply: float) -> None:
         """Fold one (measured, curve) pair into the bias."""
diff --git a/custom_components/heatpump_optimizer/flow_meter.py b/custom_components/heatpump_optimizer/flow_meter.py
index a230fbc7d9..d1c75d3f59 100644
--- a/custom_components/heatpump_optimizer/flow_meter.py
+++ b/custom_components/heatpump_optimizer/flow_meter.py
@@ -17,12 +17,15 @@ Kept free of Home Assistant imports so it can be unit-tested directly, like
 """
 from __future__ import annotations
 
+import logging
 from typing import Any
 
-from . import const
+from . import const, mixing_valve
 from .flow_lift import read_water_temps
 from .heat_energy import SPACE, observed_duty
-from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, probe_install
+from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, ThermalParameters, probe_install
+
+_LOGGER = logging.getLogger(__name__)
 
 #: The least flow, kg/s (1.2 L/min), the meter reads as water moving while the
 #: compressor runs on a duty it sees. Below it the loop's pump is off, air-locked
@@ -138,6 +141,94 @@ def read_heat_output_kw(
     )
 
 
+#: The house circuit's meter: flow, supply probe, return probe (all three or none).
+HOUSE_HEAT_KEYS: tuple[str, ...] = (
+    const.CONF_HOUSE_FLOW_METER_ENTITY, const.CONF_HOUSE_SUPPLY_TEMP_ENTITY,
+    const.CONF_HOUSE_RETURN_TEMP_ENTITY)
+
+
+def read_house_heat_kw(reader: Any, config: Any, cooling: bool = False) -> float | None:
+    """The heat the house circuit's emitters receive this cycle, kW, or ``None``.
+
+    Flow x c_p x (house supply - house return) on the emitters' water, after
+    any valve or buffer (R11-OWNER-FLOW-METER-HEAT-P2). ``None`` with any of
+    :data:`HOUSE_HEAT_KEYS` unset, unreadable or stale, an unlisted flow unit,
+    a cooling mode (``cooling``), or a drop of zero or less with water moving
+    (a cooling circuit, or swapped probes). A flow under
+    :data:`MIN_RUN_FLOW_KG_S` is 0.0: the circuit pump is off and the emitters
+    receive nothing, whatever the compressor does. Never the pump's output:
+    it enters no ``read_heat_output_kw``, ``measured_heat`` or COP evidence.
+    """
+    cfg = config or {}
+    if cooling or not all(cfg.get(k) for k in HOUSE_HEAT_KEYS):
+        return None
+    flow = reader.read_flow_kg_s(const.CONF_HOUSE_FLOW_METER_ENTITY)
+    supply = reader.read(const.CONF_HOUSE_SUPPLY_TEMP_ENTITY)
+    returned = reader.read(const.CONF_HOUSE_RETURN_TEMP_ENTITY)
+    if not (flow.ok and supply.ok and returned.ok):
+        return None
+    if flow.value < MIN_RUN_FLOW_KG_S:
+        return 0.0
+    return thermal_output_kw(flow.value, supply.value, returned.value)
+
+
+def _separated(cfg: Any) -> bool:
+    """A valve or a probed buffer separates the pump's loop from the house's."""
+    return mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)) or bool(
+        cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY))
+
+
+def house_probe_suggestions(config: Any) -> dict[str, Any]:
+    """The house probe slots' pre-fill from entities already on the same water.
+
+    Behind a valve: the valve outlet, and on one zone the floor return. A
+    probed buffer without a valve: its probe for the supply. Otherwise the
+    pump's own probes, the house's water on a direct plant. A suggestion is
+    rendered, never written (:func:`house_meter_page`).
+    """
+    cfg = config or {}
+    _, supply, ret = HOUSE_HEAT_KEYS
+    if mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)):
+        return {supply: cfg.get(const.CONF_VALVE_OUTLET_TEMP_ENTITY), ret: None if
+                ThermalParameters.from_config(cfg).two_zone_enabled else cfg.get(const.CONF_FLOOR_RETURN_TEMP_ENTITY)}
+    if cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY):
+        return {supply: cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY), ret: None}
+    return {supply: cfg.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), ret: cfg.get(const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)}
+
+
+def house_meter_refusal(page: Any, current: Any) -> dict[str, str]:
+    """The options flow's refusals of the house meter, judged like
+    :func:`needs_probes` on a save that changes one of :data:`HOUSE_HEAT_KEYS`.
+    Refused: a house flow sensor without both house probes, and one on the
+    layout whose slab bypasses the valve, where only the radiators' water
+    passes the meter."""
+    saved = {**current, **page}
+    flow, *probes = HOUSE_HEAT_KEYS
+    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):
+        return {}
+    if not all(map(saved.get, probes)):
+        return {"base": "house_flow_meter_needs_probes"}
+    params = ThermalParameters.from_config(saved)
+    return {"base": "house_flow_meter_direct_slab"} if params.two_zone_enabled and params.slab_fed_direct else {}
+
+
+def house_meter_page(page: dict[str, Any], current: Any) -> dict[str, Any]:
+    """What a page saves of the house meter: without a house flow sensor in
+    force a probe slot's value is dropped, so a kept pre-fill stores nothing
+    (a cleared slot still clears).
+    A pump-loop probe in a house slot while a valve or buffer separates the
+    loops is logged, never refused."""
+    saved = {**current, **page}
+    flow, *probes = HOUSE_HEAT_KEYS
+    if not saved.get(flow):
+        return {k: v for k, v in page.items() if k not in probes or not v}
+    pump = {saved.get(k) for k in FLOW_HEAT_KEYS[1:]} - {None, ""}
+    if _separated(saved) and pump & {saved.get(k) for k in probes}:
+        _LOGGER.warning("House meter: a heat pump loop probe sits in a house probe slot, "
+                        "but a valve or buffer separates the two loops' water")
+    return page
+
+
 def replay_freeze(
     frozen: str | None, config: Any, heat_kw: float | None
 ) -> str | None:
@@ -202,16 +293,20 @@ def space_reference_cop(
 
 
 def observe_water(
-    bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None
+    bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None,
+    cooling: bool = False,
 ) -> None:
-    """Fold this cycle's supply temperature and heat output into the flow-bias holder.
+    """Fold this cycle's supply temperature, heat output and house-circuit heat
+    into the flow-bias holder.
 
     ``running`` is the compressor's settled class and ``signals`` this cycle's
-    ``pump_signals`` read, whose duty :func:`metered_run` reads.
+    ``pump_signals`` read, whose duty :func:`metered_run` reads; ``cooling``
+    the pump's cooling mode, which :func:`read_house_heat_kw` refuses.
     """
     temps = read_water_temps(reader)
     duty = None if signals is None else observed_duty(signals.mode.key, signals.mode_live)
     run = metered_run(running, duty, probe_install(config).heat_sees_dhw)
     bias.observe_temps(
-        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run)
+        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run),
+        house_heat_kw=read_house_heat_kw(reader, config, cooling),
     )
diff --git a/custom_components/heatpump_optimizer/ledger.py b/custom_components/heatpump_optimizer/ledger.py
index d073f4baf6..78599e728d 100644
--- a/custom_components/heatpump_optimizer/ledger.py
+++ b/custom_components/heatpump_optimizer/ledger.py
@@ -34,6 +34,7 @@ from .payload import (
     REASON_UNTAGGED,
     SavingsMonth,
 )
+from .wood_fuel import WOOD_SOURCE
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -115,6 +116,21 @@ MIN_CALIBRATION_KWH = 1.0
 #: month calibrates from this pair, which no fire moves (R10-SAV-METER-FLOOR).
 SAVINGS_WOOD_FREE_LINES = ("savings_plan_wood_free", "savings_actual_wood_free")
 
+#: A heat source's fuel against the saving (owner ruling, 2026-12-02): one
+#: line per source, ``FUEL_LINE_PREFIX`` plus its name, its modelled heat kWh
+#: priced at the source's cost in force. ``savings_months`` subtracts every
+#: such line, unscaled by calibration, which corrects the pump's power only.
+FUEL_LINE_PREFIX = "savings_fuel_"
+
+#: Stamped on a month whose first savings booking carried a wood house's
+#: snapshot: its wood line covers the month. A wood house's month without it
+#: was booked before the fuel line existed and states no saving.
+FUEL_BASIS_META = "fuel_basis"
+
+#: Per source, the settled hours it heated with no estimable fuel figure:
+#: the source's name plus this suffix. A month holding any states no saving.
+UNPRICED_META_SUFFIX = "_unpriced_hours"
+
 #: Booked reference kWh over metered kWh below which a row states no saving.
 #: A thermostat that used under half the pump's metered energy over a month of
 #: the same weather is a collapsed reference, not a saving. The reference holds
@@ -194,15 +210,16 @@ def coverage_factor(meta: Mapping[str, Any], now: datetime) -> float | None:
     return pro_rata_factor(now)
 
 
-def savings_pct(baseline_sek: float, savings_sek: float) -> float | None:
-    """The saving over the baseline, in percent; None when the baseline is ~0.
+def savings_pct(baseline_sek: float, savings_sek: float | None) -> float | None:
+    """The saving over the baseline, in percent; None when the baseline is ~0
+    or the row states no saving (``savings_sek`` None).
 
     Unclipped: the row publishes both amounts beside it, so -100 beside a saving
     six times its baseline states what the row's own figures refute. The plan's
     clip (``optimizer._savings_percentage``) guards a near-zero baseline, which
     this answers by omitting the figure.
     """
-    if baseline_sek <= 0.01:
+    if savings_sek is None or baseline_sek <= 0.01:
         return None
     return savings_sek / baseline_sek * 100.0
 
@@ -216,9 +233,12 @@ def applied_calibration(
     did not heat (``"wood_free"``), so a model that reads the meter high is
     corrected down and one that reads it low up. Where those booked under
     ``MIN_CALIBRATION_KWH`` of plan (``wood_free`` None), the month's meter,
-    only ever raising the thermostat (``"wood_floor"``). A meter under the plan
-    there is what an unforeseen fire looks like, and scaling down by it would
-    cancel wood's heat from the saving.
+    only ever raising the thermostat (``"wood_floor"``). On wood-heated
+    intervals the meter reads the pump's power error less the pump energy an
+    unforeseen fire displaced. A ratio under 1 is then a lower bound, and the
+    floor is never further from the error than the uncalibrated 1.0. Scaling
+    down by it would charge that wood twice: as a lower reference, and again
+    as the fuel line (``FUEL_LINE_PREFIX``).
     """
     if measured is None:
         return None, None
@@ -229,6 +249,16 @@ def applied_calibration(
     return max(1.0, measured), "wood_floor"
 
 
+def wood_month(month: Mapping[str, Any], wood_configured: bool) -> bool:
+    """Whether a month's row reads as wood's: wood is configured, or its record
+    holds what only a wood house's snapshot books. That is its fuel basis, a
+    wood-free pair, a wood fuel line or wood's unpriced hours. Removing wood
+    later leaves the row as booked."""
+    lines, meta = month.get("lines") or {}, month.get("meta") or {}
+    return (wood_configured or FUEL_BASIS_META in meta or SAVINGS_WOOD_FREE_LINES[0] in lines
+            or FUEL_LINE_PREFIX + WOOD_SOURCE in lines or WOOD_SOURCE + UNPRICED_META_SUFFIX in meta)
+
+
 def below_meter_floor(booked_kwh: float, metered_kwh: float) -> bool:
     """Whether a row's booked reference kWh is under ``METER_FLOOR`` of its
     metered kWh, over at least ``MIN_CALIBRATION_KWH`` metered."""
@@ -346,7 +376,7 @@ class MonthlyLedger:
         self,
         when: datetime,
         spot: float,
-        pending: dict[str, float | None],
+        pending: Mapping[str, Any],
         actual_kwh: float,
         dt: float,
     ) -> None:
@@ -364,13 +394,16 @@ class MonthlyLedger:
         if dt > 0:
             self.observe_meta_mean(when, SETTLED_HOURS_META, dt)
         self.observe_meta_mean(when, SPOT_PRICE_META, spot)
-        fee = pending.get("grid_fee")
-        fee_per_kwh = float(fee) if isinstance(fee, (int, float)) and math.isfinite(fee) else 0.0
-        self.add_savings_settlement(
+        fee_per_kwh = finite_float(pending.get("grid_fee"), 0.0)
+        first = "savings_baseline" not in self.months.get(month_key(when), {}).get("lines", {})
+        if self.add_savings_settlement(
             when, actual_kwh=actual_kwh, spot=spot + fee_per_kwh, dt=dt,
             planned_kw=pending.get("power"), wood_free=pending.get("wood_heated") is False,
             **{key: pending.get(key) for key in SETTLEMENT_KEYS},
-        )
+        ):
+            self._book_fuel(when, pending.get("fuel") or {}, dt)
+            if first and pending.get("wood_heated") is not None:
+                self._entry(when, "meta", FUEL_BASIS_META, {"sum": 1.0, "count": 1})
 
     def add_savings_settlement(
         self,
@@ -385,7 +418,7 @@ class MonthlyLedger:
         comfort_kw: float | None = None,
         steady_cop: float | None = None,
         wood_free: bool = False,
-    ) -> None:
+    ) -> bool:
         """Book the savings lines, or none.
 
         ``baseline_kw is None`` means no plan covered the interval — skip.
@@ -396,10 +429,11 @@ class MonthlyLedger:
         would calibrate a share of its thermostat only. The plan step's
         ``stored_kw_th`` (with its ``steady_cop``) and ``comfort_kw`` book theirs.
         ``wood_free`` (wood did not heat it) also books the ``SAVINGS_WOOD_FREE_LINES`` pair.
-        Every line is priced at the interval's ``spot``.
+        Every line is priced at the interval's ``spot``. Whether it booked:
+        the interval's fuel (``_book_fuel``) books only where it did.
         """
         if baseline_kw is None or not all(np.isfinite(v) for v in (baseline_kw, actual_kwh, spot, dt)):
-            return
+            return False
         lines = self._month(month_key(when))["lines"]
         calibrated = SAVINGS_PLAN_LINE in lines or "savings_baseline" not in lines
         if "savings_baseline" not in lines:
@@ -420,6 +454,16 @@ class MonthlyLedger:
             self.observe_meta_mean(when, STEADY_COP_META, max(float(steady_cop), 1e-3))
         if comfort_kw is not None:
             book(SAVINGS_COMFORT_LINE, comfort_kw * dt)
+        return True
+
+    def _book_fuel(self, when: datetime, fuel: Mapping[str, Any], dt: float) -> None:
+        """Per source, [modelled heat kW, cost per kWh]: its ``FUEL_LINE_PREFIX``
+        line priced at that cost, or, either missing, the interval's unpriced hours."""
+        for source, (kw_th, cost) in fuel.items():
+            if finite_float(kw_th) is not None and finite_float(cost) is not None:
+                self.add(when, FUEL_LINE_PREFIX + source, kwh=kw_th * dt, sek=kw_th * dt * cost)
+            else:
+                self.observe_meta_mean(when, source + UNPRICED_META_SUFFIX, dt)
 
     # -- reading ------------------------------------------------------------
 
@@ -512,9 +556,13 @@ class MonthlyLedger:
         scaled to the pump's recorded power levels by ``applied_calibration``;
         ``savings_sek`` is the one less the other.
         At one flat price the saving is the volume difference alone. The
-        reference has no wood, so wood's heat counts in the saving and firewood's
-        cost nowhere; the plan's stored-heat change settles into ``baseline_sek``
-        (owner rulings, 2026-11-04; ``SAVINGS_STORED_LINE``); ``comfort_sek``, in
+        reference has no wood, so a heat source's heat counts in the saving.
+        Its booked fuel (``FUEL_LINE_PREFIX``, published per source as
+        ``fuel_sek``) is subtracted from it (owner ruling, 2026-12-02). A month
+        with unpriced hours of a source states no saving. With wood configured or booked (``wood_month``),
+        the row calibrates as wood's and ``saving_wood_cost`` says how firewood's cost is counted.
+        The plan's stored-heat change settles into ``baseline_sek``
+        (owner ruling, 2026-11-04; ``SAVINGS_STORED_LINE``); ``comfort_sek``, in
         the saving and published beside it, scales as the thermostat does. The
         lines no thermostat prices (capacity, wear, uncovered intervals)
         are in neither column: the receipt states them.
@@ -530,8 +578,9 @@ class MonthlyLedger:
             lines = self.months[key].get("lines") or {}
             if "savings_baseline" not in lines:
                 continue
+            wood = wood_month(self.months[key], wood_configured)
             calibration, calibration_basis = applied_calibration(
-                self.meter_calibration(key), self.meter_calibration(key, wood_free=True), wood_configured)
+                self.meter_calibration(key), self.meter_calibration(key, wood_free=True), wood)
             scale = 1.0 if calibration is None else calibration
             actual, cop = self.line(key, "savings_actual"), self.meta_mean(key, STEADY_COP_META)
             stored_sek = 0.0 if cop is None or actual["kwh"] <= 0 else scale * (
@@ -545,18 +594,19 @@ class MonthlyLedger:
                 continue
             baseline_sek, actual_sek = round(baseline_sek * factor, 2), round(actual_sek * factor, 2)
             stored_sek, comfort_sek = stored_sek * factor, comfort_sek * factor
-            saved = round(baseline_sek - actual_sek, 2)
+            fuel_sek, unpriced, extra = self._fuel_columns(key, factor, wood)
+            saved = round(baseline_sek - actual_sek - fuel_sek, 2)
             old_basis = self.meta_mean(key, REFERENCE_BASIS_META) != REFERENCE_BASIS
             # The booked lines, never the calibrated column, which cancels the meter.
             below_floor = not old_basis and below_meter_floor(self.line(key, "savings_baseline")["kwh"], actual["kwh"])
-            withheld = old_basis or below_floor
+            stated = None if old_basis or below_floor or unpriced else saved
             rows.append(
                 {
                     "month": key,
                     "baseline_sek": baseline_sek,
                     "actual_sek": actual_sek,
-                    "savings_sek": None if withheld else saved,
-                    "savings_pct": None if withheld else savings_pct(baseline_sek, saved),
+                    "savings_sek": stated,
+                    "savings_pct": savings_pct(baseline_sek, stated),
                     "old_basis": old_basis,
                     "below_meter_floor": below_floor,
                     "estimated": estimated,
@@ -564,10 +614,28 @@ class MonthlyLedger:
                     "calibration_basis": calibration_basis,
                     "stored_heat_sek": round(stored_sek, 2),
                     "comfort_sek": round(comfort_sek, 2),
+                    **extra,
                 }
             )
         return rows
 
+    def _fuel_columns(self, key: str, factor: float, wood: bool) -> tuple[float, bool, SavingsMonth]:
+        """A row's fuel: the SEK its sources' fuel lines subtract, scaled by
+        ``factor`` and never by calibration. Also whether a source heated
+        unpriced, or a wood month predates its line (``FUEL_BASIS_META``),
+        where the row states no saving, and the row's added keys:
+        ``fuel_sek`` per source where any was booked, ``saving_wood_cost`` with wood."""
+        month = self.months[key]
+        fuel = {name.removeprefix(FUEL_LINE_PREFIX): self.line(key, name)["sek"] * factor
+                for name in sorted(month.get("lines") or {}) if name.startswith(FUEL_LINE_PREFIX)}
+        meta = month.get("meta") or {}
+        unpriced = any(name.endswith(UNPRICED_META_SUFFIX) for name in meta) or (
+            wood and FUEL_BASIS_META not in meta)
+        extra: SavingsMonth = {"fuel_sek": {source: round(sek, 2) for source, sek in fuel.items()}} if fuel else {}
+        if wood:
+            extra["saving_wood_cost"] = "not_counted" if unpriced else "estimated"
+        return sum(fuel.values()), unpriced, extra
+
     # -- persistence --------------------------------------------------------
 
     def as_dict(self) -> dict[str, Any]:
diff --git a/custom_components/heatpump_optimizer/notifier.py b/custom_components/heatpump_optimizer/notifier.py
index e83e4779bc..39539d7007 100644
--- a/custom_components/heatpump_optimizer/notifier.py
+++ b/custom_components/heatpump_optimizer/notifier.py
@@ -27,7 +27,7 @@ holds its clock and writes it through ``issues.set_issue``.
 """
 from __future__ import annotations
 
-from collections.abc import Callable, Coroutine
+from collections.abc import Callable, Coroutine, Mapping
 from datetime import datetime, timedelta
 from typing import Any, NamedTuple
 
@@ -48,11 +48,13 @@ EVENT_PLAN_STALE = f"{DOMAIN}_plan_stale"
 EVENT_MANUAL_PLAN_RELEASED = f"{DOMAIN}_manual_plan_released"
 
 #: The data each event carries, in the order ``docs/automations.md`` lists it.
-#: What an event fires is exactly these keys, filled from its occurrence.
+#: What an event fires is exactly these keys, filled from its occurrence, but
+#: an ``OPTIONAL_EVENT_DATA`` key the occurrence leaves out is absent.
 EVENT_DATA: dict[str, tuple[str, ...]] = {
     EVENT_MONTHLY_RECEIPT: (
         "entry_id", "month", "total_sek", "saving_sek", "saving_pct", "currency",
         "saving_old_basis", "saving_includes_wood", "saving_below_meter_floor",
+        "saving_wood_cost",
     ),
     EVENT_COMFORT_AT_RISK: (
         "entry_id", "predicted_min_c", "at", "floor_c",
@@ -65,6 +67,16 @@ EVENT_DATA: dict[str, tuple[str, ...]] = {
     ),
 }
 
+#: Event keys fired only where the occurrence sets them: absent, never null,
+#: on a house the key does not describe (no wood).
+OPTIONAL_EVENT_DATA = frozenset({"saving_wood_cost"})
+
+
+def _event_data(event: str, fields: Mapping[str, Any]) -> dict[str, Any]:
+    """What ``event`` fires: its ``EVENT_DATA`` keys from ``fields``, an
+    ``OPTIONAL_EVENT_DATA`` key only where ``fields`` sets it."""
+    return {k: fields.get(k) for k in EVENT_DATA[event] if k in fields or k not in OPTIONAL_EVENT_DATA}
+
 
 class Occurrence(NamedTuple):
     """One thing worth an event: its type, the key naming this occurrence, its data."""
@@ -101,6 +113,11 @@ def _monthly_receipt(data: Payload) -> Detected:
         "saving_includes_wood": saving_includes_wood(data),
         # The reference booked under the meter floor: no saving, and why.
         "saving_below_meter_floor": bool(saving and saving.get("below_meter_floor")),
+        # With wood configured, whether firewood's estimated cost is subtracted:
+        # the month row's own label (``ledger.MonthlyLedger._fuel_columns``), never
+        # the price in force now, which may postdate the month.
+        **({} if (wood_cost := (saving or {}).get("saving_wood_cost")) is None
+           else {"saving_wood_cost": wood_cost}),
     })}
 
 
@@ -304,7 +321,7 @@ class Notifier:
                     fields = {"entry_id": self._entry_id, **occurrence.data}
                     self._hass.bus.async_fire(
                         occurrence.event,
-                        {k: fields.get(k) for k in EVENT_DATA[occurrence.event]},
+                        _event_data(occurrence.event, fields),
                     )
             for oid in [o for o in self._sent if o.startswith(prefix) and o not in seen]:
                 del self._sent[oid]
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index cf0bbe1e78..78fcb08a61 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -91,6 +91,7 @@ from .payload import (
     REASON_MANUAL,
     REASON_PUMP_MODE,
 )
+from .wood_fuel import WOOD_SOURCE
 from .thermal_model import (
     CHANNEL_ACTIVE_KW,
     ThermalModel,
@@ -2641,6 +2642,9 @@ class OptimizationResult:
     # window) but charged against the savings so borrowed heat is not counted
     # as a saving.
     deferred_energy_cost: float = 0.0
+    # Per heat source, its planned fuel over the horizon (``_planned_fuel_sek``):
+    # charged against the savings, never part of predicted_cost.
+    fuel_cost: dict[str, float] = field(default_factory=dict)
 
     # Outdoor temperature actually used for each step, so consumers can plot
     # the plan against the weather it was made for.
@@ -3094,6 +3098,8 @@ class _Horizon:
     #: (``valve_store.priced_source``, #4001); ``None`` off.
     second_source: SecondSource | None = None
     source_cost: np.ndarray | None = None
+    #: Per heat source, its fuel cost per kWh of heat (``ForecastSeries``).
+    fuel_sek_per_kwh: Mapping[str, float | None] | None = None
     #: Optional per-step mixing-valve target schedule, fully resolved. Only
     #: the objectives simulate with it — the savings baseline is a thermostat
     #: and a thermostat does not schedule a valve. ``None`` means the static
@@ -3182,6 +3188,23 @@ class ForecastSeries:
     #: source is planned only with a cost; ``None`` is off.
     second_source: SecondSource | None = None
     source_cost: np.ndarray | None = None
+    #: Per heat source besides the pump and the priced one (``source_cost``),
+    #: its fuel cost per kWh of heat, which the saving subtracts (owner ruling,
+    #: 2026-12-02) and the objective never weighs; a source absent or ``None``
+    #: adds none. ``wood_fuel.WOOD_SOURCE`` is wood's, ``external_heat_kw`` its heat.
+    fuel_sek_per_kwh: Mapping[str, float | None] | None = None
+
+
+def _planned_fuel_sek(h: _Horizon) -> dict[str, float]:
+    """Each priced source's fuel over the horizon: its cost per kWh times the
+    heat it is planned to deliver, the series the kernel saw. One entry per
+    supplier in ``heat_kw``; a supplier registers its planned heat there."""
+    heat_kw = {WOOD_SOURCE: h.external_heat_kw}
+    return {
+        source: float(cost) * float(np.sum(heat)) * h.dt if (heat := heat_kw[source]) is not None else 0.0
+        for source, cost in (h.fuel_sek_per_kwh or {}).items()
+        if cost is not None and source in heat_kw
+    }
 
 
 @dataclass(frozen=True, kw_only=True)
@@ -4044,6 +4067,7 @@ class HeatPumpOptimizer:
         baseline_cost: float,
         savings: float,
         deferred_cost: float,
+        fuel_cost: dict[str, float],
         dhw_power: np.ndarray | None = None,
         dhw_temps: np.ndarray | None = None,
         dhw_cost: float = 0.0,
@@ -4107,6 +4131,7 @@ class HeatPumpOptimizer:
             predicted_savings=savings,
             savings_percentage=_savings_percentage(savings, baseline_cost),
             deferred_energy_cost=deferred_cost,
+            fuel_cost=fuel_cost,
             optimal_setpoints=self._power_to_setpoints(space_power, room_temps[:-1]),
             status=status,
             solve_time_ms=(time.monotonic() - h.t_start) * 1000,
@@ -4698,6 +4723,7 @@ class HeatPumpOptimizer:
                 external_heat_kw=external_heat_kw,
                 second_source=weather.second_source,
                 source_cost=priced_source(series.second_source, series.source_cost, n_steps)[1],
+                fuel_sek_per_kwh=series.fuel_sek_per_kwh,
                 valve_targets=valve_targets,
                 humidity=humidity,
                 space_blocked=space_blocked,
@@ -5796,7 +5822,8 @@ class HeatPumpOptimizer:
         deferred_cost = self._settle_horizon(
             h, weather, comfort_targets, _sharing_wood_side(baseline_end, optimized_end), optimized_end, baseline_cost,
         )
-        savings = baseline_cost - predicted_cost - deferred_cost
+        fuel_cost = _planned_fuel_sek(h)
+        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
         t_elapsed = (time.monotonic() - t_start) * 1000
         _LOGGER.info(
@@ -5820,6 +5847,7 @@ class HeatPumpOptimizer:
             baseline_cost=baseline_cost,
             savings=savings,
             deferred_cost=deferred_cost,
+            fuel_cost=fuel_cost,
             baseline_power=baseline_power,
             source_kw=source_kw,
         )
@@ -6059,7 +6087,8 @@ class HeatPumpOptimizer:
                 outdoor_temps, dhw_cap=float(dhw_floor_temps[-1]), humidity=h.humidity
             ),
         )
-        savings = baseline_cost - predicted_cost - deferred_cost
+        fuel_cost = _planned_fuel_sek(h)
+        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
         t_elapsed = (time.monotonic() - t_start) * 1000
 
@@ -6084,6 +6113,7 @@ class HeatPumpOptimizer:
             baseline_cost=baseline_cost,
             savings=savings,
             deferred_cost=deferred_cost,
+            fuel_cost=fuel_cost,
             baseline_power=baseline_power + baseline_dhw,
             dhw_power=optimal_dhw,
             dhw_temps=dhw_temps,
@@ -6415,8 +6445,8 @@ class HeatPumpOptimizer:
 
         The reference has no wood: no wood tank, no fire, no refill coil, on
         every house (owner ruling, 2026-11-04). The actual stays metered, so
-        wood's heat counts in the saving, and firewood's cost is not counted;
-        the card says so where wood is configured.
+        wood's heat counts in the saving and firewood's estimated cost is
+        subtracted from it (``_planned_fuel_sek``; owner ruling, 2026-12-02).
 
         ``start`` replaces that held state: ``reference_day``'s second pass
         starts where its first ended. No solve passes it.
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index c4e089a2d3..a0088f28bc 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -305,6 +305,12 @@ class SavingsMonth(TypedDict, total=False):
     # What the plan saved by delivering less comfort than the schedule:
     # published beside ``savings_sek``, not netted out of it.
     comfort_sek: float
+    # Per heat source, its estimated fuel cost subtracted from ``savings_sek``
+    # (``ledger.FUEL_LINE_PREFIX``); absent where the month booked none.
+    fuel_sek: NotRequired[dict[str, float]]
+    # With wood configured, ``wood_fuel.saving_wood_cost``'s answer for the
+    # row: "not_counted" where the month holds unpriced wood hours.
+    saving_wood_cost: NotRequired[str]
 
 
 class NarrativeItem(TypedDict):
@@ -790,6 +796,9 @@ class AssemblerSlice(TypedDict, total=False):
     freq_control: FreqControl
     currency: str
     wood_fuel: WoodFuel
+    # On a wood house, the firewood price per kWh the saving subtracts, None
+    # where not estimable (``wood_fuel.wood_fuel_price``); absent without wood.
+    wood_fuel_sek_per_kwh: NotRequired[float | None]
     manual_plan: ManualPlan
 
 
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index 9e0e75a467..0c6856526d 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -58,7 +58,7 @@ from .entry_config import EntryConfig
 from .payload import Payload
 from .mixing_valve import is_throttling
 from .thermal_model import dhw_enabled_from_config, feedback_gaps
-from .wood_fuel import saving_includes_wood
+from .wood_fuel import saving_includes_wood, saving_wood_cost
 
 if TYPE_CHECKING:
     _SensorMixinBase = HeatPumpOptimizerEntity
@@ -569,9 +569,12 @@ class MonthlySavingsSensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
             "receipts": data.get("receipts") or [],
             "plan_replay": data.get("plan_replay"),
             # The state is the metered saving the receipt states: with wood
-            # configured it includes wood's heat and not firewood's cost.
+            # configured it includes wood's heat, and ``saving_wood_cost``
+            # says whether firewood's estimated cost is subtracted.
             "saving_includes_wood": saving_includes_wood(data),
         }
+        if (wood_cost := saving_wood_cost(data)) is not None:
+            attrs["saving_wood_cost"] = wood_cost
         waiting = self._waiting_for
         if waiting is not None:
             attrs["waiting_for"] = waiting
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index bd35476625..8598f29147 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Compressor frequency entity",
               "compressor_freq_sensor": "Actual frequency sensor (recommended for control)",
               "flow_meter_entity": "Water flow sensor (optional)",
+              "house_flow_meter_entity": "House circuit flow sensor (optional)",
+              "house_supply_temp_entity": "House circuit supply temperature (optional)",
+              "house_return_temp_entity": "House circuit return temperature (optional)",
               "freq_control_mode": "Frequency mode",
               "compressor_freq_min_hz": "Lowest compressor frequency",
               "compressor_freq_max_hz": "Highest compressor frequency"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "A number entity exposing the compressor frequency, typically from a Modbus or ESPHome integration. With it configured the optimizer learns a kW-per-Hz map and recommends a frequency — observation only, until you explicitly switch the mode below to control.",
               "compressor_freq_sensor": "A sensor carrying the compressor's ACTUAL frequency, if your integration exposes one separately. Many number entities are setpoint registers that simply echo the last written value — read from an echo, the watchdog can never see divergence and the learned map follows the setpoint instead of the machine. Leave empty only if the number entity's state genuinely tracks the real frequency. Without a number entity this sensor alone is enough to observe; control needs the number.",
               "flow_meter_entity": "A sensor carrying the water flow in the heat pump's own loop, in L/min, L/s, m³/h or kg/s: the same water as the heat pump's supply and return temperature sensors, which it needs, upstream of any mixing valve or wood tank. With a diverter valve, place it after the valve on the space-heating side (recommended: it never sees hot water), or before it and turn on \"covers hot water\". It gives the measured heat the pump delivers, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it.",
+              "house_flow_meter_entity": "A sensor carrying the water flow in the house circuit, after any mixing valve or buffer tank, on the emitters' own water. With both house temperature sensors it gives the heat the radiators or floor actually received, which the house heat-loss learners read in place of the modelled delivery. It needs both house temperature sensors.",
+              "house_supply_temp_entity": "The temperature of the water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
+              "house_return_temp_entity": "The temperature of the water coming back from the radiators or floor. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
               "freq_control_mode": "Observe learns and recommends but never writes. Switch to control only after you have validated the entity against your real hardware: writes go via number.set_value, at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks stands the controller back down to observe. Control needs the number entity.",
               "compressor_freq_min_hz": "The compressor's frequency range, used when only the sensor is configured, or when the number entity does not publish its own minimum and maximum. The learned map is divided across this range.",
               "compressor_freq_max_hz": "The top of that range. A number entity's own maximum always wins over this."
@@ -1697,6 +1703,8 @@
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
       "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
+      "house_flow_meter_needs_probes": "A house circuit flow sensor needs both house supply and return temperature sensors, on the same water. Set them, or clear the house flow sensor.",
+      "house_flow_meter_direct_slab": "A house circuit flow sensor cannot be used where the floor takes tank water past the valve: only the radiators' water would pass it. Clear the house flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "silent_mode_fraction_uncapped": "A kept silent mode schedule needs the power kept in silent mode below 1.0: at 1.0 the schedule caps nothing. Lower it, or clear the schedule.",
       "disinfection_control_needs_entity": "Control turns the pump's disinfection switch on and off, so it needs one. Pick the switch above, or set the mode back to observe.",
diff --git a/custom_components/heatpump_optimizer/sysid.py b/custom_components/heatpump_optimizer/sysid.py
index e9489bc335..0abfd5ef02 100644
--- a/custom_components/heatpump_optimizer/sysid.py
+++ b/custom_components/heatpump_optimizer/sysid.py
@@ -289,14 +289,17 @@ def _valve_regulates(
 
 
 def _valve_drive(
-    model: ThermalModel, state: ThermalState, q: float, outdoor: float, dt: float
+    model: ThermalModel, state: ThermalState, q: float, outdoor: float, dt: float,
+    measured: bool = False,
 ) -> ThermalState:
     """One step of recorded thermal power ``q`` into the candidate plant.
 
     ``q`` is electrical power times the coordinator's ``compute_cop(outdoor)``.
     Behind a throttling valve the pump charges the tank, whose temperature is
     the flow and costs COP, so ``q`` is turned back into electrical power and
-    the plant prices the lift itself (#1524).
+    the plant prices the lift itself (#1524). A ``measured`` ``q`` is the
+    pump's metered heat, which already carries the lift: it charges the tank
+    as it is.
     """
     if not is_throttling(model.params.mixing_valve_mode):
         return model.simulate_step(
@@ -305,7 +308,7 @@ def _valve_drive(
         )
     return model.simulate_step(
         state, electrical_power=q / model.compute_cop(outdoor),
-        outdoor_temp=outdoor, dt_hours=dt,
+        outdoor_temp=outdoor, dt_hours=dt, measured_heat_kw=q if measured else None,
     )
 
 
@@ -457,6 +460,8 @@ class SysIdSample:
     ``when`` -- the override the same ``step`` call returns governs it -- not
     a metered draw: the meter's reading of that interval closes it a cycle
     later, and reaches ``draw_range.fold`` (R10-CEILING-PROBE item 10).
+    ``measured`` marks a ``power_kw`` overwritten by the pump's measured heat
+    of that interval (``SystemIdentification.step``'s ``measured_heat_kw``).
     """
 
     when: datetime
@@ -464,6 +469,7 @@ class SysIdSample:
     outdoor_temp: float
     power_kw: float
     phase: str
+    measured: bool = False
 
 
 @dataclass
@@ -762,13 +768,13 @@ def _simulate_slab_path(
     ua: float,
     room_cap: float,
     gains: float,
-    slab_mass: float,
-    slab_transfer: float,
+    slab_pair: tuple[float, float],
     first_room_c: float,
     outdoor_c: np.ndarray,
     thermal_kw: np.ndarray,
     dt_hours: np.ndarray,
     two_zone: ThermalParameters | None = None,
+    measured: np.ndarray | None = None,
 ) -> np.ndarray:
     """Roll a candidate two-state plant over the recorded thermal power.
 
@@ -783,15 +789,17 @@ def _simulate_slab_path(
     ``two_zone`` is the declared two-zone plant (#1524): the candidate is
     then that plant with its zones' heat loss scaled to total ``ua`` and
     their masses to total ``room_cap``, observed through the upper zone the
-    coordinator's indoor reading is, with the lower zone hidden.
+    coordinator's indoor reading is, with the lower zone hidden. ``measured``
+    flags the entries of ``thermal_kw`` that are metered heat (:func:`_valve_drive`).
     """
-    model = _candidate_model(ua, room_cap, gains, slab_mass, slab_transfer, two_zone)
+    model = _candidate_model(ua, room_cap, gains, *slab_pair, two_zone)
     state = _held_state(model, first_room_c, float(outdoor_c[0]))
     rooms = [state.upper_floor_temperature]
-    for q, out, dt in zip(thermal_kw, outdoor_c, dt_hours):
+    flags = np.zeros(len(thermal_kw), dtype=bool) if measured is None else measured
+    for q, out, dt, flag in zip(thermal_kw, outdoor_c, dt_hours, flags):
         n_sub = max(1, int(np.ceil(float(dt) / SYSID_ROLLOUT_STEP_HOURS - 1e-9)))
         for _ in range(n_sub):
-            state = _valve_drive(model, state, float(q), float(out), float(dt) / n_sub)
+            state = _valve_drive(model, state, float(q), float(out), float(dt) / n_sub, bool(flag))
         rooms.append(state.upper_floor_temperature)
     return np.asarray(rooms)
 
@@ -891,7 +899,7 @@ def _lm_solve(
 
 def _slab_series(
     usable: list[SysIdSample],
-) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
     """The recorded series the two-state rollout needs, or None.
 
     ``None`` means fewer than five usable intervals — the one-state fit's
@@ -900,6 +908,7 @@ def _slab_series(
     rooms = np.asarray([s.room_temp for s in usable], dtype=float)
     outdoors = np.asarray([s.outdoor_temp for s in usable], dtype=float)
     powers = np.asarray([s.power_kw for s in usable], dtype=float)
+    measured = np.asarray([s.measured for s in usable], dtype=bool)
     dts = np.asarray(
         [
             utc_elapsed_seconds(b.when, a.when) / 3600.0
@@ -909,7 +918,7 @@ def _slab_series(
     )
     if len(dts) < 5:
         return None
-    return rooms, outdoors, powers, dts
+    return rooms, outdoors, powers, dts, measured
 
 
 def _slab_refusal(
@@ -979,6 +988,7 @@ def _path_error(
     outdoors: np.ndarray,
     powers: np.ndarray,
     dts: np.ndarray,
+    measured: np.ndarray,
     slab_pair: tuple[float, float],
     two_zone: ThermalParameters | None,
 ) -> _PathError:
@@ -990,8 +1000,8 @@ def _path_error(
     def error(x: np.ndarray) -> np.ndarray:
         predicted = _simulate_slab_path(
             float(np.exp(x[0])), float(np.exp(x[1])), float(x[2]),
-            slab_pair[0], slab_pair[1], float(rooms[0]),
-            outdoors[:-1], powers[:-1], dts, two_zone,
+            slab_pair, float(rooms[0]),
+            outdoors[:-1], powers[:-1], dts, two_zone, measured[:-1],
         )
         return np.asarray(predicted[1:] - rooms[1:])
 
@@ -999,7 +1009,7 @@ def _path_error(
 
 
 def _told_path_error(
-    series: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
+    series: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray],
     slab_pair: tuple[float, float],
     two_zone: ThermalParameters | None,
 ) -> Callable[[float, float], _PathError]:
@@ -1257,9 +1267,10 @@ def _declared_night_halfwidth(
     powers = np.array([hold] * settle_rows + [step_kw] * n_step + [0.0] * n_relax)
     outdoors, dts = np.full(powers.size + 1, outdoor), np.full(powers.size, dt)
     rooms = _simulate_slab_path(
-        ua0, cr0, g, *slab_pair, baseline, outdoors[:-1], powers, dts, two_zone
+        ua0, cr0, g, slab_pair, baseline, outdoors[:-1], powers, dts, two_zone
     )
-    told = _told_path_error((rooms, outdoors, np.append(powers, 0.0), dts), slab_pair, two_zone)
+    told = _told_path_error(
+        (rooms, outdoors, np.append(powers, 0.0), dts, np.zeros(powers.size + 1, dtype=bool)), slab_pair, two_zone)
     x0 = np.array([np.log(max(ua0, 1e-3)), np.log(max(cr0, 1e-2)), g])
     w = SLAB_INTERCEPT_PRIOR_SD_KW
     return float(np.hypot(
@@ -1730,8 +1741,11 @@ def step_detached(
     D9-s1-03 (P10): a step can size the injection, price the night on the
     declared plant and fit the finished experiment, which is CPU work the
     event loop must not carry. The coordinator ships a copy to the process
-    worker and takes back the advanced state and the override.
+    worker and takes back the advanced state and the override. A
+    ``measured_heat_kw`` in ``kwargs`` is booked first, over its ``interval_start``
+    to the step's ``now`` (:meth:`SystemIdentification.book_measured`).
     """
+    experiment.book_measured(kwargs.pop("measured_heat_kw", None), kwargs.pop("interval_start", None), kwargs.get("now"))
     override = experiment.step(**kwargs)
     return vars(experiment), override
 
@@ -2150,6 +2164,16 @@ class SystemIdentification:
 
         return None
 
+    def book_measured(self, heat_kw: float | None, start: datetime | None, end: datetime | None) -> None:
+        """The measured heat of the interval ``start`` to ``end`` closing now
+        (``coordinator._interval_measured_heat_kw``), over the estimate on the last sample, which
+        the fit pairs with the rate to the one the next :meth:`step` appends. A last sample over half
+        that interval, the cycle in force, from ``start`` began another (a skipped step): it, a relax
+        sample, an empty series, an ``end`` not past ``start`` and any ``None`` keep the estimate."""
+        if heat_kw is not None and start is not None and end is not None and end > start and self.samples and (
+                last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 <= end - start:
+            self.samples[-1] = replace(last, power_kw=heat_kw, measured=True)
+
     def _end_step(self, now: datetime) -> None:
         """A fit relaxes; a probe or a sweep ends, and the plan resumes after this interval."""
         if self.kind != KIND_FIT:
@@ -2663,7 +2687,7 @@ class SystemIdentification:
             return SysIdResult(
                 completed=False, reason="not enough usable intervals"
             )
-        rooms, _, _, dts = series
+        rooms, _, _, dts, _ = series
         slab_mass, slab_transfer = self._slab_pair
         ua0, cr0 = self._slab_prior
         if bool(np.any((dts <= 1e-3) | (dts > 2.0))):
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 04d54e7822..b858154305 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -36,6 +36,7 @@ import logging
 import math
 from collections.abc import Mapping
 from dataclasses import astuple, dataclass, field, replace
+from functools import partial
 from typing import Any, cast
 
 import numpy as np
@@ -44,8 +45,9 @@ from . import const
 from . import cop_law
 from . import mixing_valve
 from .valve_store import (
-    SecondSource, SourceStep, buffer_capacity, lift_delivery, single_valve_rates,
-    source_lifts, source_steps, source_track, two_tank_active, two_zone_lift, valve_flow_set,
+    MeteredStep, SecondSource, SourceStep, buffer_capacity, lift_delivery, metered_step, single_valve_rates,
+    source_lifts, source_steps, source_track, two_tank_active, two_zone_flow_set, two_zone_lift,
+    two_zone_uas, valve_flow_set,
     valve_ua,
 )
 from .mixing_valve import MODE_NONE as MIXING_VALVE_MODE_NONE
@@ -2267,8 +2269,7 @@ def combi_space_net_kw(
 
 def _valve_two_zone_delivery(
     p: ThermalParameters, state: ThermalState, thermal_power: float, ext: float,
-    q_buf_loss: float, valve_target: float | None, outdoor_temp: float,
-    zone_loss: tuple[float, float], dt_hours: float, two_tank: bool,
+    q_buf_loss: float, flow_set: float, dt_hours: float, two_tank: bool, *, emitter_factor: float = 1.0,
 ) -> tuple[float, float, float, float, float]:
     """What the two-zone emitters get from the store behind a valve:
     ``(q_rad, q_floor, wood_draw, q_wood_loss, C_w)``, the last three for the
@@ -2279,28 +2280,19 @@ def _valve_two_zone_delivery(
     store cost it. The caller owns the tank state; nothing here writes back,
     and the step's own ``state`` travels as it is -- unpacking its four
     temperatures into parameters would put this signature over the
-    ten-parameter guard for a record the caller already holds.
+    ten-parameter guard for a record the caller already holds. ``flow_set``
+    is the curve the valve holds (``valve_store.two_zone_flow_set``).
     """
     T_upper = state.upper_floor_temperature
     T_slab = state.slab_temperature
     T_buf = state.buffer_tank_temperature
     wood_temp = state.wood_tank_temperature
-    rad_fraction = p.radiator_power_fraction
     c_buf = buffer_capacity(p)
     # The emitter UA is backed out of the nameplate output at a design
     # flow-to-zone difference, so when the valve saturates wide open (tank at
     # or below the curve) this reproduces the delivery the unthrottled branch
     # would give at the design point rather than inventing a new balance.
-    design_power = p.max_electrical_power * p.cop_nominal_floored
-    design_dt = p.emitter_design_delta_t_floored
-    ua_rad = rad_fraction * design_power / design_dt
-    ua_floor = (1.0 - rad_fraction) * design_power / design_dt
-
-    # The plan lowers the curve between charging and the price peak
-    # so the tank keeps its heat for when it is worth most, which a
-    # fixed target physically cannot do.
-    flow_set = valve_flow_set(
-        p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
+    ua_rad, ua_floor = two_zone_uas(p)
     # The valve mixes return water into the flow, so the emitters see
     # the curve temperature, never raw tank water -- that is what makes
     # stored heat leave at house-demand rate instead of dumping within
@@ -2315,7 +2307,7 @@ def _valve_two_zone_delivery(
     t_mix = min(supply_temp, flow_set)
     q_rad_from_buf = mixing_valve.emitter_delivery(
         mix_temp=t_mix, zone_temp=T_upper, ua=ua_rad
-    )
+    ) * emitter_factor
     # In the valve_upper_direct_slab layout (v3.16.0) only the
     # radiator circuit sits behind the valve; the slab drinks raw
     # tank water, so its delivery follows the tank temperature with
@@ -2327,7 +2319,7 @@ def _valve_two_zone_delivery(
         mix_temp=(T_buf if p.slab_fed_direct else t_mix),
         zone_temp=T_slab,
         ua=ua_floor,
-    )
+    ) * emitter_factor
 
     # ...and the tank cannot deliver heat it does not have. Capping the
     # emitters at the curve made the discharge physical for any tank big
@@ -3125,6 +3117,11 @@ class ThermalModel:
     #: The priced second source's heat this step, kW, sub-step averaged like
     #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
     _step_source_kw: float = 0.0
+    #: The house meter's emitter node (``valve_store.metered_step``): the valve
+    #: laws' factor, the emitters' kWh this step, the last metered step.
+    _emitter_factor: float = 1.0
+    _step_emitter_kwh: float = 0.0
+    _step_house: MeteredStep = MeteredStep()
 
     def __init__(self, params: ThermalParameters) -> None:
         """Initialize the thermal model."""
@@ -3723,9 +3720,10 @@ class ThermalModel:
         if throttled:
             q_slab, dT_buf, refused, source_kw = single_valve_rates(
                 p, new_buf, state.slab_temperature, thermal_power + buffer_exo_kw,
-                outdoor_temp, u_eff, valve_target, dt_hours, source,
+                outdoor_temp, u_eff, valve_target, dt_hours, source, emitter_factor=self._emitter_factor,
             )
             thermal_power, new_buf = float(q_slab), float(new_buf + dT_buf * dt_hours)
+            self._step_emitter_kwh += thermal_power * dt_hours
             self._step_buffer_refused = float(refused)
             self._step_source_kw = float(source_kw)
 
@@ -3841,15 +3839,17 @@ class ThermalModel:
         # A priced second source's share of each circuit (R11-OUTSIDE-HYBRID-SOURCE).
         src_rad = src_floor = 0.0
         if throttled:
+            flow_set = two_zone_flow_set(p, valve_target, outdoor_temp, (u_upper, u_lower))
             (q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss,
              C_w) = _valve_two_zone_delivery(
-                p, state, thermal_power, ext, q_buf_loss, valve_target,
-                outdoor_temp, (u_upper, u_lower), dt_hours, two_tank,
+                p, state, thermal_power, ext, q_buf_loss, flow_set, dt_hours, two_tank,
+                emitter_factor=self._emitter_factor,
             )
             if source is not None:
                 q_rad_from_buf, q_floor_from_buf, src_rad, src_floor = lift_delivery(
                     p, state, (q_rad_from_buf, q_floor_from_buf), thermal_power, q_buf_loss,
-                    valve_target, outdoor_temp, (u_upper, u_lower), dt_hours, source)
+                    flow_set, dt_hours, source, emitter_factor=self._emitter_factor)
+            self._step_emitter_kwh += (q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours
         else:
             # No valve: whatever the pump makes reaches the emitters. These two
             # sum to `thermal_power` identically, so the tank is a pass-through
@@ -3957,6 +3957,7 @@ class ThermalModel:
         measured_heat_kw: float | None = None,
         buffer_exo_kw: float = 0.0,
         source: SourceStep | None = None,
+        house_heat_kw: float | None = None,
     ) -> ThermalState:
         """Simulate one time step (dispatches to single or two-zone).
 
@@ -3982,13 +3983,22 @@ class ThermalModel:
         ``WeatherSeries.second_source``'s step (``valve_store.SourceStep``):
         a priced source in series on a valve's flow, its heat booked on
         ``_step_source_kw``; ``None`` or no capacity is the step without one.
+        ``house_heat_kw`` is the house circuit's metered heat for an elapsed
+        interval (``flow_meter.read_house_heat_kw``), the emitters' delivery
+        on a valved step (``valve_store.metered_step``); ``None`` is today's.
         """
+        if house_heat_kw is not None:
+            return metered_step(self, house_heat_kw, dt_hours, partial(
+                self.simulate_step, state, electrical_power, outdoor_temp, wind_speed, precipitation,
+                solar_radiation, dt_hours, external_heat_kw, valve_target, humidity, hour_of_day,
+                measured_heat_kw, buffer_exo_kw, source))
         # Only a throttled step books the buffer cap, so the scratch would
         # otherwise carry a stale value from an earlier step. The wood
         # ledger likewise: only the two-zone step can book it.
         self._step_buffer_refused = 0.0
         self._step_wood_refused = 0.0
         self._step_source_kw = 0.0
+        self._step_emitter_kwh = 0.0
         # Explicit-Euler stability: with u·dt/C past ~2 the update
         # overshoots equilibrium and oscillates divergently. The parameter
         # boundary floors the masses, but a floored mass against a large
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 9b33c701bb..03a6c92ffe 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Entität der Verdichterfrequenz",
               "compressor_freq_sensor": "Sensor der Ist-Frequenz (für die Steuerung empfohlen)",
               "flow_meter_entity": "Wasserdurchflusssensor (optional)",
+              "house_flow_meter_entity": "Durchflusssensor des Hauskreises (optional)",
+              "house_supply_temp_entity": "Vorlauftemperatur des Hauskreises (optional)",
+              "house_return_temp_entity": "Rücklauftemperatur des Hauskreises (optional)",
               "freq_control_mode": "Frequenzmodus",
               "compressor_freq_min_hz": "Niedrigste Verdichterfrequenz",
               "compressor_freq_max_hz": "Höchste Verdichterfrequenz"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "Eine Number-Entität, die die Verdichterfrequenz bereitstellt, typischerweise aus einer Modbus- oder ESPHome-Integration. Ist sie konfiguriert, lernt der Optimierer eine kW-pro-Hz-Kennlinie und empfiehlt eine Frequenz – nur beobachtend, bis du den Modus unten ausdrücklich auf Steuerung umstellst.",
               "compressor_freq_sensor": "Ein Sensor mit der TATSÄCHLICHEN Frequenz des Verdichters, falls deine Integration eine solche separat bereitstellt. Viele Number-Entitäten sind Sollwertregister, die lediglich den zuletzt geschriebenen Wert zurückgeben – liest man aus einem solchen Echo, kann die Überwachung nie eine Abweichung erkennen, und die gelernte Kennlinie folgt dem Sollwert statt der Maschine. Lass ihn nur leer, wenn der Zustand der Number-Entität tatsächlich der echten Frequenz folgt. Ohne Number-Entität genügt dieser Sensor allein zum Beobachten; für die Steuerung wird die Number-Entität benötigt.",
               "flow_meter_entity": "Ein Sensor mit dem Wasserdurchfluss im Kreis der Wärmepumpe selbst, in L/min, L/s, m³/h oder kg/s: dasselbe Wasser wie die Vor- und Rücklauffühler der Wärmepumpe, die er braucht, vor jedem Mischventil und Holzspeicher. Mit Umschaltventil: nach dem Ventil auf der Heizungsseite einbauen (empfohlen: er sieht nie Warmwasser) oder davor, dann „schließt Warmwasser ein“ einschalten. Er liefert die gemessene Wärme der Pumpe, neben jedem Leistungs- oder Frequenzsignal; ein Wärmemengenzähler oder ein thermischer Leistungsmesser hat Vorrang.",
+              "house_flow_meter_entity": "Ein Sensor für den Wasserdurchfluss im Hauskreis, nach einem Mischventil oder Pufferspeicher, am Wasser der Heizflächen. Mit beiden Temperaturfühlern des Hauskreises ergibt er die Wärme, die Heizkörper oder Fußboden tatsächlich erhalten haben; die Lernverfahren für den Wärmeverlust des Hauses lesen sie statt der modellierten Abgabe. Er braucht beide Temperaturfühler des Hauskreises.",
+              "house_supply_temp_entity": "Die Temperatur des Wassers zu den Heizkörpern oder zum Fußboden, nach einem Ventil. Vorausgefüllt mit einem Sensor, der bereits an diesem Wasser sitzt; gespeichert nur mit einem Durchflusssensor des Hauskreises.",
+              "house_return_temp_entity": "Die Temperatur des Wassers, das von den Heizkörpern oder vom Fußboden zurückkommt. Vorausgefüllt mit einem Sensor, der bereits an diesem Wasser sitzt; gespeichert nur mit einem Durchflusssensor des Hauskreises.",
               "freq_control_mode": "Beobachten lernt und empfiehlt, schreibt aber nie. Wechsle erst auf Steuerung, nachdem du die Entität an deiner echten Hardware validiert hast: Geschrieben wird über number.set_value, höchstens einmal pro fünf Minuten, begrenzt auf den eigenen Bereich der Entität, und weicht eine gemeldete Frequenz drei Zyklen lang von der angeforderten ab, fällt der Regler zurück auf Beobachten. Die Steuerung benötigt die Number-Entität.",
               "compressor_freq_min_hz": "Der Frequenzbereich des Verdichters, verwendet, wenn nur der Sensor konfiguriert ist oder die Number-Entität kein eigenes Minimum und Maximum veröffentlicht. Die gelernte Kennlinie wird über diesen Bereich aufgeteilt.",
               "compressor_freq_max_hz": "Das obere Ende dieses Bereichs. Das eigene Maximum einer Number-Entität hat stets Vorrang."
@@ -1697,6 +1703,8 @@
       "dhw_window_too_short": "Ein Warmwasser-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
       "freq_control_needs_number": "Steuern schreibt die Frequenz über eine Number-Entität. Wähle eine aus oder belasse den Modus auf Beobachten: Ein Frequenzsensor allein kann nur beobachtet werden.",
       "flow_meter_needs_probes": "Ein Wasserdurchflusssensor braucht beide Vor- und Rücklauftemperaturfühler der Wärmepumpe am selben Wasser. Lege sie auf der Wärmepumpen-Seite fest oder entferne den Durchflusssensor.",
+      "house_flow_meter_needs_probes": "Ein Durchflusssensor des Hauskreises braucht beide Vor- und Rücklauftemperaturfühler des Hauskreises am selben Wasser. Lege sie fest oder entferne den Durchflusssensor des Hauskreises.",
+      "house_flow_meter_direct_slab": "Ein Durchflusssensor des Hauskreises ist nicht nutzbar, wenn der Fußboden Speicherwasser am Ventil vorbei erhält: nur das Wasser der Heizkörper flösse hindurch. Entferne den Durchflusssensor des Hauskreises.",
       "silent_mode_window_too_short": "Ein Flüstermodus-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
       "silent_mode_fraction_uncapped": "Ein übernommener Flüstermodus-Zeitplan braucht eine im Flüstermodus beibehaltene Leistung unter 1.0: bei 1.0 begrenzt der Zeitplan nichts. Senken Sie sie oder leeren Sie den Zeitplan.",
       "disinfection_control_needs_entity": "Steuern schaltet den Desinfektionsschalter der Pumpe ein und aus und braucht daher einen. Wähle oben den Schalter oder setze den Modus zurück auf Beobachten.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index bd35476625..8598f29147 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Compressor frequency entity",
               "compressor_freq_sensor": "Actual frequency sensor (recommended for control)",
               "flow_meter_entity": "Water flow sensor (optional)",
+              "house_flow_meter_entity": "House circuit flow sensor (optional)",
+              "house_supply_temp_entity": "House circuit supply temperature (optional)",
+              "house_return_temp_entity": "House circuit return temperature (optional)",
               "freq_control_mode": "Frequency mode",
               "compressor_freq_min_hz": "Lowest compressor frequency",
               "compressor_freq_max_hz": "Highest compressor frequency"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "A number entity exposing the compressor frequency, typically from a Modbus or ESPHome integration. With it configured the optimizer learns a kW-per-Hz map and recommends a frequency — observation only, until you explicitly switch the mode below to control.",
               "compressor_freq_sensor": "A sensor carrying the compressor's ACTUAL frequency, if your integration exposes one separately. Many number entities are setpoint registers that simply echo the last written value — read from an echo, the watchdog can never see divergence and the learned map follows the setpoint instead of the machine. Leave empty only if the number entity's state genuinely tracks the real frequency. Without a number entity this sensor alone is enough to observe; control needs the number.",
               "flow_meter_entity": "A sensor carrying the water flow in the heat pump's own loop, in L/min, L/s, m³/h or kg/s: the same water as the heat pump's supply and return temperature sensors, which it needs, upstream of any mixing valve or wood tank. With a diverter valve, place it after the valve on the space-heating side (recommended: it never sees hot water), or before it and turn on \"covers hot water\". It gives the measured heat the pump delivers, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it.",
+              "house_flow_meter_entity": "A sensor carrying the water flow in the house circuit, after any mixing valve or buffer tank, on the emitters' own water. With both house temperature sensors it gives the heat the radiators or floor actually received, which the house heat-loss learners read in place of the modelled delivery. It needs both house temperature sensors.",
+              "house_supply_temp_entity": "The temperature of the water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
+              "house_return_temp_entity": "The temperature of the water coming back from the radiators or floor. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
               "freq_control_mode": "Observe learns and recommends but never writes. Switch to control only after you have validated the entity against your real hardware: writes go via number.set_value, at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks stands the controller back down to observe. Control needs the number entity.",
               "compressor_freq_min_hz": "The compressor's frequency range, used when only the sensor is configured, or when the number entity does not publish its own minimum and maximum. The learned map is divided across this range.",
               "compressor_freq_max_hz": "The top of that range. A number entity's own maximum always wins over this."
@@ -1697,6 +1703,8 @@
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
       "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
+      "house_flow_meter_needs_probes": "A house circuit flow sensor needs both house supply and return temperature sensors, on the same water. Set them, or clear the house flow sensor.",
+      "house_flow_meter_direct_slab": "A house circuit flow sensor cannot be used where the floor takes tank water past the valve: only the radiators' water would pass it. Clear the house flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "silent_mode_fraction_uncapped": "A kept silent mode schedule needs the power kept in silent mode below 1.0: at 1.0 the schedule caps nothing. Lower it, or clear the schedule.",
       "disinfection_control_needs_entity": "Control turns the pump's disinfection switch on and off, so it needs one. Pick the switch above, or set the mode back to observe.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index c32f1f24f8..b4a6040213 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Entitet för kompressorfrekvens",
               "compressor_freq_sensor": "Sensor för faktisk frekvens (rekommenderas för styrning)",
               "flow_meter_entity": "Givare för vattenflöde (valfri)",
+              "house_flow_meter_entity": "Flödesgivare för huskretsen (valfri)",
+              "house_supply_temp_entity": "Framledningstemperatur för huskretsen (valfri)",
+              "house_return_temp_entity": "Returtemperatur för huskretsen (valfri)",
               "freq_control_mode": "Frekvensläge",
               "compressor_freq_min_hz": "Lägsta kompressorfrekvens",
               "compressor_freq_max_hz": "Högsta kompressorfrekvens"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "En number-entitet som exponerar kompressorfrekvensen, oftast från en Modbus- eller ESPHome-integration. Med den konfigurerad lär sig optimeraren en kW-per-Hz-karta och rekommenderar en frekvens — enbart observation tills du uttryckligen byter läget nedan till styrning.",
               "compressor_freq_sensor": "En sensor som bär kompressorns FAKTISKA frekvens, om din integration exponerar en separat. Många number-entiteter är börvärdesregister som bara ekar det senast skrivna värdet — läst från ett eko kan väktaren aldrig se någon avvikelse och den inlärda kartan följer börvärdet i stället för maskinen. Lämna tomt bara om number-entitetens tillstånd verkligen följer den riktiga frekvensen. Utan en number-entitet räcker den här sensorn ensam för att observera; styrning kräver number-entiteten.",
               "flow_meter_entity": "En givare för vattenflödet i värmepumpens egen krets, i L/min, L/s, m³/h eller kg/s: samma vatten som värmepumpens framlednings- och returgivare, som den behöver, före varje shuntventil och vedtank. Med växelventil: placera den efter ventilen på värmesidan (rekommenderas: den ser aldrig varmvatten), eller före den och slå på \"omfattar varmvatten\". Den ger den uppmätta värmen pumpen levererar, bredvid varje effekt- eller frekvenssignal; en värmemängdsmätare eller värmeeffektmätare går före.",
+              "house_flow_meter_entity": "En givare för vattenflödet i huskretsen, efter en shuntventil eller ackumulatortank, på värmekretsens eget vatten. Med båda huskretsens temperaturgivare ger den värmen som radiatorerna eller golvet faktiskt fick, och husets värmeförlustinlärning läser den i stället för den modellerade leveransen. Den behöver båda huskretsens temperaturgivare.",
+              "house_supply_temp_entity": "Temperaturen på vattnet ut till radiatorerna eller golvet, efter en ventil. Förifylld från en givare som redan sitter på det vattnet; sparas bara med en flödesgivare för huskretsen.",
+              "house_return_temp_entity": "Temperaturen på vattnet tillbaka från radiatorerna eller golvet. Förifylld från en givare som redan sitter på det vattnet; sparas bara med en flödesgivare för huskretsen.",
               "freq_control_mode": "Observera lär sig och rekommenderar men skriver aldrig. Byt till styrning först när du har validerat entiteten mot din verkliga hårdvara: skrivningar går via number.set_value, högst en per fem minuter, begränsade till entitetens eget intervall, och en rapporterad frekvens som avviker från den kommenderade i tre cykler ställer ner styrningen till observation igen. Styrning kräver number-entiteten.",
               "compressor_freq_min_hz": "Kompressorns frekvensintervall, som används när bara sensorn är konfigurerad eller när number-entiteten inte publicerar sitt eget minimum och maximum. Den inlärda kartan delas upp över det här intervallet.",
               "compressor_freq_max_hz": "Intervallets övre gräns. En number-entitets eget maximum går alltid före det här."
@@ -1695,6 +1701,8 @@
       "dhw_window_too_short": "En varmvattenperiod är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så en kortare period kan hamna mellan två steg och aldrig få någon verkan.",
       "freq_control_needs_number": "Styrning skriver frekvensen via en number-entitet. Välj en, eller behåll läget observera: en frekvenssensor ensam kan bara observeras.",
       "flow_meter_needs_probes": "En flödesgivare behöver både värmepumpens framlednings- och returgivare, på samma vatten. Ange dem på värmepumpssidan, eller töm flödesgivaren.",
+      "house_flow_meter_needs_probes": "En flödesgivare för huskretsen behöver både huskretsens framlednings- och returgivare, på samma vatten. Ange dem, eller töm flödesgivaren för huskretsen.",
+      "house_flow_meter_direct_slab": "En flödesgivare för huskretsen kan inte användas där golvet tar tankvatten förbi ventilen: bara radiatorernas vatten skulle passera den. Töm flödesgivaren för huskretsen.",
       "silent_mode_window_too_short": "Ett tidsfönster för tyst läge är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så ett kortare fönster kan hamna mellan två steg och aldrig få effekt.",
       "silent_mode_fraction_uncapped": "Ett behållet schema för tyst läge behöver en effekt i tyst läge under 1.0: vid 1.0 begränsar schemat ingenting. Sänk den, eller töm schemat.",
       "disinfection_control_needs_entity": "Styra slår på och av pumpens desinfektionsbrytare, så det kräver en sådan. Välj brytaren ovan, eller ställ tillbaka läget på observera.",
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index fce0075249..f9faa649a0 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -11,7 +11,7 @@ from __future__ import annotations
 
 import math
 from dataclasses import dataclass, replace
-from typing import TYPE_CHECKING, Any, Callable, cast
+from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast
 
 import numpy as np
 
@@ -102,11 +102,12 @@ def _tank_bounded_draw(
 def single_valve_rates(
     p: ThermalParameters, T_buf: Any, T_slab: Any, thermal_power: Any,
     outdoor_temp: float, u_eff: float, valve_target: float | None,
-    dt_hours: float, source: SourceStep | None = None,
+    dt_hours: float, source: SourceStep | None = None, *, emitter_factor: float = 1.0,
 ) -> tuple[Any, Any, Any, Any]:
     """The single-zone tank behind a valve: (slab delivery kW, dT_buf K/h,
     refused kW, second-source kW), floats or batch arrays through one
-    expression.
+    expression. ``emitter_factor`` scales the circuit's kW at the curve
+    before the store/source split and the tank bound (:func:`metered_step`).
 
     The two-zone throttled law with every emitter on the slab: the pump
     charges the tank, the valve feeds the slab at the curve (or the tank
@@ -125,13 +126,13 @@ def single_valve_rates(
         # A priced source in series on the flow (R11-OUTSIDE-HYBRID-SOURCE):
         # the tank gives its share, the source the rest, the slab both.
         (q_slab,), (source_kw,) = series_lift(
-            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,
+            [(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)], flow_set, T_buf,
             lambda drawn: _tank_bounded_draw(
                 drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours),
             cast(SourceStep, source), p.emitter_design_delta_t_floored,
         )
     else:
-        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))
+        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab)) * emitter_factor
         q_slab = _tank_bounded_draw(
             drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours
         )
@@ -471,6 +472,7 @@ def two_zone_uas(p: ThermalParameters) -> tuple[float, float]:
 def two_zone_lift(
     p: ThermalParameters, temps: tuple[Any, Any, Any], flow_set: Any,
     thermal_power: Any, q_buf_loss: Any, dt_hours: float, source: SourceStep,
+    *, emitter_factor: float = 1.0,
 ) -> tuple[Any, Any, Any, Any]:
     """The two-zone valve's circuits under a priced second source, kW.
 
@@ -482,8 +484,8 @@ def two_zone_lift(
     ua_rad, ua_floor = two_zone_uas(p)
     floor_temp = np.minimum(T_upper, T_slab)
     (st_rad, st_floor), (src_rad, src_floor) = series_lift(
-        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),
-         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],
+        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)) * emitter_factor, T_upper),
+         (np.maximum(0.0, ua_floor * (flow_set - T_slab)) * emitter_factor, T_slab)],
         flow_set, T_buf,
         lambda drawn: _tank_bounded_draw(
             drawn, thermal_power, q_buf_loss, buffer_capacity(p), T_buf,
@@ -501,23 +503,95 @@ def two_tank_active(p: ThermalParameters, state: ThermalState) -> bool:
     return p.two_tank_modelled and state.wood_tank_temperature is not None
 
 
+def two_zone_flow_set(
+    p: ThermalParameters, valve_target: float | None, outdoor_temp: float, zone_loss: tuple[float, float],
+) -> Any:
+    """The curve the two-zone valve holds this step, which the store law and
+    the source's lift both read. The plan lowers it between charging and the
+    price peak so the tank keeps its heat for when it is worth most, which a
+    fixed target physically cannot do."""
+    ua_rad, ua_floor = two_zone_uas(p)
+    return valve_flow_set(p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
+
+
 def lift_delivery(
     p: ThermalParameters, state: ThermalState, delivery: tuple[float, float],
-    thermal_power: float, q_buf_loss: float, valve_target: float | None,
-    outdoor_temp: float, zone_loss: tuple[float, float], dt_hours: float,
-    source: SourceStep | None,
+    thermal_power: float, q_buf_loss: float, flow_set: float, dt_hours: float,
+    source: SourceStep | None, *, emitter_factor: float = 1.0,
 ) -> tuple[float, float, float, float]:
     """The scalar two-zone valve step's ``(q_rad, q_floor)`` from the store
-    and the source's kW on each circuit: ``delivery`` (the store law's) and
-    no source heat where no source lifts this step, else ``two_zone_lift``
-    at the curve the valve holds."""
+    and the source's kW on each circuit. Where no source lifts this step:
+    ``delivery`` (the store law's, already scaled) and no source heat. Else
+    ``two_zone_lift`` at the curve ``flow_set``, ``emitter_factor`` applied
+    there once."""
     if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):
         return delivery[0], delivery[1], 0.0, 0.0
-    ua_rad, ua_floor = two_zone_uas(p)
-    flow_set = valve_flow_set(
-        p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
     lift = two_zone_lift(
         p, (state.upper_floor_temperature, state.slab_temperature,
             state.buffer_tank_temperature),
-        flow_set, thermal_power, q_buf_loss, dt_hours, cast(SourceStep, source))
+        flow_set, thermal_power, q_buf_loss, dt_hours, cast(SourceStep, source),
+        emitter_factor=emitter_factor)
     return float(lift[0]), float(lift[1]), float(lift[2]), float(lift[3])
+
+
+#: The metered step's fixed point (R11-OWNER-FLOW-METER-HEAT-P2, note dr-nsub):
+#: corrective passes after the first forced one, and the relative error of the
+#: delivered mean against the metered kW that stops them. Three corrections
+#: bring every row the tank bound leaves free within 0.0019 on the 10/35/100 L
+#: grid (``dev/audit/harnesses/r11_flow_meter_house_nsub.py``); a fourth moves
+#: no row the probe measured.
+METERED_CORRECTIONS = 3
+METERED_TOLERANCE = 1e-4
+
+
+class MeteredStep(NamedTuple):
+    """The last metered step (:func:`metered_step`): the metered kW less the
+    published pass's emitter mean, a modelled zero left unforced, the last
+    pass outside tolerance, and the passes run."""
+
+    shortfall_kw: float = 0.0
+    unforced: bool = False
+    unconverged: bool = False
+    passes: int = 1
+
+
+def metered_step(
+    model: ThermalModel, house_kw: float, dt_hours: float, step: Callable[[], ThermalState],
+) -> ThermalState:
+    """One valved step whose emitters deliver the metered ``house_kw``.
+
+    ``step`` runs the model's step from the same opening state each call. The
+    first run, unforced, books the emitters' modelled mean m; the next runs
+    the valve laws with the factor k = ``house_kw`` / m, constant over its
+    sub-steps. A subdivided step's tank feeds its own later sub-steps back.
+    So k is corrected by metered over delivered (k <- k x metered / d), at
+    most ``METERED_CORRECTIONS`` times. It stops once the delivered mean is
+    within ``METERED_TOLERANCE`` of the metered, or is not positive. The last pass is published: its state, and ``_step_house``
+    (:class:`MeteredStep`), whose shortfall is the tank bound's refusal. A
+    modelled mean of zero or less is left unforced: nothing is fabricated.
+    An unvalved or direct-slab layout is the step itself: there the pump's
+    heat is the emitters'.
+    """
+    p = model.params
+    model._step_house = MeteredStep()
+    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):
+        return step()
+    result, passes = step(), 1
+    delivered_kw = model._step_emitter_kwh / dt_hours
+    if delivered_kw <= 0.0:
+        model._step_house = MeteredStep(house_kw, house_kw > 0.0)
+        return result
+    factor = 1.0
+    try:
+        for _ in range(METERED_CORRECTIONS + 1):
+            factor *= house_kw / delivered_kw
+            model._emitter_factor = factor
+            result, passes = step(), passes + 1
+            delivered_kw = model._step_emitter_kwh / dt_hours
+            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:
+                break
+    finally:
+        model._emitter_factor = 1.0
+    shortfall = house_kw - delivered_kw
+    model._step_house = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)
+    return result
diff --git a/custom_components/heatpump_optimizer/wood_fuel.py b/custom_components/heatpump_optimizer/wood_fuel.py
index 356d93402c..780179a274 100644
--- a/custom_components/heatpump_optimizer/wood_fuel.py
+++ b/custom_components/heatpump_optimizer/wood_fuel.py
@@ -12,6 +12,7 @@ from .const import (
     CONF_DHW_WOOD_COIL_ENABLED,
     CONF_EXTERNAL_HEAT_ENABLED,
     CONF_EXTERNAL_HEAT_ENTITY,
+    CONF_VALVE_OUTLET_TEMP_ENTITY,
     CONF_WOOD_FURNACE_EFFICIENCY,
     CONF_WOOD_FURNACE_ENABLED,
     CONF_WOOD_PACKING,
@@ -23,7 +24,7 @@ from .const import (
     WOOD_TANK_MAX_TEMP,
 )
 from .const import finite_float
-from .payload import NightAdvice, WoodFuel, WoodSlot, WoodWindow
+from .payload import NightAdvice, Payload, WoodFuel, WoodSlot, WoodWindow
 
 # ``thermal_model.partload_factor``'s signature: (params, draw kW) -> multiplier.
 PartloadAt = Callable[[Any, float], Any]
@@ -94,16 +95,71 @@ def wood_furnace_on(config: Mapping[str, Any]) -> bool:
     return wood_furnace_inferred(config)
 
 
+#: The supplier name wood's fuel is planned and booked under.
+WOOD_SOURCE = "wood"
+
+#: The payload key carrying ``wood_fuel_sek_per_kwh`` on a wood house.
+WOOD_FUEL_PRICE_KEY = "wood_fuel_sek_per_kwh"
+
+
 def saving_includes_wood(data: Mapping[str, Any]) -> bool:
-    """Whether the payload's metered saving includes wood's heat.
+    """Whether the payload's saving includes wood's heat: wood is configured.
 
-    The reference has no wood, so where wood is configured the saving counts
-    its heat and not firewood's cost (owner ruling, 2026-11-04). Every surface
-    stating that saving reads this one definition.
+    The reference has no wood, so its heat lowers only the plan's and the
+    meter's side; ``saving_wood_cost`` says whether firewood's cost is
+    subtracted against it. Every surface stating that saving reads these two.
     """
     return bool((data.get("wood_fuel") or {}).get("show_whatif"))
 
 
+def saving_wood_cost(data: Mapping[str, Any]) -> str | None:
+    """How the saving counts firewood's cost: ``"estimated"``, the modelled
+    wood heat times the firewood price is subtracted (owner ruling,
+    2026-12-02); ``"not_counted"``, the price or the sensors estimating it are
+    missing; ``None`` without wood, where every surface omits the key."""
+    if not saving_includes_wood(data):
+        return None
+    return "estimated" if data.get(WOOD_FUEL_PRICE_KEY) is not None else "not_counted"
+
+
+def wood_fuel_sek_per_kwh(config: Mapping[str, Any]) -> float | None:
+    """The firewood price per kWh of useful heat the saving subtracts.
+
+    ``None`` where wood's fuel is not estimable: no complete fuel setup
+    (``wood_fuel_ready``), or a missing input of the detector's free heat, the
+    valve outlet and the wood-tank top probes. So is a detector switched off,
+    whose free heat never leaves 0 (design verdict note w9)."""
+    if not (wood_fuel_ready(config) and config.get(CONF_VALVE_OUTLET_TEMP_ENTITY)
+            and config.get(CONF_WOOD_TANK_TOP_ENTITY) and _detecting(config)):
+        return None
+    return wood_sek_per_kwh(
+        float(config[CONF_WOOD_PRICE_SEK_M3]), config[CONF_WOOD_TYPE],
+        config[CONF_WOOD_PACKING], float(config[CONF_WOOD_FURNACE_EFFICIENCY]))
+
+
+def wood_settlement(config: Mapping[str, Any], heating: bool, free_heat_kw: float) -> dict[str, Any]:
+    """The pending snapshot's wood keys, both from one detector read, so a
+    fading fire cannot book heat on an interval marked wood-free.
+
+    ``wood_heated`` is ``None`` without wood. A heated interval adds its
+    ``fuel`` supplier entry, [modelled kW, price per kWh], both ``None`` where
+    not estimable: the ledger books that interval as unpriced hours. With the
+    detector off no interval reads heated, so every one is booked unpriced.
+    """
+    if not wood_furnace_on(config):
+        return {"wood_heated": None}
+    if not heating and _detecting(config):
+        return {"wood_heated": False}
+    price = wood_fuel_sek_per_kwh(config)
+    return {"wood_heated": bool(heating),
+            "fuel": {WOOD_SOURCE: [None if price is None else float(free_heat_kw), price]}}
+
+
+def _detecting(config: Mapping[str, Any]) -> bool:
+    """Whether the external-heat detector runs, so ``heating`` is a reading."""
+    return EntryConfig.from_mapping(config).external_heat_detection_enabled
+
+
 def wood_fuel_ready(config: Mapping[str, Any]) -> bool:
     if not wood_furnace_on(config):
         return False
@@ -605,6 +661,15 @@ def _attach_night_advice(
         view["night_advice"] = advice
 
 
+def wood_fuel_price(config: Mapping[str, Any]) -> Payload:
+    """The payload's ``WOOD_FUEL_PRICE_KEY`` on a wood house, the price the
+    saving charges (``wood_fuel_sek_per_kwh``); nothing without wood."""
+    out: Payload = {}
+    if wood_furnace_on(config):
+        out["wood_fuel_sek_per_kwh"] = wood_fuel_sek_per_kwh(config)
+    return out
+
+
 def wood_fuel_from_parts(
     config: Mapping[str, Any],
     *,
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 19bd4f035d..d573462aab 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -96,6 +96,9 @@ const STRINGS = {
     "health.input_floor_return_temp_entity_floor": "Floor heating return temperature sensor",
     "health.input_floor_return_temp_entity_radiators": "Radiator loop return temperature sensor",
     "health.input_flow_meter_entity": "Water flow sensor",
+    "health.input_house_flow_meter_entity": "House circuit flow sensor",
+    "health.input_house_supply_temp_entity": "House circuit supply temperature",
+    "health.input_house_return_temp_entity": "House circuit return temperature",
     "health.input_grid_fee_entity": "Live fee sensor",
     "health.input_heat_pump_backup_heater_entity": "Space backup heater",
     "health.input_heat_pump_capacity_limited_entity": "Capacity limited (night mode)",
@@ -315,8 +318,10 @@ const STRINGS = {
     "savings.estimated": "estimated",
     "savings.old_basis": "old basis",
     "savings.below_meter_floor": "no saving stated",
+    "savings.wood_not_counted": "firewood not counted",
     "savings.meter_floor_note": "No saving is stated for a month whose baseline used under half the energy the meter recorded: a baseline that low is a fault, not a saving.",
-    "savings.wood_note": "The saving includes heat from wood. Firewood's cost is not counted.",
+    "savings.wood_note": "The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.",
+    "savings.wood_estimated": "The saving subtracts an estimated firewood cost.",
     "savings.empty": "No settled savings months yet.",
     "receipt.closed": "{month} \u00b7 closed",
     "receipt.saved": "Saved {amount} {unit} ({pct}) against a plain thermostat",
@@ -1040,6 +1045,9 @@ const STRINGS = {
     "health.input_floor_return_temp_entity_floor": "Givare för golvvärmens returtemperatur",
     "health.input_floor_return_temp_entity_radiators": "Givare för radiatorkretsens returtemperatur",
     "health.input_flow_meter_entity": "Givare för vattenflöde",
+    "health.input_house_flow_meter_entity": "Flödesgivare för huskretsen",
+    "health.input_house_supply_temp_entity": "Framledningstemperatur för huskretsen",
+    "health.input_house_return_temp_entity": "Returtemperatur för huskretsen",
     "health.input_grid_fee_entity": "Sensor för aktuell avgift",
     "health.input_heat_pump_backup_heater_entity": "Elpatron för värme",
     "health.input_heat_pump_capacity_limited_entity": "Begränsad effekt (nattläge)",
@@ -1253,8 +1261,10 @@ const STRINGS = {
     "savings.estimated": "uppskattat",
     "savings.old_basis": "gammalt underlag",
     "savings.below_meter_floor": "inget sparande anges",
+    "savings.wood_not_counted": "ved ej räknad",
     "savings.meter_floor_note": "Inget sparande anges för en månad vars referens använde under hälften av den energi mätaren registrerade: en så låg referens är ett fel, inte ett sparande.",
-    "savings.wood_note": "Sparandet inkluderar värme från ved. Vedens kostnad räknas inte.",
+    "savings.wood_note": "Sparandet inkluderar värme från ved. Vedens kostnad räknas inte: dess pris eller givarna som uppskattar den saknas.",
+    "savings.wood_estimated": "Sparandet drar av en uppskattad vedkostnad.",
     "savings.empty": "Inga avräknade sparandemånader ännu.",
     "receipt.closed": "{month} \u00b7 avslutad",
     "receipt.saved": "Sparade {amount} {unit} ({pct}) mot en vanlig termostat",
@@ -1932,6 +1942,9 @@ const STRINGS = {
     "health.input_floor_return_temp_entity_floor": "Rücklauftemperatursensor Fußbodenheizung",
     "health.input_floor_return_temp_entity_radiators": "Rücklauftemperatursensor Heizkörperkreis",
     "health.input_flow_meter_entity": "Wasserdurchflusssensor",
+    "health.input_house_flow_meter_entity": "Durchflusssensor des Hauskreises",
+    "health.input_house_supply_temp_entity": "Vorlauftemperatur des Hauskreises",
+    "health.input_house_return_temp_entity": "Rücklauftemperatur des Hauskreises",
     "health.input_grid_fee_entity": "Live-Entgelt-Sensor",
     "health.input_heat_pump_backup_heater_entity": "Zuheizer für Raumheizung",
     "health.input_heat_pump_capacity_limited_entity": "Leistung begrenzt (Nachtmodus)",
@@ -2132,7 +2145,9 @@ const STRINGS = {
     "savings.old_basis": "alte Basis",
     "savings.below_meter_floor": "keine Einsparung angegeben",
     "savings.meter_floor_note": "Für einen Monat, dessen Referenz weniger als die Hälfte der vom Zähler erfassten Energie verbraucht hat, wird keine Einsparung angegeben: Eine so niedrige Referenz ist ein Fehler, keine Einsparung.",
-    "savings.wood_note": "Die Einsparung enthält Wärme aus Holz. Die Kosten für das Brennholz sind nicht berücksichtigt.",
+    "savings.wood_note": "Die Einsparung enthält Wärme aus Holz. Die Kosten für das Brennholz sind nicht berücksichtigt: Preis oder Sensoren für die Schätzung fehlen.",
+    "savings.wood_estimated": "Die Einsparung zieht geschätzte Brennholzkosten ab.",
+    "savings.wood_not_counted": "Brennholz nicht berücksichtigt",
     "savings.empty": "Noch keine abgeschlossenen Einsparungsmonate.",
     "receipt.closed": "{month} · abgeschlossen",
     "receipt.saved": "{amount} {unit} ({pct}) gegenüber einem einfachen Thermostat gespart",
@@ -11577,8 +11592,18 @@ const RECEIPT_CSS = `
 
 const finiteNum = (n) => typeof n === "number" && Number.isFinite(n);
 
+/** The note a wood house's month carries, by its own row's saving_wood_cost
+ * (ledger _fuel_columns), never the price in force now: the estimated firewood
+ * cost subtracted, or the cost not counted, where the row states no saving;
+ * "" without wood. */
+function woodNoteKey(row) {
+  const cost = row ? row.saving_wood_cost : undefined;
+  if (cost === "estimated") return "savings.wood_estimated";
+  return cost === "not_counted" ? "savings.wood_note" : "";
+}
+
 /** The latest receipt's lines, its total and where its spot money went. */
-function receiptHtml(st, rows, cur, wood) {
+function receiptHtml(st, rows, cur) {
   const list = Array.isArray(st.attributes.receipts) ? st.attributes.receipts : [];
   const r = list.length ? list[list.length - 1] : null;
   if (!r || !r.lines || typeof r.lines !== "object") return "";
@@ -11600,16 +11625,19 @@ function receiptHtml(st, rows, cur, wood) {
     lines.push(tr(L("receipt.line_wear"), starts, L("receipt.not_priced")));
   }
   const row = rows.find((x) => x && x.month === r.month);
+  const wood = woodNoteKey(row);
   const saved = row && finiteNum(row.savings_sek)
     ? `<div>${esc(L("receipt.saved", {
         amount: row.savings_sek.toFixed(2), unit: cur,
         pct: finiteNum(row.savings_pct) ? `${row.savings_pct.toFixed(0)} %` : "—",
       }))}</div>${wood
-        ? `<div class="receipt-sub receipt-wood-note">${esc(L("savings.wood_note"))}</div>`
+        ? `<div class="receipt-sub receipt-wood-note">${esc(L(wood))}</div>`
         : ""}`
     : row && row.below_meter_floor
       ? `<div class="receipt-sub receipt-floor-note">${esc(L("savings.meter_floor_note"))}</div>`
-      : "";
+      : wood
+        ? `<div class="receipt-sub receipt-wood-note">${esc(L(wood))}</div>`
+        : "";
   const covers = basis.map((n) => L(`receipt.line_${n}`).toLowerCase()).join(", ");
   const reasons = Object.entries(r.reasons || {})
     .filter(([, e]) => e && finiteNum(e.sek) && e.sek > 0)
@@ -16719,11 +16747,9 @@ class HeatpumpOptimizerCard extends HTMLElement {
     // R9-UX-6: the closed month's receipt and yesterday's replay come first;
     // the table of every month below them is unchanged.
     // The reference has no wood: on a house with wood configured every saving
-    // the page states, the receipt's and the table's, says so (owner ruling,
-    // 2026-11-04).
-    const fuel = this.plan.woodFuel();
-    const wood = !!(fuel && fuel.show_whatif);
-    const drawn = `${receiptHtml(st, rows, cur, wood)}${replayHtml(st, cur)}`;
+    // the page states, the receipt's and the table's, says how firewood's cost
+    // counts, by its own month row's saving_wood_cost (owner ruling, 2026-12-02).
+    const drawn = `${receiptHtml(st, rows, cur)}${replayHtml(st, cur)}`;
     const top = drawn ? `<style>${RECEIPT_CSS}</style>${drawn}` : "";
     const money = (n) => (finiteNum(n) ? n.toFixed(2) : "—");
     const pct = (n) => (finiteNum(n) ? `${n.toFixed(0)}%` : "—");
@@ -16748,8 +16774,11 @@ class HeatpumpOptimizerCard extends HTMLElement {
       const floor = row.below_meter_floor
         ? ` <span class="savings-est savings-floor">${esc(L("savings.below_meter_floor"))}</span>`
         : "";
+      const unpriced = row.saving_wood_cost === "not_counted"
+        ? ` <span class="savings-est savings-wood">${esc(L("savings.wood_not_counted"))}</span>`
+        : "";
       return `<tr class="${row.estimated ? "estimated" : ""}">
-        <td>${esc(String(row.month || ""))}${est}${old}${floor}</td>
+        <td>${esc(String(row.month || ""))}${est}${old}${floor}${unpriced}</td>
         <td class="num">${money(row.baseline_sek)}</td>
         <td class="num">${money(row.actual_sek)}</td>
         <td class="num">${mag(row.savings_sek)}<span class="sv-val">${money(row.savings_sek)}</span></td>
@@ -16760,9 +16789,11 @@ class HeatpumpOptimizerCard extends HTMLElement {
     // the same unit down the whole column, and repeating it is what pushed
     // the decimal points out of line.
     const head = (key) => `${esc(L(key))} (${esc(cur)})`;
-    const woodNote = wood
-      ? `<div class="savings-wood-note">${esc(L("savings.wood_note"))}</div>`
-      : "";
+    // One note per label the rows carry, each month badged by its own.
+    const woodNote = ["estimated", "not_counted"]
+      .filter((cost) => rows.some((r) => r && r.saving_wood_cost === cost))
+      .map((cost) => `<div class="savings-wood-note">${esc(L(woodNoteKey({ saving_wood_cost: cost })))}</div>`)
+      .join("");
     // R10-SAV-METER-FLOOR: a month withheld under the meter floor says why.
     const floorNote = rows.some((r) => r && r.below_meter_floor)
       ? `<div class="savings-floor-note">${esc(L("savings.meter_floor_note"))}</div>`
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index 8965838c4c..c296d8f22d 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -362,6 +362,17 @@
       "M3",
       "M4"
      ]
+    },
+    {
+     "files": [
+      "dev/audit/harnesses/**"
+     ],
+     "steps": [
+      "M1",
+      "M2",
+      "M3",
+      "M4"
+     ]
     }
    ],
    "s3": [
@@ -411,7 +422,7 @@
      "files": [
       "tools/audit/seat/{p,q,r,s,t,u,v,w,x,y,z}*",
       "tools/audit/*",
-      "tools/{ci,coverage,devices,merge,release,replay,site}/**"
+      "tools/{ci,coverage,devices,merge,replay,site}/**"
      ],
      "steps": [
       "M1",
@@ -439,7 +450,8 @@
      "files": [
       "tests/{a,b,c,d,fi,fr}*",
       "tests/features_*",
-      "tools/audit/{archscore,round4}/**"
+      "tools/audit/{archscore,round4}/**",
+      "tools/release/**"
      ],
      "steps": [
       "M1",
@@ -465,7 +477,6 @@
      "files": [
       ".claude/hooks/*.sh",
       ".claude/workflows/*.js",
-      "dev/audit/harnesses/**",
       "tools/plan/**",
       "tools/policy/**",
       "tests/g*"
diff --git a/dev/audit/harnesses/dhw_short_charge.py b/dev/audit/harnesses/dhw_short_charge.py
new file mode 100644
index 0000000000..6fcc869012
--- /dev/null
+++ b/dev/audit/harnesses/dhw_short_charge.py
@@ -0,0 +1,220 @@
+#!/usr/bin/env python3
+"""Hot-water charges at minute resolution, and the legs R1 serves around them (carry 0af54cf3).
+
+Bankaifan's recording (#3529, comment 7556716141, posted 2026-12-09; window
+2026-12-05 to 2026-12-08, Europe/Berlin; ``tools/replay/export.py --days 3``,
+``--check`` clean) samples the supply and the tank every 30 s and the power
+meter about every 15 s, with the pump's operating-mode sensor. Design notes d3
+and d6 of R11-OUTSIDE-DHW-SHORT-CHARGE (design/R11-OUTSIDE-DHW-SHORT-CHARGE
+4e70edba68) asked for such a series through a charge from a stop and through
+one entered from running heating.
+
+Three subcommands, run from a worktree root:
+
+``cut EXPORT --out FIXTURE`` writes the committed fixture from the
+contributor's archive, which is never committed: of the export it keeps the
+format, time zone and window, the four entry options naming ``ROLE_KEYS``'s
+roles, and the rows of ``ENTITIES`` from ``PAD`` before each hot-water charge
+to ``PAD`` after it: every operating-mode row, and of the values the row in
+force at each ``GRID`` instant (each row's time and state only).
+The rest of the config entry, every other entity and every other attribute
+are dropped.
+
+``series FIXTURE`` prints, per charge (a run of the operating-mode sensor in
+``hot_water``): its entry (local time), what it was entered from (``stop``:
+the compressor at 0 Hz as the mode changed; else ``running <mode>``), its
+minutes, the supply and the tank at the entry, and the approach: the minutes
+from the entry to the first supply reading above the tank reading in force,
+``never`` where the charge ended first. Null control: the supply at the entry
+is below the tank in every charge, so no approach is 0 by construction.
+
+``sweep [--base DIR]`` runs every 4-step plan of space {0, 1, 2} and hot
+water {0, 0.2, 0.5, 1, 1.5, 2} kW at floor 0.5 through ``duty_legs._legs``
+under rule first {dhw, space} x before {IDLE, SPACE, DHW} x stopped
+{false, true} x dhw_min {0, 10}, heat_min 0, extra None, and counts per arm
+``exit_short``: the split steps whose hot-water leg is the step's last, an
+idle step right of it, served under dhw_min. With ``--base`` it adds the steps
+whose legs differ (``moved``) and those of them that are not such a step
+(``moved_elsewhere``, the null: 0), and the moved total of the rule-"dhw" and
+dhw_min-0 arms (the second null: 0).
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/dhw_short_charge.py sweep --base <base worktree>
+"""
+from __future__ import annotations
+
+import argparse
+import bisect
+import io
+import itertools
+import json
+import subprocess
+import sys
+from datetime import datetime, timedelta
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+import numpy as np
+
+MODE = "sensor.e_7ed5f45e6c"  # the export's mask of the pump's operating-mode sensor
+SUPPLY, TANK, POWER, FREQ = ("sensor.heat_pump_supply_temp", "sensor.dhw_temp", "sensor.heat_pump_power",
+                             "sensor.compressor_freq_sensor")
+ENTITIES = (MODE, SUPPLY, TANK, POWER, FREQ)
+#: The entry options naming the four roles, the one part of the config entry kept.
+ROLE_KEYS = {SUPPLY: "heat_pump_supply_temp_entity", TANK: "dhw_temp_entity", POWER: "heat_pump_power_entity",
+             FREQ: "compressor_freq_sensor"}
+#: Minutes kept either side of a charge: the heating before an entry and the stop after an exit.
+PAD = timedelta(minutes=10)
+#: The grid a value is kept on: the row in force at each instant (the meter's own period; supply and tank report
+#: every 30 s).
+GRID = timedelta(seconds=15)
+SPACE_KW, DHW_KW, FLOOR_KW, STEPS = (0.0, 1.0, 2.0), (0.0, 0.2, 0.5, 1.0, 1.5, 2.0), 0.5, 4
+#: Minutes: a leg R1 lengthened reads the minimum less a float's rounding.
+TOL_MIN = 1e-6
+ARMS = list(itertools.product(("dhw", "space"), (0, 1, 2), (False, True), (0.0, 10.0)))
+
+
+def _t(text: str) -> datetime:
+    return datetime.fromisoformat(text)
+
+
+def _charges(rows: list) -> list[tuple[datetime, datetime, str]]:
+    """Each run of ``hot_water`` rows: entry, exit and the mode before it."""
+    out, entry, prev = [], None, None
+    for row in rows:
+        if row[1] == "hot_water" and entry is None:
+            entry, before = _t(row[0]), prev
+        elif row[1] != "hot_water" and entry is not None:
+            out.append((entry, _t(row[0]), before))
+            entry = None
+        prev = row[1]
+    return out
+
+
+def cut(export: Path, out: Path) -> None:
+    src = json.loads(export.read_text())
+    spans = [(a - PAD, b + PAD) for a, b, _ in _charges(src["states"][MODE])]
+    states = {}
+    for ent in ENTITIES:
+        rows, kept = src["states"][ent], []
+        times = [_t(r[0]) for r in rows]
+        for a, b in spans:
+            if ent == MODE:
+                picks = range(max(bisect.bisect_right(times, a) - 1, 0), bisect.bisect_right(times, b))
+            else:
+                grid = (a + GRID * k for k in range(int((b - a) / GRID) + 1))
+                picks = sorted({i for i in (bisect.bisect_right(times, g) - 1 for g in grid) if i >= 0})
+            for r in (rows[i] for i in picks):
+                row = [r[0], r[1], {}, None]
+                if not kept or kept[-1][0] != row[0]:
+                    kept.append(row)
+        states[ent] = kept
+    options = {key: ent for ent, key in ROLE_KEYS.items() if src["entry"]["options"].get(key) == ent}
+    fixture = {"format": src["format"], "time_zone": src["time_zone"], "window": src["window"],
+               "entry": {"data": {}, "options": options}, "inputs": list(ENTITIES), "states": states}
+    out.write_text(json.dumps(fixture, indent=None, separators=(",", ":")) + "\n")
+
+
+def _at(rows: list, t: datetime) -> float | None:
+    i = bisect.bisect_right([_t(r[0]) for r in rows], t) - 1
+    try:
+        return float(rows[i][1]) if i >= 0 else None
+    except (TypeError, ValueError):
+        return None
+
+
+def series(fixture: Path) -> None:
+    d = json.loads(fixture.read_text())
+    tz, s = ZoneInfo(d["time_zone"]), d["states"]
+    print("entry (local)     from             minutes  supply  tank  approach")
+    for entry, exit_, before in _charges(s[MODE]):
+        hz = _at(s[FREQ], entry - timedelta(seconds=1))
+        origin = "stop" if not hz else f"running {before}"
+        sup0, tank0 = _at(s[SUPPLY], entry), _at(s[TANK], entry)
+        times = sorted({_t(r[0]) for r in s[SUPPLY] + s[TANK] if entry <= _t(r[0]) < exit_})
+        passed = next((t for t in times if _at(s[SUPPLY], t) > _at(s[TANK], t)), None)
+        approach = "never" if passed is None else f"{(passed - entry).total_seconds() / 60:.1f}"
+        print(f"{entry.astimezone(tz):%Y-%m-%d %H:%M}  {origin:15s}  {(exit_ - entry).total_seconds() / 60:7.1f}"
+              f"  {sup0:6.1f}  {tank0:4.1f}  {approach}")
+
+
+def _dump(tree: Path) -> bytes:
+    """Every arm's legs under ``tree``'s ``duty_legs``, as an npz."""
+    sys.path[:0] = [str(tree / "custom_components"), str(tree / "tests" / "hastub")]
+    from heatpump_optimizer import duty_legs as dl
+    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
+
+    space = np.array(list(itertools.product(SPACE_KW, repeat=STEPS)))
+    dhw = np.array(list(itertools.product(DHW_KW, repeat=STEPS)))
+    space, dhw = np.repeat(space, len(dhw), axis=0), np.tile(dhw, (len(space), 1))
+    out = {}
+    for n, (first, before, stopped, dhw_min) in enumerate(ARMS):
+        rule = dl.LegRule(first, None, 0.0, dhw_min, before, stopped)
+        f, l, t, m = dl._legs(space, dhw, FLOOR_KW, PLAN_STEP_MINUTES, rule)
+        out[f"a{n}"] = np.stack([f, l, t.astype(float), m], axis=0)
+    buf = io.BytesIO()
+    np.savez_compressed(buf, **out)
+    return buf.getvalue()
+
+
+def _load(tree: Path) -> dict[str, np.ndarray]:
+    raw = subprocess.run([sys.executable, __file__, "dump", str(tree)], check=True, capture_output=True).stdout
+    return dict(np.load(io.BytesIO(raw)))
+
+
+def _exit_step(legs: np.ndarray) -> np.ndarray:
+    """Per step: a split step whose last leg is hot water with an idle step right of it."""
+    first, last, two = legs[0], legs[1], legs[2] > 0
+    idle_after = np.zeros(first.shape, dtype=bool)
+    idle_after[:, :-1] = first[:, 1:] == 0
+    return two & (last == 2) & idle_after
+
+
+def sweep(base: Path | None) -> None:
+    head = _load(Path(__file__).resolve().parents[3])
+    old = _load(base) if base else None
+    nulls = {"moved_elsewhere": 0, "moved_dhw_first_or_off": 0}
+    print(f"plans per arm: {len(SPACE_KW) ** STEPS * len(DHW_KW) ** STEPS}, arms: {len(ARMS)}")
+    for n, (first, before, stopped, dhw_min) in enumerate(ARMS):
+        legs = head[f"a{n}"]
+
+        def short(x: np.ndarray) -> int:
+            return int((_exit_step(x) & (15.0 - x[3] < dhw_min - TOL_MIN)).sum())
+
+        row = f"rule={first} before={before} stopped={int(stopped)} dhw_min={dhw_min:g}: exit_short head={short(legs)}"
+        if old is not None:
+            b = old[f"a{n}"]
+            moved = (b != legs).any(axis=0)
+            elsewhere = int((moved & ~(_exit_step(b) | _exit_step(legs))).sum())
+            row += f" base={short(b)} moved={int(moved.sum())} moved_elsewhere={elsewhere}"
+            nulls["moved_elsewhere"] += elsewhere
+            if first == "dhw" or dhw_min == 0:
+                nulls["moved_dhw_first_or_off"] += int(moved.sum())
+        print(row)
+    if old is not None:
+        print("TOTAL " + " ".join(f"{k}={v}" for k, v in nulls.items()))
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    sub = ap.add_subparsers(dest="cmd", required=True)
+    c = sub.add_parser("cut")
+    c.add_argument("export", type=Path)
+    c.add_argument("--out", type=Path, required=True)
+    sub.add_parser("series").add_argument("fixture", type=Path)
+    sub.add_parser("sweep").add_argument("--base", type=Path)
+    sub.add_parser("dump").add_argument("tree", type=Path)
+    a = ap.parse_args()
+    if a.cmd == "cut":
+        cut(a.export, a.out)
+    elif a.cmd == "series":
+        series(a.fixture)
+    elif a.cmd == "sweep":
+        sweep(a.base)
+    else:
+        sys.stdout.buffer.write(_dump(a.tree))
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json b/dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json
new file mode 100644
index 0000000000..d2e52dbe22
--- /dev/null
+++ b/dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json
@@ -0,0 +1 @@
+{"format":"hpo-replay/1","time_zone":"Europe/Berlin","window":{"end":"2026-12-08T00:00:00+01:00","start":"2026-12-05T00:00:00+01:00"},"entry":{"data":{},"options":{"heat_pump_supply_temp_entity":"sensor.heat_pump_supply_temp","dhw_temp_entity":"sensor.dhw_temp","heat_pump_power_entity":"sensor.heat_pump_power","compressor_freq_sensor":"sensor.compressor_freq_sensor"}},"inputs":["sensor.e_7ed5f45e6c","sensor.heat_pump_supply_temp","sensor.dhw_temp","sensor.heat_pump_power","sensor.compressor_freq_sensor"],"states":{"sensor.e_7ed5f45e6c":[["2026-12-05T01:00:56.419644+00:00","no_request",{},null],["2026-12-05T05:47:10.411412+00:00","heating",{},null],["2026-12-05T05:52:10.409785+00:00","hot_water",{},null],["2026-12-05T06:36:19.405347+00:00","no_request",{},null],["2026-12-05T08:44:49.429029+00:00","hot_water",{},null],["2026-12-05T09:13:29.684111+00:00","hot_water",{},null],["2026-12-05T09:19:36.684522+00:00","heating",{},null],["2026-12-05T09:28:40.112114+00:00","heating",{},null],["2026-12-05T09:31:42.391178+00:00","defrost",{},null],["2026-12-05T09:34:42.415771+00:00","no_request",{},null],["2026-12-05T09:39:42.392153+00:00","hot_water",{},null],["2026-12-05T09:41:12.364354+00:00","heating",{},null],["2026-12-05T10:03:44.417240+00:00","heating",{},null],["2026-12-05T11:01:17.359674+00:00","hot_water",{},null],["2026-12-05T11:38:21.360949+00:00","no_request",{},null],["2026-12-06T22:00:07.362748+00:00","heating",{},null],["2026-12-06T22:35:07.376413+00:00","hot_water",{},null],["2026-12-06T23:14:07.368546+00:00","no_request",{},null],["2026-12-07T01:45:37.416785+00:00","no_request",{},null],["2026-12-07T11:42:12.187946+00:00","heating",{},null],["2026-12-07T11:44:45.032964+00:00","defrost",{},null],["2026-12-07T11:50:45.026100+00:00","heating",{},null],["2026-12-07T11:51:45.034049+00:00","hot_water",{},null],["2026-12-07T11:54:45.026689+00:00","no_request",{},null]],"sensor.heat_pump_supply_temp":[["2026-12-05T05:42:10.393415+00:00","26.9",{},null],["2026-12-05T05:43:10.393087+00:00","26.8",{},null],["2026-12-05T05:47:10.399444+00:00","24.7",{},null],["2026-12-05T05:47:40.445644+00:00","25.6",{},null],["2026-12-05T05:48:10.393999+00:00","26.7",{},null],["2026-12-05T05:48:40.428450+00:00","27.8",{},null],["2026-12-05T05:49:10.396226+00:00","30.3",{},null],["2026-12-05T05:49:40.443446+00:00","30.6",{},null],["2026-12-05T05:50:10.396418+00:00","30.4",{},null],["2026-12-05T05:50:40.487585+00:00","30.8",{},null],["2026-12-05T05:51:10.400969+00:00","31.2",{},null],["2026-12-05T05:51:40.445004+00:00","31.3",{},null],["2026-12-05T05:52:10.399711+00:00","31.4",{},null],["2026-12-05T05:52:40.436280+00:00","35.0",{},null],["2026-12-05T05:53:10.395913+00:00","41.2",{},null],["2026-12-05T05:53:40.473168+00:00","42.0",{},null],["2026-12-05T05:54:10.423370+00:00","42.4",{},null],["2026-12-05T05:54:40.435267+00:00","42.0",{},null],["2026-12-05T05:55:10.397479+00:00","41.7",{},null],["2026-12-05T05:55:40.422882+00:00","41.5",{},null],["2026-12-05T05:56:10.405620+00:00","41.4",{},null],["2026-12-05T05:57:40.454026+00:00","41.6",{},null],["2026-12-05T05:58:10.396152+00:00","41.8",{},null],["2026-12-05T05:58:40.431120+00:00","42.1",{},null],["2026-12-05T05:59:10.399084+00:00","42.2",{},null],["2026-12-05T05:59:40.422306+00:00","42.4",{},null],["2026-12-05T06:00:10.394940+00:00","42.8",{},null],["2026-12-05T06:00:40.420776+00:00","43.0",{},null],["2026-12-05T06:01:10.394714+00:00","43.3",{},null],["2026-12-05T06:01:40.443228+00:00","43.5",{},null],["2026-12-05T06:02:10.395144+00:00","43.8",{},null],["2026-12-05T06:02:40.424325+00:00","44.0",{},null],["2026-12-05T06:03:10.396156+00:00","44.2",{},null],["2026-12-05T06:03:40.435933+00:00","44.5",{},null],["2026-12-05T06:04:10.396696+00:00","44.8",{},null],["2026-12-05T06:04:40.426448+00:00","45.0",{},null],["2026-12-05T06:05:10.395744+00:00","45.2",{},null],["2026-12-05T06:05:40.435054+00:00","45.6",{},null],["2026-12-05T06:06:10.396457+00:00","45.8",{},null],["2026-12-05T06:06:40.449939+00:00","46.1",{},null],["2026-12-05T06:07:10.395044+00:00","46.3",{},null],["2026-12-05T06:07:40.433800+00:00","46.7",{},null],["2026-12-05T06:08:10.402978+00:00","46.8",{},null],["2026-12-05T06:08:40.425946+00:00","47.1",{},null],["2026-12-05T06:09:10.398278+00:00","47.3",{},null],["2026-12-05T06:09:40.435955+00:00","47.7",{},null],["2026-12-05T06:10:10.399402+00:00","47.9",{},null],["2026-12-05T06:10:40.424682+00:00","48.1",{},null],["2026-12-05T06:11:10.397352+00:00","48.3",{},null],["2026-12-05T06:11:40.440984+00:00","48.5",{},null],["2026-12-05T06:12:10.401372+00:00","48.8",{},null],["2026-12-05T06:12:40.426547+00:00","49.0",{},null],["2026-12-05T06:13:10.399637+00:00","49.2",{},null],["2026-12-05T06:13:40.435716+00:00","49.4",{},null],["2026-12-05T06:14:10.394879+00:00","49.6",{},null],["2026-12-05T06:14:40.421850+00:00","49.9",{},null],["2026-12-05T06:15:10.396519+00:00","50.0",{},null],["2026-12-05T06:15:40.464042+00:00","50.2",{},null],["2026-12-05T06:16:10.425417+00:00","50.4",{},null],["2026-12-05T06:16:40.472695+00:00","50.7",{},null],["2026-12-05T06:17:10.395222+00:00","50.8",{},null],["2026-12-05T06:17:40.475612+00:00","51.2",{},null],["2026-12-05T06:18:10.398755+00:00","51.4",{},null],["2026-12-05T06:18:40.433359+00:00","51.5",{},null],["2026-12-05T06:19:10.405774+00:00","51.7",{},null],["2026-12-05T06:19:40.455605+00:00","52.0",{},null],["2026-12-05T06:20:10.395020+00:00","52.2",{},null],["2026-12-05T06:21:10.397152+00:00","52.3",{},null],["2026-12-05T06:21:47.255376+00:00","52.5",{},null],["2026-12-05T06:22:19.717224+00:00","52.8",{},null],["2026-12-05T06:22:49.429111+00:00","52.9",{},null],["2026-12-05T06:23:19.397492+00:00","53.0",{},null],["2026-12-05T06:23:49.441609+00:00","53.1",{},null],["2026-12-05T06:24:19.399034+00:00","53.2",{},null],["2026-12-05T06:24:49.418991+00:00","53.7",{},null],["2026-12-05T06:25:49.479778+00:00","53.8",{},null],["2026-12-05T06:26:19.398272+00:00","53.9",{},null],["2026-12-05T06:26:49.438127+00:00","54.0",{},null],["2026-12-05T06:27:19.399630+00:00","54.2",{},null],["2026-12-05T06:27:49.442931+00:00","54.3",{},null],["2026-12-05T06:29:19.396013+00:00","54.8",{},null],["2026-12-05T06:29:49.446706+00:00","54.7",{},null],["2026-12-05T06:30:19.402460+00:00","54.8",{},null],["2026-12-05T06:30:49.427033+00:00","55.0",{},null],["2026-12-05T06:31:19.399471+00:00","55.3",{},null],["2026-12-05T06:32:49.414896+00:00","55.4",{},null],["2026-12-05T06:33:19.399189+00:00","55.6",{},null],["2026-12-05T06:33:49.444473+00:00","56.0",{},null],["2026-12-05T06:35:19.400380+00:00","56.3",{},null],["2026-12-05T06:35:49.432452+00:00","56.6",{},null],["2026-12-05T06:36:49.447956+00:00","56.4",{},null],["2026-12-05T06:37:19.397275+00:00","56.1",{},null],["2026-12-05T06:37:49.497852+00:00","55.9",{},null],["2026-12-05T06:38:19.410752+00:00","55.7",{},null],["2026-12-05T06:38:49.423752+00:00","55.5",{},null],["2026-12-05T06:39:19.402643+00:00","55.3",{},null],["2026-12-05T06:39:49.470137+00:00","54.7",{},null],["2026-12-05T06:40:19.421118+00:00","54.0",{},null],["2026-12-05T06:40:49.438694+00:00","53.4",{},null],["2026-12-05T06:41:19.406259+00:00","52.8",{},null],["2026-12-05T06:41:49.453581+00:00","52.4",{},null],["2026-12-05T06:42:19.402616+00:00","52.0",{},null],["2026-12-05T06:42:49.432553+00:00","51.6",{},null],["2026-12-05T06:43:19.408222+00:00","51.3",{},null],["2026-12-05T06:43:49.450518+00:00","50.9",{},null],["2026-12-05T06:44:19.636007+00:00","50.5",{},null],["2026-12-05T06:44:49.430290+00:00","50.1",{},null],["2026-12-05T06:45:19.396353+00:00","49.8",{},null],["2026-12-05T06:45:49.429801+00:00","49.6",{},null],["2026-12-05T08:33:19.400105+00:00","31.9",{},null],["2026-12-05T08:35:49.437632+00:00","31.8",{},null],["2026-12-05T08:36:49.434464+00:00","27.7",{},null],["2026-12-05T08:37:19.400147+00:00","24.4",{},null],["2026-12-05T08:37:49.440934+00:00","25.5",{},null],["2026-12-05T08:38:19.395768+00:00","25.6",{},null],["2026-12-05T08:38:49.428667+00:00","25.7",{},null],["2026-12-05T08:40:19.397689+00:00","25.8",{},null],["2026-12-05T08:41:49.455772+00:00","25.9",{},null],["2026-12-05T08:45:19.394145+00:00","25.6",{},null],["2026-12-05T08:45:49.471843+00:00","30.2",{},null],["2026-12-05T08:46:19.398511+00:00","34.1",{},null],["2026-12-05T08:46:49.458369+00:00","37.5",{},null],["2026-12-05T08:47:19.408704+00:00","39.6",{},null],["2026-12-05T08:47:49.457566+00:00","38.3",{},null],["2026-12-05T08:48:19.396787+00:00","38.1",{},null],["2026-12-05T08:48:49.466404+00:00","38.0",{},null],["2026-12-05T08:49:49.437936+00:00","38.7",{},null],["2026-12-05T08:50:19.399501+00:00","38.5",{},null],["2026-12-05T08:50:49.436708+00:00","38.4",{},null],["2026-12-05T08:51:49.435180+00:00","38.5",{},null],["2026-12-05T08:52:19.401997+00:00","38.7",{},null],["2026-12-05T08:52:49.432094+00:00","39.0",{},null],["2026-12-05T08:53:19.398709+00:00","38.9",{},null],["2026-12-05T08:53:49.454139+00:00","39.1",{},null],["2026-12-05T08:54:19.399429+00:00","39.4",{},null],["2026-12-05T08:54:49.426534+00:00","39.8",{},null],["2026-12-05T08:55:19.400444+00:00","40.0",{},null],["2026-12-05T08:55:49.447969+00:00","40.1",{},null],["2026-12-05T08:56:19.396784+00:00","40.3",{},null],["2026-12-05T08:56:49.437110+00:00","40.6",{},null],["2026-12-05T08:57:19.395478+00:00","40.8",{},null],["2026-12-05T08:57:49.446826+00:00","41.2",{},null],["2026-12-05T08:58:19.402001+00:00","41.4",{},null],["2026-12-05T08:58:49.433610+00:00","41.6",{},null],["2026-12-05T08:59:19.411743+00:00","41.8",{},null],["2026-12-05T08:59:49.457560+00:00","42.1",{},null],["2026-12-05T09:00:19.403203+00:00","42.5",{},null],["2026-12-05T09:00:49.441131+00:00","42.7",{},null],["2026-12-05T09:01:49.472470+00:00","43.0",{},null],["2026-12-05T09:02:19.405992+00:00","43.3",{},null],["2026-12-05T09:02:49.435887+00:00","43.6",{},null],["2026-12-05T09:03:19.395900+00:00","43.9",{},null],["2026-12-05T09:04:19.400697+00:00","44.1",{},null],["2026-12-05T09:04:49.427077+00:00","44.4",{},null],["2026-12-05T09:05:19.395004+00:00","44.6",{},null],["2026-12-05T09:05:49.455034+00:00","44.9",{},null],["2026-12-05T09:06:19.401942+00:00","45.0",{},null],["2026-12-05T09:06:49.447536+00:00","45.1",{},null],["2026-12-05T09:07:19.410748+00:00","45.3",{},null],["2026-12-05T09:07:49.443312+00:00","45.6",{},null],["2026-12-05T09:08:19.400171+00:00","46.0",{},null],["2026-12-05T09:08:49.430808+00:00","46.2",{},null],["2026-12-05T09:09:49.465360+00:00","46.4",{},null],["2026-12-05T09:10:19.400455+00:00","46.7",{},null],["2026-12-05T09:13:29.661388+00:00","47.5",{},null],["2026-12-05T09:14:00.075562+00:00","48.1",{},null],["2026-12-05T09:14:36.430219+00:00","48.3",{},null],["2026-12-05T09:15:06.615017+00:00","48.5",{},null],["2026-12-05T09:15:36.660464+00:00","48.8",{},null],["2026-12-05T09:16:06.612822+00:00","48.9",{},null],["2026-12-05T09:17:06.610360+00:00","49.1",{},null],["2026-12-05T09:17:36.690155+00:00","49.5",{},null],["2026-12-05T09:18:06.621695+00:00","49.7",{},null],["2026-12-05T09:19:06.614864+00:00","49.8",{},null],["2026-12-05T09:19:36.673936+00:00","50.0",{},null],["2026-12-05T09:20:06.618516+00:00","50.4",{},null],["2026-12-05T09:20:36.654212+00:00","38.4",{},null],["2026-12-05T09:21:06.614317+00:00","31.2",{},null],["2026-12-05T09:21:36.818763+00:00","28.6",{},null],["2026-12-05T09:22:06.613531+00:00","28.2",{},null],["2026-12-05T09:22:36.659230+00:00","28.6",{},null],["2026-12-05T09:23:06.655500+00:00","29.1",{},null],["2026-12-05T09:23:36.840152+00:00","29.5",{},null],["2026-12-05T09:24:06.640993+00:00","29.7",{},null],["2026-12-05T09:24:36.742778+00:00","29.8",{},null],["2026-12-05T09:25:06.608354+00:00","29.6",{},null],["2026-12-05T09:25:36.765003+00:00","29.5",{},null],["2026-12-05T09:28:40.081136+00:00","29.1",{},null],["2026-12-05T09:30:42.398220+00:00","29.3",{},null],["2026-12-05T09:31:12.351980+00:00","29.4",{},null],["2026-12-05T09:31:42.383673+00:00","29.2",{},null],["2026-12-05T09:32:42.389153+00:00","29.6",{},null],["2026-12-05T09:33:12.352510+00:00","23.7",{},null],["2026-12-05T09:33:42.387972+00:00","23.8",{},null],["2026-12-05T09:34:12.355607+00:00","24.7",{},null],["2026-12-05T09:34:42.405919+00:00","24.9",{},null],["2026-12-05T09:35:42.377574+00:00","25.0",{},null],["2026-12-05T09:37:42.378486+00:00","25.1",{},null],["2026-12-05T09:39:12.357467+00:00","25.2",{},null],["2026-12-05T09:40:12.375058+00:00","25.6",{},null],["2026-12-05T09:40:42.431098+00:00","39.1",{},null],["2026-12-05T09:41:12.351483+00:00","43.0",{},null],["2026-12-05T09:41:42.414124+00:00","39.5",{},null],["2026-12-05T09:42:12.359224+00:00","34.2",{},null],["2026-12-05T09:42:42.410990+00:00","31.6",{},null],["2026-12-05T09:43:12.353244+00:00","31.1",{},null],["2026-12-05T09:43:42.409475+00:00","31.4",{},null],["2026-12-05T09:44:12.360472+00:00","31.6",{},null],["2026-12-05T09:44:42.411942+00:00","30.7",{},null],["2026-12-05T09:45:14.291510+00:00","29.7",{},null],["2026-12-05T09:45:44.390861+00:00","29.9",{},null],["2026-12-05T09:46:14.358463+00:00","30.1",{},null],["2026-12-05T09:46:44.385953+00:00","29.9",{},null],["2026-12-05T09:47:14.348695+00:00","29.5",{},null],["2026-12-05T09:47:44.384135+00:00","29.3",{},null],["2026-12-05T09:48:14.353737+00:00","29.1",{},null],["2026-12-05T09:49:14.355658+00:00","29.2",{},null],["2026-12-05T09:50:14.362340+00:00","29.3",{},null],["2026-12-05T10:50:17.358596+00:00","31.3",{},null],["2026-12-05T10:51:47.391470+00:00","31.2",{},null],["2026-12-05T10:52:17.354035+00:00","31.3",{},null],["2026-12-05T10:53:17.357953+00:00","31.2",{},null],["2026-12-05T10:54:17.352115+00:00","31.3",{},null],["2026-12-05T10:54:47.417516+00:00","31.2",{},null],["2026-12-05T10:55:17.363141+00:00","31.3",{},null],["2026-12-05T10:55:47.393747+00:00","31.2",{},null],["2026-12-05T10:57:47.493634+00:00","31.1",{},null],["2026-12-05T10:58:47.539203+00:00","31.0",{},null],["2026-12-05T10:59:17.353485+00:00","31.1",{},null],["2026-12-05T11:01:17.354787+00:00","31.0",{},null],["2026-12-05T11:01:47.388729+00:00","31.6",{},null],["2026-12-05T11:02:17.367064+00:00","41.8",{},null],["2026-12-05T11:02:47.412712+00:00","45.5",{},null],["2026-12-05T11:03:17.359648+00:00","46.6",{},null],["2026-12-05T11:03:47.415965+00:00","47.2",{},null],["2026-12-05T11:04:17.374655+00:00","47.5",{},null],["2026-12-05T11:04:47.405752+00:00","47.6",{},null],["2026-12-05T11:05:17.374429+00:00","47.2",{},null],["2026-12-05T11:05:47.401848+00:00","46.6",{},null],["2026-12-05T11:06:17.352581+00:00","46.3",{},null],["2026-12-05T11:06:47.384125+00:00","46.1",{},null],["2026-12-05T11:07:47.390181+00:00","46.2",{},null],["2026-12-05T11:08:17.375072+00:00","46.3",{},null],["2026-12-05T11:08:47.425217+00:00","46.6",{},null],["2026-12-05T11:09:17.354277+00:00","46.7",{},null],["2026-12-05T11:09:47.384106+00:00","47.0",{},null],["2026-12-05T11:10:17.357802+00:00","47.2",{},null],["2026-12-05T11:10:47.396353+00:00","47.5",{},null],["2026-12-05T11:11:17.366827+00:00","47.7",{},null],["2026-12-05T11:11:47.378392+00:00","47.9",{},null],["2026-12-05T11:12:17.351778+00:00","48.2",{},null],["2026-12-05T11:12:47.410449+00:00","48.4",{},null],["2026-12-05T11:13:17.356762+00:00","48.7",{},null],["2026-12-05T11:13:47.378985+00:00","48.9",{},null],["2026-12-05T11:14:17.358233+00:00","49.1",{},null],["2026-12-05T11:14:47.398164+00:00","49.3",{},null],["2026-12-05T11:15:17.352848+00:00","49.5",{},null],["2026-12-05T11:15:47.386555+00:00","49.7",{},null],["2026-12-05T11:16:17.360568+00:00","49.9",{},null],["2026-12-05T11:16:47.398033+00:00","50.1",{},null],["2026-12-05T11:17:17.353730+00:00","50.4",{},null],["2026-12-05T11:17:47.385350+00:00","50.6",{},null],["2026-12-05T11:18:17.363696+00:00","50.8",{},null],["2026-12-05T11:18:47.418351+00:00","50.9",{},null],["2026-12-05T11:19:17.351744+00:00","51.1",{},null],["2026-12-05T11:19:47.390759+00:00","51.3",{},null],["2026-12-05T11:20:17.367889+00:00","51.5",{},null],["2026-12-05T11:20:47.414920+00:00","51.6",{},null],["2026-12-05T11:21:17.356483+00:00","51.7",{},null],["2026-12-05T11:21:47.381690+00:00","52.0",{},null],["2026-12-05T11:22:17.358330+00:00","52.1",{},null],["2026-12-05T11:22:47.421944+00:00","52.2",{},null],["2026-12-05T11:23:17.351865+00:00","52.4",{},null],["2026-12-05T11:23:47.397119+00:00","52.6",{},null],["2026-12-05T11:24:17.364203+00:00","52.7",{},null],["2026-12-05T11:25:17.354627+00:00","53.0",{},null],["2026-12-05T11:25:47.386348+00:00","53.2",{},null],["2026-12-05T11:26:17.374207+00:00","53.3",{},null],["2026-12-05T11:26:47.390862+00:00","53.5",{},null],["2026-12-05T11:27:17.393123+00:00","53.6",{},null],["2026-12-05T11:27:47.399624+00:00","53.7",{},null],["2026-12-05T11:28:17.355722+00:00","53.9",{},null],["2026-12-05T11:28:47.398627+00:00","54.0",{},null],["2026-12-05T11:29:21.464768+00:00","54.1",{},null],["2026-12-05T11:29:51.391139+00:00","54.3",{},null],["2026-12-05T11:30:21.357270+00:00","54.5",{},null],["2026-12-05T11:30:51.386986+00:00","54.4",{},null],["2026-12-05T11:31:21.356193+00:00","54.6",{},null],["2026-12-05T11:31:51.393288+00:00","54.7",{},null],["2026-12-05T11:32:21.351654+00:00","54.9",{},null],["2026-12-05T11:32:51.407194+00:00","55.2",{},null],["2026-12-05T11:33:21.351059+00:00","55.3",{},null],["2026-12-05T11:33:51.443142+00:00","55.4",{},null],["2026-12-05T11:34:21.353341+00:00","55.5",{},null],["2026-12-05T11:34:51.378800+00:00","55.7",{},null],["2026-12-05T11:35:21.354828+00:00","55.9",{},null],["2026-12-05T11:35:51.385070+00:00","56.0",{},null],["2026-12-05T11:36:21.356880+00:00","56.1",{},null],["2026-12-05T11:36:51.441879+00:00","56.3",{},null],["2026-12-05T11:37:51.377304+00:00","56.6",{},null],["2026-12-05T11:38:51.404083+00:00","56.3",{},null],["2026-12-05T11:39:21.350341+00:00","56.1",{},null],["2026-12-05T11:39:51.407190+00:00","55.9",{},null],["2026-12-05T11:40:21.359977+00:00","55.8",{},null],["2026-12-05T11:40:51.410274+00:00","55.6",{},null],["2026-12-05T11:41:21.367820+00:00","55.3",{},null],["2026-12-05T11:41:51.388531+00:00","54.8",{},null],["2026-12-05T11:42:21.355959+00:00","54.2",{},null],["2026-12-05T11:42:51.392713+00:00","53.6",{},null],["2026-12-05T11:43:21.371197+00:00","53.0",{},null],["2026-12-05T11:43:51.391186+00:00","52.5",{},null],["2026-12-05T11:44:21.358342+00:00","52.0",{},null],["2026-12-05T11:44:51.404742+00:00","51.5",{},null],["2026-12-05T11:45:21.352374+00:00","51.0",{},null],["2026-12-05T11:45:51.373904+00:00","50.6",{},null],["2026-12-05T11:46:21.377159+00:00","50.0",{},null],["2026-12-05T11:46:51.382793+00:00","49.6",{},null],["2026-12-05T11:47:21.431873+00:00","49.2",{},null],["2026-12-05T11:47:51.384850+00:00","48.9",{},null],["2026-12-06T22:24:37.398968+00:00","35.8",{},null],["2026-12-06T22:28:07.353240+00:00","35.9",{},null],["2026-12-06T22:29:07.363834+00:00","36.0",{},null],["2026-12-06T22:29:37.390973+00:00","35.9",{},null],["2026-12-06T22:30:07.403594+00:00","36.0",{},null],["2026-12-06T22:32:07.369970+00:00","36.1",{},null],["2026-12-06T22:34:37.424612+00:00","36.2",{},null],["2026-12-06T22:35:07.362018+00:00","36.3",{},null],["2026-12-06T22:35:37.398074+00:00","39.4",{},null],["2026-12-06T22:36:07.397411+00:00","43.1",{},null],["2026-12-06T22:36:37.416935+00:00","43.4",{},null],["2026-12-06T22:37:07.373850+00:00","43.2",{},null],["2026-12-06T22:37:37.395223+00:00","43.3",{},null],["2026-12-06T22:38:07.371528+00:00","43.4",{},null],["2026-12-06T22:38:37.433206+00:00","43.5",{},null],["2026-12-06T22:39:07.352641+00:00","43.8",{},null],["2026-12-06T22:39:37.392889+00:00","44.0",{},null],["2026-12-06T22:40:07.367943+00:00","44.2",{},null],["2026-12-06T22:40:37.400156+00:00","44.5",{},null],["2026-12-06T22:41:07.357758+00:00","44.7",{},null],["2026-12-06T22:41:37.393048+00:00","45.0",{},null],["2026-12-06T22:42:07.370209+00:00","45.3",{},null],["2026-12-06T22:42:37.384556+00:00","45.6",{},null],["2026-12-06T22:43:07.391250+00:00","45.9",{},null],["2026-12-06T22:43:37.379358+00:00","46.1",{},null],["2026-12-06T22:44:07.373725+00:00","46.3",{},null],["2026-12-06T22:44:37.406418+00:00","46.6",{},null],["2026-12-06T22:45:07.357875+00:00","46.9",{},null],["2026-12-06T22:45:37.402946+00:00","47.1",{},null],["2026-12-06T22:46:07.378685+00:00","47.4",{},null],["2026-12-06T22:46:37.388720+00:00","47.7",{},null],["2026-12-06T22:47:07.375978+00:00","47.9",{},null],["2026-12-06T22:47:37.386417+00:00","48.2",{},null],["2026-12-06T22:48:07.369480+00:00","48.4",{},null],["2026-12-06T22:48:37.399559+00:00","48.6",{},null],["2026-12-06T22:49:07.353073+00:00","48.8",{},null],["2026-12-06T22:49:37.390329+00:00","49.0",{},null],["2026-12-06T22:50:07.360735+00:00","49.2",{},null],["2026-12-06T22:50:37.404653+00:00","49.5",{},null],["2026-12-06T22:51:07.357442+00:00","49.7",{},null],["2026-12-06T22:51:37.395819+00:00","49.8",{},null],["2026-12-06T22:52:07.371737+00:00","50.1",{},null],["2026-12-06T22:52:37.392165+00:00","50.3",{},null],["2026-12-06T22:53:07.376731+00:00","50.4",{},null],["2026-12-06T22:53:37.389190+00:00","50.7",{},null],["2026-12-06T22:54:07.358042+00:00","50.9",{},null],["2026-12-06T22:54:37.399452+00:00","51.1",{},null],["2026-12-06T22:55:07.385841+00:00","51.3",{},null],["2026-12-06T22:55:37.397187+00:00","51.4",{},null],["2026-12-06T22:56:07.383445+00:00","51.6",{},null],["2026-12-06T22:56:37.399945+00:00","51.7",{},null],["2026-12-06T22:57:07.386628+00:00","52.0",{},null],["2026-12-06T22:58:07.386382+00:00","52.2",{},null],["2026-12-06T22:58:37.462510+00:00","52.4",{},null],["2026-12-06T22:59:37.395918+00:00","52.6",{},null],["2026-12-06T23:00:07.466197+00:00","52.9",{},null],["2026-12-06T23:00:37.411795+00:00","53.0",{},null],["2026-12-06T23:01:07.361742+00:00","53.2",{},null],["2026-12-06T23:01:37.392477+00:00","53.3",{},null],["2026-12-06T23:02:07.371101+00:00","53.5",{},null],["2026-12-06T23:02:37.414261+00:00","53.6",{},null],["2026-12-06T23:03:07.359173+00:00","53.7",{},null],["2026-12-06T23:03:37.387959+00:00","53.8",{},null],["2026-12-06T23:04:07.374447+00:00","53.9",{},null],["2026-12-06T23:04:37.395514+00:00","54.1",{},null],["2026-12-06T23:05:07.358001+00:00","54.2",{},null],["2026-12-06T23:05:37.405368+00:00","54.3",{},null],["2026-12-06T23:06:07.367562+00:00","54.5",{},null],["2026-12-06T23:06:37.390423+00:00","54.6",{},null],["2026-12-06T23:07:07.372657+00:00","54.7",{},null],["2026-12-06T23:07:37.374197+00:00","54.8",{},null],["2026-12-06T23:08:37.459573+00:00","55.0",{},null],["2026-12-06T23:09:07.373016+00:00","55.3",{},null],["2026-12-06T23:09:37.386555+00:00","55.6",{},null],["2026-12-06T23:10:37.413648+00:00","55.7",{},null],["2026-12-06T23:11:07.370430+00:00","55.9",{},null],["2026-12-06T23:11:37.395116+00:00","56.0",{},null],["2026-12-06T23:12:37.409403+00:00","56.2",{},null],["2026-12-06T23:13:07.367091+00:00","56.3",{},null],["2026-12-06T23:13:37.381705+00:00","56.6",{},null],["2026-12-06T23:14:07.354563+00:00","56.7",{},null],["2026-12-06T23:14:37.391534+00:00","56.4",{},null],["2026-12-06T23:15:07.383289+00:00","56.2",{},null],["2026-12-06T23:15:37.400336+00:00","56.0",{},null],["2026-12-06T23:16:07.367040+00:00","55.8",{},null],["2026-12-06T23:16:37.398022+00:00","55.6",{},null],["2026-12-06T23:17:07.362439+00:00","55.3",{},null],["2026-12-06T23:17:37.387232+00:00","54.7",{},null],["2026-12-06T23:18:07.364675+00:00","54.1",{},null],["2026-12-06T23:18:37.401796+00:00","53.5",{},null],["2026-12-06T23:19:07.402193+00:00","53.0",{},null],["2026-12-06T23:19:37.394713+00:00","52.5",{},null],["2026-12-06T23:20:07.372092+00:00","52.1",{},null],["2026-12-06T23:20:37.418891+00:00","51.7",{},null],["2026-12-06T23:21:07.354123+00:00","51.2",{},null],["2026-12-06T23:21:37.384147+00:00","50.9",{},null],["2026-12-06T23:22:07.376409+00:00","50.5",{},null],["2026-12-06T23:22:37.412583+00:00","50.1",{},null],["2026-12-06T23:23:07.360991+00:00","49.8",{},null],["2026-12-06T23:23:37.378651+00:00","49.6",{},null],["2026-12-07T10:35:56.389366+00:00","25.8",{},null],["2026-12-07T11:42:12.124349+00:00","31.4",{},null],["2026-12-07T11:42:42.506917+00:00","31.3",{},null],["2026-12-07T11:43:12.038784+00:00","31.2",{},null],["2026-12-07T11:43:45.692159+00:00","31.0",{},null],["2026-12-07T11:44:15.111151+00:00","30.9",{},null],["2026-12-07T11:44:45.025573+00:00","30.8",{},null],["2026-12-07T11:45:15.079118+00:00","30.5",{},null],["2026-12-07T11:45:45.018627+00:00","30.1",{},null],["2026-12-07T11:46:15.075000+00:00","24.5",{},null],["2026-12-07T11:46:45.035637+00:00","23.8",{},null],["2026-12-07T11:47:15.077437+00:00","22.6",{},null],["2026-12-07T11:47:45.025382+00:00","21.7",{},null],["2026-12-07T11:48:15.074232+00:00","21.5",{},null],["2026-12-07T11:48:45.026435+00:00","22.0",{},null],["2026-12-07T11:49:15.054827+00:00","22.3",{},null],["2026-12-07T11:49:45.028175+00:00","23.7",{},null],["2026-12-07T11:50:15.066306+00:00","23.9",{},null],["2026-12-07T11:50:45.016769+00:00","27.8",{},null],["2026-12-07T11:51:15.065222+00:00","30.1",{},null],["2026-12-07T11:51:45.024836+00:00","30.2",{},null],["2026-12-07T11:52:15.079889+00:00","32.0",{},null],["2026-12-07T11:52:45.033305+00:00","43.3",{},null],["2026-12-07T11:53:15.057723+00:00","45.6",{},null],["2026-12-07T11:53:45.031535+00:00","45.7",{},null],["2026-12-07T11:54:15.076338+00:00","45.0",{},null],["2026-12-07T11:54:45.017976+00:00","44.0",{},null],["2026-12-07T11:55:15.057948+00:00","42.7",{},null],["2026-12-07T11:55:45.026650+00:00","42.2",{},null],["2026-12-07T11:56:15.075762+00:00","41.7",{},null],["2026-12-07T11:56:45.044967+00:00","41.2",{},null],["2026-12-07T11:57:15.064554+00:00","40.8",{},null],["2026-12-07T11:57:45.024268+00:00","40.5",{},null],["2026-12-07T11:58:15.070849+00:00","40.1",{},null],["2026-12-07T11:58:45.026687+00:00","39.9",{},null],["2026-12-07T11:59:15.045208+00:00","39.6",{},null],["2026-12-07T11:59:45.024553+00:00","39.4",{},null],["2026-12-07T12:00:15.652930+00:00","39.2",{},null],["2026-12-07T12:00:45.030276+00:00","39.0",{},null],["2026-12-07T12:01:15.069319+00:00","38.8",{},null],["2026-12-07T12:01:45.042521+00:00","38.7",{},null],["2026-12-07T12:02:15.111083+00:00","38.5",{},null],["2026-12-07T12:02:45.027370+00:00","38.4",{},null],["2026-12-07T12:03:15.072935+00:00","38.2",{},null],["2026-12-07T12:03:45.026592+00:00","38.1",{},null],["2026-12-07T12:04:15.064564+00:00","38.0",{},null]],"sensor.dhw_temp":[["2026-12-05T05:26:10.399604+00:00","46.0",{},null],["2026-12-05T05:47:10.406981+00:00","45.9",{},null],["2026-12-05T05:47:40.453304+00:00","46.0",{},null],["2026-12-05T05:49:10.403673+00:00","45.9",{},null],["2026-12-05T05:49:40.451215+00:00","46.0",{},null],["2026-12-05T05:50:10.402530+00:00","45.9",{},null],["2026-12-05T05:50:40.494094+00:00","46.0",{},null],["2026-12-05T05:51:40.457296+00:00","45.9",{},null],["2026-12-05T05:53:10.403616+00:00","46.0",{},null],["2026-12-05T05:53:40.479820+00:00","45.9",{},null],["2026-12-05T05:54:40.441674+00:00","46.0",{},null],["2026-12-05T05:56:10.411008+00:00","45.9",{},null],["2026-12-05T05:57:10.402156+00:00","46.0",{},null],["2026-12-05T05:58:10.403270+00:00","45.9",{},null],["2026-12-05T06:11:10.403898+00:00","45.8",{},null],["2026-12-05T06:11:40.449353+00:00","45.9",{},null],["2026-12-05T06:12:10.409596+00:00","45.8",{},null],["2026-12-05T06:13:10.406537+00:00","45.7",{},null],["2026-12-05T06:14:10.402725+00:00","45.6",{},null],["2026-12-05T06:14:40.428771+00:00","45.5",{},null],["2026-12-05T06:15:10.403861+00:00","45.4",{},null],["2026-12-05T06:15:40.471180+00:00","45.3",{},null],["2026-12-05T06:16:10.432517+00:00","45.2",{},null],["2026-12-05T06:16:40.480084+00:00","45.1",{},null],["2026-12-05T06:17:40.482444+00:00","45.2",{},null],["2026-12-05T06:18:10.406171+00:00","45.3",{},null],["2026-12-05T06:18:40.439874+00:00","45.4",{},null],["2026-12-05T06:19:10.414382+00:00","45.5",{},null],["2026-12-05T06:19:40.465317+00:00","45.6",{},null],["2026-12-05T06:20:10.404748+00:00","45.7",{},null],["2026-12-05T06:20:40.439729+00:00","45.8",{},null],["2026-12-05T06:21:10.404524+00:00","46.0",{},null],["2026-12-05T06:21:47.261304+00:00","46.1",{},null],["2026-12-05T06:22:19.724671+00:00","46.3",{},null],["2026-12-05T06:22:49.435918+00:00","46.4",{},null],["2026-12-05T06:23:49.448087+00:00","46.6",{},null],["2026-12-05T06:24:19.406404+00:00","46.7",{},null],["2026-12-05T06:24:49.429704+00:00","46.9",{},null],["2026-12-05T06:25:19.435464+00:00","47.1",{},null],["2026-12-05T06:25:49.485811+00:00","47.3",{},null],["2026-12-05T06:26:19.404465+00:00","47.5",{},null],["2026-12-05T06:26:49.447321+00:00","47.6",{},null],["2026-12-05T06:27:19.407655+00:00","47.8",{},null],["2026-12-05T06:27:49.449891+00:00","47.9",{},null],["2026-12-05T06:28:19.402959+00:00","48.1",{},null],["2026-12-05T06:29:19.406507+00:00","48.3",{},null],["2026-12-05T06:29:49.453182+00:00","48.4",{},null],["2026-12-05T06:30:19.409228+00:00","48.5",{},null],["2026-12-05T06:30:49.432558+00:00","48.7",{},null],["2026-12-05T06:31:19.407215+00:00","48.8",{},null],["2026-12-05T06:31:49.456394+00:00","48.9",{},null],["2026-12-05T06:32:19.396431+00:00","49.0",{},null],["2026-12-05T06:32:49.422307+00:00","49.1",{},null],["2026-12-05T06:33:19.406101+00:00","49.2",{},null],["2026-12-05T06:33:49.453508+00:00","49.3",{},null],["2026-12-05T06:34:19.400669+00:00","49.5",{},null],["2026-12-05T06:34:49.432984+00:00","49.6",{},null],["2026-12-05T06:35:19.407534+00:00","49.8",{},null],["2026-12-05T06:36:19.400806+00:00","50.0",{},null],["2026-12-05T06:36:49.455039+00:00","50.2",{},null],["2026-12-05T06:37:19.404731+00:00","50.4",{},null],["2026-12-05T06:37:49.505528+00:00","50.5",{},null],["2026-12-05T06:38:19.417275+00:00","50.6",{},null],["2026-12-05T06:41:49.459569+00:00","50.7",{},null],["2026-12-05T06:42:49.439314+00:00","50.6",{},null],["2026-12-05T06:43:49.458191+00:00","50.7",{},null],["2026-12-05T06:44:19.643770+00:00","50.6",{},null],["2026-12-05T06:44:49.437870+00:00","50.7",{},null],["2026-12-05T06:45:19.405109+00:00","50.6",{},null],["2026-12-05T06:45:49.436380+00:00","50.7",{},null],["2026-12-05T08:34:19.404335+00:00","42.7",{},null],["2026-12-05T08:35:19.401262+00:00","42.8",{},null],["2026-12-05T08:36:19.403607+00:00","42.7",{},null],["2026-12-05T08:48:49.472995+00:00","42.6",{},null],["2026-12-05T08:50:19.410793+00:00","42.5",{},null],["2026-12-05T08:50:49.443705+00:00","42.6",{},null],["2026-12-05T08:51:19.399719+00:00","42.5",{},null],["2026-12-05T08:52:49.441046+00:00","42.4",{},null],["2026-12-05T08:58:19.413633+00:00","42.3",{},null],["2026-12-05T09:03:49.449209+00:00","42.2",{},null],["2026-12-05T09:05:19.402476+00:00","42.1",{},null],["2026-12-05T09:05:49.463270+00:00","42.0",{},null],["2026-12-05T09:06:19.408974+00:00","41.9",{},null],["2026-12-05T09:06:49.454928+00:00","41.7",{},null],["2026-12-05T09:07:19.417439+00:00","41.6",{},null],["2026-12-05T09:07:49.452977+00:00","41.5",{},null],["2026-12-05T09:08:19.409367+00:00","41.4",{},null],["2026-12-05T09:09:19.402670+00:00","41.3",{},null],["2026-12-05T09:13:29.666840+00:00","41.7",{},null],["2026-12-05T09:14:00.082171+00:00","42.1",{},null],["2026-12-05T09:14:36.433661+00:00","42.2",{},null],["2026-12-05T09:15:06.616964+00:00","42.4",{},null],["2026-12-05T09:15:36.667676+00:00","42.6",{},null],["2026-12-05T09:16:06.615113+00:00","42.7",{},null],["2026-12-05T09:16:36.653178+00:00","42.8",{},null],["2026-12-05T09:17:06.612780+00:00","43.0",{},null],["2026-12-05T09:17:36.694136+00:00","43.2",{},null],["2026-12-05T09:18:06.623911+00:00","43.3",{},null],["2026-12-05T09:18:36.656780+00:00","43.5",{},null],["2026-12-05T09:19:06.617188+00:00","43.6",{},null],["2026-12-05T09:19:36.677926+00:00","43.8",{},null],["2026-12-05T09:20:06.621001+00:00","44.0",{},null],["2026-12-05T09:20:36.659727+00:00","44.1",{},null],["2026-12-05T09:21:06.619281+00:00","44.2",{},null],["2026-12-05T09:21:36.823835+00:00","44.4",{},null],["2026-12-05T09:22:36.661670+00:00","44.5",{},null],["2026-12-05T09:24:06.645035+00:00","44.6",{},null],["2026-12-05T09:24:36.745814+00:00","44.5",{},null],["2026-12-05T09:25:06.613271+00:00","44.6",{},null],["2026-12-05T09:28:40.085632+00:00","44.6",{},null],["2026-12-05T09:30:12.386513+00:00","44.7",{},null],["2026-12-05T09:32:12.357950+00:00","44.6",{},null],["2026-12-05T09:32:42.392075+00:00","44.7",{},null],["2026-12-05T09:33:12.355700+00:00","44.6",{},null],["2026-12-05T09:34:12.359755+00:00","44.7",{},null],["2026-12-05T09:34:42.408109+00:00","44.6",{},null],["2026-12-05T09:35:12.349940+00:00","44.7",{},null],["2026-12-05T09:37:42.381213+00:00","44.6",{},null],["2026-12-05T09:38:12.351067+00:00","44.7",{},null],["2026-12-05T09:38:42.422204+00:00","44.6",{},null],["2026-12-05T09:40:42.435513+00:00","44.7",{},null],["2026-12-05T09:41:12.355870+00:00","44.6",{},null],["2026-12-05T09:46:14.364945+00:00","44.7",{},null],["2026-12-05T09:46:44.388004+00:00","44.6",{},null],["2026-12-05T09:47:14.351068+00:00","44.7",{},null],["2026-12-05T09:47:44.387080+00:00","44.6",{},null],["2026-12-05T10:46:17.357313+00:00","44.6",{},null],["2026-12-05T10:51:47.394726+00:00","44.5",{},null],["2026-12-05T10:52:17.357004+00:00","44.6",{},null],["2026-12-05T10:54:17.354823+00:00","44.5",{},null],["2026-12-05T10:54:47.420489+00:00","44.6",{},null],["2026-12-05T10:55:17.365468+00:00","44.5",{},null],["2026-12-05T10:55:47.397947+00:00","44.6",{},null],["2026-12-05T10:56:17.357070+00:00","44.5",{},null],["2026-12-05T10:56:47.476614+00:00","44.6",{},null],["2026-12-05T10:57:17.356094+00:00","44.5",{},null],["2026-12-05T10:57:47.497090+00:00","44.6",{},null],["2026-12-05T10:58:47.547012+00:00","44.5",{},null],["2026-12-05T11:00:17.354919+00:00","44.6",{},null],["2026-12-05T11:01:47.392929+00:00","44.5",{},null],["2026-12-05T11:02:17.372152+00:00","44.6",{},null],["2026-12-05T11:02:47.416852+00:00","44.5",{},null],["2026-12-05T11:03:17.363686+00:00","44.6",{},null],["2026-12-05T11:03:47.422147+00:00","44.5",{},null],["2026-12-05T11:04:17.377011+00:00","44.6",{},null],["2026-12-05T11:06:17.354920+00:00","44.5",{},null],["2026-12-05T11:07:17.358700+00:00","44.6",{},null],["2026-12-05T11:08:17.377780+00:00","44.5",{},null],["2026-12-05T11:08:47.429571+00:00","44.6",{},null],["2026-12-05T11:09:47.387130+00:00","44.5",{},null],["2026-12-05T11:10:17.362638+00:00","44.6",{},null],["2026-12-05T11:12:47.414249+00:00","44.5",{},null],["2026-12-05T11:14:17.361262+00:00","44.6",{},null],["2026-12-05T11:14:47.402807+00:00","44.5",{},null],["2026-12-05T11:15:47.389788+00:00","44.6",{},null],["2026-12-05T11:16:17.364619+00:00","44.5",{},null],["2026-12-05T11:17:47.387717+00:00","44.6",{},null],["2026-12-05T11:18:47.423019+00:00","44.7",{},null],["2026-12-05T11:19:17.354898+00:00","44.8",{},null],["2026-12-05T11:20:17.372818+00:00","44.9",{},null],["2026-12-05T11:20:47.417580+00:00","45.0",{},null],["2026-12-05T11:21:17.359097+00:00","45.2",{},null],["2026-12-05T11:21:47.385575+00:00","45.3",{},null],["2026-12-05T11:22:17.362138+00:00","45.4",{},null],["2026-12-05T11:22:47.423856+00:00","45.5",{},null],["2026-12-05T11:23:17.354396+00:00","45.7",{},null],["2026-12-05T11:23:47.402036+00:00","45.8",{},null],["2026-12-05T11:24:17.366389+00:00","45.9",{},null],["2026-12-05T11:24:47.395670+00:00","46.1",{},null],["2026-12-05T11:25:17.357154+00:00","46.2",{},null],["2026-12-05T11:25:47.390824+00:00","46.4",{},null],["2026-12-05T11:26:17.377989+00:00","46.5",{},null],["2026-12-05T11:26:47.393176+00:00","46.7",{},null],["2026-12-05T11:27:17.395655+00:00","46.9",{},null],["2026-12-05T11:27:47.405585+00:00","47.1",{},null],["2026-12-05T11:28:17.358950+00:00","47.3",{},null],["2026-12-05T11:28:47.402134+00:00","47.5",{},null],["2026-12-05T11:29:21.467098+00:00","47.6",{},null],["2026-12-05T11:29:51.397492+00:00","47.7",{},null],["2026-12-05T11:30:21.360975+00:00","47.8",{},null],["2026-12-05T11:30:51.389317+00:00","47.9",{},null],["2026-12-05T11:31:21.358978+00:00","48.1",{},null],["2026-12-05T11:32:21.357087+00:00","48.2",{},null],["2026-12-05T11:32:51.409874+00:00","48.4",{},null],["2026-12-05T11:33:21.353378+00:00","48.5",{},null],["2026-12-05T11:33:51.469623+00:00","48.7",{},null],["2026-12-05T11:34:21.356182+00:00","48.8",{},null],["2026-12-05T11:34:51.380854+00:00","49.1",{},null],["2026-12-05T11:35:21.359684+00:00","49.2",{},null],["2026-12-05T11:35:51.387898+00:00","49.3",{},null],["2026-12-05T11:36:21.359374+00:00","49.5",{},null],["2026-12-05T11:36:51.444587+00:00","49.6",{},null],["2026-12-05T11:37:21.363495+00:00","49.8",{},null],["2026-12-05T11:37:51.382608+00:00","49.9",{},null],["2026-12-05T11:38:21.353804+00:00","50.1",{},null],["2026-12-05T11:38:51.406967+00:00","50.2",{},null],["2026-12-05T11:39:21.355811+00:00","50.3",{},null],["2026-12-05T11:39:51.410272+00:00","50.4",{},null],["2026-12-05T11:40:21.362733+00:00","50.5",{},null],["2026-12-05T11:41:51.393972+00:00","50.4",{},null],["2026-12-05T11:42:21.360333+00:00","50.5",{},null],["2026-12-05T11:44:51.408736+00:00","50.6",{},null],["2026-12-05T11:45:51.377351+00:00","50.5",{},null],["2026-12-06T22:22:07.378541+00:00","45.2",{},null],["2026-12-06T22:37:37.403929+00:00","45.1",{},null],["2026-12-06T22:38:37.441234+00:00","45.2",{},null],["2026-12-06T22:39:07.363471+00:00","45.1",{},null],["2026-12-06T22:39:37.401511+00:00","45.2",{},null],["2026-12-06T22:40:07.374580+00:00","45.1",{},null],["2026-12-06T22:40:37.409416+00:00","45.2",{},null],["2026-12-06T22:41:07.366214+00:00","45.1",{},null],["2026-12-06T22:43:07.397974+00:00","45.2",{},null],["2026-12-06T22:43:37.389318+00:00","45.1",{},null],["2026-12-06T22:49:07.369041+00:00","45.0",{},null],["2026-12-06T22:50:07.369156+00:00","44.9",{},null],["2026-12-06T22:50:37.413888+00:00","44.8",{},null],["2026-12-06T22:51:07.365292+00:00","44.7",{},null],["2026-12-06T22:51:37.404090+00:00","44.6",{},null],["2026-12-06T22:53:37.399050+00:00","44.7",{},null],["2026-12-06T22:54:37.407695+00:00","44.8",{},null],["2026-12-06T22:55:07.396644+00:00","44.9",{},null],["2026-12-06T22:55:37.405754+00:00","45.0",{},null],["2026-12-06T22:56:07.391581+00:00","45.1",{},null],["2026-12-06T22:56:37.409071+00:00","45.3",{},null],["2026-12-06T22:57:37.400821+00:00","45.5",{},null],["2026-12-06T22:58:07.394003+00:00","45.6",{},null],["2026-12-06T22:58:37.468968+00:00","45.7",{},null],["2026-12-06T22:59:07.365331+00:00","45.8",{},null],["2026-12-06T22:59:37.406667+00:00","45.9",{},null],["2026-12-06T23:00:07.476487+00:00","46.1",{},null],["2026-12-06T23:00:37.420815+00:00","46.3",{},null],["2026-12-06T23:01:07.372933+00:00","46.4",{},null],["2026-12-06T23:01:37.401379+00:00","46.6",{},null],["2026-12-06T23:02:07.377825+00:00","46.8",{},null],["2026-12-06T23:02:37.423059+00:00","47.0",{},null],["2026-12-06T23:03:07.369819+00:00","47.1",{},null],["2026-12-06T23:03:37.394751+00:00","47.2",{},null],["2026-12-06T23:04:07.384969+00:00","47.4",{},null],["2026-12-06T23:04:37.404476+00:00","47.5",{},null],["2026-12-06T23:05:07.366749+00:00","47.7",{},null],["2026-12-06T23:05:37.413727+00:00","47.8",{},null],["2026-12-06T23:06:07.375984+00:00","48.0",{},null],["2026-12-06T23:06:37.399616+00:00","48.1",{},null],["2026-12-06T23:07:07.380950+00:00","48.2",{},null],["2026-12-06T23:08:07.416586+00:00","48.4",{},null],["2026-12-06T23:08:37.466829+00:00","48.6",{},null],["2026-12-06T23:09:07.383530+00:00","48.8",{},null],["2026-12-06T23:09:37.394756+00:00","48.9",{},null],["2026-12-06T23:10:07.389158+00:00","49.1",{},null],["2026-12-06T23:10:37.422901+00:00","49.2",{},null],["2026-12-06T23:11:07.380122+00:00","49.3",{},null],["2026-12-06T23:11:37.402023+00:00","49.4",{},null],["2026-12-06T23:12:07.383711+00:00","49.5",{},null],["2026-12-06T23:12:37.417423+00:00","49.6",{},null],["2026-12-06T23:13:07.376293+00:00","49.8",{},null],["2026-12-06T23:13:37.391471+00:00","49.9",{},null],["2026-12-06T23:14:07.362157+00:00","50.1",{},null],["2026-12-06T23:14:37.400865+00:00","50.2",{},null],["2026-12-06T23:15:07.389858+00:00","50.3",{},null],["2026-12-06T23:15:37.409863+00:00","50.4",{},null],["2026-12-06T23:16:07.375256+00:00","50.5",{},null],["2026-12-06T23:17:37.396487+00:00","50.6",{},null],["2026-12-07T11:18:56.416120+00:00","49.0",{},null],["2026-12-07T11:42:12.145844+00:00","49.0",{},null],["2026-12-07T11:44:15.113313+00:00","48.9",{},null],["2026-12-07T11:44:45.027144+00:00","49.0",{},null],["2026-12-07T11:45:15.083336+00:00","48.9",{},null],["2026-12-07T11:45:45.021047+00:00","49.0",{},null],["2026-12-07T11:47:15.084249+00:00","48.9",{},null],["2026-12-07T11:48:45.029070+00:00","49.0",{},null],["2026-12-07T11:50:15.068624+00:00","48.9",{},null],["2026-12-07T11:51:15.070619+00:00","49.0",{},null],["2026-12-07T11:51:45.027007+00:00","48.9",{},null],["2026-12-07T11:55:15.062509+00:00","49.0",{},null],["2026-12-07T11:55:45.030509+00:00","48.9",{},null]],"sensor.heat_pump_power":[["2026-12-05T05:42:01.860220+00:00","45.85",{},null],["2026-12-05T05:42:16.853210+00:00","45.6",{},null],["2026-12-05T05:42:31.854974+00:00","46.05",{},null],["2026-12-05T05:42:46.868209+00:00","45.83",{},null],["2026-12-05T05:43:01.890087+00:00","45.51",{},null],["2026-12-05T05:43:11.841650+00:00","43.11",{},null],["2026-12-05T05:43:26.847497+00:00","43.73",{},null],["2026-12-05T05:43:41.863336+00:00","43.26",{},null],["2026-12-05T05:44:01.526443+00:00","43.82",{},null],["2026-12-05T05:44:15.797676+00:00","44.29",{},null],["2026-12-05T05:44:30.813461+00:00","43.76",{},null],["2026-12-05T05:44:45.827190+00:00","43.43",{},null],["2026-12-05T05:45:02.814932+00:00","43.28",{},null],["2026-12-05T05:45:15.841582+00:00","42.82",{},null],["2026-12-05T05:45:30.856148+00:00","43.68",{},null],["2026-12-05T05:45:45.870884+00:00","43.74",{},null],["2026-12-05T05:46:01.552535+00:00","44.24",{},null],["2026-12-05T05:46:15.902402+00:00","43.36",{},null],["2026-12-05T05:46:30.914185+00:00","43.93",{},null],["2026-12-05T05:46:50.766862+00:00","46.73",{},null],["2026-12-05T05:47:02.771987+00:00","52.19",{},null],["2026-12-05T05:47:10.759052+00:00","54.41",{},null],["2026-12-05T05:47:28.747959+00:00","57.45",{},null],["2026-12-05T05:47:54.739638+00:00","159.17",{},null],["2026-12-05T05:48:09.741549+00:00","653.25",{},null],["2026-12-05T05:48:24.725879+00:00","1022.92",{},null],["2026-12-05T05:48:31.726406+00:00","1272.68",{},null],["2026-12-05T05:48:46.742002+00:00","1272.05",{},null],["2026-12-05T05:49:04.720103+00:00","1206.72",{},null],["2026-12-05T05:49:19.734862+00:00","1204.05",{},null],["2026-12-05T05:49:34.747538+00:00","1195.44",{},null],["2026-12-05T05:49:49.761241+00:00","1197.52",{},null],["2026-12-05T05:50:04.784757+00:00","1198.11",{},null],["2026-12-05T05:50:19.791817+00:00","1196.31",{},null],["2026-12-05T05:50:34.811607+00:00","1199.23",{},null],["2026-12-05T05:50:49.828065+00:00","1194.84",{},null],["2026-12-05T05:50:58.698174+00:00","1265.75",{},null],["2026-12-05T05:51:13.715081+00:00","1267.32",{},null],["2026-12-05T05:51:28.715321+00:00","1268.83",{},null],["2026-12-05T05:51:52.693553+00:00","1457.54",{},null],["2026-12-05T05:52:08.711053+00:00","1842.18",{},null],["2026-12-05T05:52:21.693912+00:00","2096.94",{},null],["2026-12-05T05:52:31.693121+00:00","2538.29",{},null],["2026-12-05T05:52:46.708818+00:00","2438.36",{},null],["2026-12-05T05:53:01.715158+00:00","2545.14",{},null],["2026-12-05T05:53:17.686057+00:00","2644.63",{},null],["2026-12-05T05:53:39.682302+00:00","3004.24",{},null],["2026-12-05T05:53:51.684213+00:00","2921.76",{},null],["2026-12-05T05:54:09.677112+00:00","2710.41",{},null],["2026-12-05T05:54:20.683893+00:00","2630.48",{},null],["2026-12-05T05:54:27.680601+00:00","2555.82",{},null],["2026-12-05T05:54:48.688184+00:00","2496.19",{},null],["2026-12-05T05:55:03.700046+00:00","2444.01",{},null],["2026-12-05T05:55:18.691937+00:00","2456.83",{},null],["2026-12-05T05:55:33.697464+00:00","2472.88",{},null],["2026-12-05T05:55:48.699153+00:00","2492.57",{},null],["2026-12-05T05:56:03.711333+00:00","2497.14",{},null],["2026-12-05T05:56:18.702698+00:00","2499.14",{},null],["2026-12-05T05:56:33.704850+00:00","2507.12",{},null],["2026-12-05T05:56:48.706605+00:00","2505.19",{},null],["2026-12-05T05:57:03.717056+00:00","2506.2",{},null],["2026-12-05T05:57:18.712724+00:00","2524.15",{},null],["2026-12-05T05:57:33.716387+00:00","2558.71",{},null],["2026-12-05T05:57:48.719813+00:00","2521.17",{},null],["2026-12-05T05:58:03.731375+00:00","2500.18",{},null],["2026-12-05T05:58:18.725921+00:00","2499.6",{},null],["2026-12-05T05:58:33.720829+00:00","2512.99",{},null],["2026-12-05T05:58:48.732115+00:00","2552.57",{},null],["2026-12-05T05:59:03.753511+00:00","2564.02",{},null],["2026-12-05T05:59:18.760083+00:00","2564.45",{},null],["2026-12-05T05:59:33.781250+00:00","2561.05",{},null],["2026-12-05T05:59:48.783645+00:00","2584.14",{},null],["2026-12-05T06:00:03.809164+00:00","2558.94",{},null],["2026-12-05T06:00:18.819891+00:00","2574.41",{},null],["2026-12-05T06:00:33.840681+00:00","2605.79",{},null],["2026-12-05T06:00:48.853744+00:00","2600.25",{},null],["2026-12-05T06:01:03.881822+00:00","2583.85",{},null],["2026-12-05T06:01:18.899342+00:00","2585.78",{},null],["2026-12-05T06:01:33.908962+00:00","2624.16",{},null],["2026-12-05T06:01:46.717345+00:00","2694.26",{},null],["2026-12-05T06:02:01.724610+00:00","2691.6",{},null],["2026-12-05T06:02:16.735500+00:00","2698.3",{},null],["2026-12-05T06:02:31.747497+00:00","2718.64",{},null],["2026-12-05T06:02:46.763415+00:00","2711.52",{},null],["2026-12-05T06:03:01.783602+00:00","2720.37",{},null],["2026-12-05T06:03:16.791480+00:00","2692.81",{},null],["2026-12-05T06:03:31.790565+00:00","2707.19",{},null],["2026-12-05T06:03:46.795978+00:00","2713.94",{},null],["2026-12-05T06:04:01.808348+00:00","2717.65",{},null],["2026-12-05T06:04:16.808543+00:00","2704.11",{},null],["2026-12-05T06:04:31.826098+00:00","2733.12",{},null],["2026-12-05T06:04:46.836960+00:00","2788.98",{},null],["2026-12-05T06:05:06.716939+00:00","2831.55",{},null],["2026-12-05T06:05:16.717191+00:00","2844.88",{},null],["2026-12-05T06:05:31.711610+00:00","2853.78",{},null],["2026-12-05T06:05:44.724044+00:00","2851.05",{},null],["2026-12-05T06:06:02.726470+00:00","2824.33",{},null],["2026-12-05T06:06:17.747344+00:00","2819.62",{},null],["2026-12-05T06:06:35.747738+00:00","2852.23",{},null],["2026-12-05T06:06:54.752709+00:00","2845.68",{},null],["2026-12-05T06:06:59.755556+00:00","2798.98",{},null],["2026-12-05T06:07:14.770198+00:00","2853.58",{},null],["2026-12-05T06:07:29.770015+00:00","2865.39",{},null],["2026-12-05T06:07:54.755892+00:00","2910.4",{},null],["2026-12-05T06:07:59.754341+00:00","2918.48",{},null],["2026-12-05T06:08:22.753660+00:00","2946.57",{},null],["2026-12-05T06:08:37.755804+00:00","2926.86",{},null],["2026-12-05T06:08:45.766192+00:00","2931.07",{},null],["2026-12-05T06:09:01.524497+00:00","2936.87",{},null],["2026-12-05T06:09:22.753439+00:00","2923.22",{},null],["2026-12-05T06:09:37.759570+00:00","2902.39",{},null],["2026-12-05T06:09:54.755077+00:00","2935.79",{},null],["2026-12-05T06:10:06.759509+00:00","2956.04",{},null],["2026-12-05T06:10:24.751981+00:00","2971.81",{},null],["2026-12-05T06:10:26.755173+00:00","2993.88",{},null],["2026-12-05T06:10:41.766012+00:00","3005.19",{},null],["2026-12-05T06:11:04.754857+00:00","2984.75",{},null],["2026-12-05T06:11:16.747063+00:00","2990.76",{},null],["2026-12-05T06:11:27.739504+00:00","3035.13",{},null],["2026-12-05T06:11:42.761381+00:00","3040.59",{},null],["2026-12-05T06:12:09.731563+00:00","3031.15",{},null],["2026-12-05T06:12:18.735674+00:00","3031.7",{},null],["2026-12-05T06:12:37.738511+00:00","3097.58",{},null],["2026-12-05T06:12:47.739997+00:00","3105.75",{},null],["2026-12-05T06:13:04.737586+00:00","3130.43",{},null],["2026-12-05T06:13:19.761785+00:00","3093.75",{},null],["2026-12-05T06:13:34.756166+00:00","3101.09",{},null],["2026-12-05T06:13:42.741347+00:00","3098.01",{},null],["2026-12-05T06:13:57.758344+00:00","3141.75",{},null],["2026-12-05T06:14:12.780611+00:00","3125.75",{},null],["2026-12-05T06:14:27.776415+00:00","3105.66",{},null],["2026-12-05T06:14:42.792452+00:00","3107.47",{},null],["2026-12-05T06:15:02.726924+00:00","3173.34",{},null],["2026-12-05T06:15:15.960025+00:00","3197.08",{},null],["2026-12-05T06:15:30.964133+00:00","3238.86",{},null],["2026-12-05T06:15:45.968586+00:00","3255.89",{},null],["2026-12-05T06:16:01.516468+00:00","3231.79",{},null],["2026-12-05T06:16:15.967349+00:00","3232.17",{},null],["2026-12-05T06:16:30.965590+00:00","3174.7",{},null],["2026-12-05T06:16:45.972641+00:00","3229.4",{},null],["2026-12-05T06:17:01.465563+00:00","3171.65",{},null],["2026-12-05T06:17:16.006662+00:00","3170.15",{},null],["2026-12-05T06:17:31.013387+00:00","3177.03",{},null],["2026-12-05T06:17:46.016014+00:00","3223.49",{},null],["2026-12-05T06:18:01.468481+00:00","3241.33",{},null],["2026-12-05T06:18:16.638502+00:00","3308.67",{},null],["2026-12-05T06:18:31.648946+00:00","3328.36",{},null],["2026-12-05T06:18:46.665627+00:00","3309.35",{},null],["2026-12-05T06:19:01.678136+00:00","3255.58",{},null],["2026-12-05T06:19:16.672061+00:00","3320.28",{},null],["2026-12-05T06:19:31.673973+00:00","3302.75",{},null],["2026-12-05T06:19:46.680521+00:00","3269.62",{},null],["2026-12-05T06:20:01.679165+00:00","3291.45",{},null],["2026-12-05T06:20:16.681896+00:00","3336.38",{},null],["2026-12-05T06:20:31.679758+00:00","3378.45",{},null],["2026-12-05T06:20:46.687968+00:00","3391.68",{},null],["2026-12-05T06:21:01.708396+00:00","3384.91",{},null],["2026-12-05T06:21:16.716533+00:00","3362.69",{},null],["2026-12-05T06:21:32.340556+00:00","3418.23",{},null],["2026-12-05T06:21:46.788356+00:00","3366.44",{},null],["2026-12-05T06:22:01.741307+00:00","3371.35",{},null],["2026-12-05T06:22:19.460059+00:00","3343.74",{},null],["2026-12-05T06:22:31.751209+00:00","3383.57",{},null],["2026-12-05T06:22:46.759844+00:00","3441.57",{},null],["2026-12-05T06:22:57.648832+00:00","3474.95",{},null],["2026-12-05T06:23:12.727333+00:00","3478.75",{},null],["2026-12-05T06:23:27.649932+00:00","3489.27",{},null],["2026-12-05T06:23:49.659940+00:00","3509.03",{},null],["2026-12-05T06:24:04.680107+00:00","3500.25",{},null],["2026-12-05T06:24:19.670798+00:00","3491.91",{},null],["2026-12-05T06:24:34.674212+00:00","3536.89",{},null],["2026-12-05T06:24:49.679053+00:00","3556.48",{},null],["2026-12-05T06:25:00.281927+00:00","3544.22",{},null],["2026-12-05T06:25:15.220704+00:00","3605.66",{},null],["2026-12-05T06:25:30.205040+00:00","3611.75",{},null],["2026-12-05T06:25:45.212380+00:00","3599.64",{},null],["2026-12-05T06:26:00.275383+00:00","3576.74",{},null],["2026-12-05T06:26:15.239146+00:00","3563.26",{},null],["2026-12-05T06:26:30.232685+00:00","3564.84",{},null],["2026-12-05T06:26:45.238304+00:00","3532.22",{},null],["2026-12-05T06:27:00.260527+00:00","3527.11",{},null],["2026-12-05T06:27:15.260580+00:00","3554.15",{},null],["2026-12-05T06:27:37.692065+00:00","3654.18",{},null],["2026-12-05T06:27:52.707824+00:00","3665.43",{},null],["2026-12-05T06:28:07.715905+00:00","3650.93",{},null],["2026-12-05T06:28:22.708453+00:00","3644.74",{},null],["2026-12-05T06:28:37.714451+00:00","3659.13",{},null],["2026-12-05T06:28:49.699507+00:00","3623.65",{},null],["2026-12-05T06:29:04.713306+00:00","3590.67",{},null],["2026-12-05T06:29:10.689799+00:00","3601.22",{},null],["2026-12-05T06:29:25.706115+00:00","3624.94",{},null],["2026-12-05T06:29:40.709184+00:00","3695.05",{},null],["2026-12-05T06:30:02.758672+00:00","3719.34",{},null],["2026-12-05T06:30:17.710966+00:00","3750.01",{},null],["2026-12-05T06:30:32.726388+00:00","3735.1",{},null],["2026-12-05T06:30:47.744173+00:00","3760.9",{},null],["2026-12-05T06:31:02.768220+00:00","3647.98",{},null],["2026-12-05T06:31:17.761904+00:00","3702.68",{},null],["2026-12-05T06:31:32.784348+00:00","3696.85",{},null],["2026-12-05T06:31:47.815544+00:00","3757.36",{},null],["2026-12-05T06:32:02.817901+00:00","3790.67",{},null],["2026-12-05T06:32:17.821332+00:00","3807.78",{},null],["2026-12-05T06:32:32.830334+00:00","3806.72",{},null],["2026-12-05T06:32:47.843787+00:00","3778.29",{},null],["2026-12-05T06:33:02.854220+00:00","3811.45",{},null],["2026-12-05T06:33:17.848561+00:00","3753.3",{},null],["2026-12-05T06:33:32.848533+00:00","3756.92",{},null],["2026-12-05T06:33:47.862966+00:00","3772.13",{},null],["2026-12-05T06:34:02.874979+00:00","3817.85",{},null],["2026-12-05T06:34:17.874743+00:00","3817.27",{},null],["2026-12-05T06:34:32.886663+00:00","3808.83",{},null],["2026-12-05T06:34:47.903506+00:00","3806.69",{},null],["2026-12-05T06:35:04.608646+00:00","3852.46",{},null],["2026-12-05T06:35:19.604091+00:00","3789.13",{},null],["2026-12-05T06:35:34.607217+00:00","3761.35",{},null],["2026-12-05T06:35:49.606025+00:00","3778.07",{},null],["2026-12-05T06:36:04.621791+00:00","3785.0",{},null],["2026-12-05T06:36:24.946095+00:00","79.74",{},null],["2026-12-05T06:36:35.622418+00:00","48.68",{},null],["2026-12-05T06:36:53.628954+00:00","46.29",{},null],["2026-12-05T06:37:08.656774+00:00","46.51",{},null],["2026-12-05T06:37:14.629632+00:00","45.4",{},null],["2026-12-05T06:37:29.638155+00:00","45.09",{},null],["2026-12-05T06:37:47.648228+00:00","42.19",{},null],["2026-12-05T06:38:02.662774+00:00","42.84",{},null],["2026-12-05T06:38:13.647970+00:00","45.43",{},null],["2026-12-05T06:38:39.642034+00:00","43.09",{},null],["2026-12-05T06:38:54.658883+00:00","43.0",{},null],["2026-12-05T06:39:09.674662+00:00","43.34",{},null],["2026-12-05T06:39:13.650007+00:00","45.57",{},null],["2026-12-05T06:39:35.656639+00:00","42.7",{},null],["2026-12-05T06:39:47.661289+00:00","42.86",{},null],["2026-12-05T06:40:02.661589+00:00","42.69",{},null],["2026-12-05T06:40:13.647523+00:00","45.15",{},null],["2026-12-05T06:40:38.650824+00:00","43.35",{},null],["2026-12-05T06:40:53.656367+00:00","43.26",{},null],["2026-12-05T06:41:08.670370+00:00","42.37",{},null],["2026-12-05T06:41:22.658650+00:00","43.34",{},null],["2026-12-05T06:41:37.658537+00:00","43.53",{},null],["2026-12-05T06:41:51.674689+00:00","43.85",{},null],["2026-12-05T06:42:06.671335+00:00","44.31",{},null],["2026-12-05T06:42:12.681672+00:00","46.05",{},null],["2026-12-05T06:42:25.694589+00:00","43.7",{},null],["2026-12-05T06:42:44.682108+00:00","45.45",{},null],["2026-12-05T06:42:55.692822+00:00","43.08",{},null],["2026-12-05T06:43:13.686424+00:00","45.57",{},null],["2026-12-05T06:43:26.690458+00:00","43.59",{},null],["2026-12-05T06:43:42.695791+00:00","45.43",{},null],["2026-12-05T06:43:58.696028+00:00","43.8",{},null],["2026-12-05T06:44:13.713919+00:00","44.09",{},null],["2026-12-05T06:44:28.723974+00:00","44.05",{},null],["2026-12-05T06:44:43.723697+00:00","43.62",{},null],["2026-12-05T06:45:02.679072+00:00","44.09",{},null],["2026-12-05T06:45:15.900599+00:00","44.79",{},null],["2026-12-05T06:45:30.905036+00:00","45.2",{},null],["2026-12-05T06:45:45.906202+00:00","43.85",{},null],["2026-12-05T06:46:01.493426+00:00","43.94",{},null],["2026-12-05T08:34:46.127528+00:00","44.08",{},null],["2026-12-05T08:35:01.453228+00:00","44.52",{},null],["2026-12-05T08:35:15.690188+00:00","44.36",{},null],["2026-12-05T08:35:30.620754+00:00","44.41",{},null],["2026-12-05T08:35:45.610852+00:00","44.76",{},null],["2026-12-05T08:36:01.404823+00:00","45.21",{},null],["2026-12-05T08:36:16.040507+00:00","44.22",{},null],["2026-12-05T08:36:25.963086+00:00","46.06",{},null],["2026-12-05T08:36:38.959306+00:00","51.37",{},null],["2026-12-05T08:36:53.976767+00:00","52.36",{},null],["2026-12-05T08:37:08.995823+00:00","52.58",{},null],["2026-12-05T08:37:24.006566+00:00","52.33",{},null],["2026-12-05T08:37:39.023141+00:00","53.09",{},null],["2026-12-05T08:37:54.040900+00:00","52.45",{},null],["2026-12-05T08:38:09.063759+00:00","52.87",{},null],["2026-12-05T08:38:24.077721+00:00","52.6",{},null],["2026-12-05T08:38:39.087655+00:00","52.83",{},null],["2026-12-05T08:38:54.098789+00:00","52.04",{},null],["2026-12-05T08:39:09.105328+00:00","53.03",{},null],["2026-12-05T08:39:24.119762+00:00","52.4",{},null],["2026-12-05T08:39:39.140847+00:00","52.77",{},null],["2026-12-05T08:39:54.146533+00:00","52.45",{},null],["2026-12-05T08:40:09.165227+00:00","52.38",{},null],["2026-12-05T08:40:26.904956+00:00","45.15",{},null],["2026-12-05T08:40:41.915763+00:00","43.56",{},null],["2026-12-05T08:40:56.912639+00:00","45.13",{},null],["2026-12-05T08:41:11.923540+00:00","44.41",{},null],["2026-12-05T08:41:26.927573+00:00","43.76",{},null],["2026-12-05T08:41:41.940566+00:00","43.6",{},null],["2026-12-05T08:41:56.953670+00:00","44.49",{},null],["2026-12-05T08:42:11.970132+00:00","43.69",{},null],["2026-12-05T08:42:26.987166+00:00","44.91",{},null],["2026-12-05T08:42:41.993534+00:00","44.39",{},null],["2026-12-05T08:42:57.002431+00:00","44.79",{},null],["2026-12-05T08:43:12.027186+00:00","44.33",{},null],["2026-12-05T08:43:27.031965+00:00","44.46",{},null],["2026-12-05T08:43:42.053248+00:00","44.51",{},null],["2026-12-05T08:43:57.064627+00:00","44.35",{},null],["2026-12-05T08:44:12.074879+00:00","44.95",{},null],["2026-12-05T08:44:27.078863+00:00","44.39",{},null],["2026-12-05T08:44:48.785807+00:00","57.98",{},null],["2026-12-05T08:45:01.178000+00:00","32.22",{},null],["2026-12-05T08:45:13.926320+00:00","36.89",{},null],["2026-12-05T08:45:22.804148+00:00","38.43",{},null],["2026-12-05T08:45:48.791706+00:00","49.83",{},null],["2026-12-05T08:46:02.797610+00:00","286.26",{},null],["2026-12-05T08:46:13.802532+00:00","984.95",{},null],["2026-12-05T08:46:33.806978+00:00","1478.58",{},null],["2026-12-05T08:46:48.809508+00:00","1494.92",{},null],["2026-12-05T08:47:03.821116+00:00","1475.15",{},null],["2026-12-05T08:47:18.830080+00:00","1444.16",{},null],["2026-12-05T08:47:33.821716+00:00","1432.84",{},null],["2026-12-05T08:47:42.832578+00:00","1424.9",{},null],["2026-12-05T08:47:57.847804+00:00","1409.21",{},null],["2026-12-05T08:48:05.843512+00:00","1400.85",{},null],["2026-12-05T08:48:20.849341+00:00","1394.83",{},null],["2026-12-05T08:48:35.851841+00:00","1392.89",{},null],["2026-12-05T08:49:01.343748+00:00","1718.78",{},null],["2026-12-05T08:49:18.840179+00:00","2031.19",{},null],["2026-12-05T08:49:25.843983+00:00","2142.81",{},null],["2026-12-05T08:49:47.838856+00:00","2294.12",{},null],["2026-12-05T08:49:54.835979+00:00","2366.11",{},null],["2026-12-05T08:50:18.839874+00:00","2594.67",{},null],["2026-12-05T08:50:30.854129+00:00","2679.39",{},null],["2026-12-05T08:50:47.845589+00:00","2673.08",{},null],["2026-12-05T08:51:03.851959+00:00","2625.18",{},null],["2026-12-05T08:51:07.852148+00:00","2620.37",{},null],["2026-12-05T08:51:22.912457+00:00","2552.63",{},null],["2026-12-05T08:51:44.856435+00:00","2642.2",{},null],["2026-12-05T08:51:56.859888+00:00","2583.83",{},null],["2026-12-05T08:52:11.869389+00:00","2510.79",{},null],["2026-12-05T08:52:26.877508+00:00","2543.48",{},null],["2026-12-05T08:52:47.862463+00:00","2633.03",{},null],["2026-12-05T08:53:01.406183+00:00","2678.74",{},null],["2026-12-05T08:53:16.112388+00:00","2725.97",{},null],["2026-12-05T08:53:31.123257+00:00","2723.36",{},null],["2026-12-05T08:53:45.859541+00:00","2671.98",{},null],["2026-12-05T08:54:02.872116+00:00","2752.85",{},null],["2026-12-05T08:54:18.854371+00:00","2656.66",{},null],["2026-12-05T08:54:27.851941+00:00","2647.75",{},null],["2026-12-05T08:54:42.867891+00:00","2581.58",{},null],["2026-12-05T08:55:01.490835+00:00","2611.54",{},null],["2026-12-05T08:55:16.215020+00:00","2623.68",{},null],["2026-12-05T08:55:32.831144+00:00","2660.29",{},null],["2026-12-05T08:55:46.824985+00:00","2710.0",{},null],["2026-12-05T08:56:02.852190+00:00","2715.47",{},null],["2026-12-05T08:56:17.823773+00:00","2724.39",{},null],["2026-12-05T08:56:32.833156+00:00","2721.99",{},null],["2026-12-05T08:56:47.833422+00:00","2735.54",{},null],["2026-12-05T08:56:56.844810+00:00","2761.75",{},null],["2026-12-05T08:57:17.836693+00:00","2727.06",{},null],["2026-12-05T08:57:32.844889+00:00","2720.56",{},null],["2026-12-05T08:57:45.835077+00:00","2754.32",{},null],["2026-12-05T08:57:59.836629+00:00","2765.71",{},null],["2026-12-05T08:58:14.855799+00:00","2820.1",{},null],["2026-12-05T08:58:22.853354+00:00","2834.99",{},null],["2026-12-05T08:58:47.846757+00:00","2827.08",{},null],["2026-12-05T08:58:57.838164+00:00","2837.55",{},null],["2026-12-05T08:59:16.843730+00:00","2841.17",{},null],["2026-12-05T08:59:30.853098+00:00","2920.75",{},null],["2026-12-05T08:59:45.869482+00:00","2838.54",{},null],["2026-12-05T09:00:03.915312+00:00","2810.75",{},null],["2026-12-05T09:00:11.854764+00:00","2830.97",{},null],["2026-12-05T09:00:26.863931+00:00","2849.38",{},null],["2026-12-05T09:00:41.880219+00:00","2882.18",{},null],["2026-12-05T09:00:56.898816+00:00","2908.75",{},null],["2026-12-05T09:01:11.907173+00:00","2942.62",{},null],["2026-12-05T09:01:26.914329+00:00","2925.58",{},null],["2026-12-05T09:01:41.923723+00:00","2919.77",{},null],["2026-12-05T09:01:56.940947+00:00","2903.16",{},null],["2026-12-05T09:02:11.946037+00:00","2909.86",{},null],["2026-12-05T09:02:26.953788+00:00","2917.95",{},null],["2026-12-05T09:02:41.953026+00:00","2895.07",{},null],["2026-12-05T09:02:56.957925+00:00","2926.34",{},null],["2026-12-05T09:03:11.962878+00:00","2943.73",{},null],["2026-12-05T09:03:26.973723+00:00","3023.18",{},null],["2026-12-05T09:03:41.970918+00:00","3043.43",{},null],["2026-12-05T09:03:56.969773+00:00","3040.17",{},null],["2026-12-05T09:04:11.983758+00:00","3024.81",{},null],["2026-12-05T09:04:26.970903+00:00","3024.17",{},null],["2026-12-05T09:04:41.971702+00:00","2991.74",{},null],["2026-12-05T09:05:00.835223+00:00","2977.01",{},null],["2026-12-05T09:05:15.354388+00:00","3005.96",{},null],["2026-12-05T09:05:30.356679+00:00","2969.25",{},null],["2026-12-05T09:05:45.391659+00:00","3000.7",{},null],["2026-12-05T09:06:00.494799+00:00","3045.18",{},null],["2026-12-05T09:06:15.389984+00:00","3071.35",{},null],["2026-12-05T09:06:30.388795+00:00","3107.24",{},null],["2026-12-05T09:06:45.408727+00:00","3133.62",{},null],["2026-12-05T09:07:00.523569+00:00","3144.01",{},null],["2026-12-05T09:07:15.433367+00:00","3106.54",{},null],["2026-12-05T09:07:30.441745+00:00","3119.13",{},null],["2026-12-05T09:07:45.454652+00:00","3068.39",{},null],["2026-12-05T09:08:00.485559+00:00","3083.1",{},null],["2026-12-05T09:08:15.473112+00:00","3132.79",{},null],["2026-12-05T09:08:30.465924+00:00","3158.82",{},null],["2026-12-05T09:08:45.975592+00:00","3161.41",{},null],["2026-12-05T09:09:01.313862+00:00","3201.76",{},null],["2026-12-05T09:09:10.968828+00:00","3257.53",{},null],["2026-12-05T09:09:25.975670+00:00","3241.48",{},null],["2026-12-05T09:09:40.990225+00:00","3228.51",{},null],["2026-12-05T09:09:56.006644+00:00","3284.27",{},null],["2026-12-05T09:10:11.093663+00:00","3210.12",{},null],["2026-12-05T09:13:37.070921+00:00","3210.12",{},null],["2026-12-05T09:14:17.319793+00:00","3468.85",{},null],["2026-12-05T09:14:24.330586+00:00","3454.79",{},null],["2026-12-05T09:14:39.232709+00:00","3443.22",{},null],["2026-12-05T09:15:01.168357+00:00","3425.49",{},null],["2026-12-05T09:15:15.494051+00:00","3396.13",{},null],["2026-12-05T09:15:30.778111+00:00","3392.76",{},null],["2026-12-05T09:15:45.628133+00:00","3462.17",{},null],["2026-12-05T09:16:01.310158+00:00","3471.43",{},null],["2026-12-05T09:16:15.895881+00:00","3510.17",{},null],["2026-12-05T09:16:30.904326+00:00","3528.94",{},null],["2026-12-05T09:16:45.900115+00:00","3494.83",{},null],["2026-12-05T09:17:01.246967+00:00","3544.66",{},null],["2026-12-05T09:17:15.935321+00:00","3486.29",{},null],["2026-12-05T09:17:30.928778+00:00","3427.18",{},null],["2026-12-05T09:17:45.929408+00:00","3443.13",{},null],["2026-12-05T09:18:01.292621+00:00","3522.73",{},null],["2026-12-05T09:18:17.914053+00:00","3582.27",{},null],["2026-12-05T09:18:32.922646+00:00","3578.85",{},null],["2026-12-05T09:18:47.984936+00:00","3587.26",{},null],["2026-12-05T09:19:02.966509+00:00","3595.96",{},null],["2026-12-05T09:19:17.966103+00:00","3616.64",{},null],["2026-12-05T09:19:33.924832+00:00","3596.33",{},null],["2026-12-05T09:19:45.923727+00:00","3163.65",{},null],["2026-12-05T09:20:01.391717+00:00","1992.73",{},null],["2026-12-05T09:20:15.944641+00:00","1460.25",{},null],["2026-12-05T09:20:33.934248+00:00","986.72",{},null],["2026-12-05T09:20:47.941356+00:00","673.7",{},null],["2026-12-05T09:20:55.946441+00:00","510.03",{},null],["2026-12-05T09:21:16.944839+00:00","493.89",{},null],["2026-12-05T09:21:31.955898+00:00","492.34",{},null],["2026-12-05T09:21:46.961549+00:00","491.9",{},null],["2026-12-05T09:22:03.947329+00:00","570.45",{},null],["2026-12-05T09:22:11.950322+00:00","535.73",{},null],["2026-12-05T09:22:30.943038+00:00","537.22",{},null],["2026-12-05T09:22:46.943285+00:00","602.22",{},null],["2026-12-05T09:23:02.949303+00:00","599.71",{},null],["2026-12-05T09:23:17.961872+00:00","573.46",{},null],["2026-12-05T09:23:25.941522+00:00","568.35",{},null],["2026-12-05T09:23:40.955014+00:00","577.32",{},null],["2026-12-05T09:23:55.960433+00:00","570.66",{},null],["2026-12-05T09:24:10.967691+00:00","563.71",{},null],["2026-12-05T09:24:25.965285+00:00","562.13",{},null],["2026-12-05T09:24:40.967001+00:00","545.39",{},null],["2026-12-05T09:25:01.342531+00:00","558.9",{},null],["2026-12-05T09:25:15.591664+00:00","550.53",{},null],["2026-12-05T09:25:30.588637+00:00","557.44",{},null],["2026-12-05T09:25:45.728191+00:00","549.74",{},null],["2026-12-05T09:26:01.359884+00:00","552.59",{},null],["2026-12-05T09:29:18.979055+00:00","552.59",{},null],["2026-12-05T09:29:57.367635+00:00","520.2",{},null],["2026-12-05T09:30:08.553827+00:00","516.57",{},null],["2026-12-05T09:30:17.071039+00:00","514.42",{},null],["2026-12-05T09:30:31.986060+00:00","516.8",{},null],["2026-12-05T09:30:46.989278+00:00","518.86",{},null],["2026-12-05T09:31:02.053519+00:00","521.33",{},null],["2026-12-05T09:31:17.023213+00:00","526.5",{},null],["2026-12-05T09:31:41.980615+00:00","674.44",{},null],["2026-12-05T09:31:55.992884+00:00","1008.97",{},null],["2026-12-05T09:32:09.998760+00:00","1388.76",{},null],["2026-12-05T09:32:16.988584+00:00","1590.36",{},null],["2026-12-05T09:32:39.993341+00:00","627.6",{},null],["2026-12-05T09:32:51.512484+00:00","848.13",{},null],["2026-12-05T09:33:01.226805+00:00","808.83",{},null],["2026-12-05T09:33:24.023635+00:00","1016.77",{},null],["2026-12-05T09:33:34.025127+00:00","1067.63",{},null],["2026-12-05T09:33:49.030581+00:00","1103.07",{},null],["2026-12-05T09:34:04.044852+00:00","1120.03",{},null],["2026-12-05T09:34:27.055356+00:00","1005.26",{},null],["2026-12-05T09:34:41.066427+00:00","26.25",{},null],["2026-12-05T09:34:53.070510+00:00","30.53",{},null],["2026-12-05T09:35:03.072195+00:00","25.75",{},null],["2026-12-05T09:35:18.094188+00:00","26.36",{},null],["2026-12-05T09:35:33.088041+00:00","26.02",{},null],["2026-12-05T09:35:48.111992+00:00","25.65",{},null],["2026-12-05T09:36:03.118018+00:00","25.39",{},null],["2026-12-05T09:36:18.115977+00:00","26.11",{},null],["2026-12-05T09:36:33.126144+00:00","25.97",{},null],["2026-12-05T09:36:52.141462+00:00","30.29",{},null],["2026-12-05T09:37:09.099656+00:00","26.76",{},null],["2026-12-05T09:37:17.096920+00:00","24.97",{},null],["2026-12-05T09:37:32.106574+00:00","24.26",{},null],["2026-12-05T09:37:47.109160+00:00","24.22",{},null],["2026-12-05T09:38:02.120534+00:00","24.2",{},null],["2026-12-05T09:38:17.141186+00:00","24.2",{},null],["2026-12-05T09:38:32.131443+00:00","24.75",{},null],["2026-12-05T09:38:47.141308+00:00","24.64",{},null],["2026-12-05T09:39:02.162371+00:00","24.01",{},null],["2026-12-05T09:39:17.154777+00:00","24.14",{},null],["2026-12-05T09:39:40.108320+00:00","33.49",{},null],["2026-12-05T09:39:51.105174+00:00","34.27",{},null],["2026-12-05T09:40:10.097774+00:00","37.34",{},null],["2026-12-05T09:40:25.108763+00:00","38.36",{},null],["2026-12-05T09:40:42.102599+00:00","99.4",{},null],["2026-12-05T09:40:56.088918+00:00","194.2",{},null],["2026-12-05T09:41:12.084013+00:00","1049.88",{},null],["2026-12-05T09:41:25.074022+00:00","1412.44",{},null],["2026-12-05T09:41:40.085527+00:00","1359.43",{},null],["2026-12-05T09:41:54.077420+00:00","1259.67",{},null],["2026-12-05T09:42:09.091292+00:00","1242.13",{},null],["2026-12-05T09:42:25.074908+00:00","1232.59",{},null],["2026-12-05T09:42:40.089660+00:00","1231.15",{},null],["2026-12-05T09:42:54.075706+00:00","1222.63",{},null],["2026-12-05T09:43:06.084887+00:00","1228.13",{},null],["2026-12-05T09:43:21.092443+00:00","1230.79",{},null],["2026-12-05T09:43:36.104702+00:00","1230.53",{},null],["2026-12-05T09:43:57.072945+00:00","1046.16",{},null],["2026-12-05T09:44:12.062224+00:00","679.3",{},null],["2026-12-05T09:44:20.066541+00:00","522.81",{},null],["2026-12-05T09:44:35.073171+00:00","521.47",{},null],["2026-12-05T09:44:50.092330+00:00","535.56",{},null],["2026-12-05T09:45:02.411249+00:00","538.65",{},null],["2026-12-05T09:45:26.062345+00:00","548.95",{},null],["2026-12-05T09:45:36.060673+00:00","546.13",{},null],["2026-12-05T09:45:51.065994+00:00","549.35",{},null],["2026-12-05T09:46:06.069728+00:00","549.2",{},null],["2026-12-05T09:46:21.084540+00:00","537.82",{},null],["2026-12-05T09:46:36.087330+00:00","534.78",{},null],["2026-12-05T09:46:54.094716+00:00","536.48",{},null],["2026-12-05T09:47:09.103981+00:00","532.46",{},null],["2026-12-05T09:47:24.112125+00:00","537.49",{},null],["2026-12-05T09:47:39.114273+00:00","535.34",{},null],["2026-12-05T09:47:54.117173+00:00","528.8",{},null],["2026-12-05T09:48:11.096328+00:00","520.47",{},null],["2026-12-05T09:48:26.115835+00:00","516.94",{},null],["2026-12-05T09:48:41.129508+00:00","516.06",{},null],["2026-12-05T09:48:56.139958+00:00","510.17",{},null],["2026-12-05T09:49:11.145507+00:00","509.29",{},null],["2026-12-05T09:49:26.139015+00:00","507.08",{},null],["2026-12-05T09:49:41.150575+00:00","513.91",{},null],["2026-12-05T09:49:56.165723+00:00","518.64",{},null],["2026-12-05T09:50:11.179262+00:00","520.82",{},null],["2026-12-05T09:50:26.175837+00:00","522.22",{},null],["2026-12-05T09:50:41.182911+00:00","522.29",{},null],["2026-12-05T09:50:56.199978+00:00","522.1",{},null],["2026-12-05T10:51:06.108328+00:00","723.09",{},null],["2026-12-05T10:51:24.955626+00:00","721.32",{},null],["2026-12-05T10:51:39.961509+00:00","721.23",{},null],["2026-12-05T10:51:54.978786+00:00","718.72",{},null],["2026-12-05T10:52:09.987451+00:00","720.17",{},null],["2026-12-05T10:52:19.915009+00:00","705.19",{},null],["2026-12-05T10:52:34.924803+00:00","699.3",{},null],["2026-12-05T10:52:49.936647+00:00","698.41",{},null],["2026-12-05T10:53:04.956043+00:00","696.98",{},null],["2026-12-05T10:53:25.909962+00:00","703.97",{},null],["2026-12-05T10:53:40.898994+00:00","706.52",{},null],["2026-12-05T10:53:55.913820+00:00","703.85",{},null],["2026-12-05T10:54:10.924670+00:00","705.43",{},null],["2026-12-05T10:54:25.931473+00:00","704.62",{},null],["2026-12-05T10:54:40.942972+00:00","704.1",{},null],["2026-12-05T10:55:01.747439+00:00","676.87",{},null],["2026-12-05T10:55:16.746746+00:00","674.92",{},null],["2026-12-05T10:55:31.744775+00:00","676.64",{},null],["2026-12-05T10:55:46.746855+00:00","677.16",{},null],["2026-12-05T10:56:01.796509+00:00","677.45",{},null],["2026-12-05T10:56:16.808215+00:00","677.66",{},null],["2026-12-05T10:56:31.814081+00:00","677.31",{},null],["2026-12-05T10:56:46.821895+00:00","677.12",{},null],["2026-12-05T10:57:01.842030+00:00","676.29",{},null],["2026-12-05T10:57:11.765623+00:00","656.73",{},null],["2026-12-05T10:57:26.777833+00:00","655.62",{},null],["2026-12-05T10:57:41.773348+00:00","656.35",{},null],["2026-12-05T10:57:56.787369+00:00","657.34",{},null],["2026-12-05T10:58:11.811412+00:00","656.72",{},null],["2026-12-05T10:58:26.813717+00:00","655.73",{},null],["2026-12-05T10:58:44.748051+00:00","661.8",{},null],["2026-12-05T10:59:00.689667+00:00","660.67",{},null],["2026-12-05T10:59:14.781209+00:00","660.45",{},null],["2026-12-05T10:59:29.827792+00:00","662.56",{},null],["2026-12-05T10:59:44.842235+00:00","662.34",{},null],["2026-12-05T11:00:02.302085+00:00","662.31",{},null],["2026-12-05T11:00:05.730769+00:00","636.84",{},null],["2026-12-05T11:00:20.735324+00:00","632.44",{},null],["2026-12-05T11:00:35.736792+00:00","635.65",{},null],["2026-12-05T11:01:01.942784+00:00","642.23",{},null],["2026-12-05T11:01:15.778482+00:00","820.26",{},null],["2026-12-05T11:01:31.785685+00:00","1259.59",{},null],["2026-12-05T11:01:44.801657+00:00","1675.63",{},null],["2026-12-05T11:01:58.807527+00:00","2056.45",{},null],["2026-12-05T11:02:15.828012+00:00","2503.54",{},null],["2026-12-05T11:02:28.845222+00:00","2808.65",{},null],["2026-12-05T11:02:41.852794+00:00","2993.03",{},null],["2026-12-05T11:02:55.870695+00:00","3159.15",{},null],["2026-12-05T11:03:10.862710+00:00","3163.54",{},null],["2026-12-05T11:03:25.888774+00:00","3102.17",{},null],["2026-12-05T11:03:40.890643+00:00","3052.8",{},null],["2026-12-05T11:03:55.919974+00:00","2951.13",{},null],["2026-12-05T11:04:14.889202+00:00","2837.45",{},null],["2026-12-05T11:04:19.900166+00:00","2785.75",{},null],["2026-12-05T11:04:34.914143+00:00","2702.06",{},null],["2026-12-05T11:04:56.909320+00:00","2629.73",{},null],["2026-12-05T11:05:02.722734+00:00","2598.62",{},null],["2026-12-05T11:05:23.913109+00:00","2505.27",{},null],["2026-12-05T11:05:38.932401+00:00","2474.43",{},null],["2026-12-05T11:05:53.954106+00:00","2460.02",{},null],["2026-12-05T11:06:08.965342+00:00","2461.63",{},null],["2026-12-05T11:06:23.970545+00:00","2456.11",{},null],["2026-12-05T11:06:38.966745+00:00","2467.25",{},null],["2026-12-05T11:06:48.934613+00:00","2458.44",{},null],["2026-12-05T11:07:03.961186+00:00","2455.05",{},null],["2026-12-05T11:07:18.965459+00:00","2503.82",{},null],["2026-12-05T11:07:40.927940+00:00","2525.43",{},null],["2026-12-05T11:07:55.930151+00:00","2548.7",{},null],["2026-12-05T11:08:10.926101+00:00","2553.87",{},null],["2026-12-05T11:08:25.927346+00:00","2545.58",{},null],["2026-12-05T11:08:40.928023+00:00","2564.53",{},null],["2026-12-05T11:08:55.968593+00:00","2559.02",{},null],["2026-12-05T11:09:10.963440+00:00","2574.48",{},null],["2026-12-05T11:09:25.973043+00:00","2575.63",{},null],["2026-12-05T11:09:34.935895+00:00","2569.7",{},null],["2026-12-05T11:09:49.936174+00:00","2576.87",{},null],["2026-12-05T11:10:04.945900+00:00","2608.37",{},null],["2026-12-05T11:10:27.938409+00:00","2624.88",{},null],["2026-12-05T11:10:42.951287+00:00","2617.4",{},null],["2026-12-05T11:10:57.969935+00:00","2638.61",{},null],["2026-12-05T11:11:13.000290+00:00","2634.27",{},null],["2026-12-05T11:11:27.999721+00:00","2649.39",{},null],["2026-12-05T11:11:36.942633+00:00","2650.63",{},null],["2026-12-05T11:11:51.966386+00:00","2635.19",{},null],["2026-12-05T11:12:06.969611+00:00","2653.22",{},null],["2026-12-05T11:12:21.973609+00:00","2653.48",{},null],["2026-12-05T11:12:37.935388+00:00","2690.07",{},null],["2026-12-05T11:12:52.949587+00:00","2662.81",{},null],["2026-12-05T11:13:07.963036+00:00","2698.52",{},null],["2026-12-05T11:13:22.973952+00:00","2708.07",{},null],["2026-12-05T11:13:37.998623+00:00","2712.37",{},null],["2026-12-05T11:13:51.926079+00:00","2706.92",{},null],["2026-12-05T11:14:06.943092+00:00","2717.74",{},null],["2026-12-05T11:14:21.943055+00:00","2711.07",{},null],["2026-12-05T11:14:36.952845+00:00","2721.97",{},null],["2026-12-05T11:14:51.951975+00:00","2744.0",{},null],["2026-12-05T11:15:16.891356+00:00","2777.36",{},null],["2026-12-05T11:15:31.904920+00:00","2754.77",{},null],["2026-12-05T11:15:46.923222+00:00","2753.53",{},null],["2026-12-05T11:16:01.947458+00:00","2767.54",{},null],["2026-12-05T11:16:16.972918+00:00","2788.44",{},null],["2026-12-05T11:16:31.966205+00:00","2783.78",{},null],["2026-12-05T11:16:46.978136+00:00","2810.08",{},null],["2026-12-05T11:16:55.888403+00:00","2793.62",{},null],["2026-12-05T11:17:10.907376+00:00","2809.76",{},null],["2026-12-05T11:17:23.881402+00:00","2808.05",{},null],["2026-12-05T11:17:38.896754+00:00","2848.27",{},null],["2026-12-05T11:17:53.907919+00:00","2842.13",{},null],["2026-12-05T11:18:08.933638+00:00","2861.12",{},null],["2026-12-05T11:18:23.938392+00:00","2852.62",{},null],["2026-12-05T11:18:38.945566+00:00","2826.59",{},null],["2026-12-05T11:18:53.936881+00:00","2842.4",{},null],["2026-12-05T11:19:08.958466+00:00","2869.28",{},null],["2026-12-05T11:19:30.824056+00:00","2860.61",{},null],["2026-12-05T11:19:45.834801+00:00","2858.09",{},null],["2026-12-05T11:20:01.229702+00:00","2869.49",{},null],["2026-12-05T11:20:15.871483+00:00","2881.59",{},null],["2026-12-05T11:20:30.873017+00:00","2892.68",{},null],["2026-12-05T11:20:45.887615+00:00","2916.05",{},null],["2026-12-05T11:20:52.785443+00:00","2899.57",{},null],["2026-12-05T11:21:07.802072+00:00","2916.77",{},null],["2026-12-05T11:21:22.802981+00:00","2899.97",{},null],["2026-12-05T11:21:37.804633+00:00","2897.75",{},null],["2026-12-05T11:21:52.808050+00:00","2916.48",{},null],["2026-12-05T11:22:07.813799+00:00","2904.76",{},null],["2026-12-05T11:22:22.818578+00:00","2917.19",{},null],["2026-12-05T11:22:37.818562+00:00","2925.81",{},null],["2026-12-05T11:22:52.821164+00:00","2937.18",{},null],["2026-12-05T11:23:07.849593+00:00","2951.31",{},null],["2026-12-05T11:23:22.841825+00:00","2952.63",{},null],["2026-12-05T11:23:37.840773+00:00","2948.65",{},null],["2026-12-05T11:23:52.843261+00:00","2938.27",{},null],["2026-12-05T11:24:07.852138+00:00","2952.03",{},null],["2026-12-05T11:24:22.849570+00:00","2966.61",{},null],["2026-12-05T11:24:37.846020+00:00","2946.17",{},null],["2026-12-05T11:25:02.310881+00:00","2982.88",{},null],["2026-12-05T11:25:17.309021+00:00","2992.07",{},null],["2026-12-05T11:25:32.307622+00:00","3016.68",{},null],["2026-12-05T11:25:47.301759+00:00","3010.93",{},null],["2026-12-05T11:26:02.304717+00:00","2998.03",{},null],["2026-12-05T11:26:17.322864+00:00","3009.75",{},null],["2026-12-05T11:26:32.323725+00:00","3007.9",{},null],["2026-12-05T11:26:47.323114+00:00","3010.34",{},null],["2026-12-05T11:27:02.318803+00:00","3010.53",{},null],["2026-12-05T11:27:17.318746+00:00","3024.75",{},null],["2026-12-05T11:27:26.763315+00:00","3035.92",{},null],["2026-12-05T11:27:41.760901+00:00","3050.43",{},null],["2026-12-05T11:27:53.770442+00:00","3063.62",{},null],["2026-12-05T11:28:08.791279+00:00","3040.94",{},null],["2026-12-05T11:28:23.796200+00:00","3053.75",{},null],["2026-12-05T11:28:38.811011+00:00","3047.58",{},null],["2026-12-05T11:28:53.838105+00:00","3055.22",{},null],["2026-12-05T11:29:09.549531+00:00","3072.04",{},null],["2026-12-05T11:29:23.846613+00:00","3070.64",{},null],["2026-12-05T11:29:38.852452+00:00","3079.04",{},null],["2026-12-05T11:29:53.857100+00:00","3101.58",{},null],["2026-12-05T11:30:08.871944+00:00","3105.49",{},null],["2026-12-05T11:30:23.857503+00:00","3107.62",{},null],["2026-12-05T11:30:38.858479+00:00","3116.28",{},null],["2026-12-05T11:30:53.866710+00:00","3108.68",{},null],["2026-12-05T11:31:08.879253+00:00","3114.68",{},null],["2026-12-05T11:31:23.889111+00:00","3128.99",{},null],["2026-12-05T11:31:38.888773+00:00","3155.29",{},null],["2026-12-05T11:31:53.889137+00:00","3175.93",{},null],["2026-12-05T11:32:08.933547+00:00","3175.71",{},null],["2026-12-05T11:32:23.888651+00:00","3162.75",{},null],["2026-12-05T11:32:38.897793+00:00","3187.89",{},null],["2026-12-05T11:32:53.892178+00:00","3167.67",{},null],["2026-12-05T11:33:08.909524+00:00","3188.61",{},null],["2026-12-05T11:33:23.925472+00:00","3188.07",{},null],["2026-12-05T11:33:38.914054+00:00","3196.26",{},null],["2026-12-05T11:33:59.794338+00:00","3211.84",{},null],["2026-12-05T11:34:14.795810+00:00","3211.55",{},null],["2026-12-05T11:34:29.790237+00:00","3222.87",{},null],["2026-12-05T11:34:44.789323+00:00","3213.25",{},null],["2026-12-05T11:34:59.797763+00:00","3229.93",{},null],["2026-12-05T11:35:11.808417+00:00","3233.58",{},null],["2026-12-05T11:35:25.808689+00:00","3215.8",{},null],["2026-12-05T11:35:40.808958+00:00","3259.65",{},null],["2026-12-05T11:35:55.811570+00:00","3227.39",{},null],["2026-12-05T11:36:10.813762+00:00","3234.95",{},null],["2026-12-05T11:36:25.826868+00:00","3244.62",{},null],["2026-12-05T11:36:40.843278+00:00","3254.05",{},null],["2026-12-05T11:36:55.863765+00:00","3268.6",{},null],["2026-12-05T11:37:10.886056+00:00","3286.72",{},null],["2026-12-05T11:37:25.896770+00:00","3287.61",{},null],["2026-12-05T11:37:40.911314+00:00","3273.62",{},null],["2026-12-05T11:37:55.905337+00:00","3275.81",{},null],["2026-12-05T11:38:15.797008+00:00","62.97",{},null],["2026-12-05T11:38:26.794012+00:00","52.42",{},null],["2026-12-05T11:38:41.796086+00:00","54.63",{},null],["2026-12-05T11:38:55.784090+00:00","50.12",{},null],["2026-12-05T11:39:08.776032+00:00","52.55",{},null],["2026-12-05T11:39:23.782151+00:00","51.32",{},null],["2026-12-05T11:39:38.805827+00:00","51.91",{},null],["2026-12-05T11:39:58.756582+00:00","42.34",{},null],["2026-12-05T11:40:03.760764+00:00","44.6",{},null],["2026-12-05T11:40:31.748171+00:00","42.66",{},null],["2026-12-05T11:40:34.745083+00:00","44.35",{},null],["2026-12-05T11:40:49.753883+00:00","44.77",{},null],["2026-12-05T11:41:04.775673+00:00","44.8",{},null],["2026-12-05T11:41:19.788142+00:00","43.57",{},null],["2026-12-05T11:41:34.811524+00:00","45.01",{},null],["2026-12-05T11:41:49.806808+00:00","42.95",{},null],["2026-12-05T11:42:04.817229+00:00","42.88",{},null],["2026-12-05T11:42:19.823351+00:00","43.76",{},null],["2026-12-05T11:42:41.740742+00:00","43.95",{},null],["2026-12-05T11:42:56.737799+00:00","45.23",{},null],["2026-12-05T11:43:11.754719+00:00","44.8",{},null],["2026-12-05T11:43:27.749813+00:00","45.83",{},null],["2026-12-05T11:43:42.758348+00:00","44.41",{},null],["2026-12-05T11:43:57.752968+00:00","44.08",{},null],["2026-12-05T11:44:12.763795+00:00","45.26",{},null],["2026-12-05T11:44:27.745358+00:00","49.26",{},null],["2026-12-05T11:44:32.745584+00:00","52.37",{},null],["2026-12-05T11:45:01.014537+00:00","49.88",{},null],["2026-12-05T11:45:15.214682+00:00","49.05",{},null],["2026-12-05T11:45:30.224191+00:00","49.9",{},null],["2026-12-05T11:45:45.764309+00:00","47.87",{},null],["2026-12-05T11:45:48.764555+00:00","46.57",{},null],["2026-12-05T11:46:12.777580+00:00","45.6",{},null],["2026-12-05T11:46:27.793534+00:00","44.82",{},null],["2026-12-05T11:46:42.784142+00:00","44.54",{},null],["2026-12-05T11:46:57.800586+00:00","45.56",{},null],["2026-12-05T11:47:16.786227+00:00","43.52",{},null],["2026-12-05T11:47:31.796123+00:00","44.04",{},null],["2026-12-05T11:47:33.786752+00:00","46.58",{},null],["2026-12-05T11:47:48.807893+00:00","46.04",{},null],["2026-12-05T11:48:03.808315+00:00","47.32",{},null],["2026-12-06T22:24:54.943927+00:00","1550.64",{},null],["2026-12-06T22:25:09.950477+00:00","1550.65",{},null],["2026-12-06T22:25:24.943553+00:00","1544.38",{},null],["2026-12-06T22:25:39.959943+00:00","1574.02",{},null],["2026-12-06T22:25:54.971255+00:00","1571.09",{},null],["2026-12-06T22:26:09.999202+00:00","1570.99",{},null],["2026-12-06T22:26:25.001570+00:00","1567.66",{},null],["2026-12-06T22:26:40.021867+00:00","1571.14",{},null],["2026-12-06T22:26:55.041437+00:00","1574.01",{},null],["2026-12-06T22:27:10.071280+00:00","1576.92",{},null],["2026-12-06T22:27:25.067707+00:00","1576.91",{},null],["2026-12-06T22:27:39.807086+00:00","1607.69",{},null],["2026-12-06T22:27:54.839095+00:00","1606.15",{},null],["2026-12-06T22:28:09.828914+00:00","1608.53",{},null],["2026-12-06T22:28:24.847462+00:00","1607.9",{},null],["2026-12-06T22:28:39.846875+00:00","1603.91",{},null],["2026-12-06T22:28:54.848545+00:00","1602.54",{},null],["2026-12-06T22:29:09.863116+00:00","1600.99",{},null],["2026-12-06T22:29:24.853016+00:00","1605.72",{},null],["2026-12-06T22:29:39.853952+00:00","1633.94",{},null],["2026-12-06T22:30:01.905573+00:00","1635.8",{},null],["2026-12-06T22:30:15.360822+00:00","1636.21",{},null],["2026-12-06T22:30:30.362075+00:00","1631.64",{},null],["2026-12-06T22:30:45.375962+00:00","1634.64",{},null],["2026-12-06T22:31:00.395345+00:00","1636.39",{},null],["2026-12-06T22:31:15.391155+00:00","1636.1",{},null],["2026-12-06T22:31:30.400852+00:00","1661.69",{},null],["2026-12-06T22:31:45.414811+00:00","1668.74",{},null],["2026-12-06T22:32:01.697313+00:00","1663.61",{},null],["2026-12-06T22:32:15.429705+00:00","1668.49",{},null],["2026-12-06T22:32:30.437808+00:00","1671.01",{},null],["2026-12-06T22:32:45.495583+00:00","1669.59",{},null],["2026-12-06T22:33:01.995282+00:00","1663.96",{},null],["2026-12-06T22:33:15.468137+00:00","1669.19",{},null],["2026-12-06T22:33:30.475682+00:00","1670.68",{},null],["2026-12-06T22:33:39.888134+00:00","1700.93",{},null],["2026-12-06T22:33:54.907995+00:00","1695.17",{},null],["2026-12-06T22:34:09.919905+00:00","1697.36",{},null],["2026-12-06T22:34:24.904130+00:00","1697.41",{},null],["2026-12-06T22:34:50.896585+00:00","1825.04",{},null],["2026-12-06T22:35:04.944377+00:00","2070.01",{},null],["2026-12-06T22:35:17.884907+00:00","2353.2",{},null],["2026-12-06T22:35:28.881295+00:00","2500.4",{},null],["2026-12-06T22:35:49.860800+00:00","2620.97",{},null],["2026-12-06T22:36:04.885756+00:00","2643.76",{},null],["2026-12-06T22:36:20.853881+00:00","2665.6",{},null],["2026-12-06T22:36:31.868793+00:00","2671.52",{},null],["2026-12-06T22:36:51.850588+00:00","2631.21",{},null],["2026-12-06T22:37:04.846880+00:00","2637.18",{},null],["2026-12-06T22:37:19.851598+00:00","2642.52",{},null],["2026-12-06T22:37:34.865210+00:00","2630.93",{},null],["2026-12-06T22:37:49.882315+00:00","2610.03",{},null],["2026-12-06T22:38:04.814204+00:00","2649.71",{},null],["2026-12-06T22:38:19.834327+00:00","2639.31",{},null],["2026-12-06T22:38:34.844494+00:00","2645.03",{},null],["2026-12-06T22:38:49.846545+00:00","2626.9",{},null],["2026-12-06T22:39:06.792308+00:00","2647.83",{},null],["2026-12-06T22:39:09.793340+00:00","2651.6",{},null],["2026-12-06T22:39:24.799172+00:00","2674.48",{},null],["2026-12-06T22:39:39.810066+00:00","2676.28",{},null],["2026-12-06T22:40:01.692492+00:00","2699.01",{},null],["2026-12-06T22:40:15.575546+00:00","2703.36",{},null],["2026-12-06T22:40:30.590216+00:00","2707.51",{},null],["2026-12-06T22:40:40.753796+00:00","2700.54",{},null],["2026-12-06T22:40:55.751378+00:00","2715.53",{},null],["2026-12-06T22:41:10.774988+00:00","2737.24",{},null],["2026-12-06T22:41:25.790940+00:00","2740.48",{},null],["2026-12-06T22:41:40.792303+00:00","2729.61",{},null],["2026-12-06T22:42:02.697783+00:00","2740.91",{},null],["2026-12-06T22:42:17.702005+00:00","2765.33",{},null],["2026-12-06T22:42:32.722038+00:00","2783.18",{},null],["2026-12-06T22:42:47.731078+00:00","2802.12",{},null],["2026-12-06T22:43:06.666428+00:00","2808.38",{},null],["2026-12-06T22:43:09.658397+00:00","2801.28",{},null],["2026-12-06T22:43:36.651966+00:00","2802.45",{},null],["2026-12-06T22:43:45.634485+00:00","2808.1",{},null],["2026-12-06T22:44:01.661286+00:00","2789.76",{},null],["2026-12-06T22:44:15.644957+00:00","2809.37",{},null],["2026-12-06T22:44:27.598126+00:00","2813.04",{},null],["2026-12-06T22:44:42.604128+00:00","2823.7",{},null],["2026-12-06T22:44:57.676866+00:00","2832.57",{},null],["2026-12-06T22:45:12.935340+00:00","2890.33",{},null],["2026-12-06T22:45:27.949389+00:00","2866.08",{},null],["2026-12-06T22:45:42.965706+00:00","2866.17",{},null],["2026-12-06T22:45:57.976505+00:00","2864.31",{},null],["2026-12-06T22:46:13.003087+00:00","2880.73",{},null],["2026-12-06T22:46:28.009716+00:00","2880.95",{},null],["2026-12-06T22:46:43.025850+00:00","2914.67",{},null],["2026-12-06T22:46:58.045155+00:00","2904.36",{},null],["2026-12-06T22:47:13.071263+00:00","2930.26",{},null],["2026-12-06T22:47:28.071837+00:00","2930.62",{},null],["2026-12-06T22:47:43.088719+00:00","2930.86",{},null],["2026-12-06T22:47:58.099623+00:00","2944.67",{},null],["2026-12-06T22:48:13.124136+00:00","2948.18",{},null],["2026-12-06T22:48:28.125635+00:00","2949.18",{},null],["2026-12-06T22:48:43.125961+00:00","2964.5",{},null],["2026-12-06T22:48:58.127357+00:00","2972.68",{},null],["2026-12-06T22:49:13.143612+00:00","2997.85",{},null],["2026-12-06T22:49:28.270910+00:00","2991.04",{},null],["2026-12-06T22:49:43.267630+00:00","2999.7",{},null],["2026-12-06T22:49:59.967140+00:00","3011.31",{},null],["2026-12-06T22:50:14.985343+00:00","3028.32",{},null],["2026-12-06T22:50:29.995734+00:00","3027.55",{},null],["2026-12-06T22:50:38.475359+00:00","3036.65",{},null],["2026-12-06T22:50:53.484284+00:00","3022.74",{},null],["2026-12-06T22:51:08.490986+00:00","3040.82",{},null],["2026-12-06T22:51:23.497620+00:00","3056.99",{},null],["2026-12-06T22:51:38.518786+00:00","3060.53",{},null],["2026-12-06T22:51:53.533276+00:00","3068.84",{},null],["2026-12-06T22:52:08.552415+00:00","3084.93",{},null],["2026-12-06T22:52:23.562826+00:00","3079.11",{},null],["2026-12-06T22:52:38.579459+00:00","3073.06",{},null],["2026-12-06T22:52:53.588692+00:00","3092.53",{},null],["2026-12-06T22:53:08.597912+00:00","3083.72",{},null],["2026-12-06T22:53:23.592202+00:00","3079.52",{},null],["2026-12-06T22:53:38.590477+00:00","3089.71",{},null],["2026-12-06T22:53:53.597572+00:00","3111.36",{},null],["2026-12-06T22:54:08.603644+00:00","3098.64",{},null],["2026-12-06T22:54:23.608838+00:00","3092.48",{},null],["2026-12-06T22:54:38.623156+00:00","3125.7",{},null],["2026-12-06T22:54:53.629993+00:00","3148.72",{},null],["2026-12-06T22:55:08.653661+00:00","3168.13",{},null],["2026-12-06T22:55:23.663465+00:00","3153.63",{},null],["2026-12-06T22:55:38.676112+00:00","3173.38",{},null],["2026-12-06T22:55:59.351021+00:00","3192.48",{},null],["2026-12-06T22:56:14.352299+00:00","3191.06",{},null],["2026-12-06T22:56:29.362058+00:00","3182.09",{},null],["2026-12-06T22:56:44.365988+00:00","3150.88",{},null],["2026-12-06T22:56:59.370622+00:00","3191.98",{},null],["2026-12-06T22:57:14.385575+00:00","3232.72",{},null],["2026-12-06T22:57:29.382110+00:00","3238.9",{},null],["2026-12-06T22:57:44.399934+00:00","3252.01",{},null],["2026-12-06T22:57:59.411693+00:00","3263.44",{},null],["2026-12-06T22:58:14.428492+00:00","3261.6",{},null],["2026-12-06T22:58:29.425418+00:00","3266.68",{},null],["2026-12-06T22:58:44.429072+00:00","3236.01",{},null],["2026-12-06T22:58:59.427586+00:00","3250.23",{},null],["2026-12-06T22:59:14.528761+00:00","3241.47",{},null],["2026-12-06T22:59:29.452873+00:00","3256.82",{},null],["2026-12-06T22:59:44.473487+00:00","3268.05",{},null],["2026-12-06T23:00:05.385616+00:00","3306.68",{},null],["2026-12-06T23:00:17.143120+00:00","3301.0",{},null],["2026-12-06T23:00:32.152150+00:00","3349.54",{},null],["2026-12-06T23:00:47.149502+00:00","3329.63",{},null],["2026-12-06T23:01:02.169519+00:00","3313.13",{},null],["2026-12-06T23:01:17.154706+00:00","3292.89",{},null],["2026-12-06T23:01:32.165542+00:00","3312.07",{},null],["2026-12-06T23:01:47.166748+00:00","3274.47",{},null],["2026-12-06T23:02:02.173463+00:00","3315.84",{},null],["2026-12-06T23:02:17.177170+00:00","3337.39",{},null],["2026-12-06T23:02:26.147076+00:00","3351.73",{},null],["2026-12-06T23:02:41.162206+00:00","3354.48",{},null],["2026-12-06T23:02:56.165704+00:00","3344.49",{},null],["2026-12-06T23:03:11.170244+00:00","3405.42",{},null],["2026-12-06T23:03:26.167730+00:00","3398.16",{},null],["2026-12-06T23:03:41.170340+00:00","3401.26",{},null],["2026-12-06T23:03:56.170668+00:00","3390.58",{},null],["2026-12-06T23:04:11.199705+00:00","3415.43",{},null],["2026-12-06T23:04:26.181672+00:00","3415.31",{},null],["2026-12-06T23:04:41.183724+00:00","3402.01",{},null],["2026-12-06T23:04:56.182356+00:00","3412.52",{},null],["2026-12-06T23:05:11.198741+00:00","3411.43",{},null],["2026-12-06T23:05:26.201470+00:00","3403.39",{},null],["2026-12-06T23:05:41.206121+00:00","3436.91",{},null],["2026-12-06T23:05:56.206332+00:00","3442.64",{},null],["2026-12-06T23:06:11.214147+00:00","3447.37",{},null],["2026-12-06T23:06:26.207713+00:00","3467.35",{},null],["2026-12-06T23:06:41.209205+00:00","3458.15",{},null],["2026-12-06T23:06:56.215229+00:00","3454.52",{},null],["2026-12-06T23:07:11.226292+00:00","3476.22",{},null],["2026-12-06T23:07:26.227428+00:00","3468.55",{},null],["2026-12-06T23:07:41.229712+00:00","3466.23",{},null],["2026-12-06T23:07:56.231336+00:00","3502.6",{},null],["2026-12-06T23:08:21.209384+00:00","3532.95",{},null],["2026-12-06T23:08:37.014855+00:00","3532.47",{},null],["2026-12-06T23:08:51.223075+00:00","3534.33",{},null],["2026-12-06T23:09:06.255896+00:00","3532.14",{},null],["2026-12-06T23:09:21.251919+00:00","3564.23",{},null],["2026-12-06T23:09:36.257420+00:00","3553.84",{},null],["2026-12-06T23:09:51.259602+00:00","3550.8",{},null],["2026-12-06T23:09:59.774563+00:00","3546.76",{},null],["2026-12-06T23:10:14.794260+00:00","3570.23",{},null],["2026-12-06T23:10:29.788554+00:00","3566.03",{},null],["2026-12-06T23:10:44.793963+00:00","3575.08",{},null],["2026-12-06T23:10:59.823929+00:00","3579.25",{},null],["2026-12-06T23:11:14.855233+00:00","3570.29",{},null],["2026-12-06T23:11:29.837952+00:00","3612.58",{},null],["2026-12-06T23:11:44.837459+00:00","3603.36",{},null],["2026-12-06T23:11:59.837593+00:00","3623.14",{},null],["2026-12-06T23:12:14.839378+00:00","3626.21",{},null],["2026-12-06T23:12:29.845227+00:00","3634.39",{},null],["2026-12-06T23:12:44.851514+00:00","3671.68",{},null],["2026-12-06T23:13:04.267437+00:00","3717.59",{},null],["2026-12-06T23:13:19.271657+00:00","3672.68",{},null],["2026-12-06T23:13:34.270248+00:00","3675.55",{},null],["2026-12-06T23:13:52.265812+00:00","107.5",{},null],["2026-12-06T23:14:06.266398+00:00","51.58",{},null],["2026-12-06T23:14:21.265402+00:00","48.99",{},null],["2026-12-06T23:14:36.274199+00:00","47.76",{},null],["2026-12-06T23:14:43.261887+00:00","46.51",{},null],["2026-12-06T23:14:58.273562+00:00","47.41",{},null],["2026-12-06T23:15:13.291758+00:00","46.88",{},null],["2026-12-06T23:15:37.254632+00:00","44.23",{},null],["2026-12-06T23:15:52.255397+00:00","44.95",{},null],["2026-12-06T23:16:05.275726+00:00","46.94",{},null],["2026-12-06T23:16:20.272954+00:00","47.53",{},null],["2026-12-06T23:16:25.281618+00:00","45.33",{},null],["2026-12-06T23:16:40.283711+00:00","44.42",{},null],["2026-12-06T23:17:05.294000+00:00","47.23",{},null],["2026-12-06T23:17:19.288553+00:00","44.78",{},null],["2026-12-06T23:17:34.307254+00:00","45.14",{},null],["2026-12-06T23:17:49.309145+00:00","44.39",{},null],["2026-12-06T23:18:04.317339+00:00","44.3",{},null],["2026-12-06T23:18:19.309934+00:00","44.51",{},null],["2026-12-06T23:18:35.296849+00:00","47.65",{},null],["2026-12-06T23:18:40.295110+00:00","43.96",{},null],["2026-12-06T23:19:05.295017+00:00","47.11",{},null],["2026-12-06T23:19:10.292739+00:00","44.51",{},null],["2026-12-06T23:19:36.290844+00:00","46.74",{},null],["2026-12-06T23:19:44.286734+00:00","44.44",{},null],["2026-12-06T23:20:06.295674+00:00","47.64",{},null],["2026-12-06T23:20:12.291790+00:00","45.1",{},null],["2026-12-06T23:20:36.302672+00:00","47.45",{},null],["2026-12-06T23:20:42.303458+00:00","45.2",{},null],["2026-12-06T23:20:57.319052+00:00","44.78",{},null],["2026-12-06T23:21:18.302919+00:00","44.16",{},null],["2026-12-06T23:21:35.294464+00:00","46.97",{},null],["2026-12-06T23:21:46.296190+00:00","44.74",{},null],["2026-12-06T23:22:06.286022+00:00","47.19",{},null],["2026-12-06T23:22:17.280618+00:00","44.83",{},null],["2026-12-06T23:22:32.295048+00:00","44.64",{},null],["2026-12-06T23:22:47.310008+00:00","45.97",{},null],["2026-12-06T23:23:02.325266+00:00","44.49",{},null],["2026-12-06T23:23:17.331538+00:00","44.56",{},null],["2026-12-06T23:23:32.386156+00:00","45.9",{},null],["2026-12-06T23:23:47.361950+00:00","45.3",{},null],["2026-12-07T11:19:34.721824+00:00","104.97",{},null],["2026-12-07T11:42:38.622935+00:00","45.2",{},null],["2026-12-07T11:43:13.536039+00:00","1157.87",{},null],["2026-12-07T11:43:29.921041+00:00","1101.35",{},null],["2026-12-07T11:43:58.859656+00:00","1032.65",{},null],["2026-12-07T11:44:13.708939+00:00","1020.52",{},null],["2026-12-07T11:44:27.693317+00:00","971.48",{},null],["2026-12-07T11:44:44.687296+00:00","1318.26",{},null],["2026-12-07T11:44:51.695624+00:00","1475.6",{},null],["2026-12-07T11:45:01.022648+00:00","1470.47",{},null],["2026-12-07T11:45:15.923105+00:00","1464.35",{},null],["2026-12-07T11:45:40.694084+00:00","890.3",{},null],["2026-12-07T11:45:55.701831+00:00","896.38",{},null],["2026-12-07T11:46:14.694256+00:00","973.85",{},null],["2026-12-07T11:46:21.700105+00:00","1083.51",{},null],["2026-12-07T11:46:32.691661+00:00","1148.71",{},null],["2026-12-07T11:46:52.703330+00:00","1209.85",{},null],["2026-12-07T11:47:09.703023+00:00","1341.54",{},null],["2026-12-07T11:47:27.701460+00:00","1478.64",{},null],["2026-12-07T11:47:37.706118+00:00","1564.94",{},null],["2026-12-07T11:47:49.705645+00:00","1656.06",{},null],["2026-12-07T11:48:04.714702+00:00","1746.45",{},null],["2026-12-07T11:48:29.718308+00:00","1929.34",{},null],["2026-12-07T11:48:44.720561+00:00","2035.03",{},null],["2026-12-07T11:48:47.719158+00:00","2058.29",{},null],["2026-12-07T11:49:04.728312+00:00","2137.69",{},null],["2026-12-07T11:49:19.737370+00:00","2180.59",{},null],["2026-12-07T11:49:37.720574+00:00","2256.95",{},null],["2026-12-07T11:49:52.733224+00:00","2295.53",{},null],["2026-12-07T11:50:07.752528+00:00","2296.78",{},null],["2026-12-07T11:50:29.705137+00:00","2072.5",{},null],["2026-12-07T11:50:42.699137+00:00","1482.49",{},null],["2026-12-07T11:50:56.691235+00:00","1121.73",{},null],["2026-12-07T11:51:02.697694+00:00","1120.82",{},null],["2026-12-07T11:51:29.689401+00:00","1203.59",{},null],["2026-12-07T11:51:42.688042+00:00","1434.25",{},null],["2026-12-07T11:51:57.701546+00:00","2073.31",{},null],["2026-12-07T11:52:12.702427+00:00","2557.47",{},null],["2026-12-07T11:52:19.704394+00:00","2690.3",{},null],["2026-12-07T11:52:36.705782+00:00","2854.6",{},null],["2026-12-07T11:52:51.721625+00:00","2904.06",{},null],["2026-12-07T11:53:06.727880+00:00","2939.03",{},null],["2026-12-07T11:53:21.729138+00:00","2957.6",{},null],["2026-12-07T11:53:36.743441+00:00","2916.26",{},null],["2026-12-07T11:53:51.932889+00:00","2880.24",{},null],["2026-12-07T11:54:06.775913+00:00","2852.66",{},null],["2026-12-07T11:54:28.690319+00:00","133.89",{},null],["2026-12-07T11:54:37.692215+00:00","115.01",{},null],["2026-12-07T11:54:47.688405+00:00","109.2",{},null],["2026-12-07T11:55:02.707873+00:00","107.46",{},null],["2026-12-07T11:55:18.690485+00:00","106.66",{},null],["2026-12-07T11:55:33.691408+00:00","107.56",{},null],["2026-12-07T11:55:48.711421+00:00","107.28",{},null],["2026-12-07T11:56:03.733323+00:00","106.29",{},null],["2026-12-07T11:56:18.744954+00:00","106.89",{},null],["2026-12-07T11:56:33.767952+00:00","106.46",{},null],["2026-12-07T11:56:47.691056+00:00","104.62",{},null],["2026-12-07T11:57:02.708144+00:00","105.22",{},null],["2026-12-07T11:57:17.700819+00:00","105.58",{},null],["2026-12-07T11:57:32.712197+00:00","105.97",{},null],["2026-12-07T11:57:47.716280+00:00","105.31",{},null],["2026-12-07T11:58:02.719340+00:00","104.49",{},null],["2026-12-07T11:58:17.730163+00:00","105.23",{},null],["2026-12-07T11:58:32.736729+00:00","103.91",{},null],["2026-12-07T11:58:54.682730+00:00","45.97",{},null],["2026-12-07T11:59:09.688060+00:00","46.38",{},null],["2026-12-07T11:59:24.695221+00:00","45.12",{},null],["2026-12-07T11:59:39.695922+00:00","44.41",{},null],["2026-12-07T11:59:54.697153+00:00","44.91",{},null],["2026-12-07T12:00:09.703253+00:00","44.75",{},null],["2026-12-07T12:00:24.716793+00:00","45.52",{},null],["2026-12-07T12:00:39.717453+00:00","46.55",{},null],["2026-12-07T12:00:54.722620+00:00","45.74",{},null],["2026-12-07T12:01:09.730814+00:00","44.94",{},null],["2026-12-07T12:01:24.730972+00:00","45.26",{},null],["2026-12-07T12:01:39.737761+00:00","45.36",{},null],["2026-12-07T12:01:54.749492+00:00","45.18",{},null],["2026-12-07T12:02:00.079321+00:00","45.49",{},null],["2026-12-07T12:02:15.085475+00:00","46.52",{},null],["2026-12-07T12:02:30.087298+00:00","45.8",{},null],["2026-12-07T12:02:45.098073+00:00","44.56",{},null],["2026-12-07T12:03:00.174811+00:00","44.74",{},null],["2026-12-07T12:03:15.120841+00:00","44.65",{},null],["2026-12-07T12:03:30.130254+00:00","45.05",{},null],["2026-12-07T12:03:45.134754+00:00","45.5",{},null],["2026-12-07T12:04:00.148293+00:00","46.03",{},null],["2026-12-07T12:04:15.157689+00:00","45.53",{},null]],"sensor.compressor_freq_sensor":[["2026-12-05T01:00:55.493823+00:00","0.0",{},null],["2026-12-05T05:48:09.503348+00:00","27.2",{},null],["2026-12-05T05:48:19.507276+00:00","35.2",{},null],["2026-12-05T05:48:39.489455+00:00","52.2",{},null],["2026-12-05T05:48:49.488755+00:00","52.1",{},null],["2026-12-05T05:49:09.497413+00:00","52.1",{},null],["2026-12-05T05:49:19.508713+00:00","52.2",{},null],["2026-12-05T05:49:39.505662+00:00","51.8",{},null],["2026-12-05T05:49:49.494714+00:00","51.9",{},null],["2026-12-05T05:50:09.519487+00:00","51.9",{},null],["2026-12-05T05:50:19.496899+00:00","52.0",{},null],["2026-12-05T05:50:29.498815+00:00","51.9",{},null],["2026-12-05T05:50:49.517148+00:00","51.8",{},null],["2026-12-05T05:51:09.494919+00:00","51.9",{},null],["2026-12-05T05:51:19.483078+00:00","52.2",{},null],["2026-12-05T05:51:39.500319+00:00","52.0",{},null],["2026-12-05T05:51:49.490191+00:00","55.4",{},null],["2026-12-05T05:52:09.501339+00:00","68.7",{},null],["2026-12-05T05:52:19.498314+00:00","71.6",{},null],["2026-12-05T05:52:39.494130+00:00","78.8",{},null],["2026-12-05T05:52:49.498349+00:00","81.1",{},null],["2026-12-05T05:53:09.499264+00:00","85.4",{},null],["2026-12-05T05:53:19.496197+00:00","89.1",{},null],["2026-12-05T05:53:39.498303+00:00","93.1",{},null],["2026-12-05T05:53:49.493461+00:00","92.4",{},null],["2026-12-05T05:54:09.507169+00:00","87.8",{},null],["2026-12-05T05:54:19.505687+00:00","85.7",{},null],["2026-12-05T05:54:39.486589+00:00","84.9",{},null],["2026-12-05T05:54:49.490747+00:00","84.4",{},null],["2026-12-05T05:55:09.490137+00:00","84.6",{},null],["2026-12-05T05:55:19.494270+00:00","85.2",{},null],["2026-12-05T05:55:39.501060+00:00","86.6",{},null],["2026-12-05T05:55:49.501500+00:00","86.7",{},null],["2026-12-05T05:56:09.496578+00:00","87.5",{},null],["2026-12-05T05:56:19.500584+00:00","88.0",{},null],["2026-12-05T05:56:39.475674+00:00","88.2",{},null],["2026-12-05T05:56:49.493326+00:00","88.0",{},null],["2026-12-05T05:57:19.481813+00:00","87.5",{},null],["2026-12-05T05:57:39.498944+00:00","86.9",{},null],["2026-12-05T05:57:49.507665+00:00","86.7",{},null],["2026-12-05T05:58:19.512727+00:00","86.5",{},null],["2026-12-05T05:58:39.476540+00:00","87.7",{},null],["2026-12-05T05:58:49.494215+00:00","87.3",{},null],["2026-12-05T05:59:09.495969+00:00","88.2",{},null],["2026-12-05T05:59:19.496215+00:00","88.6",{},null],["2026-12-05T05:59:39.496469+00:00","88.3",{},null],["2026-12-05T06:00:09.484967+00:00","88.1",{},null],["2026-12-05T06:00:19.497476+00:00","87.9",{},null],["2026-12-05T06:00:39.499519+00:00","87.6",{},null],["2026-12-05T06:01:09.490380+00:00","87.1",{},null],["2026-12-05T06:01:19.500399+00:00","87.2",{},null],["2026-12-05T06:01:39.492987+00:00","88.7",{},null],["2026-12-05T06:01:49.490797+00:00","90.0",{},null],["2026-12-05T06:02:09.489499+00:00","90.4",{},null],["2026-12-05T06:02:39.498245+00:00","90.5",{},null],["2026-12-05T06:02:49.493720+00:00","90.3",{},null],["2026-12-05T06:03:09.487725+00:00","89.9",{},null],["2026-12-05T06:03:19.500739+00:00","89.5",{},null],["2026-12-05T06:03:39.491616+00:00","89.1",{},null],["2026-12-05T06:03:49.501208+00:00","88.5",{},null],["2026-12-05T06:04:09.494717+00:00","89.1",{},null],["2026-12-05T06:04:19.481895+00:00","89.4",{},null],["2026-12-05T06:04:39.496520+00:00","89.7",{},null],["2026-12-05T06:04:49.504949+00:00","91.1",{},null],["2026-12-05T06:05:09.495456+00:00","91.9",{},null],["2026-12-05T06:05:19.500007+00:00","91.8",{},null],["2026-12-05T06:05:29.498752+00:00","92.0",{},null],["2026-12-05T06:05:49.490973+00:00","91.7",{},null],["2026-12-05T06:06:09.521978+00:00","91.2",{},null],["2026-12-05T06:06:19.480328+00:00","91.1",{},null],["2026-12-05T06:06:39.497581+00:00","90.5",{},null],["2026-12-05T06:06:49.500008+00:00","90.6",{},null],["2026-12-05T06:07:09.499648+00:00","90.4",{},null],["2026-12-05T06:07:19.496666+00:00","90.5",{},null],["2026-12-05T06:07:39.491343+00:00","91.3",{},null],["2026-12-05T06:07:49.494879+00:00","91.8",{},null],["2026-12-05T06:08:09.490904+00:00","92.2",{},null],["2026-12-05T06:08:19.507386+00:00","92.7",{},null],["2026-12-05T06:08:39.490015+00:00","92.3",{},null],["2026-12-05T06:08:59.499753+00:00","91.7",{},null],["2026-12-05T06:09:19.502956+00:00","91.2",{},null],["2026-12-05T06:09:39.481260+00:00","91.0",{},null],["2026-12-05T06:09:49.494134+00:00","91.2",{},null],["2026-12-05T06:10:09.496923+00:00","92.2",{},null],["2026-12-05T06:10:39.500107+00:00","92.6",{},null],["2026-12-05T06:10:49.496732+00:00","92.7",{},null],["2026-12-05T06:11:09.496506+00:00","92.7",{},null],["2026-12-05T06:11:19.503180+00:00","92.5",{},null],["2026-12-05T06:11:39.521449+00:00","92.4",{},null],["2026-12-05T06:11:49.507693+00:00","92.2",{},null],["2026-12-05T06:12:09.514120+00:00","92.0",{},null],["2026-12-05T06:12:19.490102+00:00","92.1",{},null],["2026-12-05T06:12:39.499076+00:00","93.7",{},null],["2026-12-05T06:12:49.481986+00:00","93.5",{},null],["2026-12-05T06:13:09.494228+00:00","94.0",{},null],["2026-12-05T06:13:19.499705+00:00","93.9",{},null],["2026-12-05T06:13:39.494527+00:00","93.8",{},null],["2026-12-05T06:13:49.494740+00:00","93.2",{},null],["2026-12-05T06:13:59.559334+00:00","93.4",{},null],["2026-12-05T06:14:19.494920+00:00","92.6",{},null],["2026-12-05T06:14:39.482667+00:00","93.0",{},null],["2026-12-05T06:14:49.491633+00:00","93.5",{},null],["2026-12-05T06:15:09.495638+00:00","94.7",{},null],["2026-12-05T06:15:39.531002+00:00","95.9",{},null],["2026-12-05T06:15:49.494110+00:00","95.0",{},null],["2026-12-05T06:16:09.498239+00:00","95.2",{},null],["2026-12-05T06:16:39.493955+00:00","94.4",{},null],["2026-12-05T06:16:49.492425+00:00","93.6",{},null],["2026-12-05T06:17:09.502151+00:00","92.4",{},null],["2026-12-05T06:17:19.498561+00:00","92.1",{},null],["2026-12-05T06:17:39.487988+00:00","92.8",{},null],["2026-12-05T06:17:49.490603+00:00","93.6",{},null],["2026-12-05T06:18:09.501308+00:00","94.7",{},null],["2026-12-05T06:18:19.526113+00:00","95.8",{},null],["2026-12-05T06:18:29.494364+00:00","96.1",{},null],["2026-12-05T06:18:49.511957+00:00","95.7",{},null],["2026-12-05T06:19:09.498161+00:00","95.7",{},null],["2026-12-05T06:19:19.503740+00:00","94.9",{},null],["2026-12-05T06:19:29.492194+00:00","94.7",{},null],["2026-12-05T06:19:49.496942+00:00","94.3",{},null],["2026-12-05T06:20:09.497510+00:00","94.5",{},null],["2026-12-05T06:20:19.477934+00:00","95.8",{},null],["2026-12-05T06:20:39.497350+00:00","96.8",{},null],["2026-12-05T06:21:09.486866+00:00","96.5",{},null],["2026-12-05T06:21:50.471344+00:00","95.5",{},null],["2026-12-05T06:22:01.642216+00:00","94.4",{},null],["2026-12-05T06:22:22.422368+00:00","94.8",{},null],["2026-12-05T06:22:32.496493+00:00","95.7",{},null],["2026-12-05T06:22:52.485023+00:00","96.9",{},null],["2026-12-05T06:23:02.498131+00:00","97.7",{},null],["2026-12-05T06:23:22.504290+00:00","98.4",{},null],["2026-12-05T06:23:32.498766+00:00","98.2",{},null],["2026-12-05T06:23:52.492876+00:00","97.6",{},null],["2026-12-05T06:24:02.486989+00:00","97.2",{},null],["2026-12-05T06:24:12.496875+00:00","97.1",{},null],["2026-12-05T06:24:32.494212+00:00","96.8",{},null],["2026-12-05T06:24:52.497191+00:00","97.9",{},null],["2026-12-05T06:25:02.487062+00:00","98.5",{},null],["2026-12-05T06:25:22.487462+00:00","100.0",{},null],["2026-12-05T06:25:32.499825+00:00","99.8",{},null],["2026-12-05T06:25:52.494681+00:00","99.4",{},null],["2026-12-05T06:26:02.489370+00:00","98.7",{},null],["2026-12-05T06:26:22.486782+00:00","98.5",{},null],["2026-12-05T06:26:32.504111+00:00","97.8",{},null],["2026-12-05T06:26:52.483674+00:00","97.0",{},null],["2026-12-05T06:27:02.483818+00:00","96.9",{},null],["2026-12-05T06:27:22.490247+00:00","98.2",{},null],["2026-12-05T06:27:32.501822+00:00","98.8",{},null],["2026-12-05T06:27:52.494121+00:00","100.0",{},null],["2026-12-05T06:28:02.515943+00:00","99.9",{},null],["2026-12-05T06:28:22.498193+00:00","99.7",{},null],["2026-12-05T06:28:32.495498+00:00","99.4",{},null],["2026-12-05T06:28:52.488017+00:00","98.1",{},null],["2026-12-05T06:29:02.508717+00:00","97.4",{},null],["2026-12-05T06:29:22.500187+00:00","98.0",{},null],["2026-12-05T06:29:32.503017+00:00","98.7",{},null],["2026-12-05T06:29:52.498683+00:00","99.6",{},null],["2026-12-05T06:30:03.012074+00:00","100.3",{},null],["2026-12-05T06:30:52.490329+00:00","98.8",{},null],["2026-12-05T06:31:02.489534+00:00","98.9",{},null],["2026-12-05T06:31:22.488104+00:00","98.9",{},null],["2026-12-05T06:31:32.503750+00:00","99.8",{},null],["2026-12-05T06:31:52.492482+00:00","101.2",{},null],["2026-12-05T06:32:22.496347+00:00","101.6",{},null],["2026-12-05T06:32:32.495130+00:00","101.3",{},null],["2026-12-05T06:32:52.498317+00:00","100.8",{},null],["2026-12-05T06:33:02.490366+00:00","100.5",{},null],["2026-12-05T06:33:22.496135+00:00","99.5",{},null],["2026-12-05T06:33:32.495959+00:00","99.9",{},null],["2026-12-05T06:33:52.494806+00:00","100.3",{},null],["2026-12-05T06:34:02.488758+00:00","100.5",{},null],["2026-12-05T06:34:22.502858+00:00","100.5",{},null],["2026-12-05T06:34:32.499041+00:00","100.6",{},null],["2026-12-05T06:34:52.466330+00:00","101.0",{},null],["2026-12-05T06:35:02.491024+00:00","100.5",{},null],["2026-12-05T06:35:22.483198+00:00","99.4",{},null],["2026-12-05T06:35:32.500106+00:00","99.1",{},null],["2026-12-05T06:35:52.494545+00:00","99.1",{},null],["2026-12-05T06:36:02.496098+00:00","99.4",{},null],["2026-12-05T06:36:22.473073+00:00","0.0",{},null],["2026-12-05T08:46:14.497511+00:00","30.2",{},null],["2026-12-05T08:46:25.227533+00:00","41.6",{},null],["2026-12-05T08:46:45.501085+00:00","52.0",{},null],["2026-12-05T08:47:15.511940+00:00","51.7",{},null],["2026-12-05T08:47:25.478558+00:00","51.9",{},null],["2026-12-05T08:47:35.501041+00:00","52.0",{},null],["2026-12-05T08:48:15.500119+00:00","51.9",{},null],["2026-12-05T08:48:25.490879+00:00","52.1",{},null],["2026-12-05T08:48:45.494289+00:00","52.1",{},null],["2026-12-05T08:48:55.504828+00:00","55.6",{},null],["2026-12-05T08:49:15.497508+00:00","66.3",{},null],["2026-12-05T08:49:25.486525+00:00","72.8",{},null],["2026-12-05T08:49:45.499306+00:00","80.2",{},null],["2026-12-05T08:49:55.499940+00:00","83.5",{},null],["2026-12-05T08:50:15.496138+00:00","91.5",{},null],["2026-12-05T08:50:25.507349+00:00","94.2",{},null],["2026-12-05T08:50:45.479643+00:00","95.2",{},null],["2026-12-05T08:50:55.505357+00:00","95.7",{},null],["2026-12-05T08:51:15.528144+00:00","93.8",{},null],["2026-12-05T08:51:25.486155+00:00","93.0",{},null],["2026-12-05T08:51:45.493986+00:00","91.9",{},null],["2026-12-05T08:51:55.506644+00:00","91.3",{},null],["2026-12-05T08:52:15.506041+00:00","90.4",{},null],["2026-12-05T08:52:25.495278+00:00","91.5",{},null],["2026-12-05T08:52:45.483207+00:00","93.9",{},null],["2026-12-05T08:52:55.501552+00:00","94.8",{},null],["2026-12-05T08:53:15.498861+00:00","97.5",{},null],["2026-12-05T08:53:25.511788+00:00","97.1",{},null],["2026-12-05T08:53:45.485065+00:00","96.0",{},null],["2026-12-05T08:53:55.488059+00:00","95.3",{},null],["2026-12-05T08:54:15.502443+00:00","94.3",{},null],["2026-12-05T08:54:25.488050+00:00","93.2",{},null],["2026-12-05T08:54:45.488086+00:00","92.0",{},null],["2026-12-05T08:54:55.486497+00:00","91.9",{},null],["2026-12-05T08:55:15.496321+00:00","93.0",{},null],["2026-12-05T08:55:25.501889+00:00","93.7",{},null],["2026-12-05T08:55:45.506812+00:00","94.6",{},null],["2026-12-05T08:55:55.489754+00:00","94.9",{},null],["2026-12-05T08:56:15.501380+00:00","96.2",{},null],["2026-12-05T08:56:25.516167+00:00","96.1",{},null],["2026-12-05T08:56:45.497404+00:00","95.8",{},null],["2026-12-05T08:57:15.505574+00:00","95.0",{},null],["2026-12-05T08:57:45.482245+00:00","94.8",{},null],["2026-12-05T08:57:55.494825+00:00","95.4",{},null],["2026-12-05T08:58:15.510735+00:00","96.7",{},null],["2026-12-05T08:58:25.493518+00:00","97.3",{},null],["2026-12-05T08:58:35.497805+00:00","97.5",{},null],["2026-12-05T08:58:55.508470+00:00","97.6",{},null],["2026-12-05T08:59:05.518633+00:00","97.8",{},null],["2026-12-05T08:59:25.489683+00:00","96.9",{},null],["2026-12-05T08:59:35.505946+00:00","96.3",{},null],["2026-12-05T08:59:55.497976+00:00","96.2",{},null],["2026-12-05T09:00:05.505822+00:00","96.0",{},null],["2026-12-05T09:00:25.494133+00:00","96.4",{},null],["2026-12-05T09:00:45.483566+00:00","97.3",{},null],["2026-12-05T09:00:55.501508+00:00","98.0",{},null],["2026-12-05T09:01:15.509440+00:00","98.7",{},null],["2026-12-05T09:01:25.505393+00:00","98.3",{},null],["2026-12-05T09:01:45.501978+00:00","98.2",{},null],["2026-12-05T09:01:55.509300+00:00","97.4",{},null],["2026-12-05T09:02:15.487132+00:00","96.7",{},null],["2026-12-05T09:02:25.502748+00:00","96.5",{},null],["2026-12-05T09:02:35.500814+00:00","96.3",{},null],["2026-12-05T09:02:55.501984+00:00","97.0",{},null],["2026-12-05T09:03:15.498810+00:00","98.1",{},null],["2026-12-05T09:03:25.484893+00:00","98.7",{},null],["2026-12-05T09:03:45.488657+00:00","100.0",{},null],["2026-12-05T09:03:55.502013+00:00","100.2",{},null],["2026-12-05T09:04:15.501633+00:00","99.5",{},null],["2026-12-05T09:04:25.485116+00:00","99.4",{},null],["2026-12-05T09:04:45.489638+00:00","97.7",{},null],["2026-12-05T09:04:55.510733+00:00","98.0",{},null],["2026-12-05T09:05:15.510028+00:00","96.8",{},null],["2026-12-05T09:05:25.488930+00:00","96.3",{},null],["2026-12-05T09:05:45.495167+00:00","97.3",{},null],["2026-12-05T09:05:55.498658+00:00","97.9",{},null],["2026-12-05T09:06:15.519515+00:00","99.7",{},null],["2026-12-05T09:06:25.487125+00:00","99.8",{},null],["2026-12-05T09:06:45.489267+00:00","100.7",{},null],["2026-12-05T09:06:55.490146+00:00","100.6",{},null],["2026-12-05T09:07:15.518139+00:00","99.7",{},null],["2026-12-05T09:07:25.489869+00:00","99.4",{},null],["2026-12-05T09:07:45.499445+00:00","97.9",{},null],["2026-12-05T09:08:15.519147+00:00","98.6",{},null],["2026-12-05T09:08:25.494352+00:00","98.8",{},null],["2026-12-05T09:08:45.499414+00:00","100.3",{},null],["2026-12-05T09:08:55.501079+00:00","100.8",{},null],["2026-12-05T09:09:15.499822+00:00","101.2",{},null],["2026-12-05T09:09:25.502675+00:00","101.1",{},null],["2026-12-05T09:09:45.492000+00:00","100.9",{},null],["2026-12-05T09:09:55.502565+00:00","100.6",{},null],["2026-12-05T09:10:16.102292+00:00","99.9",{},null],["2026-12-05T09:13:38.187943+00:00","99.9",{},null],["2026-12-05T09:14:17.788790+00:00","104.6",{},null],["2026-12-05T09:14:23.258807+00:00","104.2",{},null],["2026-12-05T09:14:45.660379+00:00","103.4",{},null],["2026-12-05T09:14:55.747589+00:00","102.7",{},null],["2026-12-05T09:15:15.689842+00:00","101.8",{},null],["2026-12-05T09:15:25.659358+00:00","101.5",{},null],["2026-12-05T09:15:45.682716+00:00","102.1",{},null],["2026-12-05T09:15:55.691524+00:00","103.1",{},null],["2026-12-05T09:16:15.803665+00:00","104.1",{},null],["2026-12-05T09:16:25.665293+00:00","104.7",{},null],["2026-12-05T09:16:45.676688+00:00","104.5",{},null],["2026-12-05T09:16:55.813621+00:00","104.2",{},null],["2026-12-05T09:17:15.667539+00:00","102.9",{},null],["2026-12-05T09:17:25.674558+00:00","101.6",{},null],["2026-12-05T09:17:45.659254+00:00","101.6",{},null],["2026-12-05T09:17:55.667498+00:00","101.8",{},null],["2026-12-05T09:18:15.739125+00:00","103.5",{},null],["2026-12-05T09:18:25.669546+00:00","104.4",{},null],["2026-12-05T09:18:45.657478+00:00","105.0",{},null],["2026-12-05T09:18:55.797376+00:00","105.1",{},null],["2026-12-05T09:19:15.691480+00:00","104.7",{},null],["2026-12-05T09:19:25.669694+00:00","103.8",{},null],["2026-12-05T09:19:45.661725+00:00","96.0",{},null],["2026-12-05T09:19:55.654958+00:00","86.2",{},null],["2026-12-05T09:20:15.675226+00:00","66.2",{},null],["2026-12-05T09:20:25.678044+00:00","55.6",{},null],["2026-12-05T09:20:45.661000+00:00","35.4",{},null],["2026-12-05T09:20:55.653430+00:00","25.3",{},null],["2026-12-05T09:21:05.665797+00:00","22.9",{},null],["2026-12-05T09:21:25.667278+00:00","23.0",{},null],["2026-12-05T09:21:45.655070+00:00","23.1",{},null],["2026-12-05T09:21:55.656669+00:00","22.9",{},null],["2026-12-05T09:22:15.683986+00:00","22.9",{},null],["2026-12-05T09:22:25.655530+00:00","23.1",{},null],["2026-12-05T09:22:45.655776+00:00","23.2",{},null],["2026-12-05T09:22:55.661117+00:00","22.6",{},null],["2026-12-05T09:23:15.662659+00:00","22.9",{},null],["2026-12-05T09:23:25.662577+00:00","22.8",{},null],["2026-12-05T09:23:45.663551+00:00","23.1",{},null],["2026-12-05T09:23:55.660116+00:00","22.9",{},null],["2026-12-05T09:24:15.664629+00:00","23.0",{},null],["2026-12-05T09:24:25.655843+00:00","23.2",{},null],["2026-12-05T09:24:45.661507+00:00","22.9",{},null],["2026-12-05T09:25:15.683774+00:00","23.1",{},null],["2026-12-05T09:25:25.661907+00:00","23.0",{},null],["2026-12-05T09:25:46.657945+00:00","22.9",{},null],["2026-12-05T09:29:20.013018+00:00","22.9",{},null],["2026-12-05T09:30:09.589839+00:00","22.8",{},null],["2026-12-05T09:30:20.513427+00:00","23.2",{},null],["2026-12-05T09:30:30.632442+00:00","23.0",{},null],["2026-12-05T09:30:50.490886+00:00","22.9",{},null],["2026-12-05T09:31:11.496515+00:00","23.1",{},null],["2026-12-05T09:31:21.499448+00:00","23.0",{},null],["2026-12-05T09:31:41.497901+00:00","27.1",{},null],["2026-12-05T09:31:51.491492+00:00","37.1",{},null],["2026-12-05T09:32:11.495041+00:00","57.4",{},null],["2026-12-05T09:32:21.495875+00:00","65.1",{},null],["2026-12-05T09:32:31.497991+00:00","65.0",{},null],["2026-12-05T09:32:51.840725+00:00","64.8",{},null],["2026-12-05T09:33:11.498156+00:00","65.0",{},null],["2026-12-05T09:33:21.503870+00:00","68.8",{},null],["2026-12-05T09:33:31.504967+00:00","75.0",{},null],["2026-12-05T09:33:51.508338+00:00","74.9",{},null],["2026-12-05T09:34:11.507749+00:00","75.1",{},null],["2026-12-05T09:34:21.510541+00:00","75.0",{},null],["2026-12-05T09:34:41.504188+00:00","0.0",{},null],["2026-12-05T09:40:51.495441+00:00","17.4",{},null],["2026-12-05T09:41:11.500133+00:00","38.0",{},null],["2026-12-05T09:41:21.503555+00:00","48.2",{},null],["2026-12-05T09:41:41.513525+00:00","52.0",{},null],["2026-12-05T09:42:21.514265+00:00","51.9",{},null],["2026-12-05T09:42:41.504429+00:00","52.0",{},null],["2026-12-05T09:43:01.512643+00:00","51.9",{},null],["2026-12-05T09:43:21.497383+00:00","52.1",{},null],["2026-12-05T09:43:41.487696+00:00","52.3",{},null],["2026-12-05T09:43:51.500863+00:00","51.8",{},null],["2026-12-05T09:44:11.487529+00:00","32.9",{},null],["2026-12-05T09:44:21.494714+00:00","24.9",{},null],["2026-12-05T09:44:41.504844+00:00","23.1",{},null],["2026-12-05T09:44:51.496578+00:00","22.9",{},null],["2026-12-05T09:45:02.665729+00:00","23.0",{},null],["2026-12-05T09:45:23.501300+00:00","22.9",{},null],["2026-12-05T09:45:33.625709+00:00","23.1",{},null],["2026-12-05T09:45:43.527950+00:00","22.9",{},null],["2026-12-05T09:46:23.500055+00:00","23.1",{},null],["2026-12-05T09:46:53.497164+00:00","23.2",{},null],["2026-12-05T09:47:03.509751+00:00","22.9",{},null],["2026-12-05T09:47:23.503225+00:00","23.1",{},null],["2026-12-05T09:47:43.496234+00:00","22.9",{},null],["2026-12-05T09:48:23.491832+00:00","23.0",{},null],["2026-12-05T09:48:33.491018+00:00","22.9",{},null],["2026-12-05T09:48:43.489316+00:00","23.0",{},null],["2026-12-05T09:49:03.497954+00:00","22.7",{},null],["2026-12-05T09:49:23.492059+00:00","22.9",{},null],["2026-12-05T09:49:33.493651+00:00","23.1",{},null],["2026-12-05T09:49:53.485209+00:00","23.0",{},null],["2026-12-05T09:50:03.502378+00:00","22.7",{},null],["2026-12-05T09:50:13.501835+00:00","23.1",{},null],["2026-12-05T09:50:33.682298+00:00","23.0",{},null],["2026-12-05T09:50:53.495087+00:00","23.2",{},null],["2026-12-05T10:51:15.487362+00:00","32.9",{},null],["2026-12-05T10:51:25.489810+00:00","32.7",{},null],["2026-12-05T10:51:45.476961+00:00","32.8",{},null],["2026-12-05T10:52:15.490966+00:00","32.7",{},null],["2026-12-05T10:52:25.480334+00:00","31.7",{},null],["2026-12-05T10:52:45.486117+00:00","31.9",{},null],["2026-12-05T10:53:15.493955+00:00","31.7",{},null],["2026-12-05T10:53:25.492470+00:00","31.8",{},null],["2026-12-05T10:53:45.476431+00:00","31.9",{},null],["2026-12-05T10:53:55.489836+00:00","31.8",{},null],["2026-12-05T10:54:15.589416+00:00","31.7",{},null],["2026-12-05T10:54:25.497274+00:00","31.8",{},null],["2026-12-05T10:54:35.500865+00:00","31.7",{},null],["2026-12-05T10:54:55.519550+00:00","31.8",{},null],["2026-12-05T10:55:15.485036+00:00","30.9",{},null],["2026-12-05T10:55:25.490485+00:00","30.8",{},null],["2026-12-05T10:55:45.494869+00:00","30.9",{},null],["2026-12-05T10:55:55.508605+00:00","30.8",{},null],["2026-12-05T10:56:15.504742+00:00","30.9",{},null],["2026-12-05T10:56:35.472496+00:00","30.8",{},null],["2026-12-05T10:57:15.708502+00:00","29.9",{},null],["2026-12-05T10:57:25.493060+00:00","29.7",{},null],["2026-12-05T10:57:45.491956+00:00","29.8",{},null],["2026-12-05T10:58:15.487434+00:00","29.8",{},null],["2026-12-05T10:58:25.493558+00:00","29.7",{},null],["2026-12-05T10:58:35.496453+00:00","29.8",{},null],["2026-12-05T10:59:15.557141+00:00","29.9",{},null],["2026-12-05T10:59:45.484374+00:00","29.8",{},null],["2026-12-05T10:59:55.560094+00:00","29.6",{},null],["2026-12-05T11:00:15.520530+00:00","28.7",{},null],["2026-12-05T11:00:25.489547+00:00","28.8",{},null],["2026-12-05T11:00:45.485885+00:00","28.8",{},null],["2026-12-05T11:00:55.547645+00:00","28.5",{},null],["2026-12-05T11:01:15.501070+00:00","35.3",{},null],["2026-12-05T11:01:25.501364+00:00","44.2",{},null],["2026-12-05T11:01:45.494354+00:00","56.4",{},null],["2026-12-05T11:01:55.496002+00:00","62.9",{},null],["2026-12-05T11:02:15.496062+00:00","79.9",{},null],["2026-12-05T11:02:25.503440+00:00","84.8",{},null],["2026-12-05T11:02:45.494380+00:00","93.7",{},null],["2026-12-05T11:02:55.487556+00:00","95.1",{},null],["2026-12-05T11:03:15.502266+00:00","95.7",{},null],["2026-12-05T11:03:25.496297+00:00","94.9",{},null],["2026-12-05T11:03:45.495953+00:00","93.3",{},null],["2026-12-05T11:03:55.494519+00:00","91.8",{},null],["2026-12-05T11:04:15.492745+00:00","88.2",{},null],["2026-12-05T11:04:25.492845+00:00","87.3",{},null],["2026-12-05T11:04:45.488486+00:00","85.0",{},null],["2026-12-05T11:04:55.485478+00:00","83.8",{},null],["2026-12-05T11:05:15.496669+00:00","82.4",{},null],["2026-12-05T11:05:25.491060+00:00","81.8",{},null],["2026-12-05T11:05:45.497779+00:00","80.2",{},null],["2026-12-05T11:05:55.496692+00:00","80.7",{},null],["2026-12-05T11:06:15.487976+00:00","80.3",{},null],["2026-12-05T11:06:25.495487+00:00","80.7",{},null],["2026-12-05T11:06:45.505513+00:00","80.6",{},null],["2026-12-05T11:06:55.486217+00:00","80.7",{},null],["2026-12-05T11:07:15.495205+00:00","81.5",{},null],["2026-12-05T11:07:25.495512+00:00","81.8",{},null],["2026-12-05T11:07:45.496187+00:00","82.2",{},null],["2026-12-05T11:07:55.492551+00:00","82.6",{},null],["2026-12-05T11:08:15.496226+00:00","82.8",{},null],["2026-12-05T11:08:25.496496+00:00","82.9",{},null],["2026-12-05T11:08:45.490553+00:00","83.0",{},null],["2026-12-05T11:08:55.485803+00:00","82.5",{},null],["2026-12-05T11:09:15.506903+00:00","82.5",{},null],["2026-12-05T11:09:25.489906+00:00","82.4",{},null],["2026-12-05T11:09:45.491429+00:00","82.4",{},null],["2026-12-05T11:09:55.487729+00:00","82.6",{},null],["2026-12-05T11:10:15.502516+00:00","83.0",{},null],["2026-12-05T11:10:25.497878+00:00","83.1",{},null],["2026-12-05T11:10:45.496584+00:00","82.9",{},null],["2026-12-05T11:10:55.492138+00:00","83.2",{},null],["2026-12-05T11:11:15.481093+00:00","83.2",{},null],["2026-12-05T11:11:45.496054+00:00","83.7",{},null],["2026-12-05T11:12:16.107747+00:00","83.3",{},null],["2026-12-05T11:12:45.497968+00:00","83.4",{},null],["2026-12-05T11:12:55.527033+00:00","83.2",{},null],["2026-12-05T11:13:15.481791+00:00","83.6",{},null],["2026-12-05T11:13:25.498523+00:00","83.8",{},null],["2026-12-05T11:13:45.503064+00:00","83.3",{},null],["2026-12-05T11:13:55.480082+00:00","83.5",{},null],["2026-12-05T11:14:15.491651+00:00","83.2",{},null],["2026-12-05T11:14:25.489720+00:00","83.3",{},null],["2026-12-05T11:14:45.502749+00:00","83.4",{},null],["2026-12-05T11:14:55.485179+00:00","83.8",{},null],["2026-12-05T11:15:15.483342+00:00","83.9",{},null],["2026-12-05T11:15:25.505154+00:00","83.7",{},null],["2026-12-05T11:15:45.500929+00:00","83.8",{},null],["2026-12-05T11:16:15.494183+00:00","84.1",{},null],["2026-12-05T11:16:25.486184+00:00","84.0",{},null],["2026-12-05T11:16:45.489798+00:00","84.3",{},null],["2026-12-05T11:16:55.509518+00:00","84.2",{},null],["2026-12-05T11:17:15.483779+00:00","84.0",{},null],["2026-12-05T11:17:25.497405+00:00","84.4",{},null],["2026-12-05T11:17:45.490676+00:00","84.1",{},null],["2026-12-05T11:17:55.491250+00:00","84.7",{},null],["2026-12-05T11:18:15.486427+00:00","84.8",{},null],["2026-12-05T11:18:25.502503+00:00","84.7",{},null],["2026-12-05T11:18:45.497539+00:00","84.7",{},null],["2026-12-05T11:18:55.492167+00:00","84.3",{},null],["2026-12-05T11:19:25.491595+00:00","83.9",{},null],["2026-12-05T11:19:45.493764+00:00","84.9",{},null],["2026-12-05T11:19:55.482764+00:00","84.6",{},null],["2026-12-05T11:20:15.488894+00:00","84.3",{},null],["2026-12-05T11:20:25.490803+00:00","85.0",{},null],["2026-12-05T11:20:45.496756+00:00","84.9",{},null],["2026-12-05T11:20:55.492940+00:00","84.7",{},null],["2026-12-05T11:21:15.483351+00:00","84.9",{},null],["2026-12-05T11:21:25.497777+00:00","84.7",{},null],["2026-12-05T11:21:45.486896+00:00","84.5",{},null],["2026-12-05T11:21:55.481837+00:00","84.8",{},null],["2026-12-05T11:22:15.504879+00:00","84.6",{},null],["2026-12-05T11:22:25.495574+00:00","84.7",{},null],["2026-12-05T11:22:45.498115+00:00","85.1",{},null],["2026-12-05T11:22:55.498423+00:00","85.2",{},null],["2026-12-05T11:23:05.487462+00:00","85.1",{},null],["2026-12-05T11:23:25.495422+00:00","85.4",{},null],["2026-12-05T11:23:35.490681+00:00","85.0",{},null],["2026-12-05T11:23:55.483732+00:00","84.5",{},null],["2026-12-05T11:24:15.495198+00:00","84.1",{},null],["2026-12-05T11:24:25.496989+00:00","85.0",{},null],["2026-12-05T11:24:45.496891+00:00","84.8",{},null],["2026-12-05T11:24:55.490145+00:00","85.3",{},null],["2026-12-05T11:25:15.484886+00:00","85.4",{},null],["2026-12-05T11:25:45.491310+00:00","85.6",{},null],["2026-12-05T11:25:55.489077+00:00","85.8",{},null],["2026-12-05T11:26:15.504329+00:00","85.4",{},null],["2026-12-05T11:26:25.498712+00:00","85.6",{},null],["2026-12-05T11:26:45.489804+00:00","85.6",{},null],["2026-12-05T11:26:55.491257+00:00","85.1",{},null],["2026-12-05T11:27:15.495910+00:00","85.2",{},null],["2026-12-05T11:27:45.499422+00:00","85.7",{},null],["2026-12-05T11:27:55.498941+00:00","85.8",{},null],["2026-12-05T11:28:15.493115+00:00","85.8",{},null],["2026-12-05T11:28:25.493977+00:00","85.3",{},null],["2026-12-05T11:28:45.479030+00:00","85.9",{},null],["2026-12-05T11:28:55.510397+00:00","85.7",{},null],["2026-12-05T11:29:06.735239+00:00","85.6",{},null],["2026-12-05T11:29:21.900785+00:00","85.5",{},null],["2026-12-05T11:29:41.500432+00:00","85.9",{},null],["2026-12-05T11:30:12.484786+00:00","86.0",{},null],["2026-12-05T11:30:22.497650+00:00","85.9",{},null],["2026-12-05T11:30:42.502297+00:00","86.0",{},null],["2026-12-05T11:30:52.486390+00:00","86.1",{},null],["2026-12-05T11:31:02.506993+00:00","86.2",{},null],["2026-12-05T11:31:22.492905+00:00","86.3",{},null],["2026-12-05T11:31:42.496320+00:00","87.3",{},null],["2026-12-05T11:31:52.486749+00:00","86.9",{},null],["2026-12-05T11:32:12.479992+00:00","86.9",{},null],["2026-12-05T11:32:42.481107+00:00","86.4",{},null],["2026-12-05T11:32:52.486324+00:00","86.8",{},null],["2026-12-05T11:33:32.504020+00:00","86.9",{},null],["2026-12-05T11:33:52.491670+00:00","87.2",{},null],["2026-12-05T11:34:02.495367+00:00","87.1",{},null],["2026-12-05T11:34:22.493496+00:00","87.3",{},null],["2026-12-05T11:34:42.496197+00:00","87.1",{},null],["2026-12-05T11:34:52.497996+00:00","86.9",{},null],["2026-12-05T11:35:12.488909+00:00","87.4",{},null],["2026-12-05T11:35:22.492946+00:00","86.9",{},null],["2026-12-05T11:35:42.483375+00:00","87.7",{},null],["2026-12-05T11:35:52.491840+00:00","86.9",{},null],["2026-12-05T11:36:02.510548+00:00","86.8",{},null],["2026-12-05T11:36:22.504844+00:00","87.1",{},null],["2026-12-05T11:36:32.501372+00:00","87.5",{},null],["2026-12-05T11:36:52.493332+00:00","87.3",{},null],["2026-12-05T11:37:02.457819+00:00","87.6",{},null],["2026-12-05T11:37:22.499354+00:00","87.8",{},null],["2026-12-05T11:37:42.503159+00:00","87.4",{},null],["2026-12-05T11:37:52.486398+00:00","87.1",{},null],["2026-12-05T11:38:12.490409+00:00","0.0",{},null],["2026-12-06T22:25:04.494406+00:00","63.1",{},null],["2026-12-06T22:25:14.488041+00:00","63.0",{},null],["2026-12-06T22:25:34.498572+00:00","63.0",{},null],["2026-12-06T22:25:44.499645+00:00","64.1",{},null],["2026-12-06T22:26:04.487976+00:00","64.0",{},null],["2026-12-06T22:26:24.501227+00:00","64.2",{},null],["2026-12-06T22:26:44.500044+00:00","64.1",{},null],["2026-12-06T22:27:14.490302+00:00","63.9",{},null],["2026-12-06T22:27:34.499022+00:00","64.0",{},null],["2026-12-06T22:27:44.496322+00:00","65.0",{},null],["2026-12-06T22:28:04.496304+00:00","64.9",{},null],["2026-12-06T22:28:14.478878+00:00","65.0",{},null],["2026-12-06T22:28:34.491703+00:00","65.3",{},null],["2026-12-06T22:28:44.497171+00:00","65.0",{},null],["2026-12-06T22:29:04.496761+00:00","64.8",{},null],["2026-12-06T22:29:14.493596+00:00","65.0",{},null],["2026-12-06T22:29:34.507416+00:00","66.1",{},null],["2026-12-06T22:29:44.490551+00:00","66.2",{},null],["2026-12-06T22:30:04.507282+00:00","66.1",{},null],["2026-12-06T22:30:14.500519+00:00","66.2",{},null],["2026-12-06T22:30:34.502868+00:00","66.1",{},null],["2026-12-06T22:30:44.500037+00:00","66.2",{},null],["2026-12-06T22:31:04.483342+00:00","66.0",{},null],["2026-12-06T22:31:14.483513+00:00","65.8",{},null],["2026-12-06T22:31:34.485086+00:00","67.1",{},null],["2026-12-06T22:31:44.497843+00:00","67.2",{},null],["2026-12-06T22:32:05.491156+00:00","67.2",{},null],["2026-12-06T22:32:15.487827+00:00","67.0",{},null],["2026-12-06T22:32:35.485626+00:00","67.2",{},null],["2026-12-06T22:32:45.580468+00:00","66.9",{},null],["2026-12-06T22:33:05.482886+00:00","66.8",{},null],["2026-12-06T22:33:15.507740+00:00","67.0",{},null],["2026-12-06T22:33:35.480654+00:00","67.2",{},null],["2026-12-06T22:33:45.536065+00:00","68.1",{},null],["2026-12-06T22:34:05.478503+00:00","68.2",{},null],["2026-12-06T22:34:15.491357+00:00","68.1",{},null],["2026-12-06T22:34:35.497448+00:00","68.2",{},null],["2026-12-06T22:34:45.492097+00:00","68.4",{},null],["2026-12-06T22:35:05.490808+00:00","78.0",{},null],["2026-12-06T22:35:15.492009+00:00","79.8",{},null],["2026-12-06T22:35:35.491277+00:00","85.5",{},null],["2026-12-06T22:35:45.491841+00:00","87.1",{},null],["2026-12-06T22:36:05.497301+00:00","88.5",{},null],["2026-12-06T22:36:15.501701+00:00","88.9",{},null],["2026-12-06T22:36:25.490644+00:00","89.2",{},null],["2026-12-06T22:36:45.488018+00:00","89.5",{},null],["2026-12-06T22:36:55.517645+00:00","89.0",{},null],["2026-12-06T22:37:15.496297+00:00","89.2",{},null],["2026-12-06T22:37:35.513183+00:00","88.8",{},null],["2026-12-06T22:37:45.488958+00:00","89.0",{},null],["2026-12-06T22:38:05.496969+00:00","88.3",{},null],["2026-12-06T22:38:15.489855+00:00","88.2",{},null],["2026-12-06T22:38:35.487705+00:00","88.5",{},null],["2026-12-06T22:38:45.469842+00:00","88.2",{},null],["2026-12-06T22:38:55.511244+00:00","88.4",{},null],["2026-12-06T22:39:15.515107+00:00","88.7",{},null],["2026-12-06T22:39:35.500392+00:00","88.6",{},null],["2026-12-06T22:39:45.500463+00:00","88.8",{},null],["2026-12-06T22:40:05.487356+00:00","89.1",{},null],["2026-12-06T22:40:35.505837+00:00","89.2",{},null],["2026-12-06T22:40:45.490271+00:00","89.1",{},null],["2026-12-06T22:40:55.486906+00:00","88.8",{},null],["2026-12-06T22:41:15.490374+00:00","89.2",{},null],["2026-12-06T22:41:35.502491+00:00","88.9",{},null],["2026-12-06T22:41:45.488514+00:00","88.7",{},null],["2026-12-06T22:42:05.491442+00:00","89.2",{},null],["2026-12-06T22:42:15.499298+00:00","89.3",{},null],["2026-12-06T22:42:35.492851+00:00","89.6",{},null],["2026-12-06T22:42:45.510596+00:00","89.8",{},null],["2026-12-06T22:42:55.490441+00:00","90.0",{},null],["2026-12-06T22:43:35.500143+00:00","90.1",{},null],["2026-12-06T22:43:45.488051+00:00","89.7",{},null],["2026-12-06T22:44:05.492310+00:00","89.3",{},null],["2026-12-06T22:44:15.495326+00:00","89.5",{},null],["2026-12-06T22:44:35.495567+00:00","89.5",{},null],["2026-12-06T22:44:45.490105+00:00","89.6",{},null],["2026-12-06T22:45:05.495005+00:00","89.9",{},null],["2026-12-06T22:45:15.494805+00:00","90.3",{},null],["2026-12-06T22:45:35.486755+00:00","90.0",{},null],["2026-12-06T22:45:45.495223+00:00","90.2",{},null],["2026-12-06T22:45:55.495830+00:00","90.1",{},null],["2026-12-06T22:46:15.472278+00:00","89.8",{},null],["2026-12-06T22:46:35.486055+00:00","90.3",{},null],["2026-12-06T22:46:45.491965+00:00","90.0",{},null],["2026-12-06T22:47:06.494105+00:00","90.6",{},null],["2026-12-06T22:47:36.495404+00:00","90.5",{},null],["2026-12-06T22:47:46.503888+00:00","90.6",{},null],["2026-12-06T22:48:06.487599+00:00","90.6",{},null],["2026-12-06T22:48:16.493682+00:00","90.5",{},null],["2026-12-06T22:48:36.497284+00:00","90.9",{},null],["2026-12-06T22:48:46.498159+00:00","90.5",{},null],["2026-12-06T22:49:06.497919+00:00","91.1",{},null],["2026-12-06T22:49:16.495030+00:00","91.0",{},null],["2026-12-06T22:49:36.490737+00:00","90.8",{},null],["2026-12-06T22:49:46.489521+00:00","90.7",{},null],["2026-12-06T22:50:06.488889+00:00","91.3",{},null],["2026-12-06T22:50:16.499180+00:00","90.9",{},null],["2026-12-06T22:50:26.499507+00:00","90.6",{},null],["2026-12-06T22:50:46.504347+00:00","91.2",{},null],["2026-12-06T22:51:06.498534+00:00","91.2",{},null],["2026-12-06T22:51:16.492478+00:00","91.3",{},null],["2026-12-06T22:51:26.489887+00:00","91.6",{},null],["2026-12-06T22:51:46.486451+00:00","91.2",{},null],["2026-12-06T22:52:06.495552+00:00","91.0",{},null],["2026-12-06T22:52:16.494805+00:00","91.4",{},null],["2026-12-06T22:52:36.493623+00:00","91.7",{},null],["2026-12-06T22:52:46.494404+00:00","91.4",{},null],["2026-12-06T22:53:06.492823+00:00","91.4",{},null],["2026-12-06T22:53:16.497466+00:00","91.2",{},null],["2026-12-06T22:53:37.199499+00:00","90.6",{},null],["2026-12-06T22:53:47.489837+00:00","91.7",{},null],["2026-12-06T22:53:57.497901+00:00","91.5",{},null],["2026-12-06T22:54:17.489645+00:00","92.1",{},null],["2026-12-06T22:54:27.500673+00:00","92.0",{},null],["2026-12-06T22:54:47.486185+00:00","92.5",{},null],["2026-12-06T22:54:57.486482+00:00","92.2",{},null],["2026-12-06T22:55:17.529344+00:00","92.9",{},null],["2026-12-06T22:55:27.478814+00:00","92.0",{},null],["2026-12-06T22:55:47.484332+00:00","92.0",{},null],["2026-12-06T22:55:57.502037+00:00","92.6",{},null],["2026-12-06T22:56:17.488453+00:00","92.4",{},null],["2026-12-06T22:56:27.500784+00:00","91.8",{},null],["2026-12-06T22:56:47.489832+00:00","91.6",{},null],["2026-12-06T22:56:57.482153+00:00","91.9",{},null],["2026-12-06T22:57:17.486544+00:00","93.0",{},null],["2026-12-06T22:57:27.489635+00:00","93.1",{},null],["2026-12-06T22:57:47.501431+00:00","93.3",{},null],["2026-12-06T22:58:17.495401+00:00","93.2",{},null],["2026-12-06T22:58:27.504190+00:00","92.9",{},null],["2026-12-06T22:58:47.473966+00:00","93.0",{},null],["2026-12-06T22:58:57.475608+00:00","93.1",{},null],["2026-12-06T22:59:32.494481+00:00","93.0",{},null],["2026-12-06T22:59:42.491534+00:00","92.1",{},null],["2026-12-06T23:00:05.742215+00:00","93.5",{},null],["2026-12-06T23:00:15.503115+00:00","93.6",{},null],["2026-12-06T23:00:35.486446+00:00","93.2",{},null],["2026-12-06T23:00:45.488433+00:00","93.6",{},null],["2026-12-06T23:01:05.490362+00:00","93.1",{},null],["2026-12-06T23:01:15.492637+00:00","93.3",{},null],["2026-12-06T23:01:35.491245+00:00","92.6",{},null],["2026-12-06T23:01:45.489954+00:00","92.8",{},null],["2026-12-06T23:02:05.491352+00:00","92.9",{},null],["2026-12-06T23:02:15.497841+00:00","93.2",{},null],["2026-12-06T23:02:35.492941+00:00","93.5",{},null],["2026-12-06T23:02:45.490437+00:00","93.4",{},null],["2026-12-06T23:03:05.483757+00:00","94.4",{},null],["2026-12-06T23:03:15.496666+00:00","94.2",{},null],["2026-12-06T23:03:35.490034+00:00","94.1",{},null],["2026-12-06T23:04:05.488881+00:00","94.1",{},null],["2026-12-06T23:04:15.492775+00:00","93.6",{},null],["2026-12-06T23:04:35.496817+00:00","93.5",{},null],["2026-12-06T23:04:45.498383+00:00","93.8",{},null],["2026-12-06T23:05:05.491477+00:00","94.0",{},null],["2026-12-06T23:05:15.493010+00:00","94.3",{},null],["2026-12-06T23:05:35.487614+00:00","94.2",{},null],["2026-12-06T23:06:05.490960+00:00","94.8",{},null],["2026-12-06T23:06:15.485837+00:00","94.3",{},null],["2026-12-06T23:06:35.498327+00:00","94.5",{},null],["2026-12-06T23:06:45.487062+00:00","94.0",{},null],["2026-12-06T23:07:05.494061+00:00","94.6",{},null],["2026-12-06T23:07:15.497611+00:00","94.5",{},null],["2026-12-06T23:07:35.496532+00:00","94.3",{},null],["2026-12-06T23:07:45.493539+00:00","94.6",{},null],["2026-12-06T23:08:05.494557+00:00","94.7",{},null],["2026-12-06T23:08:25.490638+00:00","95.2",{},null],["2026-12-06T23:08:46.492452+00:00","95.4",{},null],["2026-12-06T23:09:06.481081+00:00","95.4",{},null],["2026-12-06T23:09:16.503322+00:00","95.5",{},null],["2026-12-06T23:09:36.501160+00:00","94.8",{},null],["2026-12-06T23:09:46.485425+00:00","95.2",{},null],["2026-12-06T23:10:06.503948+00:00","95.2",{},null],["2026-12-06T23:10:16.496156+00:00","95.6",{},null],["2026-12-06T23:10:26.507807+00:00","95.5",{},null],["2026-12-06T23:10:46.493239+00:00","95.4",{},null],["2026-12-06T23:11:06.489428+00:00","96.2",{},null],["2026-12-06T23:11:16.491861+00:00","95.5",{},null],["2026-12-06T23:11:36.497238+00:00","95.6",{},null],["2026-12-06T23:11:46.483486+00:00","96.0",{},null],["2026-12-06T23:12:16.487304+00:00","96.3",{},null],["2026-12-06T23:12:36.489708+00:00","96.2",{},null],["2026-12-06T23:12:46.489618+00:00","96.4",{},null],["2026-12-06T23:13:06.511395+00:00","96.9",{},null],["2026-12-06T23:13:16.488869+00:00","96.5",{},null],["2026-12-06T23:13:36.493691+00:00","96.9",{},null],["2026-12-06T23:13:46.486691+00:00","96.6",{},null],["2026-12-06T23:13:56.519403+00:00","0.0",{},null],["2026-12-07T01:45:34.503766+00:00","0.0",{},null],["2026-12-07T11:42:39.467195+00:00","0.0",{},null],["2026-12-07T11:43:14.010856+00:00","52.6",{},null],["2026-12-07T11:43:22.341583+00:00","51.6",{},null],["2026-12-07T11:43:44.813396+00:00","49.7",{},null],["2026-12-07T11:43:55.194320+00:00","48.6",{},null],["2026-12-07T11:44:05.213550+00:00","47.7",{},null],["2026-12-07T11:44:25.165279+00:00","45.5",{},null],["2026-12-07T11:44:35.157008+00:00","46.9",{},null],["2026-12-07T11:44:55.185930+00:00","65.0",{},null],["2026-12-07T11:45:05.166470+00:00","65.1",{},null],["2026-12-07T11:45:25.165240+00:00","64.9",{},null],["2026-12-07T11:45:35.161757+00:00","65.0",{},null],["2026-12-07T11:45:55.162657+00:00","65.0",{},null],["2026-12-07T11:46:25.175281+00:00","75.0",{},null],["2026-12-07T11:47:25.159740+00:00","74.8",{},null],["2026-12-07T11:47:35.269929+00:00","75.1",{},null],["2026-12-07T11:47:55.165699+00:00","75.2",{},null],["2026-12-07T11:48:05.199400+00:00","75.0",{},null],["2026-12-07T11:48:36.797100+00:00","74.8",{},null],["2026-12-07T11:48:56.165685+00:00","75.0",{},null],["2026-12-07T11:49:06.169493+00:00","74.9",{},null],["2026-12-07T11:49:26.167655+00:00","75.0",{},null],["2026-12-07T11:49:36.170268+00:00","75.1",{},null],["2026-12-07T11:49:56.169372+00:00","75.0",{},null],["2026-12-07T11:50:36.167954+00:00","74.9",{},null],["2026-12-07T11:50:56.174241+00:00","54.4",{},null],["2026-12-07T11:51:06.169340+00:00","52.0",{},null],["2026-12-07T11:51:26.171200+00:00","52.1",{},null],["2026-12-07T11:51:36.169175+00:00","58.0",{},null],["2026-12-07T11:51:56.179069+00:00","71.8",{},null],["2026-12-07T11:52:06.172300+00:00","78.9",{},null],["2026-12-07T11:52:26.167857+00:00","87.5",{},null],["2026-12-07T11:52:36.171361+00:00","89.4",{},null],["2026-12-07T11:52:56.169418+00:00","92.4",{},null],["2026-12-07T11:53:06.189759+00:00","92.7",{},null],["2026-12-07T11:53:26.169191+00:00","93.0",{},null],["2026-12-07T11:53:36.175582+00:00","93.6",{},null],["2026-12-07T11:53:46.191314+00:00","93.2",{},null],["2026-12-07T11:54:06.188173+00:00","92.1",{},null],["2026-12-07T11:54:26.172673+00:00","0.0",{},null]]}}
diff --git a/dev/audit/harnesses/r11_d12_idle_floor.py b/dev/audit/harnesses/r11_d12_idle_floor.py
new file mode 100644
index 0000000000..a5491ccf13
--- /dev/null
+++ b/dev/audit/harnesses/r11_d12_idle_floor.py
@@ -0,0 +1,88 @@
+"""R11-D12-idle-floor: an idle meter reading above ``RUNNING_FLOOR_KW`` through
+``draw_range``'s classifier on each control surface, measured on one tree.
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/r11_d12_idle_floor.py
+
+Synthetic; no private data. Survey gap G5 of the round-11 D12 survey. One
+install per row of the combination matrix: control surface x idle draw x
+power meter. Each folds a day of 48 half-hour intervals through
+``draw_range.fold``: 24 the plan asked nothing of, metered at the idle draw,
+then 24 the plan asked 1.5 kW of space whose meter still read the idle draw
+(the pump's own controller holding the compressor off). The flow-set-point
+surface holds its command at the gate while nothing is asked and at mid range
+while space is asked; every other surface has no flow command. Each surface is
+an entry configuration, and where ``Span`` carries ``plan_idle`` it is the
+coordinator's own reading, ``not thermal_model.flow_setpoint_driven(config)``;
+a tree without it takes the gate rule alone. ``power``: a flow set-point the
+arbiter only observes (duty mode ``observe``), so no write commands the draw.
+
+Printed per row: the learned idle draw (``DrawRange.idle_kw``), the space draw
+booked for one idle reading (``space_draw_kw``, ``-`` with no meter), and the window's running samples
+and how many of them ``_evidence`` keeps. A row whose idle reading is classed
+running books the idle draw and keeps its samples. Null controls: an idle draw
+of 0.15 kW books 0.0 and keeps nothing on every surface, and with no meter
+nothing is learned or kept anywhere. Exits 1 where a null control fails.
+"""
+from __future__ import annotations
+
+import sys
+from types import SimpleNamespace
+
+from heatpump_optimizer import const as c
+from heatpump_optimizer import draw_range as dr
+from heatpump_optimizer.pump_arbiter import FlowCommand
+from heatpump_optimizer.thermal_model import flow_setpoint_driven
+
+PARAMS = SimpleNamespace(min_electrical_power=0.8, max_electrical_power=3.0)
+GATE = FlowCommand(25.0, 25.0, 55.0)
+MID = FlowCommand(40.0, 25.0, 55.0)
+_CONTROL = {c.CONF_PUMP_DUTY_MODE: "control"}
+SURFACES = {
+    "switch": {**_CONTROL, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"},
+    "space_setpoint": {**_CONTROL, c.CONF_SPACE_SETPOINT_ENTITY: "climate.hp", c.CONF_SPACE_SETPOINT_UNIT: "indoor"},
+    "heat_curve": {**_CONTROL, c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve"},
+    "frequency": {**_CONTROL, c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: "control",
+                  c.CONF_SPACE_SETPOINT_ENTITY: "number.flow", c.CONF_SPACE_SETPOINT_UNIT: "flow"},
+    "power": {c.CONF_PUMP_DUTY_MODE: "observe", c.CONF_SPACE_SETPOINT_ENTITY: "number.flow",
+              c.CONF_SPACE_SETPOINT_UNIT: "flow"},
+    "flow_setpoint": {**_CONTROL, c.CONF_SPACE_SETPOINT_ENTITY: "number.flow", c.CONF_SPACE_SETPOINT_UNIT: "flow"},
+}
+HALF_HOUR_S = 1800.0
+
+
+def run(surface: str, idle_kw: float, metered: bool) -> tuple:
+    draw = dr.DrawRange()
+    flow = flow_setpoint_driven(SURFACES[surface])
+    extra = {"plan_idle": not flow} if "plan_idle" in dr.Span._fields else {}
+    for i in range(48):
+        asked = 0.0 if i < 24 else 1.5
+        command = (GATE if asked == 0.0 else MID) if flow else None
+        dr.fold(
+            draw, idle_kw if metered else None, (asked, 0.0), PARAMS,
+            frozen=False, distorted=False, defrost=False, command=command,
+            span=dr.Span(i * HALF_HOUR_S, (i + 1) * HALF_HOUR_S, **extra),
+        )
+    booked = dr.space_draw_kw(draw, idle_kw if metered else None, (1.0, 0.0), shared=False, space_served=True)
+    return draw.idle_kw(), booked, len(draw.samples), len(draw._evidence())
+
+
+def main() -> int:
+    print("surface         idle_kw meter  learned_idle  booked_kw  samples  evidence")
+    ok = True
+    for surface in SURFACES:
+        for idle_kw in (0.15, 0.40):
+            for metered in (True, False):
+                learned, booked, samples, evidence = run(surface, idle_kw, metered)
+                print(f"{surface:15s} {idle_kw:7.2f} {str(metered):6s} {str(learned):13s} "
+                      f"{'-' if booked is None else f'{booked:.2f}':>9s} {samples:8d} {evidence:9d}")
+                if idle_kw == 0.15 and metered and (booked != 0.0 or evidence):
+                    ok = False
+                if not metered and (learned is not None or samples or booked is not None):
+                    ok = False
+    print("null controls: PASS" if ok else "null controls: FAIL")
+    return 0 if ok else 1
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/r11_flow_meter_house_nsub.py b/dev/audit/harnesses/r11_flow_meter_house_nsub.py
new file mode 100644
index 0000000000..a7a9bbcdbc
--- /dev/null
+++ b/dev/audit/harnesses/r11_flow_meter_house_nsub.py
@@ -0,0 +1,92 @@
+#!/usr/bin/env python3
+"""The house meter's metered step on subdivided valved steps (note dr-nsub).
+
+R11-OWNER-FLOW-METER-HEAT-P2's cost and error harness: the fixer's probe at
+handoff-wip 9ef39e8f35 (BLOCKED.md), extended to drive the production
+``simulate_step(house_heat_kw=...)`` and to time a pass. A single-zone
+throttled step behind a buffer of 10/35/100/300 L (n_sub 26/8/3/1) on one
+opening state; the metered kW is f times the unforced emitter mean, f in
+{0.5, 0.8, 1.2, 1.5}. Run from a worktree root, at the base and the head:
+
+    PYTHONPATH=tests/hastub:custom_components \
+        python3 dev/audit/harnesses/r11_flow_meter_house_nsub.py
+
+Columns: buffer L, n_sub, f, the relative error of the published delivered
+mean against the metered kW with the correction cap at 0 (one forced pass,
+the approved note's shape) and at the production cap, the passes run, the
+not-converged flag and the shortfall kW. A base without the house keyword
+prints ``NO-KEYWORD`` and exits 0 (nothing to measure there). The null
+control is the 300 L row: n_sub 1, both arms +0.0000.
+
+``PASS_US`` is the least of 7 medians of 2000 unforced 10 L steps (n_sub 26),
+printed at both ends; a metered step costs at most ``passes`` of them.
+"""
+from __future__ import annotations
+
+import inspect
+import statistics
+import sys
+import time
+
+from heatpump_optimizer import thermal_model as tm
+from heatpump_optimizer import valve_store
+
+DT = 0.25
+
+
+def model(vol: float):
+    p = tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=vol)
+    m = tm.ThermalModel(p)
+    s = tm.ThermalState(room_temperature=20.0, slab_temperature=24.0,
+                        outdoor_temperature=0.0, buffer_tank_temperature=45.0)
+    return m, s
+
+
+def run(vol: float, f: float, cap: int):
+    m, s = model(vol)
+    n = m._substeps_and_loss(0.0, 0.0, DT)[0]
+    m.simulate_step(s, 1.0, 0.0)
+    house = m._step_emitter_kwh / DT * f
+    saved = valve_store.METERED_CORRECTIONS
+    valve_store.METERED_CORRECTIONS = cap
+    try:
+        m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
+    finally:
+        valve_store.METERED_CORRECTIONS = saved
+    got = m._step_emitter_kwh / DT
+    o = m._step_house
+    return n, got / house - 1, o.passes, o.unconverged, o.shortfall_kw
+
+
+def pass_us() -> float:
+    """The least of 7 medians of 2000 unforced 10 L steps, microseconds."""
+    m, s = model(10)
+    medians = []
+    for _ in range(7):
+        times = []
+        for _ in range(2000):
+            t0 = time.perf_counter()
+            m.simulate_step(s, 1.0, 0.0)
+            times.append(time.perf_counter() - t0)
+        medians.append(statistics.median(times))
+    return min(medians) * 1e6
+
+
+def main() -> int:
+    print(f"PASS_US {pass_us():.0f}")
+    if "house_heat_kw" not in inspect.signature(tm.ThermalModel.simulate_step).parameters:
+        print("NO-KEYWORD: this tree's simulate_step takes no house_heat_kw")
+        return 0
+    cap = valve_store.METERED_CORRECTIONS
+    print(f"cap {cap}")
+    print("vol n_sub f err_single err_iter passes unconverged shortfall_kw")
+    for vol in (10, 35, 100, 300):
+        for f in (0.5, 0.8, 1.2, 1.5):
+            n, e0, _, _, _ = run(vol, f, 0)
+            _, e, passes, unconv, short = run(vol, f, cap)
+            print(f"RESULT {vol} {n} {f} {e0:+.4f} {e:+.4f} {passes} {int(unconv)} {short:+.4f}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/r11_nightly_gate_block.py b/dev/audit/harnesses/r11_nightly_gate_block.py
new file mode 100644
index 0000000000..371d7733a3
--- /dev/null
+++ b/dev/audit/harnesses/r11_nightly_gate_block.py
@@ -0,0 +1,78 @@
+#!/usr/bin/env python3
+"""Run tests/entities.py's nightly-gate and drain-plan checks alone, exit 1 on a red.
+
+    python3 dev/audit/harnesses/r11_nightly_gate_block.py [gate|drain|plan|total]...
+
+entities.py runs every check in one process for tens of minutes; a mutant of
+tools/ci/nightly_gate.py or of the drain plan in tests/mutation_table.py needs
+only the block pinning it. Each block is executed verbatim from entities.py,
+from its opening comment line to the close of its last `R.check(`, after the
+names it reads from earlier blocks (the nightly reporter's four-state
+fixtures, the drain fixtures' `_dp_site`) are built by executing those blocks
+verbatim too -- so the checks read the production symbols and nothing here
+restates them. Default: every block. Exit status: 1 when any check failed,
+or a block raised before its check.
+"""
+from __future__ import annotations
+
+import importlib.util as _importlib_util
+import json  # noqa: F401 -- the blocks read it
+import re  # noqa: F401
+import subprocess  # noqa: F401
+import sys
+import tempfile as _tempfile  # noqa: F401
+from datetime import UTC, datetime  # noqa: F401
+from pathlib import Path  # noqa: F401
+
+sys.path[:0] = ["tests", "tests/hastub"]
+import mutation_table as _mut  # noqa: E402,F401
+import nightly_status as _nstatus  # noqa: E402,F401
+from throwaway_git import throwaway_git_init  # noqa: E402,F401 -- entities.py's import
+
+SRC = Path("tests/entities.py").read_text()
+BLOCKS = {
+    "gate": ("# The nightly change gate (owner order", 5),
+    "drain": ("# --drain (R9 F10.5)", 1),
+    "plan": ("# The drain plan (R11-CI-MUTATION-BUDGET)", 1),
+    "total": ("# The one-way total (carry of 2026-12-05)", 1),
+}
+PRELUDE = ("# --- the four states", "_dp_site = lambda anchor, file, line:")
+
+
+class _R:
+    failed = 0
+
+    def check(self, name, ok, detail=""):
+        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
+        self.failed += not ok
+
+
+R = _R()
+
+
+def _span(start: str, checks: int) -> str:
+    s = SRC.rindex("\n", 0, SRC.index(start)) + 1
+    e = s
+    for _ in range(checks):
+        e = SRC.index("\n)\n", SRC.index("R.check(", e)) + 3
+    return SRC[s:e]
+
+
+def main(argv: list[str]) -> int:
+    s = SRC.index('_ng_spec = _cig_util.spec_from_file_location(')
+    exec("import importlib.util as _cig_util\n"  # noqa: S102 -- the tree's own import
+         + SRC[s:SRC.index("_ng_spec.loader.exec_module(_ng)\n", s) + 33], globals())
+    exec(_span(PRELUDE[0], 1), globals())  # noqa: S102 -- the tree's own checks
+    s = SRC.index(PRELUDE[1])
+    exec(SRC[s:SRC.index("}\n", s) + 2], globals())  # noqa: S102
+    for name in argv or list(BLOCKS):
+        try:
+            exec(_span(*BLOCKS[name]), globals())  # noqa: S102
+        except Exception as exc:  # noqa: BLE001 -- a raise is a red block
+            print(f"FAIL {name}: {type(exc).__name__}: {exc}")
+            R.failed += 1
+    return 1 if R.failed else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/harnesses/r11_nightly_gate_replay.py b/dev/audit/harnesses/r11_nightly_gate_replay.py
new file mode 100644
index 0000000000..d326345f34
--- /dev/null
+++ b/dev/audit/harnesses/r11_nightly_gate_replay.py
@@ -0,0 +1,52 @@
+#!/usr/bin/env python3
+"""What tools/ci/nightly_gate.py would have run on past nights, and how much
+of the tree each lane's closure covers.
+
+    python3 dev/audit/harnesses/r11_nightly_gate_replay.py SHA... [--partition]
+
+Each SHA is one scheduled nightly's head, oldest first (from `gh api
+repos/<owner>/<repo>/actions/workflows/nightly.yml/runs?event=schedule`,
+reversed). The rule: night 1 has no record and runs every lane; each later
+night is `decide`d against the record `new_record` wrote after the night
+before as if it was green, the Home Assistant version held fixed, with this
+checkout's lane closures (`all_paths`) and git's diff between the two shas.
+Prints each night's lanes and the total against five lanes a night.
+`--partition` prints how many tracked files reach each lane set, `()` being
+the files no lane reads, so a change there runs nothing.
+"""
+from __future__ import annotations
+
+import subprocess
+import sys
+from collections import Counter
+
+sys.path.insert(0, "tools/ci")
+import nightly_gate as g  # noqa: E402
+
+
+def main(argv: list[str]) -> int:
+    paths = g.all_paths()
+    if "--partition" in argv:
+        files = subprocess.run(["git", "ls-files"], capture_output=True,
+                               text=True).stdout.split()
+        parts = Counter(tuple(l for l in g.LANES if g.touches([f], paths[l]))
+                        for f in files)
+        for lanes, n in parts.most_common():
+            print(n, lanes)
+        print(f"tracked {len(files)}")
+        argv = [a for a in argv if a != "--partition"]
+    record, total = None, 0
+    for sha in argv:
+        decision, unchanged = g.decide(record, sha, "fixed",
+                                       lambda base: g.git_changed(base, sha), paths)
+        ran = [lane for lane, (go, _) in decision.items() if go]
+        total += len(ran)
+        print(sha[:10], "UNCHANGED" if unchanged else "", len(ran), ran)
+        record = g.new_record(record, sha, "fixed", "replay", ran)
+    if argv:
+        print(f"nights {len(argv)}: lanes run {total} of {len(g.LANES) * len(argv)}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/harnesses/r11_owner_flow_meter_house.py b/dev/audit/harnesses/r11_owner_flow_meter_house.py
new file mode 100644
index 0000000000..beaf856c7d
--- /dev/null
+++ b/dev/audit/harnesses/r11_owner_flow_meter_house.py
@@ -0,0 +1,161 @@
+"""R11-OWNER-FLOW-METER-HEAT, item (d): does a house-circuit meter after the valve help the house learner?
+
+Ported by R11-OWNER-FLOW-METER-HEAT-P2's fixer from the design branch's
+prototype (acd3d9156f) onto the production keyword: the truth plant's meter
+reads ``ThermalModel._step_emitter_kwh`` and the ``house`` arms pass it as
+``simulate_step(house_heat_kw=...)`` (``valve_store.metered_step``). The
+prototype's ``house_flat`` arm (the losing alternative) has no production
+path and is dropped. A tree without the keyword prints ``NO-KEYWORD`` for the
+house arms, so the base reads the ``hp`` arm alone.
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/r11_owner_flow_meter_house.py [--passes N]
+
+Synthetic installs only; no private data. 
+
+A replay of the house heat-loss fold (``fabric_learning.fold_house_heat_loss``
+on ``ThermalModel.simulate_step``), shaped as the coordinator runs it: each
+15-minute interval the learner's model is replayed from the observed state
+(room, upper and lower floors, buffer and wood tank are probes; the slab is
+unsensed, so the learner carries its own replayed slab, as
+``_propagated_slab`` does), the residual is the fitted zone's observed minus
+predicted temperature (``learned_zone_temperature``), and the scale folds.
+Plant: 0 degC outdoor, the pump on for one hour and off the next, 6 kW of
+heat while on; 192 steps per pass, the scale carried across passes.
+
+The truth plant is the same model at perturbed parameters. Arms (what the
+learner's replay is given):
+
+* ``hp``    -- the heat-pump-loop meter: ``measured_heat_kw`` = the pump's heat
+  (P1's input, entering at the store).
+* ``house`` -- both meters: the pump's heat at the store, and the house meter's
+  interval heat at the emitter node (production ``house_heat_kw``).
+* ``house_only`` -- the house meter without a heat-pump-loop meter: the pump's
+  heat at the store is the model's own inference (``measured_heat_kw`` None).
+
+Rows: R2 single-zone, 200 L buffer behind a manual valve (no secondary
+source); R3 two-zone, 200 L buffer plus a 500 L wood tank behind a 4-way
+valve (the owner's topology). A direct plant without buffer or valve is not
+a row: both meters read the same water there, nothing enters between them.
+
+Perturbations of the truth plant: P0 none (null control), PC true scale 1.3
+(positive control), U02/U10 0.2 / 1.0 kW of water-borne heat into the store
+the learner is not told of (R2: an immersion element or solar coil in the
+buffer; R3: the wood fire into the wood tank), SLAB slab transfer x1.2, EDT
+emitter design flow-to-zone difference x1.3.
+
+Printed per row, perturbation and arm: ``RESULT row pert arm scale=<s>
+bias=<%>``, bias the converged scale (the last pass's mean) against the true
+scale, in percent. At a tree with the keyword the run is void unless P0 reads 0.00 and PC +30.00 (as
+scale 1.30) on the ``house`` arm of every row; exit 2 then.
+"""
+from __future__ import annotations
+
+import argparse
+import inspect
+import sys
+
+import numpy as np
+
+from heatpump_optimizer import thermal_model as tm
+from heatpump_optimizer.fabric_learning import fold_house_heat_loss, learned_zone_temperature
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
+from profiles import house
+
+DT = 0.25
+STEPS = 192
+OUTDOOR = 0.0
+PUMP_HEAT_KW = 6.0
+PUMP_ELEC_KW = 2.0
+
+ROWS = {
+    "R2": dict(two_zone=False, over=dict(
+        buffer_tank_volume=200.0, mixing_valve_mode="manual")),
+    "R3": dict(two_zone=True, over=dict(
+        buffer_tank_volume=200.0, mixing_valve_mode="manual",
+        wood_furnace_enabled=True, wood_tank_volume=500.0,
+        topology_layout="two_tank_4way")),
+}
+PERTS = {
+    "P0": {}, "PC": {"scale": 1.3}, "U02": {"unseen": 0.2}, "U10": {"unseen": 1.0},
+    "SLAB": {"slab": 1.2}, "EDT": {"edt": 1.3},
+}
+
+HAS_KEYWORD = "house_heat_kw" in inspect.signature(ThermalModel.simulate_step).parameters
+
+
+def _params(row: dict, pert: dict, truth: bool) -> ThermalParameters:
+    cfg = house(two_zone=row["two_zone"], dhw=False, **row["over"])
+    p = ThermalParameters.from_config(cfg)
+    p.dhw_enabled = False
+    if truth:
+        p.house_heat_loss_scale = pert.get("scale", 1.0)
+        p.slab_heat_transfer *= pert.get("slab", 1.0)
+        p.emitter_design_delta_t *= pert.get("edt", 1.0)
+    return p
+
+
+def run(row_key: str, pert_key: str, arm: str, passes: int) -> float:
+    row, pert = ROWS[row_key], PERTS[pert_key]
+    pt = _params(row, pert, truth=True)
+    pl = _params(row, pert, truth=False)
+    truth, learner = ThermalModel(pt), ThermalModel(pl)
+    two_tank = pt.two_tank_modelled
+    state = ThermalState(
+        room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=OUTDOOR,
+        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
+        buffer_tank_temperature=40.0, dhw_charge_under_way=False,
+        wood_tank_temperature=50.0 if two_tank else None)
+    est_slab = state.slab_temperature
+    scale, last = 1.0, []
+    for n in range(passes):
+        for i in range(STEPS):
+            on = (i // 4) % 2 == 0
+            q_hp = PUMP_HEAT_KW if on else 0.0
+            elec = PUMP_ELEC_KW if on else 0.0
+            nxt = truth.simulate_step(
+                state, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_hp,
+                external_heat_kw=pert.get("unseen", 0.0))
+            pl.house_heat_loss_scale = scale
+            observed = tm._copy_state_with(state, slab_temperature=est_slab)
+            q_in = None if arm == "house_only" else q_hp
+            house_kw = {} if arm == "hp" else {"house_heat_kw": truth._step_emitter_kwh / DT}
+            pred = learner.simulate_step(
+                observed, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_in, **house_kw)
+            est_slab = float(pred.slab_temperature)
+            residual = learned_zone_temperature(nxt, pl) - learned_zone_temperature(pred, pl)
+            delta_t = learned_zone_temperature(state, pl) - OUTDOOR
+            step = fold_house_heat_loss(scale, pl, residual, delta_t, DT)
+            if step is not None:
+                scale = float(np.clip(step[1], 0.1, 5.0))
+            if n == passes - 1:
+                last.append(scale)
+            state = nxt
+    return float(np.mean(last))
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--passes", type=int, default=10)
+    args = ap.parse_args()
+    void = False
+    for row_key in ROWS:
+        for pert_key, pert in PERTS.items():
+            truth_scale = pert.get("scale", 1.0)
+            for arm in ("hp", "house", "house_only"):
+                if arm != "hp" and not HAS_KEYWORD:
+                    print(f"RESULT {row_key} {pert_key} {arm} NO-KEYWORD")
+                    continue
+                s = run(row_key, pert_key, arm, args.passes)
+                bias = (s / truth_scale - 1.0) * 100.0
+                print(f"RESULT {row_key} {pert_key} {arm} scale={s:.4f} bias={bias:+.2f}")
+                if HAS_KEYWORD and arm == "house" and pert_key in ("P0", "PC") and abs(bias) >= 0.005:
+                    void = True
+    if void:
+        print("VOID: a control on the house arm did not read exact", file=sys.stderr)
+        return 2
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/r11_owner_wood_cost_saving.py b/dev/audit/harnesses/r11_owner_wood_cost_saving.py
new file mode 100644
index 0000000000..dab58188af
--- /dev/null
+++ b/dev/audit/harnesses/r11_owner_wood_cost_saving.py
@@ -0,0 +1,239 @@
+#!/usr/bin/env python3
+"""R11-OWNER-WOOD-COST-SAVING: firewood's estimated cost against the saving.
+
+    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py
+
+Owner ruling 2026-12-02: the saving subtracts the modelled wood heat times the
+configured firewood price per kWh. Three arms, each printing ``RESULT`` lines
+and exiting non-zero on a failed assertion:
+
+* ``plan``: the planned saving of a six-hour solve with a two-hour fading burn
+  falls by price x the burn's kWh; doubling the price doubles the drop; no
+  burn, no drop; the plan (schedules, objective) never moves. Also the
+  what-if (``simulate_wood_slots``): its slots' kWh at the configured price
+  per kWh against its own ``wood_sek``.
+* ``ledger``: a synthetic burn's free-heat trace settled through
+  ``wood_fuel.wood_settlement`` and the real ledger; the month's wood line
+  against the sum computed here from the trace, and the plan's wood kWh
+  (the detector forecast's first step per cycle, and one horizon at the burn's
+  start) against the ledger's, the gaps printed.
+* ``floor``: design M1. A month wholly wood-heated with true pump power error
+  b, unforeseen-fire displacement u and missed-fire overdraw o (fractions of
+  plan kWh); the reference's error under the ledger's applied calibration
+  (``max(1, measured)``, read from the row), uncalibrated (1.0) and the raw
+  measurement. Asserted: floor <= uncalibrated wherever o <= u, and
+  floor <= raw wherever u - o >= |b - 1|. Ties are printed, never counted.
+  The design's stated second condition (u >= |b - 1|) is printed as a
+  counter-example where it fails.
+* ``removed``: the D12 row wood removed after months were booked with it
+  (review block on 18a499c9f19c). Each month kind the ledger can book with
+  wood (priced, unpriced, fireless, detector off; wood configured mid-month
+  with a fire, without one, unpriced; a wood-floor month) is read with wood
+  configured and removed: the two rows must be equal and labelled. The
+  domain is every mark ``ledger.wood_month`` reads, each alone. Null: a month
+  with no wood record carries no label with wood removed.
+"""
+from __future__ import annotations
+
+import dataclasses
+import itertools
+import sys
+from datetime import datetime, timedelta, timezone
+
+import numpy as np
+
+from profiles import DT, house, prices, solve_inputs, weather
+
+from heatpump_optimizer import const, ledger, wood_fuel
+from heatpump_optimizer.external_heat import ExternalHeatDetector
+from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
+
+FAILS: list[str] = []
+
+
+def result(arm: str, name: str, ok: bool, detail: str) -> None:
+    print(f"RESULT {arm} {name}: {'ok' if ok else 'FAIL'} {detail}")
+    if not ok:
+        FAILS.append(f"{arm} {name}")
+
+
+# -- plan ---------------------------------------------------------------------
+
+START = datetime(2026, 1, 15)
+HOURS = 6
+
+
+def solve(price: float | None, fire: bool, dhw: bool):
+    cfg = house(two_zone=False, dhw=dhw)
+    params = ThermalParameters.from_config(cfg)
+    params.dhw_enabled = dhw
+    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
+        horizon_hours=HOURS, time_step_minutes=15, target_temp=cfg["target_temperature"],
+        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
+    n = int(HOURS / DT)
+    outdoor, wind, rain, solar = (np.asarray(a, dtype=float)[:n] for a in weather("winter_cold", START))
+    burn = int(2.0 / DT)
+    ext = np.array([8.0 * (1.0 - i / burn) if i < burn else 0.0 for i in range(n)]) if fire else None
+    state = ThermalState(
+        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
+        upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
+        dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
+    inputs = solve_inputs(
+        initial_state=state, prices=np.asarray(prices("winter_typical", START), dtype=float)[:n],
+        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar,
+        start_time=START, external_heat_kw=ext)
+    if price is not None:
+        inputs = dataclasses.replace(inputs, forecast=dataclasses.replace(
+            inputs.forecast, fuel_sek_per_kwh={wood_fuel.WOOD_SOURCE: price}))
+    return opt.optimize(inputs=inputs), (float(np.sum(ext)) * DT if fire else 0.0)
+
+
+WOOD_CFG = {
+    const.CONF_WOOD_FURNACE_ENABLED: True,
+    const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
+    const.CONF_EXTERNAL_HEAT_ENABLED: True,
+    const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet",
+    const.CONF_WOOD_TYPE: "birch",
+    const.CONF_WOOD_PACKING: "packed",
+    const.CONF_WOOD_PRICE_SEK_M3: 600.0,
+    const.CONF_WOOD_FURNACE_EFFICIENCY: 80.0,
+}
+PRICE = wood_fuel.wood_fuel_sek_per_kwh(WOOD_CFG)
+
+
+def arm_plan() -> None:
+    for dhw in (False, True):
+        path = "dhw" if dhw else "space"
+        (base, kwh), (p1, _), (p2, _) = (solve(p, True, dhw) for p in (None, PRICE, 2 * PRICE))
+        (cold, _), (cold_p, _) = (solve(p, False, dhw) for p in (None, PRICE))
+        d1, d2 = base.predicted_savings - p1.predicted_savings, base.predicted_savings - p2.predicted_savings
+        result("plan", f"{path}.drop", abs(d1 - PRICE * kwh) < 1e-9,
+               f"drop {d1:.6f} price*kWh {PRICE * kwh:.6f} (kWh {kwh:.3f}, price {PRICE:.6f})")
+        result("plan", f"{path}.doubled", abs(d2 - 2 * d1) < 1e-9, f"drop x2 {d2:.6f} vs 2x {2 * d1:.6f}")
+        result("plan", f"{path}.no_fire", cold_p.predicted_savings == cold.predicted_savings,
+               f"{cold_p.predicted_savings!r} vs {cold.predicted_savings!r}")
+        result("plan", f"{path}.plan_unmoved",
+               p2.power_schedule == base.power_schedule and p2.dhw_power_schedule == base.dhw_power_schedule
+               and p2.objective_value == base.objective_value,
+               f"objective {p2.objective_value!r} vs {base.objective_value!r}")
+    # w2: the what-if prices its slots by litres at the m3 price; the planned
+    # fuel would price the same slots' kW at the per-kWh price.
+    anchor = datetime(2026, 1, 15, 6, tzinfo=timezone.utc)
+    slots = [{"start": (anchor + timedelta(hours=1)).isoformat(), "end": (anchor + timedelta(hours=2)).isoformat(),
+              "liters": 40.0},
+             {"start": (anchor + timedelta(hours=3)).isoformat(), "end": (anchor + timedelta(hours=3.5)).isoformat(),
+              "liters": 25.0}]
+    err, kw, wood_sek = wood_fuel.simulate_wood_slots({"wood_slots": slots}, WOOD_CFG, 24, DT, anchor)
+    planned = None if kw is None else PRICE * float(np.sum(kw)) * DT
+    result("plan", "whatif_slots", err is None and planned is not None and abs(planned - wood_sek) < 1e-6,
+           f"err {err} planned {planned} wood_sek {wood_sek}")
+
+
+# -- ledger -------------------------------------------------------------------
+
+def arm_ledger() -> None:
+    dt, n = 0.25, 96
+    trace = [0.0] * 8 + [6.0 * (1 - i / 24) for i in range(24)] + [0.0] * (n - 32)
+    led = ledger.MonthlyLedger()
+    t0 = datetime(2026, 1, 3, tzinfo=timezone.utc)
+    for i, kw in enumerate(trace):
+        snap = wood_fuel.wood_settlement(WOOD_CFG, kw > 0.0, kw)
+        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
+                                            {"power": 1.0, "baseline_kw": 1.5, **snap}, 0.25, dt)
+    month = ledger.month_key(t0)
+    line = led.line(month, ledger.FUEL_LINE_PREFIX + "wood")
+    want_kwh = sum(kw * dt for kw in trace)
+    want_sek = sum(kw * dt * PRICE for kw in trace)
+    result("ledger", "wood_line", abs(line["kwh"] - want_kwh) < 1e-9 and abs(line["sek"] - want_sek) < 1e-9,
+           f"line {line} trace kWh {want_kwh:.6f} sek {want_sek:.6f}")
+    row = led.savings_months(datetime(2026, 2, 2, tzinfo=timezone.utc), wood_configured=True)[0]
+    result("ledger", "row_fuel", row.get("fuel_sek") == {"wood": round(want_sek, 2)}
+           and row.get("saving_wood_cost") == "estimated", f"row fuel {row.get('fuel_sek')}")
+    det = ExternalHeatDetector()
+    first = 0.0
+    for kw in trace:
+        det.state.free_heat_kw = kw
+        first += det.forecast_free_heat(24, dt, tank_modelled=True)[0] * dt
+    det.state.free_heat_kw = trace[8]
+    horizon = sum(det.forecast_free_heat(24, dt, tank_modelled=True)) * dt
+    print(f"RESULT ledger plan_vs_ledger: first-step plan kWh {first:.3f}, ledger kWh {line['kwh']:.3f}, "
+          f"gap {first - line['kwh']:.3f}; one horizon at the burn's start {horizon:.3f}, "
+          f"gap {horizon - line['kwh']:.3f}")
+
+
+# -- removed ------------------------------------------------------------------
+
+def removed_month(snapshot: dict, late: bool = False, actual: float = 0.4) -> ledger.MonthlyLedger:
+    """January of 400 quarter-hours at 1.6 kW planned, 2.0 kW reference; with
+    ``late`` the first 200 book no wood keys (wood configured mid-month)."""
+    led = ledger.MonthlyLedger()
+    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
+    for i in range(400):
+        snap = {} if late and i < 200 else snapshot
+        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
+                                            {"power": 1.6, "baseline_kw": 2.0, **snap}, actual, 0.25)
+    return led
+
+
+def arm_removed() -> None:
+    no_valve = {k: v for k, v in WOOD_CFG.items() if k != const.CONF_VALVE_OUTLET_TEMP_ENTITY}
+    no_detect = {**WOOD_CFG, const.CONF_EXTERNAL_HEAT_ENABLED: False, const.CONF_DHW_WOOD_COIL_ENABLED: True}
+    kinds = {
+        "priced": removed_month(wood_fuel.wood_settlement(WOOD_CFG, True, 3.0)),
+        "unpriced": removed_month(wood_fuel.wood_settlement(no_valve, True, 3.0)),
+        "fireless": removed_month(wood_fuel.wood_settlement(WOOD_CFG, False, 0.0)),
+        "detector_off": removed_month(wood_fuel.wood_settlement(no_detect, False, 0.0)),
+        "mid_fire": removed_month(wood_fuel.wood_settlement(WOOD_CFG, True, 3.0), late=True),
+        "mid_fireless": removed_month(wood_fuel.wood_settlement(WOOD_CFG, False, 0.0), late=True),
+        "mid_unpriced": removed_month(wood_fuel.wood_settlement(no_valve, True, 3.0), late=True),
+        "floor": removed_month({"wood_heated": True}, actual=0.32),
+    }
+    now = datetime(2026, 2, 10, tzinfo=timezone.utc)
+    for name, led in kinds.items():
+        kept, gone = (led.savings_months(now, wood_configured=w)[0] for w in (True, False))
+        result("removed", name, kept == gone and "saving_wood_cost" in gone,
+               f"label {gone.get('saving_wood_cost', 'ABSENT')} saving {gone['savings_sek']} "
+               f"fuel {gone.get('fuel_sek')} basis {gone['calibration_basis']}")
+    plain = removed_month({}).savings_months(now, wood_configured=False)[0]
+    result("removed", "null_no_record", "saving_wood_cost" not in plain, f"label {plain.get('saving_wood_cost', 'ABSENT')}")
+
+
+# -- floor --------------------------------------------------------------------
+
+def floor_month(b: float, u: float, o: float) -> tuple[float, float, float]:
+    """The reference's SEK error under floor (the ledger's), uncalibrated and raw."""
+    led = ledger.MonthlyLedger()
+    t0, plan_kw, ref_kw, dt, n = datetime(2026, 1, 1, tzinfo=timezone.utc), 1.0, 1.2, 0.25, 400
+    actual = (b - u + o) * plan_kw * dt
+    for i in range(n):
+        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
+                                            {"power": plan_kw, "baseline_kw": ref_kw, "wood_heated": True}, actual, dt)
+    row = led.savings_months(datetime(2026, 2, 2, tzinfo=timezone.utc), wood_configured=True)[0]
+    booked = ref_kw * dt * n
+    truth = b * booked
+    return (abs(row["baseline_sek"] - truth), abs(booked - truth), abs((b - u + o) * booked - truth))
+
+
+def arm_floor() -> None:
+    eps = 1e-6
+    for b, u, o in itertools.product((0.8, 1.0, 1.2), (0.0, 0.2), (0.0, 0.2)):
+        fl, unc, raw = floor_month(b, u, o)
+        tag = f"b={b} u={u} o={o}: floor {fl:.2f} uncal {unc:.2f} raw {raw:.2f}"
+        ties = [name for name, v in (("uncal", unc), ("raw", raw)) if abs(fl - v) <= eps]
+        print(f"RESULT floor point {tag}{' ties ' + ','.join(ties) if ties else ''}")
+        if o <= u:
+            result("floor", f"vs_uncal b={b} u={u} o={o}", fl <= unc + eps, tag)
+        if u - o >= abs(b - 1) - eps:
+            result("floor", f"vs_raw b={b} u={u} o={o}", fl <= raw + eps, tag)
+        if u >= abs(b - 1) - eps and fl > raw + eps:
+            print(f"RESULT floor design_condition_counterexample {tag}")
+
+
+if __name__ == "__main__":
+    arm_plan()
+    arm_ledger()
+    arm_floor()
+    arm_removed()
+    print(f"RESULT summary: {len(FAILS)} failed {FAILS}")
+    sys.exit(1 if FAILS else 0)
diff --git a/dev/audit/harnesses/r11_sysid_measured_heat.py b/dev/audit/harnesses/r11_sysid_measured_heat.py
new file mode 100644
index 0000000000..2c0d182789
--- /dev/null
+++ b/dev/audit/harnesses/r11_sysid_measured_heat.py
@@ -0,0 +1,112 @@
+#!/usr/bin/env python3
+"""Carry G4 (R11-OWNER-FLOW-METER-HEAT-P2, item g): sysid's UA when the heat
+it books is the COP model's estimate against when it is the pump's measured heat.
+
+The truth plant and protocol are ``truth_series`` of
+dev/audit/rounds/round11/D2/s3/m5_sysid.py (the production fit's own
+candidate class rolled by ``sysid._valve_drive``; 1 h settle, 2 h step at
+hold + 3 kW, 2 h relax, 10-min cadence, noise-free), copied here so the file
+runs alone. ``r`` is the true COP over the modelled one: the estimate books
+``q / r`` where the plant received ``q``.
+
+Arms (the samples ``SystemIdentification.identify_slab`` fits):
+  booked   -- every sample's ``power_kw`` is the estimate ``q / r`` (today);
+  measured -- each settle and step sample is booked by the production
+              ``SystemIdentification.book_measured(q, start, end)`` before the next one;
+  mixed    -- as measured, but every third sample's source reads ``None``,
+              so it keeps the estimate.
+Grid: s_true {0.8, 1.0, 1.25} x capacity {0.7, 1.4}; r {1.00, 0.85, 1.15}.
+Printed per arm and r: ``RESULT <arm> r=<r> lo=<min bias %> hi=<max bias %>``,
+bias = UA_fit / UA_true - 1 over the grid. A tree without ``book_measured``
+prints ``NO-METHOD`` for the measured and mixed arms.
+
+Exits 2 unless r = 1 reads 0.00 on every arm run (the null control), the
+booked arm moves at least 1 % at r = 1.15, and the mixed arm's worst |bias|
+lies between the measured and booked arms'.
+
+    PYTHONPATH=tests/hastub:custom_components:tests \
+        python3 dev/audit/harnesses/r11_sysid_measured_heat.py
+"""
+from __future__ import annotations
+
+import sys
+from datetime import datetime, timedelta, timezone
+
+import numpy as np
+
+import harness  # noqa: F401
+from heatpump_optimizer import sysid
+from heatpump_optimizer.thermal_model import ThermalParameters
+
+_SID_ON = {"enabled": True} if "enabled" in sysid.SysIdConfig.__dataclass_fields__ else {}
+declared = ThermalParameters()
+UA0 = declared.heat_loss_coefficient * declared.house_heat_loss_scale
+CR0 = declared.room_thermal_mass
+CS, KS = declared.slab_thermal_mass, declared.slab_heat_transfer
+OUT = 0.0
+CAD = 10.0 / 60.0
+T0 = datetime(2026, 1, 20, 23, 0, tzinfo=timezone.utc)
+HAS_METHOD = hasattr(sysid.SystemIdentification, "book_measured")
+
+
+def truth_series(s_true: float, cr_mult: float, gains: float = 0.3):
+    ua, cr = UA0 * s_true, CR0 * cr_mult
+    model = sysid._candidate_model(ua, cr, gains, CS, KS, None)
+    state = sysid._held_state(model, 21.0, OUT)
+    hold = max(ua * (21.0 - OUT) - gains, 0.0)
+    plan = [(sysid.PHASE_SETTLING, hold, 6), (sysid.PHASE_STEP, hold + 3.0, 12), (sysid.PHASE_RELAX, 0.0, 12)]
+    rows, t = [], 0.0
+    for phase, q, n in plan:
+        for _ in range(n):
+            rows.append((t, state.room_temperature, q, phase))
+            sub = int(np.ceil(CAD / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
+            for _ in range(sub):
+                state = sysid._valve_drive(model, state, q, OUT, CAD / sub)
+            t += CAD
+    rows.append((t, state.room_temperature, 0.0, sysid.PHASE_RELAX))
+    return rows, ua
+
+
+def fit(rows, arm: str, r: float) -> float | None:
+    si = sysid.SystemIdentification(sysid.SysIdConfig(**_SID_ON))
+    si._slab_pair = (CS, KS)
+    si._slab_prior = (UA0, CR0)
+    si.config.gains_prior_kw = 0.3
+    for i, (t, room, q, phase) in enumerate(rows):
+        si.samples.append(sysid.SysIdSample(T0 + timedelta(hours=t), float(room), OUT, q / r, phase))
+        if arm == "measured" or (arm == "mixed" and i % 3 != 2):
+            si.book_measured(q, T0 + timedelta(hours=t), T0 + timedelta(hours=t + CAD))  # the interval this sample began
+    res = si.identify_slab()
+    return res.heat_loss_kw_per_c if res.completed else None
+
+
+def main() -> int:
+    worst: dict[tuple[str, float], float] = {}
+    ok = True
+    for arm in ("booked", "measured", "mixed"):
+        for r in (1.0, 0.85, 1.15):
+            if arm != "booked" and not HAS_METHOD:
+                print(f"RESULT {arm} r={r:.2f} NO-METHOD")
+                continue
+            biases = []
+            for s_true in (0.8, 1.0, 1.25):
+                for cap in (0.7, 1.4):
+                    rows, ua = truth_series(s_true, cap)
+                    got = fit(rows, arm, r)
+                    biases.append(float("nan") if got is None else (got / ua - 1.0) * 100.0)
+            lo, hi = min(biases), max(biases)
+            print(f"RESULT {arm} r={r:.2f} lo={lo:+.2f} hi={hi:+.2f}")
+            worst[(arm, r)] = max(abs(lo), abs(hi))
+            if r == 1.0 and not worst[(arm, r)] < 0.005:
+                ok = False
+    ok = ok and worst[("booked", 1.15)] >= 1.0
+    if HAS_METHOD:
+        ok = ok and worst[("measured", 1.15)] <= worst[("mixed", 1.15)] <= worst[("booked", 1.15)]
+    if not ok:
+        print("VOID: a control did not hold", file=sys.stderr)
+        return 2
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/rounds/round3/D5/option_doc_coverage.py b/dev/audit/rounds/round3/D5/option_doc_coverage.py
index 85360afb32..894df6e13d 100644
--- a/dev/audit/rounds/round3/D5/option_doc_coverage.py
+++ b/dev/audit/rounds/round3/D5/option_doc_coverage.py
@@ -40,12 +40,10 @@ EXPECTED on this tree. This block is an ASSERTION `tests/harness_headers.py`
     RESULT option_pages_unrendered=0 count
     RESULT option_fields_undocumented=0 count
     RESULT wood_economics_fields_rendered=4 count
-    RESULT wood_economics_doc_lines=8 count      (tolerance: exact;
-    moved 6 -> 8 by #1645/F8.1: the Services section's `simulate_plan`
-    field list did not document any wood field before that fix, so adding
-    `wood_type`, `wood_packing`, `wood_price_sek_m3`,
-    `wood_furnace_efficiency` and `wood_slots` to it put 2 more lines in
-    the wood-economics scan's match set)
+    RESULT wood_economics_doc_lines=10 count      (tolerance: exact;
+    moved 8 -> 10 by R11-OWNER-WOOD-COST-SAVING: the docs it rewrote say the
+    saving subtracts a firewood price derived from the wood-fuel inputs,
+    2 more lines in the wood-economics scan's match set)
 MACHINE: 8-core Apple M1, 8 GB, python3 3.11.5.
 INSTRUMENTED SYMBOL: heatpump_optimizer.config_flow:_page_schema — the field
     list is produced by rendering every option page, not by reading a table.
diff --git a/dev/governance/roles/fix-review.md b/dev/governance/roles/fix-review.md
index ec82af47f3..a0a9361822 100644
--- a/dev/governance/roles/fix-review.md
+++ b/dev/governance/roles/fix-review.md
@@ -1,11 +1,11 @@
 # The fix reviewer's contract
 
 You review one fix PR adversarially, fresh, from a worktree at
-its head SHA. You check that the numbers are real, not that the code looks right.
+its head SHA.
 **This copy is frozen with the tree, so can be old**; start from the dispatch's `review-packet:`, whose check digest is as rendered: re-read live checks before a verdict.
 Before step 1: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`; empty is current.
 Before the handoff freezes the branch (`fixer.md`), prepare against the merge base only: steps 2, 12 govern after. Publish with `bus.sh push-verdict <pr> <verdict file> <evidence dir>` (a file there names the head) and report its output to be confirmed; a cloud seat, with no `push-verdict`, commits `cloud_relay.sh`'s verdict file and `ev/` in one commit, subject `verdict <pr> <head40>`, to a fresh repository and pushes `probe/rev-<pr>-<nonce first 8>`. Evidence names differ beyond case. First line: `Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <reason>`, class `[a-z-]+`, then your brief's `bus-nonce: <nonce>`.
-**Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8). It posts as `hpo-approver` (0013), never the author App (#1233) or the owner's review.
+**Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8).
 Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: between rounds, never mid-review, by ~150 k tokens.
 
 1. Re-run the mutation proof: delete the production line(s) the PR names,
@@ -60,6 +60,8 @@ Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: betw
     `blocked <sha> root-cause-detectable: <check>` is routed. `UNDER-SCOPED` and
     `INHERITED CLAIMS` are answered by naming them (`ci-autofix.md`). You check that the trigger was answered, not the answer (`root-cause.md`'s).
     The rule's `instrument-self-tests` block is `classify --pr`'s INTRODUCED.
+    Each line the head's scoped prepr prints from the D12 matrix check or a
+    changed instrument's bare self-test is answered in the body (`fixer.md` 5).
 
     **The head's runs are not the range's** (#1144). The body check prints
     `record`/`skip red-history` for the range; `skip`: every earlier head UNCHECKED.
diff --git a/dev/governance/roles/fixer.md b/dev/governance/roles/fixer.md
index 3e0df9781c..3536dff514 100644
--- a/dev/governance/roles/fixer.md
+++ b/dev/governance/roles/fixer.md
@@ -54,15 +54,14 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    needs no person.
 4. **Goldens that move are claimed by whoever measured the drift**, in
    `tests/golden/claimed_drift.txt` or `card_claimed_drift.txt`, with the
-   expected direction per fixture. `claims-for:` stays at the live `VERSION`.
+   expected direction per fixture.
 5. **Measure the gate's scope, then run what it names.** Derive it:
 
        D=$(mktemp -d); python3 tests/closure.py select \
          --diff $(git merge-base origin/main HEAD) --workdir "$D"
        cat "$D/scope.txt"; cat "$D/scope.run"
 
-   Key on the **mode line**, never the count (`CLAUDE.md` rule 1). Run what
-   `scope.run` and `tests/run.sh`'s `run_always` lines name, with
+   Run what `scope.run` and `tests/run.sh`'s `run_always` lines name, with
    `PYTHONPATH=tests/hastub`, leaving the rest to CI (`tests/README.md`, "The
    scoped gate"): `MODE: FULL` is a diff the gate cannot scope (a gate file,
    a doc, a scratch file: keep the body out), not CI to reproduce.
@@ -72,7 +71,9 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    **Running locally does not discharge CI.** What `scope.run` names is green,
    every red `prepr.sh` step 6d predicts is repaired before the handoff
    (a red `UNDER-SCOPED` or `INHERITED CLAIMS` is answered by naming it), and
-   the body passes `tools/pr/prepr.sh`, run on a committed tree. **Prepr runs scoped** (tvofi, 2026-11-15):
+   the body passes `tools/pr/prepr.sh`, run on a committed tree, and answers each
+   line it prints from the D12 matrix check or a changed instrument's bare
+   self-test. **Prepr runs scoped** (tvofi, 2026-11-15):
    `PREPR_SKIP_CLOSURES=1`, plus `PREPR_SKIP_CODE=1` for a text-only delta
    since the last clean run; a full run only where the change reaches what
    only it measures, the reason in the body.
@@ -279,8 +280,7 @@ several; `CoordinatorContext` additions), moves none of the first group.
 `python3 tests/structure.py` name what moved at your merge base. Outside the
 coordinator class a split moves the maxima *down*; re-record them.
 
-A raise is the owner's, confirmed before the push (`CLAUDE.md` rule 2); zero
-headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
+Zero headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
 payment you considered and why each was not taken**, measured where possible,
 never a bare assertion; the reviewer judges them (`fix-review.md` step 14).
 
diff --git a/dev/governance/rules/ci-autofix.md b/dev/governance/rules/ci-autofix.md
index 6a5c8c6ac8..b154fa3776 100644
--- a/dev/governance/rules/ci-autofix.md
+++ b/dev/governance/rules/ci-autofix.md
@@ -76,8 +76,8 @@ a `GITHUB_TOKEN` push's `pull_request` runs are held `action_required`, so the r
 until approved: all three jobs approve them (kept until M-3), fail-soft without their
 secrets, when an App push or body edit cures it. Absent is not green (`orchestrator.md` section 11).
 
-When `mutation-autofix` goes red, run `--pin-killed` yourself. If `mutation-pins` has not concluded by `tests / mutation`'s conclusion, the pin is owed by the handoff and the body says `unmeasured`;
-`pinned` only if `--pin-killed` ran on this head. A pin stales the body's `## Red checks` `mutation` line; the reviewer re-checks it. Do not automate survivor triage,
+When `mutation-autofix` goes red, run `--pin-killed` yourself. The handoff runs `--pin-killed` on its own head and the body says `pinned`, never `unmeasured`;
+a site the diff adds or edits merges only pinned or triaged. A pin stales the body's `## Red checks` `mutation` line; the reviewer re-checks it. Do not automate survivor triage,
 golden drift, structure budgets, `no-copies`, orphan → `INERT`, or briefs lint. A new selectable script with **no** recording is
 not UNDER-SCOPED — add it to a derive lane or `--single` it; autofix cannot invent a trace.
 
diff --git a/dev/programme/delivery/4067.md b/dev/programme/delivery/4067.md
new file mode 100644
index 0000000000..8682e3a371
--- /dev/null
+++ b/dev/programme/delivery/4067.md
@@ -0,0 +1 @@
+- [#4067](https://github.com/tvofi/heatpump_optimizer/pull/4067) — **open**, R11-OWNER-WOOD-COST-SAVING: r11 owner wood cost saving (R11-OWNER-WOOD-COST-SAVING)
diff --git a/dev/programme/delivery/4123.md b/dev/programme/delivery/4123.md
new file mode 100644
index 0000000000..f101bf038c
--- /dev/null
+++ b/dev/programme/delivery/4123.md
@@ -0,0 +1 @@
+- [#4123](https://github.com/tvofi/heatpump_optimizer/pull/4123) — **open**, R11-CI-MUTATION-BUDGET: the nightly mutation drain is planned once and dealt by measured cost; a change gate runs a nightly lane only when its inputs moved (R11-CI-MUTATION-BUDGET)
diff --git a/dev/programme/delivery/4138.md b/dev/programme/delivery/4138.md
new file mode 100644
index 0000000000..9ba436c0d3
--- /dev/null
+++ b/dev/programme/delivery/4138.md
@@ -0,0 +1 @@
+- [#4138](https://github.com/tvofi/heatpump_optimizer/pull/4138) — **open**, R11-CI-MUTATION-BUDGET: plan the nightly mutation drain once and gate nightly lanes on moved inputs (R11-CI-MUTATION-BUDGET)
diff --git a/dev/programme/delivery/4146.md b/dev/programme/delivery/4146.md
index 854f49ca2f..8ac4b45384 100644
--- a/dev/programme/delivery/4146.md
+++ b/dev/programme/delivery/4146.md
@@ -1 +1 @@
-- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **open**, R11-MUTPIN-topology: pin the topology.py survivors (R11-MUTPIN-topology)
+- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **merged `9a08a4a`**, R11-MUTPIN-topology: pin the topology.py survivors.
diff --git a/dev/programme/delivery/4163.md b/dev/programme/delivery/4163.md
new file mode 100644
index 0000000000..6d45c88cb3
--- /dev/null
+++ b/dev/programme/delivery/4163.md
@@ -0,0 +1 @@
+- [#4163](https://github.com/tvofi/heatpump_optimizer/pull/4163) — **open**, R11-REINTAKE-test-barriers: the test-barriers reintake (R11-REINTAKE-test-barriers)
diff --git a/dev/programme/delivery/4172.md b/dev/programme/delivery/4172.md
index 7241061dc6..e9d537cc9b 100644
--- a/dev/programme/delivery/4172.md
+++ b/dev/programme/delivery/4172.md
@@ -1 +1 @@
-- [#4172](https://github.com/tvofi/heatpump_optimizer/pull/4172) — **open**, plan: capacity pauses, capacity-aware replan and cost recalibration on the plan page (R11-PLAN-CAPACITY)
+- [#4172](https://github.com/tvofi/heatpump_optimizer/pull/4172) — **merged `84b68dc`**, plan: capacity pauses, capacity-aware replan and cost recalibration on the plan page.
diff --git a/dev/programme/delivery/4178.md b/dev/programme/delivery/4178.md
index de875cbb81..5e97e9e424 100644
--- a/dev/programme/delivery/4178.md
+++ b/dev/programme/delivery/4178.md
@@ -1 +1 @@
-- [#4178](https://github.com/tvofi/heatpump_optimizer/pull/4178) — **open**, R11-TRAIN-THROUGHPUT p1: post-merge bookkeeping off the merge path (spool and drain), proof push before pre-approval (R11-TRAIN-THROUGHPUT)
+- [#4178](https://github.com/tvofi/heatpump_optimizer/pull/4178) — **merged `b6075de`**, R11-TRAIN-THROUGHPUT p1: post-merge bookkeeping off the merge path (spool and drain), proof push before pre-approval.
diff --git a/dev/programme/delivery/4194.md b/dev/programme/delivery/4194.md
index db523d2ad7..5d9d48acf5 100644
--- a/dev/programme/delivery/4194.md
+++ b/dev/programme/delivery/4194.md
@@ -1 +1 @@
-- [#4194](https://github.com/tvofi/heatpump_optimizer/pull/4194) — **open**, R11-D12-apply-schedule-dhw (part 2): r11 d12 apply schedule dhw p2 (R11-D12-apply-schedule-dhw)
+- [#4194](https://github.com/tvofi/heatpump_optimizer/pull/4194) — **merged `3f2f299`**, R11-D12-apply-schedule-dhw (part 2): r11 d12 apply schedule dhw p2.
diff --git a/dev/programme/delivery/4195.md b/dev/programme/delivery/4195.md
new file mode 100644
index 0000000000..89551caa65
--- /dev/null
+++ b/dev/programme/delivery/4195.md
@@ -0,0 +1 @@
+- [#4195](https://github.com/tvofi/heatpump_optimizer/pull/4195) — **open**, R11-D12-idle-floor: r11 d12 idle floor (R11-D12-idle-floor)
diff --git a/dev/programme/delivery/4196.md b/dev/programme/delivery/4196.md
index 4d56288efb..46a572e8a9 100644
--- a/dev/programme/delivery/4196.md
+++ b/dev/programme/delivery/4196.md
@@ -1 +1 @@
-- [#4196](https://github.com/tvofi/heatpump_optimizer/pull/4196) — **open**, R11-SEAM-product-text: product text (R11-SEAM-product-text)
+- [#4196](https://github.com/tvofi/heatpump_optimizer/pull/4196) — **merged `1d75d73`**, R11-SEAM-product-text: product text.
diff --git a/dev/programme/delivery/4197.md b/dev/programme/delivery/4197.md
index 8dfef6e74d..f692bd7dc3 100644
--- a/dev/programme/delivery/4197.md
+++ b/dev/programme/delivery/4197.md
@@ -1 +1 @@
-- [#4197](https://github.com/tvofi/heatpump_optimizer/pull/4197) — **open**, R11-D0-SOLVER-BASINS: r11 d0 solver basins (R11-D0-SOLVER-BASINS)
+- [#4197](https://github.com/tvofi/heatpump_optimizer/pull/4197) — **merged `037b184`**, R11-D0-SOLVER-BASINS: r11 d0 solver basins.
diff --git a/dev/programme/delivery/4198.md b/dev/programme/delivery/4198.md
index 4fd018ce5d..577b347ee4 100644
--- a/dev/programme/delivery/4198.md
+++ b/dev/programme/delivery/4198.md
@@ -1 +1 @@
-- [#4198](https://github.com/tvofi/heatpump_optimizer/pull/4198) — **open**, R11-D12-WOOD-MIX-PROBE-TEXT: r11 d12 wood mix probe text (R11-D12-WOOD-MIX-PROBE-TEXT)
+- [#4198](https://github.com/tvofi/heatpump_optimizer/pull/4198) — **merged `f56bf59`**, R11-D12-WOOD-MIX-PROBE-TEXT: r11 d12 wood mix probe text.
diff --git a/dev/programme/delivery/4199.md b/dev/programme/delivery/4199.md
index 815b2eb361..06d629e0d2 100644
--- a/dev/programme/delivery/4199.md
+++ b/dev/programme/delivery/4199.md
@@ -1 +1 @@
-- [#4199](https://github.com/tvofi/heatpump_optimizer/pull/4199) — **open**, R11-HOTFIX-CODESCAN-CARRIED: codescan_wait reads an earlier-attempt codeql job as carried over (R11-HOTFIX-CODESCAN-CARRIED)
+- [#4199](https://github.com/tvofi/heatpump_optimizer/pull/4199) — **merged `b41ca17`**, R11-HOTFIX-CODESCAN-CARRIED: codescan_wait reads an earlier-attempt codeql job as carried over.
diff --git a/dev/programme/delivery/4200.md b/dev/programme/delivery/4200.md
new file mode 100644
index 0000000000..b9a50420f7
--- /dev/null
+++ b/dev/programme/delivery/4200.md
@@ -0,0 +1 @@
+- [#4200](https://github.com/tvofi/heatpump_optimizer/pull/4200) — **open**, R11-OWNER-FLOW-METER-HEAT-P2: r11 owner flow meter heat p2 (R11-OWNER-FLOW-METER-HEAT-P2)
diff --git a/dev/programme/delivery/4205.md b/dev/programme/delivery/4205.md
new file mode 100644
index 0000000000..7d4ef4596d
--- /dev/null
+++ b/dev/programme/delivery/4205.md
@@ -0,0 +1 @@
+- [#4205](https://github.com/tvofi/heatpump_optimizer/pull/4205) — **open**, R11-OUTSIDE-RUNS-RESIDUE carry 3: hot-water short-charge approach series and run length (d3, d6) (R11-OUTSIDE-RUNS-RESIDUE)
diff --git a/dev/programme/delivery/4207.md b/dev/programme/delivery/4207.md
new file mode 100644
index 0000000000..5c41efccfc
--- /dev/null
+++ b/dev/programme/delivery/4207.md
@@ -0,0 +1 @@
+- [#4207](https://github.com/tvofi/heatpump_optimizer/pull/4207) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4209.md b/dev/programme/delivery/4209.md
new file mode 100644
index 0000000000..cca0b7a607
--- /dev/null
+++ b/dev/programme/delivery/4209.md
@@ -0,0 +1 @@
+- [#4209](https://github.com/tvofi/heatpump_optimizer/pull/4209) — **open**, R11-HOTFIX-D5-S10-RECUT: dev/audit/harnesses moves from scope s10 to s2 (s10 held 4564 units over the 4500 max) (R11-HOTFIX-D5-S10-RECUT)
diff --git a/dev/programme/delivery/4210.md b/dev/programme/delivery/4210.md
new file mode 100644
index 0000000000..8183b2369d
--- /dev/null
+++ b/dev/programme/delivery/4210.md
@@ -0,0 +1 @@
+- [#4210](https://github.com/tvofi/heatpump_optimizer/pull/4210) — **open**, R11-HOTFIX-GUARDPINS-BUFFER-HEADING: guard_pins reads the System water heading for a non-store buffer (R11-HOTFIX-GUARDPINS-BUFFER-HEADING)
diff --git a/dev/programme/delivery/4215.md b/dev/programme/delivery/4215.md
new file mode 100644
index 0000000000..a736542c3b
--- /dev/null
+++ b/dev/programme/delivery/4215.md
@@ -0,0 +1 @@
+- [#4215](https://github.com/tvofi/heatpump_optimizer/pull/4215) — **open**, R11-HOTFIX-BEATD-KILLPG-EPERM: beatd kill_group survives a PermissionError from killpg (R11-HOTFIX-BEATD-KILLPG-EPERM)
diff --git a/dev/programme/delivery/4217.md b/dev/programme/delivery/4217.md
new file mode 100644
index 0000000000..581f697840
--- /dev/null
+++ b/dev/programme/delivery/4217.md
@@ -0,0 +1 @@
+- [#4217](https://github.com/tvofi/heatpump_optimizer/pull/4217) — **open**, R11-P797-POLICY-HALF: fixer and fix-review read the prehandoff check lines (R11-P797-POLICY-HALF)
diff --git a/dev/programme/delivery/4218.md b/dev/programme/delivery/4218.md
new file mode 100644
index 0000000000..b3e5e6190a
--- /dev/null
+++ b/dev/programme/delivery/4218.md
@@ -0,0 +1 @@
+- [#4218](https://github.com/tvofi/heatpump_optimizer/pull/4218) — **open**, R11-MUTATION-TABLE-BASELINE: r11 mutation table baseline (R11-MUTATION-TABLE-BASELINE)
diff --git a/docs/automations.md b/docs/automations.md
index 95b39f5962..5b14298868 100644
--- a/docs/automations.md
+++ b/docs/automations.md
@@ -143,7 +143,7 @@ temperature and back on successive refreshes, which fires at each crossing.
 
 | Event | Fires when | Data |
 |---|---|---|
-| `heatpump_optimizer_monthly_receipt` | a month has closed and its receipt is published | `entry_id`, `month` (`YYYY-MM`), `total_sek`, `saving_sek` and `saving_pct` (against a plain thermostat with no wood, `null` when the month has no savings row, was booked on an older reference, or is under the meter floor), `currency`, `saving_old_basis` (`true` for that older reference), `saving_includes_wood` (`true` where wood is configured: the saving includes its heat, and firewood's cost is not counted), `saving_below_meter_floor` (`true` when the month's baseline used under half the energy the meter recorded, so no saving is stated) |
+| `heatpump_optimizer_monthly_receipt` | a month has closed and its receipt is published | `entry_id`, `month` (`YYYY-MM`), `total_sek`, `saving_sek` and `saving_pct` (against a plain thermostat with no wood, `null` when the month has no savings row, was booked on an older reference, is under the meter floor, had hours wood heated without a firewood cost estimate, or was booked on a wood house before firewood's cost was counted), `currency`, `saving_old_basis` (`true` for that older reference), `saving_includes_wood` (`true` where wood is configured: the saving includes its heat), `saving_below_meter_floor` (`true` when the month's baseline used under half the energy the meter recorded, so no saving is stated), `saving_wood_cost` (the month's own: `"estimated"` when its saving subtracts an estimated firewood cost, `"not_counted"` when firewood's price or the sensors that estimate it were missing, so its cost is not counted and no saving is stated; absent without wood) |
 | `heatpump_optimizer_comfort_at_risk` | the coldest step of the plan is below your minimum temperature | `entry_id`, `predicted_min_c`, `at` (the step's time), `floor_c`, `peak_guard_suppressing` (the peak guard is holding heating back), `cause` (the coldest step's published reason, for example `idle_fuse`, or null when the plan has none) |
 | `heatpump_optimizer_input_stale` | a required input has not updated within its limit; once per input | `entry_id`, `input`, `age_minutes`, `max_age_minutes` |
 | `heatpump_optimizer_plan_stale` | the plan is older than three solve cycles (at least 90 minutes) | `entry_id`, `age_minutes` |
@@ -178,5 +178,5 @@ Blueprints → Import Blueprint:
 - [Charge an EV from grid headroom](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/charge_ev_from_grid_headroom.yaml) — from the first example above.
 - [Economy mode through the evening price peak](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/economy_mode_on_price_peak.yaml) — from the second example above.
 - [Notify when a manual plan takes over](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_on_manual_plan.yaml) — from the third example above.
-- [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the five events above to a notify target, one switch per event, with quiet hours that the comfort alert passes through. Where wood is configured, the monthly receipt's message says the saving includes heat from wood and that firewood's cost is not counted (`saving_includes_wood`).
+- [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the five events above to a notify target, one switch per event, with quiet hours that the comfort alert passes through. Where wood is configured, the monthly receipt's message says the saving subtracts an estimated firewood cost (`saving_wood_cost`), or, where the price or the sensors that estimate it are missing, that it includes heat from wood and firewood's cost is not counted (`saving_includes_wood`).
 - [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump, naming the cheaper windows (the Wood Cheaper Than Heat Pump sensor's `cheaper_windows` attribute) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the wood page's lead time before the first window), with an optional follow-up when a replan brings a window that is not yet open and overlaps none the plan had before (a moved or split window sends nothing), and no follow-up after a configurable time, 21:00 by default. Silent on a day with none.
diff --git a/docs/configuration.md b/docs/configuration.md
index 075db13a18..a7368a387a 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -658,6 +658,9 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | Compressor frequency entity | none | a `number` entity | Typically from Modbus or ESPHome. With it the optimizer learns a kW-per-Hz map and recommends a frequency. |
 | Actual frequency sensor | none | a `frequency` sensor | Many number entities are setpoint registers that echo the last written value. Read from an echo, the watchdog can never see divergence. Leave empty only if the number entity genuinely tracks the machine. Without a number entity, this sensor alone is enough to observe. |
 | Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank. Both of those sensors are required; saving the flow sensor without them is refused. With a hot-water diverter valve there are two valid places: after the valve on the space-heating side (recommended; it never sees hot water, and *Heat reading (meter or flow sensor) covers hot water* stays off), or on the common leg before the valve, with *Heat reading (meter or flow sensor) covers hot water* on. It gives the measured heat the pump delivers (flow × the water's heat capacity × the drop), published as `measured_heat_output_kw` on the Recommended Power sensor, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it. While the compressor is stopped the reading is 0 kW at any circulation; while it runs on a duty the sensor sees, a flow under 1.2 L/min (0.02 kg/s) is reported on the Health tab as *no flow while the compressor runs* (pump off, air lock or a dead sensor) and the reading is skipped; a hot-water run past a space-side sensor is skipped without a report. An unavailable, negative or unknown-unit reading is ignored. It is the heat the two interval learners replay the elapsed period with — the house heat-loss scale and the lower-floor ratio — for an interval the plan gave to space heating alone; a hot-water interval carries no usable space figure, so that replay falls back to the commanded draw. |
+| House circuit flow sensor | none | a `sensor` in L/min, L/s, L/h, m³/h, m³/s, kg/s, kg/min or kg/h | The water flow in the house circuit: on the radiators' or floor's own water, after any mixing valve or buffer tank. It needs both house circuit temperature sensors below; saving it without them is refused, and so is saving it where the floor takes tank water past the valve (only the radiators' water would pass it). With both, it gives the heat the emitters received (flow × the water's heat capacity × the drop). The house heat-loss and lower-floor learners replay each elapsed interval with that heat delivered to the radiators or floor, in place of the delivery the model works out from the valve; the pump's own heat reading, if any, still charges the tank. It is never read as the pump's output, so it does not make COP measurable. A flow under 1.2 L/min (0.02 kg/s) reads 0 kW (the circuit pump is off); a drop of zero or less, a cooling mode, an unavailable, stale or unknown-unit reading is ignored. Without a valve the pump's heat already reaches the emitters, so it changes nothing there. |
+| House circuit supply temperature | none | a `sensor` entity | The water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water: behind a valve the valve outlet; with a probed buffer and no valve, the buffer sensor; otherwise the heat pump's own supply sensor. The pre-fill is only a suggestion: nothing is stored unless the house circuit flow sensor is set. A heat pump loop sensor here while a valve or buffer separates the two loops is logged as a warning. |
+| House circuit return temperature | none | a `sensor` entity | The water coming back from the radiators or floor. Pre-filled, behind a valve on one zone, from the floor return sensor; on a direct plant from the heat pump's own return sensor; otherwise left empty. Stored, and warned about, as the supply temperature is. |
 | Frequency mode | Observe | Observe / Control | Observe learns and recommends but never writes. Switch to Control only after validating the entity against your hardware: writes go through `number.set_value`, at most one per five minutes, clamped to the entity's own range, and three ticks of divergence stand the controller back down to Observe. Control needs the number entity; with only the sensor the page refuses it. |
 | Lowest compressor frequency | 20 Hz | 1–250, 1 steps | The bottom of the compressor's frequency range, used when only the sensor is configured or when the number entity does not publish its own minimum. The learned map is divided across this range. |
 | Highest compressor frequency | 120 Hz | 1–250, 1 steps | The top of that range. A number entity's own maximum always wins over this. |
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index 8fcdad60f9..b0b34bbeb5 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -695,9 +695,16 @@ carries a bar scaled to the biggest month in the table, which answers "compared
 with the others" without quoting a target the page does not show. The open
 month is an estimate until it closes, and is badged as one; a month with no
 settled rows yet says so in words rather than drawing an empty table. The
-baseline has no wood, so where wood is configured the receipt and the table
-both say the saving includes heat from wood and that firewood's cost is not
-counted. On a wood house the baseline is scaled to the meter over the hours
+baseline has no wood, so where wood is configured the saving subtracts an
+estimated firewood cost: the wood heat the model attributes to the fire times
+the firewood price per kWh of useful heat, and the receipt and the table label
+it estimated because burned firewood is not measured. Where the firewood price
+or the sensors the estimate needs (valve outlet temperature and wood-tank top
+temperature) are missing, the cost is not counted, the receipt and the table say
+the saving includes heat from wood and that its cost is not counted, and a month
+in which wood heated without a usable estimate states no saving and is badged
+"firewood not counted" in the table. Each month's note follows that month's own
+row, not the price in force today. On a wood house the baseline is scaled to the meter over the hours
 wood did not heat, and only where too few of those were metered is it scaled
 by the whole month, upwards only. A month whose booked baseline used under
 half the energy the meter recorded (`METER_FLOOR` in `ledger.py`, over at least
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index 1461cbfce4..1e2a1096b7 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -949,9 +949,15 @@ for water the pump never made — and cannot eat the buffer's
 safe-temperature headroom, so the plan keeps charging cheap hours right through
 a burn. Heat still in the wood tank at day's end counts in the thermal-battery
 view, up to 95 °C. The savings reference has no wood at all, so wood's heat
-counts in the saving and firewood's cost is not counted; the savings page, the
-Plan Monthly Savings sensor and the notifications blueprint's monthly receipt
-say so where wood is configured. The reference is scaled to the meter, and on a
+counts in the saving, so with wood configured the saving subtracts an estimated
+firewood cost: the wood heat the model attributes to the fire times the
+configured firewood price per kWh of useful heat (from price per m³, wood type,
+packing and furnace efficiency). It is labelled estimated because burned
+firewood is not measured. Where the firewood price or the sensors the estimate
+needs (valve outlet temperature and wood-tank top temperature) are missing, the
+cost is not counted, and a month in which wood heated without a usable estimate
+states no saving. The savings page, the Plan Monthly Savings sensor and the
+notifications blueprint's monthly receipt say which applies. The reference is scaled to the meter, and on a
 wood house only over the intervals wood did not heat, so a meter that falls
 under the plan during a fire cannot cancel wood's heat; where too few such
 intervals were metered, the whole month's scale applies and only raises it. A fire the plan did not foresee moves
diff --git a/tests/card.mjs b/tests/card.mjs
index 096153e10f..d6fe840608 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -3453,13 +3453,23 @@ check("the hand-scheduled reason has a label",
     /Covers spot energy, grid energy fee, capacity charge\. The savings figure compares only the spot price and the per-kWh grid fee\./.test(rcpPage));
   check("UX-6: the saving against a thermostat is the month's own row",
     /Saved 148\.00 SEK \(19 %\) against a plain thermostat/.test(rcpPage));
-  // R10-SAV-WOOD-HEAT (owner ruling, 2026-11-04): the reference has no wood, so
-  // on a house with wood configured the receipt's saving states, beside the
-  // figure, that it includes wood's heat and not firewood's cost, in en and sv.
-  // The null control is the page above: no wood configured, no disclaimer.
-  const rcpWood = (lang) => {
+  // R10-SAV-WOOD-HEAT (owner ruling, 2026-11-04; amended 2026-12-02): the
+  // reference has no wood, so on a house with wood configured the saving
+  // subtracts an estimated firewood cost, labelled estimated; a month whose
+  // cost is not counted states no saving, is badged, and says why. Each label
+  // is the month row's own: the sensor's attribute, which follows the price in
+  // force now, is set to the other label and must not move a note. The null
+  // control is the page above: no wood, no note and no badge.
+  // removed: wood taken out of the config after the month was booked, so the
+  // sensor carries no label and the plan no wood view; only the row does.
+  const rcpWood = (lang, rowCost, removed = false) => {
     const st = JSON.parse(JSON.stringify(rcpStates));
-    st[DEFAULT_SPACE].attributes.wood_fuel = { ready: true, cheaper: false, show_whatif: true, slots: [] };
+    const sav = st["sensor.heat_pump_optimizer_monthly_savings"].attributes;
+    sav.saving_wood_cost = rowCost === "estimated" ? "not_counted" : "estimated";
+    Object.assign(sav.savings_months[0], { saving_wood_cost: rowCost },
+      rowCost === "not_counted" ? { savings_sek: null, savings_pct: null } : {});
+    if (removed) delete sav.saving_wood_cost;
+    else st[DEFAULT_SPACE].attributes.wood_fuel = { ready: true, cheaper: false, show_whatif: true, slots: [] };
     const c = build(st);
     c.hass = { states: st, language: lang };
     c._onCardClick({});
@@ -3467,12 +3477,36 @@ check("the hand-scheduled reason has a label",
     c._render();
     return collect(c.shadowRoot).join("\n");
   };
-  const rcpWoodNote = (page) => (page.match(/receipt-wood-note">([^<]*)/) || [])[1] || "";
-  check("the receipt's saving on a wood house says it includes wood's heat, not firewood's cost (en, sv); none without wood",
-    rcpWoodNote(rcpWood("en")) === "The saving includes heat from wood. Firewood's cost is not counted." &&
-    rcpWoodNote(rcpWood("sv-SE")) === "Sparandet inkluderar värme från ved. Vedens kostnad räknas inte." &&
-    !/receipt-wood-note/.test(rcpPage),
-    `${rcpWoodNote(rcpWood("en"))} | ${rcpWoodNote(rcpWood("sv-SE"))}`);
+  const rcpWoodNotes = (page) => [
+    (page.match(/receipt-wood-note">([^<]*)/) || [])[1] || "",
+    (page.match(/savings-wood-note"[^>]*>([^<]*)/) || [])[1] || "",
+    (page.match(/savings-wood">([^<]*)/) || [])[1] || "",
+  ];
+  const woodNoteEn = "The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.";
+  const woodNoteSv = "Sparandet inkluderar värme från ved. Vedens kostnad räknas inte: dess pris eller givarna som uppskattar den saknas.";
+  const woodEstEn = "The saving subtracts an estimated firewood cost.";
+  const woodEstSv = "Sparandet drar av en uppskattad vedkostnad.";
+  const rcpWoodUnEn = rcpWoodNotes(rcpWood("en", "not_counted"));
+  const rcpWoodUnSv = rcpWoodNotes(rcpWood("sv-SE", "not_counted"));
+  check("a wood month whose firewood cost is not counted states no saving, is badged, and says why on the receipt and the table (en, sv), by its own row",
+    rcpWoodUnEn.join("|") === `${woodNoteEn}|${woodNoteEn}|firewood not counted` &&
+    rcpWoodUnSv.join("|") === `${woodNoteSv}|${woodNoteSv}|ved ej räknad` &&
+    !/Saved [0-9.]+ SEK/.test(rcpWood("en", "not_counted")),
+    `${rcpWoodUnEn.join("|")} || ${rcpWoodUnSv.join("|")}`);
+  const rcpWoodEstEn = rcpWoodNotes(rcpWood("en", "estimated"));
+  const rcpWoodEstSv = rcpWoodNotes(rcpWood("sv-SE", "estimated"));
+  check("a wood month with an estimated cost says on the receipt and the table that it is subtracted and estimated (en, sv), unbadged, by its own row",
+    rcpWoodEstEn.join("|") === `${woodEstEn}|${woodEstEn}|` &&
+    rcpWoodEstSv.join("|") === `${woodEstSv}|${woodEstSv}|` &&
+    /Saved 148\.00 SEK/.test(rcpWood("en", "estimated")),
+    `${rcpWoodEstEn.join("|")} || ${rcpWoodEstSv.join("|")}`);
+  check("no wood note and no wood badge without wood",
+    rcpWoodNotes(rcpPage).join("") === "");
+  const rcpWoodGone = ["not_counted", "estimated"].map((cost) => rcpWoodNotes(rcpWood("en", cost, true)).join("|"));
+  check("a month booked with wood keeps its note and badge once wood is removed from the config, by its own row",
+    rcpWoodGone[0] === rcpWoodUnEn.join("|") && rcpWoodGone[1] === rcpWoodEstEn.join("|") &&
+    /Saved 148\.00 SEK/.test(rcpWood("en", "estimated", true)) && !/Saved [0-9.]+ SEK/.test(rcpWood("en", "not_counted", true)),
+    rcpWoodGone.join(" || "));
   // R10-SAV-METER-FLOOR: a month whose booked reference fell under the meter
   // floor states no saving; the receipt and the table say why, in en and sv.
   // The null control is the page above: no row under the floor, no note.
diff --git a/tests/card_browser.mjs b/tests/card_browser.mjs
index a062329a41..c7960179c6 100644
--- a/tests/card_browser.mjs
+++ b/tests/card_browser.mjs
@@ -308,7 +308,8 @@ function gridStates(plan) {
       steps: [["cardClick"], ["page", "savings"]] }),
     S("savings_page_wood", { states: { ...wood({ cheaper: false, show_whatif: true, ready: true, slots: [] }),
       "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1", attributes: { unit_of_measurement: "SEK", savings_months: [
-        { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: null, savings_pct: null, old_basis: true }] } } },
+        { month: "2026-01", baseline_sek: 900, actual_sek: 820, savings_sek: 80, savings_pct: 8.9, saving_wood_cost: "estimated" },
+        { month: "2025-12", baseline_sek: 700, actual_sek: 712, savings_sek: null, savings_pct: null, old_basis: true, saving_wood_cost: "not_counted" }] } } },
       steps: [["cardClick"], ["page", "savings"]] }),
     S("savings_page_floor", { states: { ...planStates(plan), "sensor.heat_pump_optimizer_plan_monthly_savings": { state: "8.1",
       attributes: { unit_of_measurement: "SEK", savings_months: [
@@ -2592,7 +2593,10 @@ try {
     `in the thinnest savings table`);
   // R10-HOTFIX-SAV-ESTIMATE: an old-basis month draws its two columns, a dash
   // for the saving and the percent, and the note; a house with wood configured
-  // carries the disclaimer, painted, and a house without it does not.
+  // carries the disclaimer, painted, and a house without it does not. The note
+  // is keyed on each row's saving_wood_cost, which the ledger (_fuel_columns)
+  // writes with wood configured only: the old-basis month predates its fuel
+  // line, so "not_counted", and the priced month "estimated".
   const savingsRows = (woodConfigured) => clipPage.evaluate(async ([st]) => {
     document.body.innerHTML = "";
     const card = document.createElement("heatpump-optimizer-card");
@@ -2604,21 +2608,23 @@ try {
     card.dialog.page = "savings";
     card._render();
     await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
-    const note = card.shadowRoot.querySelector(".savings-wood-note");
+    const notes = [...card.shadowRoot.querySelectorAll(".savings-wood-note")];
     return {
-      note: note && note.getClientRects().length > 0 ? note.textContent.trim() : "",
-      noteRight: note ? note.getBoundingClientRect().right : 0,
+      notes: notes.map((n) => (n.getClientRects().length > 0 ? n.textContent.trim() : "")),
+      noteRight: Math.max(0, ...notes.map((n) => n.getBoundingClientRect().right)),
       rows: [...card.shadowRoot.querySelectorAll(".savings-table tbody tr")].map((tr) => ({
         cells: [...tr.querySelectorAll("td")].map((td) => td.textContent.trim().replace(/\s+/g, " ")),
         old: !!tr.querySelector(".savings-old"),
+        unpriced: !!tr.querySelector(".savings-wood"),
         barWidth: tr.querySelector(".sv-mag")?.getBoundingClientRect().width ?? -1,
       })),
     };
   }, [(() => {
+    const wood = (cost) => (woodConfigured ? { saving_wood_cost: cost } : {});
     const st = { ...clipStates, "sensor.heat_pump_optimizer_monthly_savings": {
       state: "0", attributes: { unit_of_measurement: "SEK", savings_months: [
-        { month: "2026-09", baseline_sek: 1779.92, actual_sek: 344.81, savings_sek: null, savings_pct: null, old_basis: true, estimated: false },
-        { month: "2026-12", baseline_sek: 900, actual_sek: 1500, savings_sek: -600, savings_pct: -66.7, old_basis: false, estimated: false },
+        { month: "2026-09", baseline_sek: 1779.92, actual_sek: 344.81, savings_sek: null, savings_pct: null, old_basis: true, estimated: false, ...wood("not_counted") },
+        { month: "2026-12", baseline_sek: 900, actual_sek: 1500, savings_sek: -600, savings_pct: -66.7, old_basis: false, estimated: false, ...wood("estimated") },
       ] } } };
     st[DEFAULT_SPACE] = { ...st[DEFAULT_SPACE], attributes: { ...st[DEFAULT_SPACE].attributes,
       wood_fuel: woodConfigured ? { ready: true, cheaper: false, show_whatif: true } : { ready: false, cheaper: false, show_whatif: false } } };
@@ -2636,10 +2642,16 @@ try {
     statedRow?.cells[3].includes("-600.00") && statedRow.cells[4] === "-67%" && !statedRow.old && statedRow.barWidth > 0,
     JSON.stringify(statedRow));
   check("a house with wood configured carries the disclaimer, painted within a phone's width",
-    /includes heat from wood/.test(woodPage.note) && /not counted/.test(woodPage.note) && woodPage.noteRight <= 320.5,
-    JSON.stringify([woodPage.note, woodPage.noteRight]));
+    woodPage.notes.length === 2 && /estimated firewood cost/.test(woodPage.notes[0])
+      && /includes heat from wood/.test(woodPage.notes[1]) && /not counted/.test(woodPage.notes[1])
+      && woodPage.noteRight > 0 && woodPage.noteRight <= 320.5,
+    JSON.stringify([woodPage.notes, woodPage.noteRight]));
+  check("and only the month its row withholds wood's cost for is badged so",
+    oldRow?.unpriced === true && statedRow?.unpriced === false,
+    JSON.stringify([oldRow?.unpriced, statedRow?.unpriced]));
   check("a house with no wood configured carries none",
-    plainPage.note === "" && plainPage.rows.length === 2, JSON.stringify(plainPage.note));
+    plainPage.notes.length === 0 && plainPage.rows.length === 2 && plainPage.rows.every((r) => !r.unpriced),
+    JSON.stringify(plainPage.notes));
   await clipPage.close();
 
   // #258: axis unit labels must not ink-collide with their top tick once the
diff --git a/tests/case_select.py b/tests/case_select.py
index cb4f4a6027..c7a01118e1 100644
--- a/tests/case_select.py
+++ b/tests/case_select.py
@@ -66,7 +66,7 @@ VERSION = 1
 SCRIPTS = ("tests/features.py", "tests/entities.py", "tests/features_plan.py",
            "tests/features_surface.py", "tests/features_inputs.py",
            "tests/features_model.py",
-           "tests/features_actuation.py")
+           "tests/features_actuation.py", "tests/features_cycle.py")
 _TOOL_ID = 4  # a sys.monitoring tool slot no debugger, profiler or coverage tool claims
 
 # In-place methods that change their receiver (design 25fa1f76, section 3).
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index 5bc868b91c..0302de0bc0 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 68 -> 70 and script_runs_full_case_pr 80 -> 82 (R11-REINTAKE-test-barriers, D1-s1-02, under the owner's scope-all mandate 6893738184): tests/features_cycle.py, the cycle seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names cycle for the harness on_unload-order span, which the freeze refuses in features.py by its line cap), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "42d4b33cf33334bf79fdf5f6e1486221d948430e",
- "script_runs_full_case_pr": 80,
- "script_runs_per_push": 68
+ "script_runs_full_case_pr": 82,
+ "script_runs_per_push": 70
 }
diff --git a/tests/closures.json b/tests/closures.json
index 787c07f9d3..f9bced3f22 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -7,6 +7,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/seam_map.json",
    "tests/structure.py",
@@ -308,6 +309,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/structure.py",
    "tools/audit/archscore/__init__.py",
@@ -373,6 +375,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -1883,6 +1886,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_cycle.py",
    "tests/features_inputs.py",
    "tests/features_model.py",
    "tests/features_plan.py",
@@ -2340,6 +2344,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_cycle.py",
    "tests/features_frozen_budgets.json",
    "tests/features_inputs.py",
    "tests/features_model.py",
@@ -2635,6 +2640,8 @@
    "tools/ci/codescan_wait.py",
    "tools/ci/gate.py",
    "tools/ci/ghapi.py",
+   "tools/ci/nightly_gate.py",
+   "tools/ci/nightly_lanes.json",
    "tools/ci/prelude.py",
    "tools/ci/ruleset_cutover.py",
    "tools/ci/selftest_scope.py",
@@ -3240,6 +3247,129 @@
    "tests/plants.py",
    "tests/profiles.py"
   ],
+  "tests/features_cycle.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
+   "custom_components/heatpump_optimizer/away.py",
+   "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/battery.py",
+   "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/comfort_band.py",
+   "custom_components/heatpump_optimizer/comfort_floor.py",
+   "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/coordinator.py",
+   "custom_components/heatpump_optimizer/cop_law.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_charges.py",
+   "custom_components/heatpump_optimizer/dhw_draws.py",
+   "custom_components/heatpump_optimizer/dhw_learning.py",
+   "custom_components/heatpump_optimizer/dhw_planner.py",
+   "custom_components/heatpump_optimizer/dhw_schedule.py",
+   "custom_components/heatpump_optimizer/dhw_start.py",
+   "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/disinfection.py",
+   "custom_components/heatpump_optimizer/draw_range.py",
+   "custom_components/heatpump_optimizer/drift.py",
+   "custom_components/heatpump_optimizer/driving_grade.py",
+   "custom_components/heatpump_optimizer/duty_ledger.py",
+   "custom_components/heatpump_optimizer/duty_legs.py",
+   "custom_components/heatpump_optimizer/duty_switch.py",
+   "custom_components/heatpump_optimizer/early_cutoff.py",
+   "custom_components/heatpump_optimizer/entity.py",
+   "custom_components/heatpump_optimizer/entry_config.py",
+   "custom_components/heatpump_optimizer/external_heat.py",
+   "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
+   "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/inputs.py",
+   "custom_components/heatpump_optimizer/issues.py",
+   "custom_components/heatpump_optimizer/learner_progress.py",
+   "custom_components/heatpump_optimizer/learning_freeze.py",
+   "custom_components/heatpump_optimizer/ledger.py",
+   "custom_components/heatpump_optimizer/legionella.py",
+   "custom_components/heatpump_optimizer/log_latch.py",
+   "custom_components/heatpump_optimizer/manual_plan.py",
+   "custom_components/heatpump_optimizer/mixing_valve.py",
+   "custom_components/heatpump_optimizer/modbus_prefill.py",
+   "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/number_restore.py",
+   "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/open_meteo.py",
+   "custom_components/heatpump_optimizer/optimizer.py",
+   "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_slots.py",
+   "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/power_guard.py",
+   "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/price_model.py",
+   "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/pump_arbiter.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pump_schedule.py",
+   "custom_components/heatpump_optimizer/pump_signals.py",
+   "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/room_history.py",
+   "custom_components/heatpump_optimizer/room_record.py",
+   "custom_components/heatpump_optimizer/rooms.py",
+   "custom_components/heatpump_optimizer/running_signal.py",
+   "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/slab_seed.py",
+   "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/snapshots.py",
+   "custom_components/heatpump_optimizer/solve_gate.py",
+   "custom_components/heatpump_optimizer/store.py",
+   "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/sysid.py",
+   "custom_components/heatpump_optimizer/tariff.py",
+   "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_cycle.py",
+   "tests/golden.py",
+   "tests/harness.py",
+   "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/const.py",
+   "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
+   "tests/hastub/homeassistant/helpers/__init__.py",
+   "tests/hastub/homeassistant/helpers/aiohttp_client.py",
+   "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/device_registry.py",
+   "tests/hastub/homeassistant/helpers/dispatcher.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py",
+   "tests/plants.py",
+   "tests/profiles.py"
+  ],
   "tests/features_inputs.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
@@ -5030,6 +5160,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -5339,6 +5470,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -5871,6 +6003,7 @@
    "tools/audit/seat/topic_grammar.py",
    "tools/audit/seat/unread.py",
    "tools/audit/seat/verdict_audit.py",
+   "tools/audit/seat/verify_eight.py",
    "tools/policy/budget_raise_gate.py",
    "tools/policy/figure_lint.mjs",
    "tools/policy/fixtures/policy-rot/prepr/raise/bare-payments.md",
@@ -5919,6 +6052,7 @@
    "dev/audit/harnesses/d907_kernel_band.py",
    "dev/audit/harnesses/dependabot_stale_hash.py",
    "dev/audit/harnesses/dhw_entry_from_stop.py",
+   "dev/audit/harnesses/dhw_short_charge.py",
    "dev/audit/harnesses/drain_admission_probe.py",
    "dev/audit/harnesses/draw_map_linearity.py",
    "dev/audit/harnesses/draw_map_rows.py",
@@ -6210,6 +6344,7 @@
    "dev/audit/harnesses/r11_cop_map.py",
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
    "dev/audit/harnesses/r11_d0_solver_basins.py",
+   "dev/audit/harnesses/r11_d12_idle_floor.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
    "dev/audit/harnesses/r11_denominator_planted.py",
    "dev/audit/harnesses/r11_dhw_seeds_sweep.py",
@@ -6218,6 +6353,7 @@
    "dev/audit/harnesses/r11_fast_shards_mutants.py",
    "dev/audit/harnesses/r11_fast_shards_random.sh",
    "dev/audit/harnesses/r11_fast_shards_readers.py",
+   "dev/audit/harnesses/r11_flow_meter_house_nsub.py",
    "dev/audit/harnesses/r11_fold_refusal_domain.sh",
    "dev/audit/harnesses/r11_friction_items_census.py",
    "dev/audit/harnesses/r11_full_draw_lift.py",
@@ -6230,6 +6366,8 @@
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
+   "dev/audit/harnesses/r11_nightly_gate_block.py",
+   "dev/audit/harnesses/r11_nightly_gate_replay.py",
    "dev/audit/harnesses/r11_no_indoor_learners.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
    "dev/audit/harnesses/r11_outside_hybrid_source.py",
@@ -6239,7 +6377,9 @@
    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
    "dev/audit/harnesses/r11_owner_fault_latch.py",
    "dev/audit/harnesses/r11_owner_fault_text.py",
+   "dev/audit/harnesses/r11_owner_flow_meter_house.py",
    "dev/audit/harnesses/r11_owner_step_kick.py",
+   "dev/audit/harnesses/r11_owner_wood_cost_saving.py",
    "dev/audit/harnesses/r11_plan_page_inventory.py",
    "dev/audit/harnesses/r11_prompt_cache_prefix.py",
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
@@ -6249,6 +6389,7 @@
    "dev/audit/harnesses/r11_shared_files_p2_mutants.sh",
    "dev/audit/harnesses/r11_slot_floor_null.mjs",
    "dev/audit/harnesses/r11_solve_cost_sweep.py",
+   "dev/audit/harnesses/r11_sysid_measured_heat.py",
    "dev/audit/harnesses/r11_toolchain_mutants.py",
    "dev/audit/harnesses/r11_two_zone_slab.py",
    "dev/audit/harnesses/r11_wallclock_dst.py",
@@ -7589,7 +7730,7 @@
   },
   "tests/backtest.py": {
    "rc": 0,
-   "seconds": 88.5
+   "seconds": 201.1
   },
   "tests/block_duty.py": {
    "rc": 0,
@@ -7601,7 +7742,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 1.4
+   "seconds": 2.0
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7621,7 +7762,7 @@
   },
   "tests/debug_collect.py": {
    "rc": 0,
-   "seconds": 1.5
+   "seconds": 3.2
   },
   "tests/deployment_shape.py": {
    "rc": 0,
@@ -7629,7 +7770,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 212.3
+   "seconds": 228.1
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7653,7 +7794,11 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 5.6
+   "seconds": 6.4
+  },
+  "tests/features_cycle.py": {
+   "rc": 0,
+   "seconds": 1.5
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -7685,7 +7830,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 24.0
+   "seconds": 29.9
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7693,11 +7838,11 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 221.2
+   "seconds": 444.8
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 8.9
+   "seconds": 22.7
   },
   "tests/manual_plan.py": {
    "rc": 0,
@@ -7713,11 +7858,11 @@
   },
   "tests/optimality.py": {
    "rc": 0,
-   "seconds": 387.4
+   "seconds": 615.4
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 2.1
+   "seconds": 2.3
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7725,7 +7870,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1540.0
+   "seconds": 1843.7
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7733,7 +7878,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.7
+   "seconds": 0.8
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 6251964fd2..3b302734ae 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -3161,6 +3161,7 @@ async def entity_clear_survives_the_flow_manager():
     )
 
     not_presented: dict[str, list[str]] = {}
+    _HOUSE_PROBES = (const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY)
     for step in pages:
         keys = [row.key for row in rows if row.step == step]
         seed = {row.key: _stored_seed(row, row.key) for row in rows if row.step == step}
@@ -3192,6 +3193,39 @@ async def entity_clear_survives_the_flow_manager():
                 f"{entry.options.get(key)!r}",
             )
 
+            if key in _HOUSE_PROBES:
+                # R11-OWNER-FLOW-METER-HEAT-P2: a house probe cleared while the
+                # seed keeps the house flow sensor is the save rule's refusal
+                # (flow_meter.house_meter_refusal), so the stored probe stays;
+                # clearing the flow sensor with it saves the clear.
+                flow, entry, _ = fresh_options(pre_options=seed)
+                shown = await getattr(flow, f"async_step_{step}")(None)
+                schema = shown["data_schema"]
+                refused = await getattr(flow, f"async_step_{step}")(schema(_nested_drop(_untouched_post(schema), key)))
+                check(
+                    f"opt_{step}",
+                    "error",
+                    f"clearing {key} while the house flow sensor stays set is refused and keeps it",
+                    (refused.get("errors") or {}).get("base") == "house_flow_meter_needs_probes"
+                    and entry.options.get(key) == seed[key],
+                    f"errors={refused.get('errors')} stored {entry.options.get(key)!r}",
+                )
+                both = _nested_drop(_nested_drop(_untouched_post(schema), key), const.CONF_HOUSE_FLOW_METER_ENTITY)
+                await recover(flow, step, {**both, **SAVE_CLOSE})
+                flow, entry, _ = fresh_options(pre_options=seed)
+                shown = await getattr(flow, f"async_step_{step}")(None)
+                schema = shown["data_schema"]
+                await getattr(flow, f"async_step_{step}")(schema(
+                    _nested_drop(_nested_drop(_untouched_post(schema), key), const.CONF_HOUSE_FLOW_METER_ENTITY)))
+                check(
+                    f"opt_{step}",
+                    "happy",
+                    f"clearing {key} with the house flow sensor clears both",
+                    entry.options.get(key) is None and entry.options.get(const.CONF_HOUSE_FLOW_METER_ENTITY) is None,
+                    f"stored {entry.options.get(key)!r} flow {entry.options.get(const.CONF_HOUSE_FLOW_METER_ENTITY)!r}",
+                )
+                continue
+
             # The browser's post for the same form with THIS picker cleared,
             # then the manager's own validation of it.
             flow, entry, _ = fresh_options(pre_options=seed)
@@ -4336,6 +4370,23 @@ async def residual_statement_branches():
         f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
     )
     await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
+    # R11-OWNER-FLOW-METER-HEAT-P2 (f): behind a valve the house probes pre-fill
+    # from the valve outlet and the floor return; the browser posts the pre-fill
+    # back untouched, and without a house flow sensor neither is stored.
+    _hs, _hr = const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY
+    flow, entry, _ = fresh_options({const.CONF_MIXING_VALVE_MODE: "manual",
+                                    const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout",
+                                    const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fret"})
+    shown = await flow.async_step_entities_metering(None)
+    pre = (suggested_value(shown, _hs), suggested_value(shown, _hr))
+    await flow.async_step_entities_metering(shown["data_schema"](_untouched_post(shown["data_schema"])))
+    check(
+        "opt_entities_metering",
+        "happy",
+        "the house probes pre-fill from the valve outlet and floor return; an untouched save stores neither",
+        pre == ("sensor.vout", "sensor.fret") and _hs not in entry.options and _hr not in entry.options,
+        f"pre={pre} stored={entry.options.get(_hs)!r}/{entry.options.get(_hr)!r}",
+    )
     flow, entry, _ = fresh_options()
     await flow.async_step_entities_metering(None)
     result = await submit(
@@ -6002,6 +6053,19 @@ _NOOP_CONTEXT = {
         const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
         const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
     },
+    # The house circuit's meter is read only with all three of its keys.
+    const.CONF_HOUSE_FLOW_METER_ENTITY: {
+        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply",
+        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.house_return",
+    },
+    const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: {
+        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
+        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.house_return",
+    },
+    const.CONF_HOUSE_RETURN_TEMP_ENTITY: {
+        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
+        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply",
+    },
     const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: {
         const.CONF_MIXING_VALVE_MODE: "smart_write",
         const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve",
diff --git a/tests/entities.py b/tests/entities.py
index 66ecdce6a9..f0791b8ebb 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -3971,6 +3971,8 @@ def _p2_registry(sources):
                      "guarded: normalises the flag after wood_furnace_on(merged)",
                  "thermal_model.py::ThermalParameters.from_config":
                      "guarded: under _on = wood_furnace_on(config)",
+                 "wood_fuel.py::wood_fuel_sek_per_kwh":
+                     "guarded: ANDed with wood_fuel_ready, which requires wood_furnace_on",
                  "quick_setup.py::stored_answers": answer,
              }),
         dict(fact="dhw_enabled", finding="D14-s2-01",
@@ -13972,32 +13974,54 @@ R.check(
     f"{sorted(c.__name__ for c in _wfe_classes - _wfe_seen)}",
 )
 # R10-SAV-WOOD-HEAT (owner ruling, 2026-11-04): the reference has no wood, so on
-# a house with wood configured the entity's saving says it includes wood's heat
-# and not firewood's cost, by the receipt event's one definition. The null
-# controls: no wood_fuel at all, and wood not configured, both state False.
+# a house with wood configured the entity's saving says it includes wood's heat,
+# by the receipt event's one definition. The receipt labels firewood's cost by
+# its month row; the rows where row and price in force disagree are the null
+# controls for that. No wood_fuel at all, and wood not configured, state False.
 from heatpump_optimizer.notifier import _monthly_receipt as _sav_receipt  # noqa: E402
 from heatpump_optimizer import notifier as _sav_notifier  # noqa: E402
 
 
-def _sav_wood(fuel):
+def _sav_wood(fuel, price=None, row_cost=None):
     data = {k: v for k, v in _ATTR_RICH.items() if k != "wood_fuel"}
     if fuel is not None:
         data["wood_fuel"] = fuel
+    if price is not None:
+        data["wood_fuel_sek_per_kwh"] = price
+    if row_cost is not None:
+        data["savings_months"] = [{**data["savings_months"][0], "saving_wood_cost": row_cost},
+                                  *data["savings_months"][1:]]
     attrs = sensor.MonthlySavingsSensor(FakeCoordinator(data), ENTRY).extra_state_attributes
     month = data["savings_months"][0]["month"]
     event = _sav_receipt({**data, "insight": {"monthly_report": {"month": month}}})
-    return attrs.get("saving_includes_wood"), event["receipt"].data["saving_includes_wood"]
+    return (
+        attrs.get("saving_includes_wood"),
+        event["receipt"].data["saving_includes_wood"],
+        attrs.get("saving_wood_cost", "ABSENT"),
+        event["receipt"].data.get("saving_wood_cost", "ABSENT"),
+    )
 
 
 _sav_wood_cases = (
-    _sav_wood({"ready": True, "show_whatif": True}),
+    _sav_wood({"ready": True, "show_whatif": True}, 0.5, "estimated"),
+    _sav_wood({"ready": True, "show_whatif": True}, None, "not_counted"),
+    _sav_wood({"ready": True, "show_whatif": True}, None, "estimated"),
+    _sav_wood({"ready": True, "show_whatif": True}, 0.5, "not_counted"),
     _sav_wood({"ready": False, "show_whatif": False}),
     _sav_wood(None),
 )
 R.check(
     "MonthlySavingsSensor states that a wood house's saving includes wood's heat, as the receipt event does; "
-    "False without wood",
-    _sav_wood_cases == ((True, True), (False, False), (False, False)),
+    "False without wood; the sensor's saving_wood_cost is estimated with a firewood price in force, not_counted "
+    "without, absent without wood; the receipt's is its month row's, whatever price is in force",
+    _sav_wood_cases == (
+        (True, True, "estimated", "estimated"),
+        (True, True, "not_counted", "not_counted"),
+        (True, True, "not_counted", "estimated"),
+        (True, True, "estimated", "not_counted"),
+        (False, False, "ABSENT", "ABSENT"),
+        (False, False, "ABSENT", "ABSENT"),
+    ),
     repr(_sav_wood_cases),
 )
 
@@ -14026,13 +14050,21 @@ _sav_bp_note = re.search(
     r'"savings\.wood_note": "([^"]+)"',
     (_sav_bp_root / ROOT / "www/heatpump-optimizer-card.js").read_text(),
 ).group(1)
+_sav_bp_est = re.search(
+    r'"savings\.wood_estimated": "([^"]+)"',
+    (_sav_bp_root / ROOT / "www/heatpump-optimizer-card.js").read_text(),
+).group(1)
 R.check(
-    "The notifications blueprint's monthly receipt says a wood house's saving includes wood's heat, "
-    "in the card's words, and says nothing without wood",
+    "The notifications blueprint's monthly receipt says a wood house's saving subtracts an estimated firewood "
+    "cost, or includes wood's heat with its cost not counted, in the card's words, and says nothing without wood",
     "saving_includes_wood" in _sav_notifier.EVENT_DATA[_sav_notifier.EVENT_MONTHLY_RECEIPT]
+    and "saving_wood_cost" in _sav_notifier.EVENT_DATA[_sav_notifier.EVENT_MONTHLY_RECEIPT]
     and _sav_bp_msg.count(_sav_bp_note) == 1
+    and _sav_bp_msg.count(_sav_bp_est) == 1
     and re.search(
-        r"\{%-? if data\.saving_sek is not none and data\.saving_includes_wood %\}\s*"
+        r"\{%-? if data\.saving_sek is not none and data\.saving_wood_cost == 'estimated' %\}\s*"
+        + re.escape(_sav_bp_est)
+        + r"\s*\{%-? elif data\.saving_sek is not none and data\.saving_includes_wood %\}\s*"
         + re.escape(_sav_bp_note) + r"\s*\{%-? endif %\}",
         _sav_bp_msg,
     ) is not None,
@@ -14216,8 +14248,8 @@ _PUBLISHED_ATTRS: dict[str, frozenset[str]] = {
         "outage_recovery_active", "projected_peak_cost", "projected_peak_kw"
     }),
     "MonthlySavingsSensor": frozenset(
-        {"plan_replay", "receipts", "saving_includes_wood", "savings_months",
-         "waiting_for"}
+        {"plan_replay", "receipts", "saving_includes_wood", "saving_wood_cost",
+         "savings_months", "waiting_for"}
     ),
     "ObservedCOPSensor": frozenset({
         "cop_samples", "cop_scale", "defrost_buckets", "defrost_derate",
@@ -24432,9 +24464,17 @@ R.check(
 # the resolved tag, never the raw input.
 _NHA_FLOOR = [s for s in _NHA_STEPS if "tests/ha_floor.py verify" in s]
 _NHA_RESOLVE = [s for s in _NHA_STEPS if "id: tag\n" in s]
+_ng_spec = _cig_util.spec_from_file_location("nightly_gate", "tools/ci/nightly_gate.py")
+_ng = _cig_util.module_from_spec(_ng_spec)
+_ng_spec.loader.exec_module(_ng)
+# nightly.yml's arms are the change gate's `ha_images`, which a forced night
+# (every arm owed) reads as both.
 _NHA_MATRICES = [
-    _j.split("image: [", 1)[-1].split("]", 1)[0]
-    for _j in (_NHA_JOB, _workflow_job(_NIGHTLY_YML, "nightly-ha"))
+    _NHA_JOB.split("image: [", 1)[-1].split("]", 1)[0],
+    json.loads(_ng.outputs({_l: (True, "") for _l in _ng.LANES}, None, False, "s", "v")
+               ["ha_images"])
+    if "image: ${{ fromJSON(needs.nightly-gate.outputs.ha_images) }}"
+    in _workflow_job(_NIGHTLY_YML, "nightly-ha") else None,
 ]
 R.check(
     "nightly-ha re-asks the floor-names snapshot in the floor's own image",
@@ -24446,7 +24486,7 @@ R.check(
 R.check(
     "both nightly-ha matrices run exactly the floor and the latest stable, and "
     "the floor arm's tag is the one hacs.json declares, read by the action",
-    _NHA_MATRICES == ['"floor", "stable"', '"floor", "stable"']
+    _NHA_MATRICES == ['"floor", "stable"', ["floor", "stable"]]
     and len(_NHA_RESOLVE) == 1
     and 'json.load(open("hacs.json"))["homeassistant"]' in _NHA_RESOLVE[0]
     and '"$IMAGE" = floor' in _NHA_RESOLVE[0]
@@ -30058,6 +30098,12 @@ R.check(
 # of being watched by nobody -- which is the silence #533 is about, one level
 # further out. tests.yml carries no schedule at all, so none of its jobs can be
 # one (its nightly-ha arm runs on the pull request that changes its driver).
+def _ns_gate_open(body: str) -> "dict[str, str]":
+    # The change gate's outputs read as a night whose inputs all moved: the
+    # derivation asks which jobs the schedule CAN run, as before the gate.
+    return {_o: "true" for _o in re.findall(r"needs\.[\w-]+\.outputs\.\w+", body)}
+
+
 def _ns_nightly_lanes(text: str) -> "list[str]":
     _body = text.split("\njobs:", 1)[1]
     _ids = re.findall(r"^  ([A-Za-z][\w-]*):$", _body, re.M)
@@ -30066,7 +30112,8 @@ def _ns_nightly_lanes(text: str) -> "list[str]":
     def _runs(_n, _ev):
         _ctx = {"github.event_name": _ev, "github.ref": "refs/heads/main",
                 "inputs.lanes": "all",
-                **{f"needs.{_m}.result": _v for _m, _v in _ok.items()}}
+                **{f"needs.{_m}.result": _v for _m, _v in _ok.items()},
+                **_ns_gate_open(_body)}
         return _gh_eval(_gh_if(_workflow_job(_body, _n)), _ctx)
     return sorted(_n for _n in _ids if _runs(_n, "schedule") and not _runs(_n, "push"))
 
@@ -30087,8 +30134,8 @@ R.check(
 # The derivation's null control: a lane whose `if:` admits the push too (the
 # record beat's shape) is not a nightly lane, and one added on the schedule is.
 _NS_PLANT = _NIGHTLY_YML.replace(
-    "\n  slow:\n    if: github.event_name != 'push' && inputs.lanes != 'beat'\n",
-    "\n  slow:\n    if: github.event_name != 'pull_request'\n", 1) + (
+    "\n  slow:\n    needs: [nightly-gate]\n    if: >-\n      github.event_name != 'push' && inputs.lanes != 'beat'\n",
+    "\n  slow:\n    needs: [nightly-gate]\n    if: >-\n      github.event_name != 'pull_request'\n", 1) + (
     "\n  planted-lane:\n    if: github.event_name == 'schedule'\n    runs-on: x\n")
 R.check(
     "and the derivation drops a lane that also runs on push and adds one that runs on the schedule (null control)",
@@ -30104,7 +30151,7 @@ def _nightly_runs_on(_text: str, _ev: str, _lanes: str) -> "dict[str, bool]":
     _body = _text.split("\njobs:", 1)[1]
     _ids = re.findall(r"^  ([A-Za-z][\w-]*):$", _body, re.M)
     _ctx = {"github.event_name": _ev, "github.ref": "refs/heads/main", "inputs.lanes": _lanes,
-            **{f"needs.{_m}.result": "success" for _m in _ids}}
+            **{f"needs.{_m}.result": "success" for _m in _ids}, **_ns_gate_open(_body)}
     return {_n: _gh_eval(_gh_if(_workflow_job(_body, _n)), _ctx) for _n in _ids}
 
 
@@ -30156,6 +30203,9 @@ _NS_LIVE = [_ns_job("nightly-ha (stable)", "success"),
             _ns_job("mutation-nightly", "success"),
             _ns_job("mutation-ledger", "success"),
             _ns_job("mutation-ledger-push", "success"),
+            _ns_job("mutation-ledger-plan", "success"),
+            _ns_job("nightly-gate", "success"),
+            _ns_job("nightly-gate-record", "success"),
             _ns_job("fast", "skipped")]
 _NS_LAST_NIGHT = _ns_run(1, "2026-09-10T02:17:00Z")
 _NS_CASES = {
@@ -37583,6 +37633,101 @@ _MUTN_JOB = _workflow_job(_NIGHTLY_YML, "mutation-nightly")
 # request's suite, and a grader after that in the same job is not the base's.
 _COV_JOB = _workflow_job(_TESTS_YML, "coverage-ratchet")
 
+# A worker tree's cached bytecode (R11-MUTATION-TABLE-BASELINE): a same-width
+# mutant written within the second its tree last ran keeps the source's size
+# and whole-second mtime, so CPython validates the stale `.pyc`. The check
+# drives a synthetic tree with every write pinned to one mtime, as on a fast
+# host. It takes both orders the drive takes. An eager baseline then a mutant:
+# a stale original reads the mutant as survived. A lazy baseline after a
+# mutant's restore: a stale mutant reads the baseline red, CI's shard 1. The
+# control writes the same sequences with a bare `write_text` and must read
+# stale, or the check would pass on a host that never caches.
+_PYC_DRIVER = ("import sys\nsys.path.insert(0, '.')\nimport fx\n"
+               "sys.exit(0 if fx.X == 1 else 1)\n")
+
+
+def _pyc_sequence(swap, eager: bool) -> tuple[int, ...]:
+    """Exit codes of (baseline,) mutant, restored baseline on one tree."""
+    def _same_second(_f: Path) -> None:
+        os.utime(_f, (1_700_000_000, 1_700_000_000))
+
+    with tempfile.TemporaryDirectory() as _d:
+        _t = Path(_d)
+        _fx = _t / "fx.py"
+        (_t / "driver.py").write_text(_PYC_DRIVER)
+        _fx.write_text("X = 1\n")
+        _same_second(_fx)
+        _rcs = [_mut.run_script("driver.py", _t, 60).rc] if eager else []
+        with swap(_fx, "X = 2\n"):
+            _same_second(_fx)
+            _rcs.append(_mut.run_script("driver.py", _t, 60).rc)
+        _same_second(_fx)
+        _rcs.append(_mut.run_script("driver.py", _t, 60).rc)
+        return tuple(_rcs)
+
+
+@_contextlib.contextmanager
+def _pyc_bare_swap(path: Path, text: str):
+    original = path.read_text()
+    path.write_text(text)
+    try:
+        yield path
+    finally:
+        path.write_text(original)
+
+
+def _pyc_null_swap(path: Path, text: str):
+    return _mut.null_edit(path.parent, {"file": path.name, "line": 1,
+                                        "new": text.rstrip("\n")})
+
+
+_PYC_GOT = {_o: _pyc_sequence(_mut.source_swapped, _o == "eager")
+            for _o in ("eager", "lazy")}
+_PYC_GOT["null"] = _pyc_sequence(_pyc_null_swap, False)
+# The drive is a closure inside main(), unreachable without a tree and a
+# driver, so its wiring is read from the source. It is the `drive` calling
+# run_script; the pin selftest's fake shares the name. Its mutant write is a
+# `source_swapped` context. Its one other write restores a hidden ledger row
+# (`p`), never a source. verify_eight.py's `worker` mutates early_cutoff.py in
+# reused worktrees that tests/features.py imports from, so it swaps through
+# the same context and writes nothing bare.
+def _pyc_wiring(_f: ast.AST) -> tuple[bool, list[str]]:
+    return (any(isinstance(_c, ast.Call) and "source_swapped" in (
+                    getattr(_c.func, "id", ""), getattr(_c.func, "attr", ""))
+                for _w in ast.walk(_f) if isinstance(_w, ast.With)
+                for _i in _w.items for _c in [_i.context_expr]),
+            sorted(ast.unparse(_c.func) for _c in ast.walk(_f)
+                   if isinstance(_c, ast.Call)
+                   and isinstance(_c.func, ast.Attribute)
+                   and _c.func.attr in ("write_text", "write_bytes")))
+
+
+def _pyc_fns(_src: Path, _name: str, _calls: str) -> list[ast.FunctionDef]:
+    return [_n for _n in ast.walk(ast.parse(_src.read_text()))
+            if isinstance(_n, ast.FunctionDef) and _n.name == _name
+            and any(_calls in (getattr(_c, "id", ""), getattr(_c, "attr", ""))
+                    for _c in ast.walk(_n))]
+
+
+_PYC_WIRING = [_pyc_wiring(_f) for _f in
+               _pyc_fns(Path(_mut.__file__), "drive", "run_script")]
+_PYC_SEAT = [_pyc_wiring(_f) for _f in _pyc_fns(
+    Path("tools/audit/seat/verify_eight.py"), "worker", "run")]
+_PYC_CONTROL = {_o: _pyc_sequence(_pyc_bare_swap, _o == "eager")
+                for _o in ("eager", "lazy")}
+R.check(
+    "a mutant swapped into a worker tree within one mtime second runs as the "
+    "mutant, and the baseline after its restore runs green, in both orders and "
+    "through null_edit, the drive and verify_eight.py's worker swapping "
+    "through it; a bare write of the same sequences reads the cached bytecode",
+    _PYC_GOT == {"eager": (0, 1, 0), "lazy": (1, 0), "null": (1, 0)}
+    and _PYC_CONTROL == {"eager": (0, 0, 0), "lazy": (1, 1)}
+    and _PYC_WIRING == [(True, ["p.write_text"])]
+    and _PYC_SEAT == [(True, [])],
+    f"swapped={_PYC_GOT} bare={_PYC_CONTROL} drive={_PYC_WIRING} "
+    f"seat={_PYC_SEAT}",
+)
+
 # The reach skip (#1930 fold (e)): a mutant x driver pair is not driven when
 # the driver's traced baseline never executed the mutated line. One wrong
 # skip loses a real killer, so what is pinned is every way a row is REFUSED,
@@ -37802,13 +37947,266 @@ R.check(
 )
 
 
+# The nightly change gate (owner order, tvofi 2026-12-05), through its own
+# decision function and the tree's measured lane closures (`all_paths`), never
+# a restated rule. Null controls: an unchanged night runs nothing and says so;
+# an HA-only bump runs the stable arm alone; a docs-only move runs no lane. A
+# move inside one closure runs that lane; the workflow itself reaches every
+# lane; no record, a last sha off main's ancestry, or a forced run (the gate
+# disabled) runs every lane. The reporter half: a lane the gate skipped is
+# satisfied only by the recorded run showing that job green at that sha.
+# The case table is INERT, so these rows read the tree's closures with an
+# empty one; `lane_paths`' own check below drives a case table.
+try:
+    _NG_PATHS = _ng.all_paths(cases={})
+    _NG_REC = {"sha": "a" * 40, "ha": "2026.12.0",
+               "lanes": {_l: {"sha": "a" * 40, "run": "7"} for _l in _ng.LANES}}
+
+    def _ng_runs(record, sha="b" * 40, ha="2026.12.0", changed=(), forced=False):
+        _d, _u = _ng.decide(record, sha, ha, lambda _b: None if changed is None else list(changed),
+                            _NG_PATHS, forced)
+        return sorted(_l for _l, (_go, _) in _d.items() if _go), _u
+    _NG_ALL = sorted(_ng.LANES)
+    _ng_same = _ng.decide(_NG_REC, "a" * 40, "2026.12.0", lambda _b: [], _NG_PATHS)
+    _ng_out = _ng.outputs(_ng_same[0], _NG_REC, _ng_same[1], "a" * 40, "2026.12.0")
+    _NG_GOT = [
+        _ng_runs(_NG_REC, sha="a" * 40) == ([], True)
+        and _ng_out["summary"] == f"NIGHTLY UNCHANGED sha={'a' * 40} ha=2026.12.0"
+        and _ng_out["ha_images"] == "[]" and json.loads(_ng_out["satisfied"])["slow"]["run"] == "7",
+        _ng_runs(_NG_REC, sha="a" * 40, ha="2027.1.0") == (["nightly-ha (stable)"], False),
+        _ng_runs(_NG_REC, changed=["docs/design/2026-09-05-away-plan-toggle/design.md",
+                                   "ROADMAP.md"]) == ([], False),
+        # Every tracked path slow or nightly-ha reads, a mutation driver reads
+        # too (measured), so the one-lane probes are files no recording has yet.
+        _ng_runs(_NG_REC, changed=["tests/replay/new_case.json"]) == (["slow"], False),
+        _ng_runs(_NG_REC, changed=[".github/actions/nightly-ha/new.sh"])
+        == (["nightly-ha (floor)", "nightly-ha (stable)"], False),
+        _ng_runs(_NG_REC, changed=["tests/mutation_table.py"]) == (["mutation-ledger", "mutation-nightly"], False),
+        _ng_runs(_NG_REC, changed=[".github/workflows/nightly.yml"]) == (_NG_ALL, False),
+        _ng_runs(None) == (_NG_ALL, False) and _ng_runs({"bad": 1}) == (_NG_ALL, False),
+        _ng_runs(_NG_REC, changed=None) == (_NG_ALL, False),
+        _ng_runs(_NG_REC, sha="a" * 40, forced=True) == (_NG_ALL, False),
+        _ng.new_record(_NG_REC, "b" * 40, "2026.12.0", "9", ["slow"])["lanes"]["slow"]
+        == {"sha": "b" * 40, "run": "9"}
+        and _ng.new_record(_NG_REC, "b" * 40, "2026.12.0", "9", ["slow"])["lanes"]["mutation-ledger"]
+        == {"sha": "a" * 40, "run": "7"},
+    ]
+    _ng_notice = {"slow": {"sha": "a" * 40, "run": "7", "job": "slow"}}
+    _ng_jobs = [*(_j for _j in _NS_LIVE if _j["name"] != "slow"), _ns_job("slow", "skipped")]
+    _ng_run7 = {"head_sha": "a" * 40}
+    _NG_REPORT = [
+        _nstatus.gate_satisfied(_ng_notice, {"7": (_ng_run7, [_ns_job("slow", "success")])}),
+        _nstatus.gate_satisfied(_ng_notice, {"7": (_ng_run7, [_ns_job("slow", "failure")])}),
+        _nstatus.gate_satisfied(_ng_notice, {"7": ({"head_sha": "c" * 40}, [_ns_job("slow", "success")])}),
+        _nstatus.gate_satisfied(_ng_notice, {}),
+        _nstatus.gate_notice([{"title": "NIGHTLY GATE", "message": json.dumps(_ng_notice)}]) == _ng_notice,
+        _nstatus.verdict(_NS_LAST_NIGHT, None, _ng_jobs, _NS_NOW, satisfied={"slow": "run 7"})[0],
+        _nstatus.verdict(_NS_LAST_NIGHT, None, _ng_jobs, _NS_NOW)[0],
+    ]
+except Exception as _ng_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _NG_GOT = _NG_REPORT = [f"{type(_ng_exc).__name__}: {_ng_exc}"]
+R.check(
+    "the nightly gate runs a lane only when its inputs moved, and fails open to running",
+    _NG_GOT == [True] * 11,
+    "(unchanged, HA-only, docs-only, a replay case -> slow, the action -> HA arms, mutation_table -> "
+    "mutation lanes, workflow -> all, no record, off ancestry, forced, record carries "
+    f"skipped lanes) -> {_NG_GOT}",
+)
+# The gate's own inputs and outputs. The first is a lane's measured closure (a
+# script's recorded closure, its case closures' indexed files, `drivers_of`'s
+# scripts). The rest are git's answer in a scratch repository (an ancestor's
+# diff, and None off the ancestry), the step outputs, and the two subcommands
+# end to end.
+try:
+    _ng_decl = {"common": ["g"], "lanes": {"x": {"drivers_of": ["custom_components/*"],
+                                                 "scripts": ["tests/c.py"], "paths": ["h"]}}}
+    _ng_cl = {"closures": {"tests/a.py": ["custom_components/p.py", "q"], "tests/b.py": ["r"],
+                           "tests/c.py": ["s"]}}
+    _ng_cc = {"files": ["f0", "f1", "f2"],
+              "scripts": {"tests/a.py": {"header": [0], "spans": {"c": [2, 9, -1]}}}}
+    with _tempfile.TemporaryDirectory() as _ng_td:
+        _ng_env = throwaway_git_init(_ng_td, "-q")
+        _ng_g = lambda *a: subprocess.run(  # noqa: E731
+            ["git", *a], cwd=_ng_td, env=_ng_env, capture_output=True, text=True).stdout.strip()
+        Path(_ng_td, "a").write_text("1")
+        _ng_g("add", "a"), _ng_g("commit", "-qm", "a")
+        _ng_c1 = _ng_g("rev-parse", "HEAD")
+        Path(_ng_td, "b").write_text("2")
+        _ng_g("add", "b"), _ng_g("commit", "-qm", "b")
+        _ng_c2 = _ng_g("rev-parse", "HEAD")
+        _ng_git = [_ng.git_changed(_ng_c1, _ng_c2, Path(_ng_td)),
+                   _ng.git_changed(_ng_c2, _ng_c1, Path(_ng_td)),
+                   _ng.git_changed("f" * 40, _ng_c2, Path(_ng_td))]
+        Path(_ng_td, "l.json").write_text("[1]")
+        _ng_rec_out = Path(_ng_td, "o", "p", "r.json")
+        _ng_main_rc = _ng.main(["record", "--record", str(Path(_ng_td, "none")),
+                                "--out", str(_ng_rec_out), "--sha", "s", "--ha", "v",
+                                "--run", "5", "--ran", "slow", "nightly-ha (stable)"])
+        _ng_gho = Path(_ng_td, "gho")
+        # As the workflow runs it: a script, so its entry point is read too.
+        _ng_dec_rc = subprocess.run(
+            [sys.executable, "tools/ci/nightly_gate.py", "decide", "--record",
+             str(_ng_rec_out), "--sha", "s", "--ha", "v", "--forced",
+             "--github-output", str(_ng_gho)], capture_output=True).returncode
+        # ... and forced, it opens no lane table: the case table is INERT, and
+        # the child above reading it put all of tests/ in this script's reach.
+        _ng_ap, _ng.all_paths = _ng.all_paths, lambda *_a, **_k: 1 / 0
+        try:
+            _ng_forced_rc = _ng.main(["decide", "--record", str(_ng_rec_out),
+                                      "--sha", "s", "--forced"])
+        finally:
+            _ng.all_paths = _ng_ap
+        _ng_io = [_ng.read_json(Path(_ng_td, "l.json")), _ng.read_json(Path(_ng_td, "none")),
+                  (_ng_main_rc, _ng_dec_rc), _ng.read_json(_ng_rec_out),
+                  dict(_l.split("=", 1) for _l in _ng_gho.read_text().splitlines())]
+    _ng_half = {_l: (_l != "slow", "") for _l in _ng.LANES}
+    _NG_IO = [
+        _ng.lane_paths("x", _ng_cl, _ng_cc, _ng_decl)
+        == ({"tests/a.py", "custom_components/p.py", "q", "f0", "f2", "tests/c.py", "s"},
+            ["g", "h"]),
+        _ng_git == [["b"], None, None],
+        _ng_io[:3] == [None, None, (0, 0)],
+        _ng_io[3] == {"sha": "s", "ha": "v", "lanes": {"slow": {"sha": "s", "run": "5"},
+                                                         "nightly-ha (stable)": {"sha": "s", "run": "5"}}},
+        {_k: _v for _k, _v in _ng_io[4].items() if _k != "summary"}
+        == {"mutation_nightly": "true", "mutation_ledger": "true", "slow": "true", "ha": "true",
+            "ha_images": '["floor", "stable"]', "unchanged": "false", "satisfied": "{}"},
+        _ng.outputs(_ng_half, _NG_REC, False, "b", "v")
+        == {"mutation_nightly": "true", "mutation_ledger": "true", "slow": "false", "ha": "true",
+            "ha_images": '["floor", "stable"]', "unchanged": "false",
+            "summary": "NIGHTLY GATE mutation-nightly=run mutation-ledger=run slow=skip "
+                       "nightly-ha (stable)=run nightly-ha (floor)=run mutation-ledger-plan=run "
+                       "mutation-ledger-push=run",
+            "satisfied": json.dumps({"slow": {"job": "slow", "run": "7", "sha": "a" * 40}},
+                                    sort_keys=True)},
+        _ng.new_record(_NG_REC, "b", "2027.1.0", "9", [])["ha"] == ""
+        and _ng.new_record(_NG_REC, "b", "2026.12.0", "9", [])["ha"] == "2026.12.0",
+        _ng_forced_rc == 0,
+    ]
+except Exception as _ng_io_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _NG_IO = [f"{type(_ng_io_exc).__name__}: {_ng_io_exc}"]
+R.check(
+    "the nightly gate's closures, git reads, outputs and subcommands",
+    _NG_IO == [True] * 8,
+    "(lane_paths, git_changed ancestor/reverse/unknown, read_json + record rc, record file, "
+    "forced decide outputs, a skip's outputs and notice, ha kept only when proven, "
+    f"forced decide reads no lane table) -> {_NG_IO}",
+)
+R.check(
+    "nightly-status reads a gate-skipped lane as satisfied only by its recorded green run",
+    _NG_REPORT == [{"slow": "run 7 at aaaaaaa"}, {}, {}, {}, True, "PASSED", "ABSENT"],
+    f"(green, red, other sha, unread, notice parsed, verdict satisfied, verdict bare) -> {_NG_REPORT}",
+)
+# Every input a lane's own jobs read reaches that lane (R11-CI-MUTATION-BUDGET
+# review, 2026-12-06: tools/replay/export.py, which tests/replay.py imports, ran
+# no lane). The enumeration is the gate's own (`job_reads`): the scripts each
+# lane's jobs run, named in nightly.yml and the composite actions those jobs use,
+# followed through their imports and path literals. Each path it returns, moved
+# alone, must run that lane. The review's seams are named, so a derivation that
+# loses them is red here too; a docs path is the control that runs nothing. The
+# exact-closure probe is a slow input no lane's glob matches, so `touches`
+# dropping its exact operand is red.
+try:
+    _ng_ix = _ng.TreeIndex(_ng.tracked_files())  # one scan of the tree for all five lanes
+    _NG_READS = {_l: _ng.job_reads(_l, _ng_ix) for _l in _ng.LANES}
+    _NG_UNREACHED = sorted(f"{_l}: {_p}" for _l, (_fs, _gs) in _NG_READS.items()
+                           for _p in sorted(_fs) if _l not in _ng_runs(_NG_REC, changed=[_p])[0])
+    _NG_SEAMS = ["tools/replay/export.py", "tools/replay/synthesize.py", "tools/replay/cut_day.py",
+                 "tests/nightly_ha.py", "tests/replay_cost_draws.tsv", ".github/workflows/tests.yml",
+                 "tests/rolling.py", "tests/replay.py",
+                 # a file added to a directory tests/replay.py reads whole: no declared glob names it
+                 "tools/replay/new_module.py"]
+    _NG_SEAM_MISS = [_p for _p in _NG_SEAMS if "slow" not in _ng_runs(_NG_REC, changed=[_p])[0]]
+    _NG_GLOBS = [_g for _l in _ng.LANES for _g in _NG_PATHS[_l][1]]
+    _NG_EXACT_ONLY = sorted(_p for _p in _NG_PATHS["slow"][0]
+                            if not any(_ng.fnmatch.fnmatch(_p, _g) for _g in _NG_GLOBS))
+    _NG_ENUM = [
+        _NG_UNREACHED,
+        _NG_SEAM_MISS,
+        bool(_NG_READS["slow"][0]) and bool(_NG_READS["nightly-ha (stable)"][0]),
+        bool(_NG_EXACT_ONLY) and "slow" in _ng_runs(_NG_REC, changed=_NG_EXACT_ONLY[:1])[0],
+        _ng_runs(_NG_REC, changed=["docs/README.md"]) == ([], False),
+    ]
+except Exception as _ng_enum_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _NG_ENUM = [f"{type(_ng_enum_exc).__name__}: {_ng_enum_exc}"]
+R.check(
+    "every path a nightly lane's own jobs read runs that lane when it moves alone",
+    _NG_ENUM == [[], [], True, True, True],
+    "(paths the lanes' jobs read that run no such lane, the review's seams that skip slow, "
+    f"slow and HA reads derived, an exact-only slow input runs slow, docs run nothing) -> {_NG_ENUM}",
+)
+# Each derivation rule `job_reads` applies, on a tree built here. A rule the
+# repository's lanes do not need at this head is still exercised. The rules:
+# an inline `sys.path` insert plus import; a measured script's closure, not
+# scanned; `import a.b`, `from a import b` and `import_module("a.b")`; and
+# `from .. import c` resolved from the importer's own directory, where no
+# scanned module's directory holds `c`. Then the literals: a `/` chain, a path
+# handed to `open`, the tail of a tracked path, a bare file name beside a
+# scanned module, and a directory of files, read as its glob and searched for
+# imports. A lane whose job the workflow lacks is refused. The tree index scans
+# each module once however many lanes ask; the gate job and this file both
+# derive all five.
+try:
+    with _tempfile.TemporaryDirectory() as _ngd_td:
+        _ngd_files = {
+            "run.py": 'from pathlib import Path\nROOT = Path(__file__).parent\n'
+                      'A = ROOT / "data" / "a.json"\nB = open("cfg/b.txt")\nC = ROOT / "cases"\n'
+                      'D = open("deep/conf.yaml")\nE = ROOT / "lib2"\nimport helper2\n'
+                      'from pkg.deep import x\n',
+            "pkg/deep/x.py": 'import other.mod_a\nfrom .. import up\nN = open("near.txt")\n'
+                             'import importlib\nD = importlib.import_module("dyn.mod")\n',
+            "other/mod_a.py": "", "dyn/mod.py": "", "pkg/up.py": "", "pkg/deep/near.txt": "", "lib2/helper2.py": "",
+            "etc/deep/conf.yaml": "",
+            "m.py": 'import never_followed\n', "m_dep.txt": "", "lib/helper.py": "",
+            "data/a.json": "", "cfg/b.txt": "", "cases/one.json": "", "unread.txt": "",
+        }
+        for _ngd_rel, _ngd_body in _ngd_files.items():
+            Path(_ngd_td, _ngd_rel).parent.mkdir(parents=True, exist_ok=True)
+            Path(_ngd_td, _ngd_rel).write_text(_ngd_body)
+        _ngd_flow = ("jobs:\n  slow:\n    steps:\n      - run: python3 run.py && python3 m.py\n"
+                     "      - run: python3 -c \"import sys; sys.path.insert(0, 'lib'); import helper\"\n"
+                     "  other:\n    steps: []\n")
+        _ngd_ix = _ng.TreeIndex(set(_ngd_files), Path(_ngd_td))
+        _ngd_real_literals, _ngd_scans = _ng._literals, []
+        _ng._literals = lambda _t: (_ngd_scans.append(1), _ngd_real_literals(_t))[1]
+        try:
+            _ngd_got = [_ng.job_reads("slow", _ngd_ix, workflow=_ngd_flow,
+                                      measured={"m.py": ["m_dep.txt"]})
+                        for _ in range(2)]
+        finally:
+            _ng._literals = _ngd_real_literals
+        try:
+            _ngd_no_job = _ng.job_reads("mutation-nightly", _ngd_ix, workflow=_ngd_flow,
+                                        measured={})
+        except ValueError as _ngd_ve:
+            _ngd_no_job = f"ValueError: {_ngd_ve}"
+    _NG_DERIVE = [
+        _ngd_got[0] == ({"run.py", "m.py", "m_dep.txt", "lib/helper.py", "data/a.json", "cfg/b.txt",
+                         "etc/deep/conf.yaml", "lib2/helper2.py", "pkg/deep/x.py", "other/mod_a.py",
+                         "dyn/mod.py",
+                         "pkg/up.py", "pkg/deep/near.txt"},
+                        ["cases/*", "lib2/*"]),
+        _ngd_got[1] == _ngd_got[0],
+        len(_ngd_scans),
+        str(_ngd_no_job).startswith("ValueError: ") and "mutation-nightly" in str(_ngd_no_job),
+        _ngd_got[0],
+    ]
+except Exception as _ngd_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _NG_DERIVE = [f"{type(_ngd_exc).__name__}: {_ngd_exc}"]
+R.check(
+    "the gate's read derivation follows each rule it states, scanning each module once per tree",
+    _NG_DERIVE[:4] == [True, True, 7, True],
+    "(every rule's read derived; the same on a second lane; modules scanned for both; "
+    f"a lane with no job refused; the reads) -> {_NG_DERIVE}",
+)
+
 # The mutation budget's `reason` is a claim about the tree like any other, and
 # the one it carried was falsifiable: both caps were said to wait on a
 # full-package run that "cannot happen until `mutation-nightly` is on main",
 # while `.github/workflows/tests.yml` defines that job and `tests/nightly_status.py`
-# requires it (#1136). A reason must not DEFER on a lane's EXISTENCE, because
-# `REQUIRED_LANES` is exactly the set the workflow defines -- the check above
-# pins that equality -- so a reason waiting for one of them to arrive is false
+# requires it (#1136). A reason must not DEFER on a lane's EXISTENCE:
+# `REQUIRED_LANES` is exactly the set the workflow defines, and the check above
+# the change gate's pins that equality. So a reason waiting for one of them to arrive is false
 # however it is worded, and `last_measured` is the record that is owed instead.
 #
 # Key: (a lane in `REQUIRED_LANES` named in a deferral clause -- "until
@@ -39536,6 +39934,93 @@ R.check(
     f"pin-merge writes none) -> {_SH_GOT}",
 )
 
+# The one-way total (carry of 2026-12-05): the committed max_unpinned_sites
+# holds at this head and refuses one unpinned site past it, a cap raised
+# above the base's, and a removed cap. Main's pins lower the count below the
+# cap between records, so growth is measured from the cap, never from the
+# count, which equals the cap only at the head that recorded it.
+try:
+    _TC_B = _mut.load_budgets()
+    _TC_UN = _mut.unpinned_sites(_TC_B, _mut.inventory())
+    _TC_CAP = _TC_B[_mut.TOTAL_CAP]
+    _TC_PAST = [_dp_site(f"p.py:g CLAMP_DROP t{i}", "p.py", 1 + i)
+                for i in range(_TC_CAP - len(_TC_UN) + 1)]
+    _TC_GOT = [
+        _mut.total_cap_refusal(_TC_B, _TC_UN, _TC_CAP),
+        bool(_mut.total_cap_refusal(_TC_B, [*_TC_UN, *_TC_PAST])),
+        bool(_mut.total_cap_refusal({**_TC_B, _mut.TOTAL_CAP: _TC_CAP + 1}, _TC_UN, _TC_CAP)),
+        bool(_mut.total_cap_refusal({k: v for k, v in _TC_B.items() if k != _mut.TOTAL_CAP}, _TC_UN)),
+    ]
+except Exception as _tc_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _TC_GOT = [f"{type(_tc_exc).__name__}: {_tc_exc}"]
+R.check(
+    "the unpinned total may only fall: the recorded cap holds at this head and refuses growth",
+    _TC_GOT == [None, True, True, True],
+    f"(head passes, one more site, cap raised, cap removed) -> {_TC_GOT}",
+)
+
+# The drain plan (R11-CI-MUTATION-BUDGET): one runner pays the baselines and
+# deals the night's whole anchors to the shards by the sweep `drive_pool`
+# charges at admission, so a shard draws what its budget can drive. Six
+# one-site anchors of 4 s each (two drivers, 2 s a run) over two shards of
+# 10 s: each shard takes two (8 s), the fifth and sixth fit neither, and the
+# deal alternates. A traced reach that never ran one site's line takes that
+# driver's run off the charge (`reach_skip`, drive_pool's `free`), so a third
+# anchor fits; a run longer than the budget fits no shard however empty. A
+# plan of another head or shard count is refused, so the shard falls back to
+# `drain_pool` -- the null control: no plan, main's draw.
+_PL_CL = {"tests/x.py": ["p.py"], "tests/y.py": ["p.py"]}
+_PL_UN = [_dp_site(f"p.py:g CLAMP_DROP c{i}", "p.py", 60 + i) for i in range(6)]
+try:
+    _PL_GROUPS = _mut.drain_order(_PL_UN, _PL_CL, ["tests/x.py", "tests/y.py"], 3)
+    _PL_SEC = {"tests/x.py": 2.0, "tests/y.py": 2.0}
+    _pl_sl, _pl_ld = _mut.plan_slices(_PL_GROUPS, 2, 10.0, 5.0, _PL_SEC, {})
+    _PL_ORDER = [g[0]["anchor"] for g in _PL_GROUPS]
+    _PL_SAVED_EX = dict(_mut._EXECUTABLE)
+    _mut._EXECUTABLE["p.py"] = set(range(60, 66))
+    _PL_REACH = {"rc": 0, "foreign": [], "untraced": [], "reads": [],
+                 "processes": {"started": 1, "recorded": 1},
+                 "hits": {"p.py": [60 + i for i in range(6)
+                                   if f"c{i}" != _PL_ORDER[0].split()[-1]]}}
+    _pl_rsl, _pl_rld = _mut.plan_slices(_PL_GROUPS, 2, 10.0, 5.0, _PL_SEC,
+                                        {"tests/y.py": _PL_REACH})
+    _mut._EXECUTABLE.clear()
+    _mut._EXECUTABLE.update(_PL_SAVED_EX)
+    _pl_long = _mut.plan_slices(_PL_GROUPS, 2, 100.0, 1.5, _PL_SEC, {})
+    with _tempfile.TemporaryDirectory() as _pl_td:
+        _mut.write_plan(Path(_pl_td), "h" * 40, _pl_sl, _pl_ld,
+                        {"tests/x.py": _mut.ScriptRun(0, 0, 2.04)}, {"tests/x.py": None})
+        _pl_path = str(Path(_pl_td) / _mut.PLAN_NAME)
+        _pl_ok, _ = _mut.load_plan(_pl_path, "h" * 40, (2, 2))
+        _PL_REFUSED = [_mut.load_plan(_pl_path, "g" * 40, (2, 2))[0],
+                       _mut.load_plan(_pl_path, "h" * 40, (1, 3))[0],
+                       _mut.load_plan(str(Path(_pl_td) / "none"), "h" * 40, (1, 2))[0],
+                       _mut.load_plan(None, "h" * 40, (1, 2))[0]]
+    _PL_GOT = [
+        _pl_sl == [_PL_ORDER[0:4:2], _PL_ORDER[1:4:2]] and _pl_ld == [8.0, 8.0],
+        sum(map(len, _pl_rsl)) == 5 and _pl_rld == [10.0, 8.0],
+        _pl_long[0] == [[], []],
+        [m["anchor"] for m in _mut.plan_pool(_pl_ok, 2, _PL_GROUPS[1:])] == _PL_ORDER[1:4:2],
+        _pl_ok["baselines"] == {"tests/x.py": [0, 0, 2.0]}
+        and _mut.ScriptRun(*_pl_ok["baselines"]["tests/x.py"]).seconds == 2.0,
+        _PL_REFUSED == [None, None, None, None],
+        _mut.anchor_cost([dict(_PL_UN[0], drivers=["tests/stress.py", "tests/x.py"])],
+                         {"tests/stress.py": 100.0, "tests/x.py": 2.0}, {}) == 2.0,
+        [m["anchor"] for g in _mut.drain_order(_PL_UN, _PL_CL, ["tests/x.py"], 3) for m in g]
+        == [m["anchor"] for m in _mut.drain_pool(_PL_UN, _PL_CL, ["tests/x.py"], 3, 99)],
+    ]
+except Exception as _pl_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _PL_GOT = [f"{type(_pl_exc).__name__}: {_pl_exc}"]
+R.check(
+    "the drain plan deals whole anchors by their charged sweep under each shard's budget; "
+    "a plan of another head or shard count is refused (the draw falls back to drain_pool)",
+    _PL_GOT == [True] * 8,
+    "(balanced deal at 8 s of 10, reach-skipped run frees a third anchor, a run over "
+    "the budget fits nowhere, shard 2's sites in order, baselines round-trip, "
+    f"stale/absent plans refused, an EXCLUSIVE driver uncharged, drain_order is drain_pool's "
+    f"walk) -> {_PL_GOT}",
+)
+
 # The push half. On the measured head every pin applies once and a second
 # apply writes nothing; on a main that moved, a pin lands while its killer's
 # closure still holds the mutated module and its line is unchanged, whatever
@@ -39704,11 +40189,12 @@ R.check(
 _dr_at = _MUT_BODY.find("    if args.drain:\n        head = ")
 R.check(
     "--drain is wired: its slice from drain_pool, its pins written out, the ledger here untouched",
-    "pool = drain_pool(unpinned, closures, allow, args.seed, args.max, shard,\n" in _MUT_BODY
+    "pool = drain_pool(unpinned, closures, allow, args.seed, args.max,\n" in _MUT_BODY
+    and "plan, why = load_plan(args.plan, _rev(ROOT, \"HEAD\") or \"\", shard)" in _MUT_BODY
     and "status = write_drain(Path(args.drain), entries, head, survivors,\n" in _MUT_BODY
     and 'how="--drain"' in _MUT_BODY
     and 0 < _dr_at < _MUT_BODY.find("        budgets.setdefault(\"killed_by\", {}).update(entries)")
-    and "and not (args.pin_killed or args.drain or args.anchor)):" in _MUT_BODY,
+    and "and not (args.pin_killed or args.drain or args.anchor\n" in _MUT_BODY,
     f"drain branch at {_dr_at}",
 )
 
@@ -39721,7 +40207,8 @@ _ml_push = _workflow_job(_NIGHTLY_YML, "mutation-ledger-push")
 _ML_MISSING = [w for w, job in (
     ('--scope full --drain "$out" --shard ${{ matrix.shard }}/4', _ml_meas),
     ("--max 80 --jobs 4", _ml_meas),
-    ("--budget-minutes 270", _ml_meas),
+    ("--budget-minutes 200", _ml_meas),
+    ('--plan "$RUNNER_TEMP/drain-plan/plan.json"', _ml_meas),
     ("shard: [1, 2, 3, 4]", _ml_meas),
     ("pattern: mutation-ledger-*", _ml_push),
     ("m.merge_pin_shards(sys.argv[1], sys.argv[2])", _ml_push),
@@ -39762,7 +40249,8 @@ _REACH: list = []
 try:
     for _rv in _NIGHTLY_EVENTS:
         for _rr in ("refs/heads/main", "refs/heads/fix/x"):
-            _rx = {"github.event_name": _rv, "github.ref": _rr, "inputs.lanes": "all"}
+            _rx = {"github.event_name": _rv, "github.ref": _rr, "inputs.lanes": "all",
+                   **_ns_gate_open(_NIGHTLY_YML)}
             _r_meas = _gh_eval(_gh_if(_ml_meas), _rx)
             _r_push = _gh_eval(_gh_if(_ml_push), {
                 **_rx, "needs.mutation-ledger.result": "success" if _r_meas else "skipped"})
@@ -39812,7 +40300,8 @@ try:
                                        "needs.closure-scope.outputs.nightly_ha": _nf})
             # nightly.yml lists push, schedule and dispatch alone.
             _ngot_n = _nv in _NIGHTLY_EVENTS and _gh_eval(
-                _NHA_NIGHT_IF, {"github.event_name": _nv, "inputs.lanes": "all"})
+                _NHA_NIGHT_IF, {"github.event_name": _nv, "inputs.lanes": "all",
+                                **_ns_gate_open(_NIGHTLY_YML)})
             _nwant = _nv == "pull_request" and _nf == "true"
             _nwant_n = _nv in ("schedule", "workflow_dispatch")
             if (_ngot, _ngot_n) != (_nwant, _nwant_n):
@@ -42234,7 +42723,8 @@ R.check(
 # pull request's pin step only to a base program that has the flag.
 _MUT_BW_MISSING = [(j, w) for j, w in (
     ("mutation-nightly", "--budget-minutes 270"),
-    ("mutation-ledger", "--budget-minutes 270"),
+    ("mutation-ledger", "--budget-minutes 200"),
+    ("mutation-ledger-plan", "--budget-minutes 200"),
     ("mutation-pins", "&& budget=(--budget-minutes 260)"),
     ("mutation-pins", '"${budget[@]}" "${shard[@]}" 2>&1 | tee "$RUNNER_TEMP/pin-run.txt"'),
     # The budget's ceilings, derived 2026-10-09 from the draw_range-class
@@ -43950,9 +44440,9 @@ R.check(
 )
 
 # P10 (#1658): the replayed day's model kernels, counted by the route they ran
-# on, in three arms (the tree, the process route made unusable, a sysid night
-# armed through its fit). Red at 3dfebc16: the sensor-advisor re-simulated on
-# the loop in every arm and the fit ran there in the third.
+# on, in each arm ``tests/replay.py``'s ``KERNEL_ARMS`` names. Red at 3dfebc16:
+# the sensor-advisor re-simulated on the loop in every arm and the fit ran
+# there in the sysid one.
 for _rp_name, _rp_ok, _rp_detail in _replay.kernel_checks():
     R.check(_rp_name, _rp_ok, _rp_detail)
 
@@ -44498,6 +44988,8 @@ _egb3_resolve = {
     "_plan_settings_view(ctx._opt_config)": ("coordinator", "_plan_settings_view"),
     # #3862: a producer that returns its owner's view whole (a listed source only).
     "extheat.view(self._external_heat, boost.extheat_block_ignored(self))": ("external_heat", "view"),
+    # R11-OWNER-WOOD-COST-SAVING: the price the saving charges firewood at, on a wood house.
+    "wood_fuel_price(ctx._config)": ("wood_fuel", "wood_fuel_price"),
     "cop_law.basis_view(ctx._thermal_params.cop_map)": ("cop_law", "basis_view"),  # #4002
 }
 _egb3_inline = {"two_tank", "view()", "data"}
@@ -45564,6 +46056,8 @@ _R10_LOG_ALLOWED_BY_REASON = {
         ("price_model.py", "_in_domain"): 1, ("snapshots.py", "from_dict"): 1,
         ("snapshots.py", "best_restore"): 1, ("store.py", "_bound_instants"): 1,
         ("store.py", "_surface_version"): 1, ("tariff.py", "from_dict"): 1,
+        # R11-OWNER-FLOW-METER-HEAT-P2: an options-flow save's pump-probe warning.
+        ("flow_meter.py", "house_meter_page"): 1,
         ("thermal_model.py", "from_config"): 1, ("grid_fee.py", "from_config"): 1,
         ("grid_fee.py", "apply_catalog"): 2, ("frontend.py", "_register_lovelace_resource"): 2,
         ("frontend.py", "_register_static_path"): 2, ("dhw_schedule.py", "parse_day_overrides"): 1,
diff --git a/tests/features.py b/tests/features.py
index e8e609bc6e..ff0de4fea2 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -39338,9 +39338,8 @@ class _SysIdHost:
         self._input_health = None
         self._vent_cusum = type("_Vent", (), {"tripped": False})()
         self._away_state = away_mode.AwayState()
-        self._sysid = _SysIdModule.SystemIdentification(
-            _SysIdModule.SysIdConfig()
-        )
+        self._flow_bias = flow_lift.FlowCurveBias()  # the pump's measured heat sysid books: none here
+        self._sysid = _SysIdModule.SystemIdentification(_SysIdModule.SysIdConfig())
         self._sysid.arm(datetime(2026, 1, 5, 2, 0, tzinfo=UTC))
         self._current_action = {"power": 0.0, "heat_pump_on": False}
         self._current_state = ThermalState(
@@ -49192,7 +49191,7 @@ def _sb_meter_row(meter_over_plan, wood):
     led = _SavLedger()
     for hour in range(24):
         led.observe_spot_and_settle_savings(
-            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0}, meter_over_plan, 1.0
+            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0, **({"wood_heated": True} if wood else {})}, meter_over_plan, 1.0
         )
     return led.savings_months(_SavDT(2026, 3, 2, 0, 0), wood_configured=wood)[0]
 
@@ -49255,20 +49254,20 @@ R.check(
 _sb_fields = ("meter_calibration", "baseline_sek", "actual_sek", "savings_sek", "savings_pct")
 _sb_plain_rows = {f: {k: _sb_meter_row(f, False)[k] for k in _sb_fields} for f in (1.0, 0.5, 0.25)}
 R.check(
-    "a no-wood row is unchanged field by field at a meter of 1.0, 0.5 and 0.25 of the plan, the pair or not",
+    "a no-wood row is unchanged field by field at a meter of 1.0, 0.5 and 0.25 of the plan; a booked pair is wood's",
     _sb_plain_rows == {f: {"meter_calibration": f, "baseline_sek": 48.0 * f, "actual_sek": 24.0 * f,
                            "savings_sek": 24.0 * f, "savings_pct": 50.0} for f in (1.0, 0.5, 0.25)}
-    and {k: _sb_wood_free_row(0.8, 0.2, wood=False)[k] for k in _sb_fields}
-    == {k: _sb_wood_free_row(0.8, 0.2, wood=False, flag=False)[k] for k in _sb_fields},
+    and {k: _sb_wood_free_row(0.8, 0.2, wood=False)[k] for k in _sb_fields}  # wood removed after booking
+    == {k: _sb_wood_free_row(0.8, 0.2)[k] for k in _sb_fields} != {k: _sb_wood_free_row(0.8, 0.2, wood=False, flag=False)[k] for k in _sb_fields},
     repr(_sb_plain_rows),
 )
 _sb_fallback = {k: _sb_wood_free_row(0.8, 0.2, free_hours=0)[k] for k in _sb_fields}
 R.check(
-    "a wood month with too few wood-free kWh, or booked before the pair existed, keeps the floor's row exactly",
+    "a wood month with too few wood-free kWh keeps the floor's row exactly; one booked before the pair (and the fuel line) existed keeps its columns and states no saving",
     _sb_fallback == {"meter_calibration": 1.0, "baseline_sek": 48.0, "actual_sek": 4.8,
                      "savings_sek": 43.2, "savings_pct": 90.0}
     and {k: _sb_wood_free_row(0.8, 0.2, flag=False)[k] for k in _sb_fields}
-    == {"meter_calibration": 1.0, "baseline_sek": 48.0, "actual_sek": 12.0, "savings_sek": 36.0, "savings_pct": 75.0}
+    == {"meter_calibration": 1.0, "baseline_sek": 48.0, "actual_sek": 12.0, "savings_sek": None, "savings_pct": None}
     and _sb_wood_free_row(0.8, 0.2, free_hours=0).get("calibration_basis") == "wood_floor"
     and _sb_meter_row(1.0, False).get("calibration_basis") == "meter",
     repr(_sb_fallback),
@@ -50512,13 +50511,13 @@ R.check(
 
 
 # R10-SAV-WOOD-HEAT: the published row takes the wood floor from the house's
-# own configuration, read where the coordinator publishes it (a meter at half
-# the plan books 75 % on a wood house, 50 % on a plain one: _sb_meter_row's).
+# configuration, read where the coordinator publishes it. A meter at half the plan
+# books 75 % on a wood house and 50 % on a plain one. Its snapshots carry no wood keys.
 def _sv_published_pct(**config):
     coord = _t2_coord(**config)
     for hour in range(24):
         coord._ledger.observe_spot_and_settle_savings(
-            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0}, 0.5, 1.0
+            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True if config else None}, 0.5, 1.0
         )
     try:
         _dt_sav.now = lambda: NOW
@@ -75972,7 +75971,7 @@ R.check(
     "UX-4 each event carries exactly the data keys the module declares for it, "
     "and all five were seen firing",
     set(_ux4_fired_keys) == set(tuple(_ux4_mod.EVENT_DATA))
-    and all(keys == {tuple(_ux4_mod.EVENT_DATA[t])} for t, keys in _ux4_fired_keys.items()),
+    and all(keys == {tuple(k for k in _ux4_mod.EVENT_DATA[t] if k not in _ux4_mod.OPTIONAL_EVENT_DATA)} for t, keys in _ux4_fired_keys.items()),
     str(_ux4_fired_keys),
 )
 
diff --git a/tests/features_actuation.py b/tests/features_actuation.py
index 26e5fae324..397c8db100 100644
--- a/tests/features_actuation.py
+++ b/tests/features_actuation.py
@@ -1462,6 +1462,166 @@ R.check(
 )
 
 
+# R11-D12-idle-floor: every surface no flow set-point drives learns its idle
+# draw from the intervals the plan asked nothing of (survey gap G5).
+R.check(
+    "the plan's idle rule by name: neither circuit asked, nothing blocked, and "
+    "IDLE_MARGIN times the reading under the configured minimum (strict: 0.4 kW "
+    "against a 0.5 kW minimum is refused, 0.39 taken); a space or hot-water ask, "
+    "or a blocked meter, is no idle reading",
+    _mr_dr.is_plan_idle_reading(0.39, (0.0, 0.0), 0.5, blocked=False) is True
+    and _mr_dr.is_plan_idle_reading(0.4, (0.0, 0.0), 0.5, blocked=False) is False
+    and _mr_dr.is_plan_idle_reading(0.3, (1.0, 0.0), 0.5, blocked=False) is False
+    and _mr_dr.is_plan_idle_reading(0.3, (0.0, 1.0), 0.5, blocked=False) is False
+    and _mr_dr.is_plan_idle_reading(0.3, (0.0, 0.0), 0.5, blocked=True) is False
+    and _mr_dr.is_plan_idle_reading(0.3, (0.5, 0.0), 0.5, blocked=False) is False
+    and _mr_dr.is_plan_idle_reading(0.3, (0.06, 0.06), 0.5, blocked=False) is False,
+)
+_pi_default = _mr_dr.DrawRange()
+for _pi_k in range(12):
+    _mr_dr.fold(_pi_default, 0.3, (0.0, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False,
+                span=_mr_dr.Span(_SW_S0 + 1800.0 * _pi_k, _SW_S0 + 1800.0 * (_pi_k + 1)))
+R.check(
+    "a span not marked plan_idle keeps the gate rule: twelve asked-nothing readings "
+    "with no flow command learn no idle draw (the default is the flow-set-point "
+    "route, which every caller before this rule took)",
+    len(_pi_default.idle) == 0,
+    f"{list(_pi_default.idle)}",
+)
+
+
+def _pi_day(idle_kw, *, plan_idle, running_kw=None, n_idle=24, command=None):
+    """A day folded with no flow command: ``n_idle`` intervals the plan asked
+    nothing of, metered at ``idle_kw``, then 24 asking 1.5 kW of space metered
+    at ``running_kw`` (default the idle draw: the pump's own controller kept
+    the compressor off)."""
+    d, t = _mr_dr.DrawRange(), _SW_S0
+    for k in range(n_idle + 24):
+        asked = 0.0 if k < n_idle else 1.5
+        drawn = idle_kw if asked == 0.0 or running_kw is None else running_kw
+        _mr_dr.fold(d, drawn, (asked, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False,
+                    command=command, span=_mr_dr.Span(t, t + 1800.0, plan_idle=plan_idle))
+        t += 1800.0
+    return d
+
+
+_pi_on, _pi_off = _pi_day(0.35, plan_idle=True), _pi_day(0.35, plan_idle=False)
+R.check(
+    "a pump idling at 0.35 kW, above RUNNING_FLOOR_KW, on a surface no flow set-point "
+    "drives: the plan's idle intervals learn the idle draw, so the space draw booked "
+    "for an idle reading is 0.0 and none of the 24 idle readings the plan asked space "
+    "of is run evidence; null: the gate rule alone (Span.plan_idle False, no command) learns "
+    "nothing and books the 0.35 kW as running, as before",
+    _pi_on.idle_kw() == 0.35 and _mr_dr.running_kw(_pi_on, 0.35) == 0.0 and _pi_on._evidence() == []
+    and _pi_off.idle_kw() is None and _mr_dr.running_kw(_pi_off, 0.35) == 0.35
+    and len(_pi_off._evidence()) == 24,
+    f"{_pi_on.idle_kw()} {len(_pi_on._evidence())} {_pi_off.idle_kw()} {len(_pi_off._evidence())}",
+)
+_pi_low = _pi_day(0.15, plan_idle=True, running_kw=0.26)
+_pi_few = _pi_day(0.35, plan_idle=True, n_idle=11)
+_pi_cap = _pi_day(0.39, plan_idle=True, running_kw=0.5)
+R.check(
+    "both ends of the idle range: a pump idling at 0.15 kW (under RUNNING_FLOOR_KW / "
+    "IDLE_MARGIN) keeps every run at 0.26 kW, as before; eleven idle readings, one "
+    "short of MIN_IDLE, learn nothing and leave the 0.35 kW runs as evidence; and "
+    "the highest idle the cap takes (0.39 kW on a 0.5 kW minimum) still keeps a run "
+    "drawn at the configured minimum",
+    _pi_low.idle_kw() == 0.15 and len(_pi_low._evidence()) == 24
+    and _pi_few.idle_kw() is None and len(_pi_few._evidence()) == 24
+    and _pi_cap.idle_kw() == 0.39 and len(_pi_cap._evidence()) == 24,
+    f"{_pi_low.idle_kw()} {len(_pi_low._evidence())} {_pi_few.idle_kw()} {_pi_cap.idle_kw()} "
+    f"{len(_pi_cap._evidence())}",
+)
+_pi_run = _pi_day(0.6, plan_idle=True)
+_pi_flow = _pi_day(0.35, plan_idle=False, command=_SW_GATE)
+R.check(
+    "a pump the plan cannot stop, drawing 0.6 kW (over the 0.5 kW minimum) while "
+    "asked nothing, teaches no idle draw; null: a flow-set-point install learns its "
+    "idle from the held gate alone, all 48 intervals of a day held there",
+    _pi_run.idle_kw() is None and len(_pi_run._evidence()) == 24
+    and _pi_flow.idle_kw() == 0.35 and list(_pi_flow.idle) == [0.35] * 48,
+    f"{_pi_run.idle_kw()} {_pi_flow.idle_kw()} {len(_pi_flow.idle)}",
+)
+
+
+def _pi_coord_plan_idle(cfg):
+    """The ``Span.plan_idle`` the coordinator's interval close hands ``draw_range.fold``
+    for an entry ``cfg``: the production call, the fold itself captured."""
+    coord = Coord(FakeHass({}), FakeEntry(data={**_LC_DATA, "heat_pump_power_entity": "sensor.p", **cfg}))
+    coord._measured_power = 0.35
+    coord._pending_prediction = {
+        "when": _ca_dt.now() - timedelta(minutes=30), "split": (0.0, 0.0), "flow_command": None,
+        "predicted_temp": 20.5, "power": 0.0, "space_power": 0.0, "dhw_power": 0.0,
+        "outdoor_temp": 8.0, "indoor_entity": "sensor.indoor"}
+    seen, real = [], _mr_dr.fold
+    _mr_dr.fold = lambda *a, **kw: seen.append(kw["span"].plan_idle)
+    try:
+        coord._record_accuracy()
+    except Exception:  # noqa: BLE001 -- the fold is the call measured; what follows it is not
+        pass
+    finally:
+        _mr_dr.fold = real
+    return seen
+
+
+_PI_FLOW = {"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"}
+R.check(
+    "the coordinator marks the fold's span plan_idle on every surface no flow set-point drives "
+    "(a power switch, an indoor set-point, a heat-curve displace, a frequency write, a flow "
+    "set-point only observed); null: a flow-set-point install keeps the gate rule (plan_idle False)",
+    _pi_coord_plan_idle({"pump_duty_mode": "control", "heat_pump_switch_entity": "switch.hp"}) == [True]
+    and _pi_coord_plan_idle({"pump_duty_mode": "control", "space_setpoint_entity": "climate.hp",
+                             "space_setpoint_unit": "indoor"}) == [True]
+    and _pi_coord_plan_idle({"pump_duty_mode": "control",
+                             "heat_curve_displace_entity": "number.curve"}) == [True]
+    and _pi_coord_plan_idle({**_PI_FLOW, "compressor_freq_entity": "number.hz",
+                             "freq_control_mode": "control"}) == [True]
+    and _pi_coord_plan_idle({**_PI_FLOW, "pump_duty_mode": "observe"}) == [True]
+    and _pi_coord_plan_idle(_PI_FLOW) == [False],
+    f"{_pi_coord_plan_idle(_PI_FLOW)}",
+)
+
+from heatpump_optimizer import const as _pi_c  # noqa: E402
+
+# The surface decision's whole input domain, each axis from the constant that defines it:
+# pump duty x set-point unit (or none) x compressor-frequency write x heat-curve displace.
+_PI_DOMAIN = [
+    (duty, unit, freq, curve)
+    for duty in _pi_c.PUMP_DUTY_MODES
+    for unit in (None, *_pi_c.SPACE_SETPOINT_UNITS)
+    for freq in (None, _pi_c.FREQ_MODE_OBSERVE, _pi_c.FREQ_MODE_CONTROL)
+    for curve in (False, True)
+]
+
+
+def _pi_domain_cfg(duty, unit, freq, curve):
+    cfg = {"pump_duty_mode": duty}
+    if unit is not None:
+        cfg.update(space_setpoint_entity="number.sp", space_setpoint_unit=unit)
+    if freq is not None:
+        cfg.update(compressor_freq_entity="number.hz", freq_control_mode=freq)
+    if curve:
+        cfg["heat_curve_displace_entity"] = "number.curve"
+    return cfg
+
+
+_pi_seen = {row: _pi_coord_plan_idle(_pi_domain_cfg(*row)) for row in _PI_DOMAIN}
+_pi_gate_rows = sorted((row for row, seen in _pi_seen.items() if seen != [True]), key=repr)
+R.check(
+    "census of the coordinator's surface decision over its whole input domain (every pump duty "
+    "x set-point unit or none x frequency write absent/observed/written x heat-curve displace or "
+    "not, 72 installs): only a controlled water set-point (flow or return) with no frequency "
+    "write keeps the gate rule (one fold, plan_idle False), with or without a heat-curve "
+    "displace beside it; every other install's one fold is marked plan_idle",
+    len(_PI_DOMAIN) == 72
+    and all(seen in ([True], [False]) for seen in _pi_seen.values())
+    and _pi_gate_rows == sorted((
+        ("control", unit, freq, curve)
+        for unit in ("flow", "return") for freq in (None, "observe") for curve in (False, True)), key=repr),
+    f"{_pi_gate_rows}",
+)
+
+
 def _sw_level_pass(minute, level, written, drawn=2.0, duty="space", origin="sweep"):
     return _mr_dc_replace(_mr_pass(minute, written=written, drawn=drawn, level=level, duty=duty, origin=origin),
                           band_low_kw=1.0, band_high_kw=4.0)
diff --git a/tests/features_cycle.py b/tests/features_cycle.py
new file mode 100644
index 0000000000..36495bd11d
--- /dev/null
+++ b/tests/features_cycle.py
@@ -0,0 +1,104 @@
+"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).
+
+    PYTHONPATH=tests/hastub python tests/features_cycle.py
+
+The frozen feature script takes no new span and no new line
+(dev/audit/harnesses/features_freeze.py). A span naming no production module
+outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
+seam as its home, and runs here, in its own process.
+
+The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
+lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
+``async_on_unload`` callbacks in Home Assistant's order.
+"""
+from __future__ import annotations
+
+import asyncio as _asyncio
+import sys
+from types import SimpleNamespace
+
+from homeassistant.config_entries import ConfigEntryState as _OU_State
+from homeassistant.exceptions import (
+    ConfigEntryAuthFailed as _OU_AuthFailed,
+    ConfigEntryNotReady as _OU_NotReady,
+)
+
+from harness import FakeEntry, FakeHass, Results
+from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
+from plants import _LC_DATA
+
+from heatpump_optimizer.const import DOMAIN as _DOMAIN
+
+R = Results("Feature modules: the cycle seam")
+
+R.section("D1-s1-02: the harness runs on_unload callbacks in Home Assistant's order")
+
+# Home Assistant's order (``ConfigEntry._async_process_on_unload``): last
+# registered first, a returned coroutine awaited -- the coordinator's own
+# shutdown is one such coroutine -- and after a ConfigEntryNotReady or
+# ConfigEntryAuthFailed setup as well as after an unload. A FIFO,
+# fire-and-forget harness ran the shutdown once where Home Assistant runs it
+# twice, and leaked a failed attempt's registrations into the next one.
+
+
+def _ou_integration(order, fail=None):
+    async def _awaited(tag):
+        # Eagerly started: runs to its first suspension before the next
+        # callback is popped, and the unload waits for its end. A timer, not
+        # ``sleep(0)``: a step already queued would still run before
+        # ``asyncio.run`` stops, so an unload that did not wait would pass.
+        order.append(f"{tag} started")
+        await _asyncio.sleep(0.01)
+        order.append(f"{tag} done")
+
+    async def setup_entry(hass, entry):
+        for tag in ("first", "second", "third"):
+            entry.async_on_unload(lambda tag=tag: order.append(tag))
+        entry.async_on_unload(lambda: _awaited("coroutine"))
+        if fail is not None:
+            raise fail
+        return True
+
+    async def unload_entry(hass, entry):
+        return True
+
+    return SimpleNamespace(DOMAIN=_DOMAIN, async_setup_entry=setup_entry,
+                           async_unload_entry=unload_entry)
+
+
+#: upstream's order over the four registrations above
+_OU_HA_ORDER = ["coroutine started", "third", "second", "first", "coroutine done"]
+_ou_order: list = []
+_ou_entry = FakeEntry(data=_LC_DATA)
+_ou_hass = FakeHass()
+_ou_integ = _ou_integration(_ou_order)
+_asyncio.run(_ha_setup_entry(_ou_integ, _ou_hass, _ou_entry))
+_asyncio.run(_ha_unload_entry(_ou_integ, _ou_hass, _ou_entry))
+R.check(
+    "the harness's unload runs on_unload callbacks last-registered first and "
+    "awaits a returned coroutine, as Home Assistant does (D1-s1-02)",
+    _ou_order == _OU_HA_ORDER
+    and _ou_entry._on_unload == [],
+    f"ran {_ou_order}, left {len(_ou_entry._on_unload)}",
+)
+for _ou_err, _ou_state in ((_OU_NotReady("not yet"), _OU_State.SETUP_RETRY),
+                           (_OU_AuthFailed("token"), _OU_State.SETUP_ERROR)):
+    _ou_order = []
+    _ou_entry = FakeEntry(data=_LC_DATA)
+    _ou_raised = None
+    try:
+        _asyncio.run(_ha_setup_entry(_ou_integration(_ou_order, _ou_err), FakeHass(), _ou_entry))
+    except type(_ou_err) as _err:
+        _ou_raised = _err
+    R.check(
+        f"a setup raising {type(_ou_err).__name__} through the harness runs the "
+        "attempt's on_unload callbacks, re-raises and leaves the entry "
+        f"{_ou_state.name}, as Home Assistant does (D1-s1-02)",
+        _ou_raised is _ou_err
+        and _ou_order == _OU_HA_ORDER
+        and _ou_entry._on_unload == [] and _ou_entry.state == _ou_state,
+        f"raised {_ou_raised!r}, ran {_ou_order}, left {len(_ou_entry._on_unload)}, "
+        f"state {_ou_entry.state}",
+    )
+
+sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 07a5f328e8..3358fc3d7d 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -867,7 +867,7 @@ from heatpump_optimizer.thermal_model import InstallCapability as _InCap  # noqa
 
 
 class _InBias:
-    def observe_temps(self, supply, heat_output_kw=None):
+    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None):
         self.seen = (supply, heat_output_kw)
 
 
diff --git a/tests/features_model.py b/tests/features_model.py
index d40b09bc6c..51015ca12f 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -15,6 +15,10 @@ the law moves.
 The second span is R11-OUTSIDE-HYBRID-SOURCE part 1 (outside request #4001 by
 Markus8510): a priced second heat source lifting the valve's flow in series,
 through thermal_model's step, trajectories and batch.
+
+The third and fourth are R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's
+meter at the replay's emitter node, its options-flow slots, sysid's measured
+heat, and the coordinator's wiring of each.
 """
 from __future__ import annotations
 
@@ -1763,4 +1767,573 @@ R.check(
     f"{_dg_rows}",
 )
 
+
+# ===========================================================================
+R.section("R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's meter at the emitter node")
+# Item (d): simulate_step's house_heat_kw drives the valve laws' emitter factor
+# (valve_store.metered_step); item (f): the slots; item (g): sysid's heat input.
+from heatpump_optimizer import thermal_model as _hm_tm  # noqa: E402
+from heatpump_optimizer import valve_store as _hm_vs  # noqa: E402
+from heatpump_optimizer import flow_meter as _hm_fm  # noqa: E402
+from heatpump_optimizer import sysid as _hm_sysid  # noqa: E402
+from heatpump_optimizer import const as _hm_c  # noqa: E402
+from heatpump_optimizer.inputs import InputReader as _hm_Reader  # noqa: E402
+from heatpump_optimizer.coordinator import _replay_step as _hm_replay  # noqa: E402
+from harness import FakeState, minutes_ago  # noqa: E402
+
+_HM_DT = 0.25
+_HM_NOW = datetime(2026, 1, 15, 3, 0, tzinfo=UTC)
+
+
+def _hm_model(vol=300.0, **kw):
+    p = _hm_tm.ThermalParameters(mixing_valve_mode=kw.pop("mode", "manual"), buffer_tank_volume=vol, **kw)
+    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0)
+    return _hm_tm.ThermalModel(p), s
+
+
+def _hm_metered(vol, f, cap=None, **kw):
+    """(n_sub, rel. error of the published mean, passes, unconverged, shortfall, mean, house, state)."""
+    m, s = _hm_model(vol, **kw)
+    n = m._substeps_and_loss(0.0, 0.0, _HM_DT)[0]
+    m.simulate_step(s, 1.0, 0.0)
+    house = m._step_emitter_kwh / _HM_DT * f
+    saved = _hm_vs.METERED_CORRECTIONS
+    _hm_vs.METERED_CORRECTIONS = saved if cap is None else cap
+    try:
+        out = m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
+    finally:
+        _hm_vs.METERED_CORRECTIONS = saved
+    mean = m._step_emitter_kwh / _HM_DT
+    return (n, mean / house - 1, m._step_house.passes, m._step_house.unconverged,
+            m._step_house.shortfall_kw, mean, house, out)
+
+
+# dr-nsub: the amended note's measured table, buffer L -> per k {0.5, 0.8, 1.2, 1.5}.
+_HM_TABLE = {10: (0.0, 0.0019, -0.1581, -0.3325), 35: (0.0, 0.0, -0.1455, -0.3279),
+             100: (0.0, 0.0, 0.0, 0.0), 300: (0.0, 0.0, 0.0, 0.0)}
+_HM_BOUND = {(10, 1.2), (10, 1.5), (35, 1.2), (35, 1.5)}
+_hm_rows = {}
+for _vol, _errs in _HM_TABLE.items():
+    for _f, _want in zip((0.5, 0.8, 1.2, 1.5), _errs):
+        _hm_rows[(_vol, _f)] = _r = _hm_metered(_vol, _f)
+        _n, _e, _passes, _unc, _short, _mean, _house, _st = _r
+        _ok = abs(_e - _want) <= 5e-4 and _passes <= 5
+        if (_vol, _f) in _HM_BOUND:
+            _ok = (_ok and _unc and _e < -0.10 and _short == _house - _mean
+                   and _st.buffer_tank_temperature >= _st.slab_temperature)
+        elif (_vol, _f) == (10, 0.8):
+            _ok = _ok and _unc and _passes == 5
+        else:
+            _ok = _ok and not _unc and abs(_e) <= 1e-4
+        R.check(f"dr-nsub: a {_vol} L buffer metered at {_f} x modelled reads the note's error {_want:+.4f}",
+                _ok, f"n_sub={_n} err={_e:+.6f} passes={_passes} unconverged={_unc} shortfall={_short:+.5f}")
+_hm_null = [_hm_rows[(300, _f)] for _f in (0.5, 0.8, 1.2, 1.5)]
+R.check(
+    "dr-nsub null control: at n_sub 1 (300 L) two passes deliver the metered kW exactly",
+    all(r[0] == 1 and r[2] == 2 and r[5] == r[6] for r in _hm_null),
+    str([(r[0], r[2], r[5] - r[6]) for r in _hm_null]),
+)
+_hm_single = _hm_metered(10, 0.5, cap=0)
+R.check(
+    "dr-nsub: without the corrections (cap 0) a 10 L step over-delivers +0.7563, so the iteration is what closes it",
+    abs(_hm_single[1] - 0.7563) <= 5e-4 and _hm_single[2] == 2,
+    f"err={_hm_single[1]:+.6f} passes={_hm_single[2]}",
+)
+_hm_m, _hm_s = _hm_model(300.0)
+R.check(
+    "a house meter reading 0 kW (circuit pump off) gives the emitters nothing",
+    _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=0.0) is not None and _hm_m._step_emitter_kwh == 0.0
+    and not _hm_m._step_house.unconverged,
+    f"{_hm_m._step_emitter_kwh}",
+)
+
+# Unvalved and direct-slab layouts: the keyword is accepted and not read.
+for _mode_label, _kw in (("no valve", {"mode": "none"}),):
+    _hm_m, _hm_s = _hm_model(300.0, **_kw)
+    _a = _hm_m.simulate_step(_hm_s, 1.0, 0.0)
+    _b = _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=7.0)
+    R.check(f"{_mode_label}: the house meter is not read (the pump's heat is the emitters')",
+            _a == _b and _hm_m._step_house == _hm_vs.MeteredStep(), str(_hm_m._step_house))
+# Modelled zero with heat metered: unforced, flagged, nothing fabricated.
+_hm_m, _hm_s = _hm_model(300.0)
+_hm_cold = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=30.0, outdoor_temperature=0.0,
+                               buffer_tank_temperature=25.0, upper_floor_temperature=20.0)
+_a = _hm_m.simulate_step(_hm_cold, 0.0, 0.0)
+_b = _hm_m.simulate_step(_hm_cold, 0.0, 0.0, house_heat_kw=3.0)
+R.check(
+    "a step the model gives the emitters nothing while the meter reads heat is left unforced and flagged",
+    _a == _b and _hm_m._step_house.unforced and _hm_m._step_house.shortfall_kw == 3.0,
+    f"{_hm_m._step_house}",
+)
+# Factor composition (note dr-double): k on the law once, never k^2.
+_hm_p = _hm_tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=300.0)
+_q1 = _hm_vs.single_valve_rates(_hm_p, 45.0, 24.0, 3.0, 0.0, 0.2, None, 0.25)[0]
+_q2 = _hm_vs.single_valve_rates(_hm_p, 45.0, 24.0, 3.0, 0.0, 0.2, None, 0.25, emitter_factor=0.7)[0]
+R.check("the single-zone law with factor k delivers k x its factor-1 kW while unbound", abs(_q2 - 0.7 * _q1) < 1e-12,
+        f"{_q1} {_q2}")
+R.check(
+    "lift_delivery's no-source branch returns the store law's (already scaled) delivery as given",
+    _hm_vs.lift_delivery(_hm_p, _hm_s, (1.5, 2.5), 3.0, 0.1, 45.0, 0.25, None, emitter_factor=3.0) == (1.5, 2.5, 0.0, 0.0),
+)
+# Emitter axis: two zones at radiator_power_fraction 0, 0.4 and 1; single zone floor and radiators.
+for _frac in (0.0, 0.4, 1.0):
+    _r = _hm_metered(300.0, 0.7, two_zone_enabled=True, radiator_power_fraction=_frac)
+    R.check(f"two zones at radiator_power_fraction {_frac}: the emitters' mean equals the metered kW",
+            abs(_r[1]) <= 1e-9 and not _r[3], f"err={_r[1]} passes={_r[2]}")
+for _label, _mass in (("floor", 8.0), ("radiators", 0.5)):
+    _r = _hm_metered(300.0, 0.7, slab_thermal_mass=_mass)
+    R.check(f"single zone, {_label} emitter store: the emitters' mean equals the metered kW",
+            abs(_r[1]) <= 1e-9, f"err={_r[1]}")
+# External heat into the step: k unchanged while the bound does not bind.
+_hm_m, _hm_s = _hm_model(300.0)
+_hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=2.0)
+_e0 = _hm_m._step_emitter_kwh
+_hm_m.simulate_step(_hm_s, 1.0, 0.0, external_heat_kw=1.5, house_heat_kw=2.0)
+R.check("external heat into the step leaves the metered emitter delivery unchanged on a large store",
+        abs(_e0 - _hm_m._step_emitter_kwh) < 1e-9, f"{_e0} {_hm_m._step_emitter_kwh}")
+# The replay passes the house meter's value and computes nothing.
+_hm_m, _hm_s = _hm_model(300.0)
+_direct = _hm_m.simulate_step(_hm_s, 1.0, 0.0, wind_speed=0.0, precipitation=0.0,
+                              solar_radiation=_hm_s.solar_radiation, dt_hours=_HM_DT, hour_of_day=3.0,
+                              house_heat_kw=2.0)
+R.check(
+    "the interval replay hands the house meter's kW to the step as given",
+    _hm_replay(_hm_m, _hm_s, 1.0, 0.0, (0.0, 0.0), _HM_DT, 3.0, None, 2.0) == _direct
+    and _hm_replay(_hm_m, _hm_s, 1.0, 0.0, (0.0, 0.0), _HM_DT, 3.0, None) != _direct,
+)
+
+
+# The reader (flow_meter.read_house_heat_kw).
+def _hm_reader(cfg=None, flow="15.0", unit="L/min", sup="35.0", ret="30.0", age=1, drop=()):
+    states = {
+        "sensor.hflow": FakeState(flow, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit=unit),
+        "sensor.hsup": FakeState(sup, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit="°C"),
+        "sensor.hret": FakeState(ret, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit="°C"),
+    }
+    full = {_hm_c.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.hflow", _hm_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.hsup",
+            _hm_c.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.hret", **(cfg or {})}
+    for k in drop:
+        full.pop(k)
+    return _hm_Reader(FakeHass(states), full, now=lambda: _HM_NOW), full
+
+
+_hm_kw = _hm_fm.read_house_heat_kw(*_hm_reader())
+R.check("the house reader: 15 L/min over a 5 K drop is the pump reader's 5.22 kW", abs(_hm_kw - 5.22) < 1e-9, f"{_hm_kw}")
+_hm_units = {u: _hm_fm.read_house_heat_kw(*_hm_reader(flow=repr(0.25 / f), unit=u))
+             for u, f in _hm_c.FLOW_UNIT_TO_KG_S.items()}
+R.check(
+    "every listed flow unit gives the same kW for the same 0.25 kg/s (all eight), an unlisted unit none",
+    len(_hm_units) == 8 and all(abs(v - _hm_fm.thermal_output_kw(0.25, 35.0, 30.0)) < 1e-9 for v in _hm_units.values())
+    and _hm_fm.read_house_heat_kw(*_hm_reader(unit="gal/min")) is None,
+    str(_hm_units),
+)
+R.check(
+    "the house reader is None with any of its three keys unset (null control: no keys, no reading)",
+    all(_hm_fm.read_house_heat_kw(*_hm_reader(drop=(k,))) is None for k in _hm_fm.HOUSE_HEAT_KEYS)
+    and _hm_fm.read_house_heat_kw(*_hm_reader(drop=_hm_fm.HOUSE_HEAT_KEYS)) is None,
+)
+R.check("a stale house probe or flow is no reading", _hm_fm.read_house_heat_kw(*_hm_reader(age=45)) is None)
+R.check("a circuit flow under the run floor is 0 kW: the emitters receive nothing",
+        _hm_fm.read_house_heat_kw(*_hm_reader(flow="0.5")) == 0.0)
+R.check("a drop of zero or less with water moving is None (a cooling circuit or swapped probes)",
+        _hm_fm.read_house_heat_kw(*_hm_reader(sup="30.0", ret="30.0")) is None
+        and _hm_fm.read_house_heat_kw(*_hm_reader(sup="28.0", ret="30.0")) is None)
+R.check("a cooling mode is None", _hm_fm.read_house_heat_kw(*_hm_reader(), cooling=True) is None)
+R.check(
+    "the house meter never reaches the pump's heat: read_heat_output_kw and measured_heat ignore its keys",
+    _hm_fm.read_heat_output_kw(*_hm_reader()) is None
+    and not _hm_tm.probe_install(_hm_reader()[1]).measured_heat,
+)
+
+# Item (f): the slots.
+_HM_V = {_hm_c.CONF_MIXING_VALVE_MODE: "manual", _hm_c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout",
+         _hm_c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fret", _hm_c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
+         _hm_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hps", _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hpr"}
+_HS, _HR = _hm_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY, _hm_c.CONF_HOUSE_RETURN_TEMP_ENTITY
+_HF = _hm_c.CONF_HOUSE_FLOW_METER_ENTITY
+_hm_two = {**_HM_V, _hm_c.CONF_TWO_ZONE_MODE: "on"}
+_hm_nov = {k: v for k, v in _HM_V.items() if k != _hm_c.CONF_MIXING_VALVE_MODE}
+_hm_dir = {k: v for k, v in _hm_nov.items() if k != _hm_c.CONF_BUFFER_TANK_TEMP_ENTITY}
+R.check(
+    "the pre-fill rows: valve (outlet + floor return on one zone, outlet only on two), buffer, direct, none",
+    _hm_fm.house_probe_suggestions(_HM_V) == {_HS: "sensor.vout", _HR: "sensor.fret"}
+    and _hm_fm.house_probe_suggestions(_hm_two)[_HR] is None
+    and _hm_fm.house_probe_suggestions(_hm_nov) == {_HS: "sensor.buf", _HR: None}
+    and _hm_fm.house_probe_suggestions(_hm_dir) == {_HS: "sensor.hps", _HR: "sensor.hpr"}
+    and _hm_fm.house_probe_suggestions({}) == {_HS: None, _HR: None},
+    str([_hm_fm.house_probe_suggestions(c) for c in (_HM_V, _hm_two, _hm_nov, _hm_dir)]),
+)
+R.check(
+    "a kept pre-fill is never stored without a house flow sensor; with one, shared, partly shared and separate probes are kept",
+    _hm_fm.house_meter_page({_HS: "sensor.vout", _HR: "sensor.fret", "x": 1}, _HM_V) == {"x": 1}
+    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.fret"}, _HM_V)
+    == {_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.fret"}
+    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.new"}, _HM_V)[_HR] == "sensor.new"
+    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.a", _HR: "sensor.b"}, _HM_V)[_HS] == "sensor.a",
+)
+R.check(
+    "null control: a page without the house keys saves exactly what was submitted",
+    _hm_fm.house_meter_page({"a": 1, "b": None}, {}) == {"a": 1, "b": None},
+)
+_hm_slab = {**_hm_two, _hm_c.CONF_TOPOLOGY_LAYOUT: _hm_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}
+R.check(
+    "the save refusals: a house flow sensor without both probes; on the direct-slab layout; none otherwise",
+    _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "sensor.a"}, _HM_V) == {"base": "house_flow_meter_needs_probes"}
+    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_slab)
+    == {"base": "house_flow_meter_direct_slab"}
+    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _HM_V) == {}
+    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_two) == {}
+    and _hm_fm.house_meter_refusal({"x": 1}, {_HF: "sensor.f"}) == {},
+    str(_hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_slab)),
+)
+
+# Item (g): sysid's heat input.
+_hm_si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+_hm_si.arm(_HM_NOW)
+_hm_si.phase, _hm_si.phase_started, _hm_si._baseline_temp = _hm_sysid.PHASE_SETTLING, _HM_NOW, 20.0
+_hm_t = [_HM_NOW + timedelta(minutes=15 * i) for i in range(4)]
+_hm_cheap = np.full(96, 0.5)
+for _i, (_t, _meas) in enumerate(zip(_hm_t, (None, 4.0, None, 2.5))):
+    vars(_hm_si).update(_hm_sysid.step_detached(_hm_si, dict(
+        now=_t, room_temp=20.0, outdoor_temp=0.0, price=0.5, price_horizon=_hm_cheap, learner_samples=0,
+        max_power_kw=6.0, cop=3.0, plan_power_kw=1.0, measured_heat_kw=_meas,
+        interval_start=_hm_t[_i - 1] if _i else None))[0])
+_hm_s3 = _hm_si.samples
+R.check(
+    "sysid books the interval's measured heat on the sample it began at, flagged, and keeps the estimate on None",
+    [(s.power_kw, s.measured) for s in _hm_s3] == [(4.0, True), (3.0, False), (2.5, True), (3.0, False)],
+    str([(s.when.minute, s.power_kw, s.measured) for s in _hm_s3]),
+)
+_hm_relax = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+_hm_relax.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 0.0, _hm_sysid.PHASE_RELAX)]
+_hm_relax.book_measured(1.5, _HM_NOW, _HM_NOW + timedelta(minutes=30))
+R.check("a relax sample keeps its estimate: only settle and step samples are booked",
+        (_hm_relax.samples[0].power_kw, _hm_relax.samples[0].measured) == (0.0, False))
+R.check(
+    "the overwritten sample is the one the fit pairs with that interval's rate (previous of the pair ending now)",
+    _hm_s3[0].when == _hm_t[0] and _hm_s3[1].when == _hm_t[1],
+)
+# The pairing guard (orchestrator ruling on the (g) pairing): the last sample
+# is booked only within half a cycle of the interval's start, here a 30 min
+# interval. A skipped step leaves it a cycle off, so nothing is written; so do
+# an interval with no start, no end, or an end not past its start. The
+# half-cycle edge itself is booked.
+_hm_half = timedelta(minutes=15)
+
+
+def _hm_guard(start, end=...):
+    si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+    si.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 3.0, _hm_sysid.PHASE_STEP)]
+    si.book_measured(4.0, start, (start and start + 2 * _hm_half) if end is ... else end)
+    return si.samples[0].power_kw, si.samples[0].measured
+
+
+_hm_gd = {k: _hm_guard(v) for k, v in (
+    ("same", _HM_NOW), ("edge", _HM_NOW - _hm_half), ("edge+", _HM_NOW + _hm_half),
+    ("skipped", _HM_NOW - 2 * _hm_half), ("past edge", _HM_NOW + _hm_half + timedelta(seconds=1)),
+    ("no start", None))}
+_hm_gd["no end"] = _hm_guard(_HM_NOW, None)
+_hm_gd["end at start"] = _hm_guard(_HM_NOW, _HM_NOW)
+_hm_gd["no start, an end"] = _hm_guard(None, _HM_NOW)  # the meter's first cycle: cycle[0] unread
+R.check("sysid books the measured heat only onto a last sample within half a cycle of the interval's start; "
+        "a skipped step's sample, one past the edge and no start keep the estimate",
+        _hm_gd == {"same": (4.0, True), "edge": (4.0, True), "edge+": (4.0, True), "skipped": (3.0, False),
+                   "past edge": (3.0, False), "no start": (3.0, False), "no end": (3.0, False),
+                   "end at start": (3.0, False), "no start, an end": (3.0, False)}, str(_hm_gd))
+# The window is the cycle in force (verdict/4200 on b046055a): step_detached reads it as
+# the step's ``now`` less ``interval_start``, never the fixed CYCLE_HOURS. Over every
+# optimization_interval the options flow offers (10 to 120 min in 5s) and 5 min: a skipped
+# step's sample, one cycle before the start, keeps its estimate, and a taken step's is booked.
+def _hm_axis(minutes, skipped):
+    si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+    si.arm(_HM_NOW)
+    si.phase, si.phase_started, si._baseline_temp = _hm_sysid.PHASE_SETTLING, _HM_NOW, 20.0
+    si.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 3.0, _hm_sysid.PHASE_SETTLING)]
+    start = _HM_NOW + timedelta(minutes=minutes if skipped else 0)
+    vars(si).update(_hm_sysid.step_detached(si, dict(
+        now=start + timedelta(minutes=minutes), room_temp=20.0, outdoor_temp=0.0, price=0.5,
+        price_horizon=_hm_cheap, learner_samples=0, max_power_kw=6.0, cop=3.0, plan_power_kw=1.0,
+        measured_heat_kw=4.0, interval_start=start))[0])
+    return si.samples[0].power_kw, si.samples[0].measured
+
+
+_hm_ax = {(m, s): _hm_axis(m, s) for m in range(5, 125, 5) for s in (False, True)}
+R.check("sysid's pairing window is half the cycle in force: at every interval a skipped step's sample keeps "
+        "its estimate and a taken step's is booked",
+        len(_hm_ax) == 48 and all(v == ((3.0, False) if s else (4.0, True)) for (_m, s), v in _hm_ax.items()),
+        str({k: v for k, v in _hm_ax.items() if v != ((3.0, False) if k[1] else (4.0, True))}))
+_hm_vm = _hm_sysid._candidate_model(0.2, 3.0, 0.3, 8.0, 1.0, _hm_tm.ThermalParameters(mixing_valve_mode="manual"))
+_hm_vs0 = _hm_sysid._held_state(_hm_vm, 20.0, 0.0)
+# A COP that pays the lift: 3.0 at the outdoor reading, 2.0 at the tank's flow.
+# The default law reads no flow here, where the flag changes nothing.
+_hm_vm.compute_cop = lambda outdoor, humidity=None, flow_temp=None: 3.0 if flow_temp is None else 2.0
+_d_est = _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25)
+_d_meas = _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25, True)
+_d_ref = _hm_vm.simulate_step(_hm_vs0, electrical_power=3.0 / _hm_vm.compute_cop(0.0), outdoor_temp=0.0,
+                              dt_hours=0.25, measured_heat_kw=3.0)
+R.check(
+    "a flagged sample charges the throttled tank with its metered heat; an unflagged one keeps today's COP division",
+    _d_meas == _d_ref and _d_est == _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25)
+    and _d_meas.buffer_tank_temperature > _d_est.buffer_tank_temperature,
+    f"{_d_meas.buffer_tank_temperature} {_d_est.buffer_tank_temperature}",
+)
+
+# Carry 3: the house meter does not widen measured_heat, so the COP learner's
+# readers stay where P1 left them. MeasuredCop._admits at this head: the house
+# meter's install is admitted (True, as at the base), P1's flow-heat install
+# is not (False at both ends), the one-probe twin is (True at both ends).
+from heatpump_optimizer import accuracy as _hm_acc  # noqa: E402
+_HM_PW = {_hm_c.CONF_POWER_ENTITY: "sensor.p"}
+_hm_house_cfg = {**_HM_PW, _HF: "sensor.hf", _HS: "sensor.hs", _HR: "sensor.hr"}
+_hm_flow_cfg = {**_HM_PW, _hm_c.CONF_FLOW_METER_ENTITY: "sensor.f", _hm_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s",
+                _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.r"}
+_hm_one = {k: v for k, v in _hm_flow_cfg.items() if k != _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
+_hm_admits = [_hm_acc.MeasuredCop._admits(_hm_acc.ASK_UNOBTAINABLE, object(), _hm_tm.probe_install(c).measured_heat)
+              for c in (_hm_house_cfg, _hm_flow_cfg, _hm_one)]
+R.check("carry 3: _admits reads the house meter's install True, P1's flow-heat install False, the one-probe twin True",
+        _hm_admits == [True, False, True], str(_hm_admits))
+# The stored latch (check B, ruling 38f909719a: keep today's ScaleProbe.reset).
+# A stored does_not_follow loads with the restore due. On a measured-heat
+# install the cycle's reset(True) drops it: no scale is owed, and the stored
+# COP scale stays until heat folds walk it. The estimate twin keeps it.
+_hm_latch = _hm_acc.ScaleProbe.from_dict({"scale_response": "does_not_follow"})
+_hm_due = _hm_latch.restore_due
+_hm_latch.reset(_hm_tm.probe_install(_hm_flow_cfg).measured_heat)
+_hm_twin = _hm_acc.ScaleProbe.from_dict({"scale_response": "does_not_follow"})
+_hm_twin.reset(_hm_tm.probe_install(_hm_one).measured_heat)
+R.check(
+    "carry 3: a stored does_not_follow on a measured-heat install owes no scale after the reset (the stored scale "
+    "stands); on the estimate twin the configured scale is restored",
+    _hm_due and _hm_latch.owed_scale(lambda: 1.0, _HM_NOW) is None and _hm_latch.owed is None
+    and _hm_twin.owed_scale(lambda: 1.0, _HM_NOW) == 1.0,
+)
+
+# D12 rows on the reached axes the grid above leaves. A hybrid source in
+# series: store share plus source sum to the metered mean, the source booked
+# and moving down with it (below the return it also warms the store). The R3
+# two-tank 4-way plant with a wood tank. The DHW wood coil, applied in the
+# trajectory loop and never in simulate_step: the metered step is identical
+# with the coil on and off.
+_hm_src = _hm_vs.SourceStep(capacity_kw=float("inf"), hold_temp_c=None, design_spread_k=5.0)
+for _label, _kw in (("one zone", {}), ("two zones", {"two_zone_enabled": True})):
+    _hm_m, _hm_s = _hm_model(300.0, **_kw)
+    _hm_cool = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                                   buffer_tank_temperature=26.0, upper_floor_temperature=20.0)
+    _hm_m.simulate_step(_hm_cool, 1.0, 0.0, source=_hm_src)
+    _m0, _src0 = _hm_m._step_emitter_kwh / _HM_DT, _hm_m._step_source_kw
+    # The store's share per sub-step, read where the valve law returns it
+    # (lift_delivery). The _step_emitter_kwh ledger is what metered_step
+    # converges on. A ledger dropping the source's kW would converge the
+    # store alone onto the metered kW, over-delivering by the source's.
+    _hm_lifts = []
+    _hm_lift0 = _hm_tm.lift_delivery
+
+    def _hm_lift(*a, **k):
+        out = _hm_lift0(*a, **k)
+        _hm_lifts.append(out[0] + out[1])
+        return out
+
+    _hm_tm.lift_delivery = _hm_lift
+    try:
+        _hm_m.simulate_step(_hm_cool, 1.0, 0.0, source=_hm_src, house_heat_kw=0.6 * _m0)
+    finally:
+        _hm_tm.lift_delivery = _hm_lift0
+    _m1, _src1 = _hm_m._step_emitter_kwh / _HM_DT, _hm_m._step_source_kw
+    _hm_n = _hm_m._substeps_and_loss(0.0, 0.0, _HM_DT)[0]
+    _hm_store1 = sum(_hm_lifts[-_hm_n:]) / _hm_n
+    R.check(f"hybrid source on, {_label}: the store's and the source's heat sum to the metered mean, the source booked",
+            _src0 > 0.0 and abs(_m1 / (0.6 * _m0) - 1.0) <= 1e-4 and 0.0 < _src1 < _src0,
+            f"m0={_m0:.4f} src0={_src0:.4f} m1={_m1:.4f} src1={_src1:.4f} {_hm_m._step_house}")
+    if _kw:  # lift_delivery is the two-zone valve law's; the single-zone step books its ledger apart
+        R.check("hybrid source on, two zones: the forced pass's store delivery (lift_delivery) plus "
+                "_step_source_kw equals house_heat_kw, read apart from the emitter ledger",
+                len(_hm_lifts) % _hm_n == 0 and len(_hm_lifts) >= 2 * _hm_n
+                and abs((_hm_store1 + _src1) / (0.6 * _m0) - 1.0) <= 1e-4,
+                f"n={_hm_n} calls={len(_hm_lifts)} store1={_hm_store1:.4f} src1={_src1:.4f} house={0.6 * _m0:.4f}")
+# The cycle's cooling argument (coordinator._update_current_state's
+# observe_water call): a pump in a cooling mode refuses the house meter's
+# reading, which read_house_heat_kw does only when the coordinator passes the
+# arbiter's cooling mode. Driven through the real cycle, the mode select at
+# cool and, as the null control, at heat.
+import asyncio as _hm_aio  # noqa: E402
+
+from harness import FakeEntry as _HmEntry, FakeHass as _HmHass  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HmCoord  # noqa: E402
+
+
+def _hm_cycle_house_kw(mode):
+    hass = _HmHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0"),
+                    "select.mode": FakeState(mode), "sensor.hflow": FakeState("15.0", unit="L/min"),
+                    "sensor.hsup": FakeState("35.0", unit="°C"), "sensor.hret": FakeState("30.0", unit="°C")})
+    coord = _HmCoord(hass, _HmEntry(data={
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+        "heat_pump_mode_entity": "select.mode", _HF: "sensor.hflow", _HS: "sensor.hsup", _HR: "sensor.hret"}))
+    _hm_aio.run(coord._update_current_state())
+    return coord._flow_bias.house_heat_kw
+
+
+_hm_cyc = {m: _hm_cycle_house_kw(m) for m in ("heat", "cool")}
+R.check("the cycle refuses the house meter's heat while the pump reads a cooling mode "
+        "(null control: in heat the same sensors fold 15 L/min over 5 K)",
+        _hm_cyc["cool"] is None and _hm_cyc["heat"] is not None and abs(_hm_cyc["heat"] - 5.22) < 0.01,
+        f"{_hm_cyc}")
+_hm_r3 = dict(two_zone_enabled=True, wood_tank_configured=True, topology_layout_override="two_tank_4way",
+              wood_tank_volume=500.0)
+_hm_m, _ = _hm_model(200.0, **_hm_r3)
+_hm_s3w = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                              buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
+_hm_m.simulate_step(_hm_s3w, 1.0, 0.0)
+_m0 = _hm_m._step_emitter_kwh / _HM_DT
+_hm_out3 = _hm_m.simulate_step(_hm_s3w, 1.0, 0.0, house_heat_kw=0.8 * _m0)
+R.check("R3, two tanks behind a 4-way valve: the emitters' mean equals the metered kW, each tank above its zone",
+        _hm_m.params.two_tank_modelled and abs(_hm_m._step_emitter_kwh / _HM_DT / (0.8 * _m0) - 1.0) <= 1e-4
+        and _hm_out3.buffer_tank_temperature >= _hm_out3.slab_temperature,
+        f"{_hm_m._step_house} two_tank={_hm_m.params.two_tank_modelled}")
+_hm_coil = []
+for _on in (False, True):
+    _hm_m, _ = _hm_model(200.0, dhw_wood_coil_enabled=_on, **_hm_r3)
+    _hm_coil.append((_hm_m.simulate_step(_hm_s3w, 1.0, 0.0, house_heat_kw=2.0), _hm_m._step_house))
+R.check("the DHW wood coil is unreached by the replay: the metered R3 step is identical with it on and off",
+        _hm_coil[0] == _hm_coil[1])
+
+# The throttled rollout the fit reads (sysid._path_error -> _simulate_slab_path
+# -> _valve_drive) carries each sample's flag: under a COP that pays the lift,
+# the same series flagged measured rolls out differently from the estimate.
+_hm_tz = _hm_tm.ThermalParameters(mixing_valve_mode="manual")
+_hm_series = (np.array([20.0, 20.1, 20.3, 20.4, 20.5, 20.6, 20.6]), np.zeros(7), np.array([1.0, 3.0, 3.0, 3.0, 3.0, 0.0, 0.0]),
+              np.full(6, 0.25))
+_hm_real_cop = _hm_tm.ThermalModel.compute_cop
+_hm_tm.ThermalModel.compute_cop = lambda self, outdoor, humidity=None, flow_temp=None: 3.0 if flow_temp is None else 2.0
+try:
+    _hm_x = np.array([np.log(0.2), np.log(3.0), 0.3])
+    _hm_err = [_hm_sysid._path_error(*_hm_series, np.full(7, flag), (8.0, 1.0), _hm_tz)(_hm_x) for flag in (False, True)]
+finally:
+    _hm_tm.ThermalModel.compute_cop = _hm_real_cop
+R.check("the fit's throttled rollout charges a flagged sample's metered heat: its path differs from the estimate's",
+        not np.array_equal(_hm_err[0], _hm_err[1]), f"{_hm_err[0][-1]} {_hm_err[1][-1]}")
+
+# The direct-slab layout: only the radiators' water passes a house meter, so the
+# keyword is not read there (and the options flow refuses the key).
+_hm_m, _hm_s = _hm_model(300.0, two_zone_enabled=True, topology_layout_override="valve_upper_direct_slab")
+_a = _hm_m.simulate_step(_hm_s, 1.0, 0.0)
+_b = _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=7.0)
+R.check("valve upper, direct slab: the house meter is not read",
+        _hm_m.params.slab_fed_direct and _a == _b and _hm_m._step_house == _hm_vs.MeteredStep(), str(_hm_m._step_house))
+# The pump-loop probe warning: logged where a valve or a probed buffer separates
+# the loops, silent on a direct plant and for probes of the house's own water.
+import logging as _hm_logging  # noqa: E402
+
+
+class _HmLog(_hm_logging.Handler):
+    def __init__(self):
+        super().__init__()
+        self.seen = []
+
+    def emit(self, record):
+        self.seen.append(record.getMessage())
+
+
+def _hm_warned(page, current):
+    h = _HmLog()
+    log = _hm_logging.getLogger(_hm_fm.__name__)
+    log.addHandler(h)
+    try:
+        _hm_fm.house_meter_page(page, current)
+    finally:
+        log.removeHandler(h)
+    return any("heat pump loop probe" in m for m in h.seen)
+
+
+_hm_pump_in = {_HF: "sensor.f", _HS: "sensor.hps", _HR: "sensor.x"}
+R.check(
+    "a pump-loop probe in a house slot is warned about behind a valve or probed buffer, never on a direct plant or for "
+    "the house's own probes",
+    _hm_warned(_hm_pump_in, _HM_V) and _hm_warned(_hm_pump_in, _hm_nov) and not _hm_warned(_hm_pump_in, _hm_dir)
+    and not _hm_warned({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.x"}, _HM_V),
+)
+
+# Boundaries: a flow exactly at the run floor is water moving; a modelled zero
+# with nothing metered is not "unforced" (no heat was fabricated or refused);
+# the rollout's series carries each sample's flag as its fifth column.
+R.check("a house flow exactly at MIN_RUN_FLOW_KG_S reads heat, not the circuit-off 0 kW",
+        (_hm_fm.read_house_heat_kw(*_hm_reader(flow=repr(_hm_fm.MIN_RUN_FLOW_KG_S), unit="kg/s")) or 0.0) > 0.0)
+_hm_m, _hm_s = _hm_model(300.0)
+_hm_m.simulate_step(_hm_cold, 0.0, 0.0, house_heat_kw=0.0)
+R.check("a modelled zero with 0 kW metered leaves nothing unforced", _hm_m._step_house == _hm_vs.MeteredStep(0.0, False),
+        str(_hm_m._step_house))
+_hm_ser = _hm_sysid._slab_series([_hm_sysid.SysIdSample(_HM_NOW + timedelta(minutes=10 * i), 20.0, 0.0, 1.0,
+                                                         _hm_sysid.PHASE_STEP, i % 2 == 0) for i in range(7)])
+R.check("the rollout's series carries each sample's measured flag",
+        _hm_ser is not None and list(_hm_ser[4]) == [True, False, True, False, True, False, True])
+
+R.section("R11-OWNER-FLOW-METER-HEAT-P2: the coordinator passes the house meter and the measured heat")
+# The coordinator computes nothing: the flow-bias holder's house kW reaches
+# _replay_step through the one interval replay (_replay_interval reads it on
+# the loop) for both fabric learners and the slab propagation, and the
+# pump's measured heat reaches sysid's booking (step_detached).
+from heatpump_optimizer import coordinator as _hw_cm  # noqa: E402
+from plants import _t2_coord as _hw_coord  # noqa: E402
+
+_hw_calls = []
+_hw_real = (_hw_cm._replay_step, _hw_cm._replay_interval, _hw_cm.draw_range.space_draw_kw)
+
+
+def _hw_step(*args):
+    _hw_calls.append(("step", args[-1]))
+    return _hw_real[0](*args)
+
+
+async def _hw_interval(coord, *args):
+    _hw_calls.append((args[5], "replay"))
+    return await _hw_real[1](coord, *args)
+
+
+_hw_c = _hw_coord()
+_hw_c._flow_bias.house_heat_kw = 2.5
+_hw_t0 = _hw_cm.dt_util.now()
+_hw_cm._replay_step, _hw_cm._replay_interval = _hw_step, _hw_interval
+_hw_cm.draw_range.space_draw_kw = lambda *a, **k: 2.0
+try:
+    asyncio.run(_hw_cm._replay_fabric(_hw_c, _hw_cm.FabricInterval(
+        _hw_c._current_state, _hw_t0 - timedelta(minutes=15), _hw_t0, 0.25, 1.0), None, "House heat loss"))
+    _hw_fabric = list(_hw_calls)
+    _hw_calls.clear()
+    asyncio.run(_hw_cm._propagated_slab(_hw_c, _hw_c._current_state, _hw_t0 - timedelta(minutes=15)))
+    _hw_slab = list(_hw_calls)
+finally:
+    _hw_cm._replay_step, _hw_cm._replay_interval, _hw_cm.draw_range.space_draw_kw = _hw_real
+R.check("the house meter's kW reaches a fabric learner's replay step as given",
+        ("House heat loss", "replay") in _hw_fabric and ("step", 2.5) in _hw_fabric, str(_hw_fabric))
+R.check("and the unsensed slab's propagation, which replays the same interval",
+        ("Slab estimate", "replay") in _hw_slab and ("step", 2.5) in _hw_slab, str(_hw_slab))
+
+
+async def _hw_no_process(hass, fn, *args):
+    raise _hw_cm.ProcessWorkerUnavailable("features_model: executor route")
+
+
+_hw_host = _hw_coord()
+_hw_sid = _hw_host._sysid
+_hw_sid.arm(_hw_t0)
+_hw_sid.phase, _hw_sid.phase_started = _tr_sysid.PHASE_SETTLING, _hw_t0
+_hw_sid._baseline_temp = _hw_host._current_state.room_temperature
+_hw_sid.samples = [_tr_sysid.SysIdSample(_hw_t0, _hw_host._current_state.room_temperature, 0.0, 1.0,
+                                         _tr_sysid.PHASE_SETTLING)]
+_hw_saved = (_hw_cm._await_process, _hw_cm._interval_measured_heat_kw, _tr_sysid.hold_reason,
+             _tr_sysid.sweep_hold_reason)
+_hw_cm._await_process, _hw_cm._interval_measured_heat_kw = _hw_no_process, lambda c: 4.2
+_tr_sysid.hold_reason = _tr_sysid.sweep_hold_reason = lambda *a, **k: None
+try:
+    # The heat-energy meter's cycle is the interval the measured heat is
+    # attributed over; its start is the time sysid's last sample began.
+    _hw_cm.heat_energy.meter_of(_hw_host).cycle = (_hw_t0, _hw_t0 + timedelta(minutes=30))
+    asyncio.run(_hw_host._run_system_identification(np.array([1.0])))
+finally:
+    (_hw_cm._await_process, _hw_cm._interval_measured_heat_kw, _tr_sysid.hold_reason,
+     _tr_sysid.sweep_hold_reason) = _hw_saved
+_hw_first = _hw_host._sysid.samples[0]
+R.check("the interval's measured heat reaches sysid's booking: the sample it began at reads it, flagged",
+        _hw_first.power_kw == 4.2 and _hw_first.measured, f"{_hw_host._sysid.samples[:2]} phase={_hw_host._sysid.phase}")
+
 sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 67387e8e2c..89dfebe59e 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -560,8 +560,8 @@ R.check(
 # stopped compressor left the tank flat, and R1 read the release as part of a
 # run an idle step continued. Design: design/R11-OUTSIDE-DHW-SHORT-CHARGE
 # 4e70edba68. R1 cuts a hot-water run at its entry from a stop (after an idle
-# step, or step 0 of a stopped plan); its exit side and R2 read today's run.
-# Every number is invented.
+# step, or step 0 of a stopped plan) and, since carry 0af54cf3 (design note d6),
+# at its exit into an idle step; R2 reads today's run. Every number is invented.
 def _sc_leg(space_kw, dhw_kw, step, first="dhw", before=_ds_legs.IDLE, stopped=False):
     rule = _ds_legs.LegRule(first, None, 0.0, 10.0, before, stopped)
     return " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(space_kw, dhw_kw, 0.5, rule)[step])
@@ -571,17 +571,44 @@ _sc_cases = {
     "after an idle step": _sc_leg([0, 0, 0, 1], [0, 1.5, 0, 0.5], 3),
     "control, no hot water before": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3),
     "null, a continuing charge": _sc_leg([0, 0, 0, 1], [0, 1.5, 1.5, 0.5], 3),
-    "space first, idle after": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 0], 1, first="space"),
 }
 R.check(
     "#3805 (Bankaifan): a split step's hot-water leg entered from an idle step is served dhw_min (10), not the "
     "5 min an idle step's mode time made of it; null control, a leg continuing a charge keeps 5; control, no "
-    "earlier hot water lengthens it either way; a hot-water share after heating in its own step, an idle step "
-    "right of it, keeps today's 5 (the exit side is not cut)",
+    "earlier hot water lengthens it either way",
     _sc_cases == {"after an idle step": "dhw:10 space:5", "control, no hot water before": "dhw:10 space:5",
-                  "null, a continuing charge": "dhw:5 space:10", "space first, idle after": "space:10 dhw:5"},
+                  "null, a continuing charge": "dhw:5 space:10"},
     str(_sc_cases),
 )
+# Carry 0af54cf3 (design note d6): a hot-water share entered from running heating and
+# followed by an idle step is a charge the stop ends. Bankaifan's recording (#3529,
+# comment 7556716141, 2026-12-05 to 07) holds four charges entered from running
+# heating; the supply passed the tank 1.5, 7 and 14.5 min after the entry, and the fourth,
+# 3 min long, never passed it (dev/audit/harnesses/dhw_short_charge.py series). So R1
+# cuts the run at its exit into an idle step too.
+_sc_exit = {
+    "space first, idle after": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 0], 1, first="space"),
+    "space first, idle then hot water": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 1], 1, first="space"),
+    "step 0 from running heating, idle after": _sc_leg([1, 0, 0, 0], [0.5, 0, 0, 0], 0, first="space",
+                                                       before=_ds_legs.SPACE),
+    "control, heating after": _sc_leg([0, 1, 1, 0], [0, 0.5, 0, 0], 1, first="space"),
+    "control, the plan's end": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3, first="space"),
+    "null, a continuing charge": _sc_leg([0, 1, 0, 0], [0, 0.5, 1, 0], 1, first="space"),
+    "unchanged, hot water first": _sc_leg([1, 1, 0, 0], [0, 0.5, 0, 0], 1),
+}
+R.check(
+    "carry 0af54cf3 (Bankaifan's recording): a hot-water share after heating in its own step, an idle step "
+    "right of it, is served dhw_min (10), not the 5 min the idle step's mode time made of it, also with hot "
+    "water again after the stop and at step 0 from running heating; controls, heating after it, or the plan's "
+    "end with nothing known right of it, lengthen it by the 5 min it lacks either way; null control, a charge continuing into the next step keeps 5; hot water first after heating (its "
+    "exit is the step's own heating leg) keeps today's 10 at both",
+    _sc_exit == {"space first, idle after": "space:5 dhw:10", "space first, idle then hot water": "space:5 dhw:10",
+                 "step 0 from running heating, idle after": "space:5 dhw:10",
+                 "control, heating after": "space:5 dhw:10", "control, the plan's end": "space:5 dhw:10",
+                 "null, a continuing charge": "space:10 dhw:5",
+                 "unchanged, hot water first": "dhw:10 space:5"},
+    str(_sc_exit),
+)
 # R2 reads the whole heating run, not one cut at its entry: a space-first leg after an idle step
 # continues the heating run before it (15 + 15 + 9 min), so N = 10 keeps it between hot water.
 _sc_r2 = " | ".join(" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(
@@ -3256,6 +3283,89 @@ R.check(
     f"{len(_ret_previous.quarter_days_seen)} window {_RET_WINDOW}",
 )
 
+R.section("firewood's estimated cost against the planned saving (R11-OWNER-WOOD-COST-SAVING)")
+# Owner ruling 2026-12-02: the planned saving subtracts each heat source's
+# planned fuel (``optimizer._planned_fuel_sek``); wood's is its price per kWh
+# times the free-heat series the kernel saw. The objective never weighs it, so
+# the plan is the unpriced one; without a price, or without a fire forecast,
+# the saving is the base's bit for bit. Both solve paths: space-only and the
+# hot-water joint solve.
+import dataclasses as _wc_dc  # noqa: E402
+
+from profiles import DT as _WC_DT, house as _wc_house, prices as _wc_prices  # noqa: E402
+from profiles import solve_inputs as _wc_inputs, weather as _wc_weather  # noqa: E402
+
+_WcState, _WC_WOOD = _dsp_om.ThermalState, _dsp_om.WOOD_SOURCE
+
+_WC_START = datetime(2026, 1, 15)
+_WC_HOURS = 6
+
+
+def _wc_solve(dhw: bool, price: float | None, fire: bool = True):
+    """One six-hour solve with a two-hour fading burn (``fire``), wood priced
+    at ``price`` per kWh or unpriced; (result, the burn's kWh)."""
+    cfg = _wc_house(two_zone=False, dhw=dhw)
+    params = _dsp_om.ThermalParameters.from_config(cfg)
+    params.dhw_enabled = dhw
+    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(params), _dsp_om.OptimizationConfig(
+        horizon_hours=_WC_HOURS, time_step_minutes=15, target_temp=cfg["target_temperature"],
+        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
+    n = int(_WC_HOURS / _WC_DT)
+    outdoor, wind, rain, solar = (np.asarray(a, dtype=float)[:n] for a in _wc_weather("winter_cold", _WC_START))
+    burn = int(2.0 / _WC_DT)
+    ext = np.array([8.0 * (1.0 - i / burn) if i < burn else 0.0 for i in range(n)]) if fire else None
+    state = _WcState(
+        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
+        upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
+        dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
+    inputs = _wc_inputs(
+        initial_state=state, prices=np.asarray(_wc_prices("winter_typical", _WC_START), dtype=float)[:n],
+        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar,
+        start_time=_WC_START, external_heat_kw=ext)
+    if price is not None:
+        inputs = _wc_dc.replace(inputs, forecast=_wc_dc.replace(inputs.forecast, fuel_sek_per_kwh={_WC_WOOD: price}))
+    return opt.optimize(inputs=inputs), (float(np.sum(ext)) * _WC_DT if fire else 0.0)
+
+
+_wc_h = SimpleNamespace(external_heat_kw=np.full(4, 2.0), dt=0.25)
+_wc_planned = tuple(_dsp_om._planned_fuel_sek(SimpleNamespace(**vars(_wc_h), fuel_sek_per_kwh=costs))
+                    for costs in (None, {_WC_WOOD: None}, {"gas": 1.0}, {_WC_WOOD: 0.5}))
+R.check(
+    "planned fuel lists only a priced, registered supplier: no price, a None price or an unregistered source plan none",
+    _wc_planned == ({}, {}, {}, {_WC_WOOD: 0.5 * 8.0 * 0.25}),
+    repr(_wc_planned),
+)
+
+for _wc_dhw in (False, True):
+    _wc_path = "hot-water joint solve" if _wc_dhw else "space-only solve"
+    (_wc_base, _wc_kwh), (_wc_p1, _), (_wc_p2, _) = (_wc_solve(_wc_dhw, p) for p in (None, 0.5, 1.0))
+    _wc_drop1 = _wc_base.predicted_savings - _wc_p1.predicted_savings
+    _wc_drop2 = _wc_base.predicted_savings - _wc_p2.predicted_savings
+    R.check(
+        f"{_wc_path}: a priced fire lowers the planned saving by price x the burn's kWh, "
+        "and doubling the price doubles the drop",
+        _wc_kwh > 0 and abs(_wc_drop1 - 0.5 * _wc_kwh) < 1e-9 and abs(_wc_drop2 - 2.0 * _wc_drop1) < 1e-9
+        and _wc_p1.fuel_cost == {_WC_WOOD: 0.5 * _wc_kwh},
+        f"kWh {_wc_kwh} drops {_wc_drop1} {_wc_drop2} fuel {_wc_p1.fuel_cost}",
+    )
+    R.check(
+        f"{_wc_path}: the firewood price moves no plan: schedules and objective equal the unpriced solve's",
+        _wc_p2.power_schedule == _wc_base.power_schedule
+        and _wc_p2.dhw_power_schedule == _wc_base.dhw_power_schedule
+        and _wc_p2.objective_value == _wc_base.objective_value
+        and _wc_p2.predicted_cost == _wc_base.predicted_cost,
+        f"{_wc_p2.objective_value} vs {_wc_base.objective_value}",
+    )
+    (_wc_cold, _), (_wc_cold_priced, _) = (_wc_solve(_wc_dhw, p, fire=False) for p in (None, 0.5))
+    R.check(
+        f"{_wc_path}: no price, or a price with no fire forecast, keeps the saving bit for bit",
+        _wc_base.fuel_cost == {} and _wc_cold.fuel_cost == {}
+        and _wc_cold_priced.fuel_cost == {_WC_WOOD: 0.0}
+        and _wc_cold_priced.predicted_savings == _wc_cold.predicted_savings,
+        f"{_wc_cold_priced.predicted_savings!r} vs {_wc_cold.predicted_savings!r}",
+    )
+
+
 R.section("The descent's capacity threshold (R11-HOTFIX-SOLVE-COST)")
 # A descent (optimizer._descent_pair) prices the capacity threshold as a
 # softplus DESCENT_HINGE_KW wide (tariff.threshold_excess); the objective a
diff --git a/tests/features_surface.py b/tests/features_surface.py
index a40ed6c580..62f37973a4 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -2176,6 +2176,366 @@ for _ad_label, _ad_shape in _ad_shapes.items():
             f"{_ad_label}, {'with' if _ad_with_sensors else 'without'} optional sensors", _ad_data))
 
 
+R.section("firewood's estimated cost against the metered saving (R11-OWNER-WOOD-COST-SAVING)")
+# Owner ruling 2026-12-02: the settlement books each heated interval's wood
+# fuel as a per-source fuel line (``wood_fuel.wood_settlement``: the
+# detector's free heat and the price, from one read). ``savings_months``
+# subtracts it unscaled. An interval wood heated with no estimate books
+# unpriced hours, and such a month states no saving. Null: a house without
+# wood books no fuel line and its rows carry neither new key.
+from heatpump_optimizer import const as _wc_const  # noqa: E402
+from heatpump_optimizer import ledger as _wc_ledger  # noqa: E402
+from heatpump_optimizer import notifier as _wc_notifier  # noqa: E402
+from heatpump_optimizer import wood_fuel as _wc_wf  # noqa: E402
+
+_WC_WOOD_CFG = {
+    _wc_const.CONF_WOOD_FURNACE_ENABLED: True,
+    _wc_const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
+    _wc_const.CONF_EXTERNAL_HEAT_ENABLED: True,
+    _wc_const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet",
+    _wc_const.CONF_WOOD_TYPE: "birch",
+    _wc_const.CONF_WOOD_PACKING: "packed",
+    _wc_const.CONF_WOOD_PRICE_SEK_M3: 600.0,
+    _wc_const.CONF_WOOD_FURNACE_EFFICIENCY: 80.0,
+}
+_WC_PRICE = _wc_wf.wood_sek_per_kwh(600.0, "birch", "packed", 80.0)
+_WC_NO_SENSOR = {k: v for k, v in _WC_WOOD_CFG.items() if k != _wc_const.CONF_VALVE_OUTLET_TEMP_ENTITY}
+_WC_NO_PRICE = {k: v for k, v in _WC_WOOD_CFG.items() if k != _wc_const.CONF_WOOD_PRICE_SEK_M3}
+# Only the bottom probe: wood_fuel_ready takes either probe, so the price's own top-probe term is what refuses.
+_WC_NO_TOP = {**{k: v for k, v in _WC_WOOD_CFG.items() if k != _wc_const.CONF_WOOD_TANK_TOP_ENTITY},
+              _wc_const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom"}
+_wc_settle_cases = (
+    _wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0),
+    _wc_wf.wood_settlement(_WC_WOOD_CFG, False, 3.0),
+    _wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0),
+    _wc_wf.wood_settlement(_WC_NO_PRICE, True, 3.0),
+    _wc_wf.wood_settlement({}, True, 3.0),
+)
+R.check(
+    "the settlement snapshot books a heated interval's free heat at the firewood price, "
+    "unpriced without the price or the valve outlet probe, nothing unheated, and no wood key without wood",
+    _wc_settle_cases == (
+        {"wood_heated": True, "fuel": {"wood": [3.0, _WC_PRICE]}},
+        {"wood_heated": False},
+        {"wood_heated": True, "fuel": {"wood": [None, None]}},
+        {"wood_heated": True, "fuel": {"wood": [None, None]}},
+        {"wood_heated": None},
+    ),
+    repr(_wc_settle_cases),
+)
+R.check(
+    "the firewood price needs the wood-tank top probe: with only the bottom probe no price is in force, "
+    "though the fuel setup is ready; with the top probe the price is",
+    _wc_wf.wood_fuel_sek_per_kwh(_WC_NO_TOP) is None and _wc_wf.wood_fuel_ready(_WC_NO_TOP)
+    and _wc_wf.wood_fuel_sek_per_kwh(_WC_WOOD_CFG) == _WC_PRICE,
+    repr((_wc_wf.wood_fuel_sek_per_kwh(_WC_NO_TOP), _wc_wf.wood_fuel_sek_per_kwh(_WC_WOOD_CFG))),
+)
+R.check(
+    "saving_wood_cost: estimated with a price, not_counted without, None without wood",
+    (_wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: 0.4}),
+     _wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: None}),
+     _wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": False}, _wc_wf.WOOD_FUEL_PRICE_KEY: 0.4}),
+     _wc_wf.saving_wood_cost({})) == ("estimated", "not_counted", None, None),
+)
+
+
+def _wc_month(snapshot: dict | None, *, wood: bool, intervals: int = 400) -> list:
+    """A closed January of ``intervals`` quarter-hours, each settled with the
+    plan at 1.6 kW, the reference at 2.0 kW, 0.4 metered kWh and
+    ``snapshot``'s wood keys; its rows read in February."""
+    led = _wc_ledger.MonthlyLedger()
+    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
+    for i in range(intervals):
+        pending = {"power": 1.6, "baseline_kw": 2.0, **(snapshot or {})}
+        led.observe_spot_and_settle_savings(start + timedelta(minutes=15 * i), 1.0, pending, 0.4, 0.25)
+    return led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=wood)
+
+
+_wc_bare = _wc_month(None, wood=False)
+_wc_unheated = _wc_month({"wood_heated": None}, wood=False)
+_wc_priced = _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0), wood=True)
+_wc_double = _wc_month({"wood_heated": True, "fuel": {"wood": [3.0, 2 * _WC_PRICE]}}, wood=True)
+_wc_free = _wc_month({"wood_heated": True, "fuel": {"wood": [3.0, 0.0]}}, wood=True)
+_wc_unpriced = _wc_month(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0), wood=True)
+_wc_fuel_kwh = 400 * 3.0 * 0.25
+R.check(
+    "a wood month's saving is reduced by its wood line, the sum of free heat x dt x price over its intervals, "
+    "linear in the price",
+    abs((_wc_free[0]["savings_sek"] - _wc_priced[0]["savings_sek"]) - round(_wc_fuel_kwh * _WC_PRICE, 2)) <= 0.011
+    and abs((_wc_free[0]["savings_sek"] - _wc_double[0]["savings_sek"])
+            - 2 * (_wc_free[0]["savings_sek"] - _wc_priced[0]["savings_sek"])) <= 0.011
+    and _wc_priced[0]["fuel_sek"] == {"wood": round(_wc_fuel_kwh * _WC_PRICE, 2)}
+    and _wc_priced[0]["saving_wood_cost"] == "estimated",
+    repr((_wc_free[0], _wc_priced[0])),
+)
+R.check(
+    "a month wood heated without an estimate states no saving and says firewood's cost is not counted",
+    _wc_unpriced[0]["savings_sek"] is None and _wc_unpriced[0]["savings_pct"] is None
+    and _wc_unpriced[0]["saving_wood_cost"] == "not_counted" and "fuel_sek" not in _wc_unpriced[0]
+    and _wc_unpriced[0]["baseline_sek"] == _wc_free[0]["baseline_sek"],
+    repr(_wc_unpriced[0]),
+)
+
+
+def _wc_receipt(rows: list, wood: dict) -> dict:
+    """The monthly receipt event's data for January's ``rows`` and ``wood``'s payload keys."""
+    data = {"insight": {"monthly_report": {"month": "2026-01", "total_sek": 10.0}},
+            "savings_months": rows, "currency": "SEK", **wood}
+    return _wc_notifier._monthly_receipt(data)["receipt"].data
+
+
+# The receipt's label is its month row's (ledger _fuel_columns), never the price
+# in force when it fires (review block on 7c412fc19c87). A priced month is read
+# once the price is gone. A month booked before the fuel line is read once a
+# price is in force. Each row is read under both payloads. The nulls are the
+# payload that agrees with the row, and a house without wood.
+_WC_PAYLOADS = ({"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: _WC_PRICE},
+                {"wood_fuel": {"show_whatif": True}, _wc_wf.WOOD_FUEL_PRICE_KEY: None})
+_wc_pre_line = _wc_month(None, wood=True)
+_wc_events = tuple(
+    tuple(_wc_receipt(rows, wood).get("saving_wood_cost", "ABSENT") for wood in (*_WC_PAYLOADS, {}))
+    + (rows[0].get("saving_wood_cost", "ABSENT"), _wc_receipt(rows, _WC_PAYLOADS[0])["saving_sek"])
+    for rows in (_wc_priced, _wc_pre_line, _wc_bare))
+R.check(
+    "the receipt event's saving_wood_cost is its month row's whatever price is in force when it fires: estimated "
+    "beside a saving that subtracted firewood, not_counted beside a withheld one, absent without wood; "
+    "an optional key of the fired data",
+    _wc_events == (
+        ("estimated",) * 4 + (_wc_priced[0]["savings_sek"],),
+        ("not_counted",) * 4 + (None,),
+        ("ABSENT",) * 4 + (_wc_bare[0]["savings_sek"],),
+    )
+    and _wc_priced[0]["savings_sek"] is not None
+    and "saving_wood_cost" in _wc_notifier.OPTIONAL_EVENT_DATA
+    and "saving_wood_cost" in _wc_notifier.EVENT_DATA[_wc_notifier.EVENT_MONTHLY_RECEIPT],
+    repr(_wc_events),
+)
+_wc_fired = tuple(
+    _wc_notifier._event_data(_wc_notifier.EVENT_MONTHLY_RECEIPT, _wc_receipt(rows, wood))
+    for rows, wood in ((_wc_bare, {}), (_wc_priced, _WC_PAYLOADS[0])))
+R.check(
+    "the fired receipt carries every listed key, null where unset, but saving_wood_cost only where set",
+    "saving_wood_cost" not in _wc_fired[0] and _wc_fired[1]["saving_wood_cost"] == "estimated"
+    and "entry_id" in _wc_fired[0] and _wc_fired[0]["entry_id"] is None
+    and set(_wc_fired[1]) == set(_wc_notifier.EVENT_DATA[_wc_notifier.EVENT_MONTHLY_RECEIPT]),
+    repr(_wc_fired),
+)
+_wc_uncovered = _wc_ledger.MonthlyLedger()
+_wc_uncovered.observe_spot_and_settle_savings(
+    datetime(2026, 1, 3, tzinfo=timezone.utc), 1.0,
+    {"power": 1.6, "baseline_kw": None, **_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0)}, 0.4, 0.25)
+R.check(
+    "an interval no plan covered books no fuel line, as it books no saving; the row's saving is in whole cents",
+    not any(name.startswith(_wc_ledger.FUEL_LINE_PREFIX) for name in _wc_uncovered.month_summary("2026-01"))
+    and _wc_priced[0]["savings_sek"] == round(_wc_priced[0]["savings_sek"], 2)
+    and _wc_priced[0]["savings_sek"] != round(_wc_priced[0]["savings_sek"], 1),
+    repr((_wc_uncovered.month_summary("2026-01"), _wc_priced[0]["savings_sek"])),
+)
+
+
+def _wc_coord(wood: bool):
+    """A coordinator with wood fully priced and a burning fire (detector at 3 kW), or none."""
+    from heatpump_optimizer.plan_step import plan_step_start
+    from homeassistant.util import dt as _wc_dt
+
+    cfg = {"tibber_token": "x", "weather_entity": "weather.home", **(_WC_WOOD_CFG if wood else {})}
+    coord = Coord(FakeHass(), FakeEntry(data=cfg))
+    coord._external_heat.state.active, coord._external_heat.state.free_heat_kw = True, 3.0
+    coord._current_action = {"power": 1.0, "dhw_power": 0.0}
+    coord._record_accuracy()
+    now = plan_step_start(_wc_dt.now())
+    record = coord._solve_record(now, coord._forecast_arrays(now))
+    return coord._pending_prediction, record.inputs.forecast.fuel_sek_per_kwh
+
+
+(_wc_snap, _wc_series), (_wc_snap0, _wc_series0) = _wc_coord(True), _wc_coord(False)
+R.check(
+    "the coordinator hands the solve the firewood price and books the snapshot's fuel from the detector; "
+    "without wood the price is None and the snapshot has no fuel",
+    _wc_series == {"wood": _WC_PRICE} and _wc_snap.get("wood_heated") is True
+    and _wc_snap.get("fuel") == {"wood": [3.0, _WC_PRICE]}
+    and _wc_series0 == {"wood": None} and _wc_snap0.get("wood_heated") is None and "fuel" not in _wc_snap0,
+    repr((_wc_series, _wc_snap.get("fuel"), _wc_series0, _wc_snap0.get("wood_heated"))),
+)
+R.check(
+    "a house without wood keeps its rows bit for bit: no fuel line, no fuel_sek, no saving_wood_cost",
+    _wc_bare == _wc_unheated and "fuel_sek" not in _wc_bare[0] and "saving_wood_cost" not in _wc_bare[0]
+    and _wc_bare[0]["savings_sek"] is not None,
+    repr(_wc_bare[0]),
+)
+# Design verdict note w9: with the detector off free_heat_kw never leaves 0, so
+# wood with a price is never estimated: every interval books unpriced hours and
+# the row states no saving. A coil keeps wood_fuel_ready true with detection
+# off, so only the detector term refuses. Null: the same house detecting.
+_WC_NO_DETECT = {**_WC_WOOD_CFG, _wc_const.CONF_EXTERNAL_HEAT_ENABLED: False,
+                 _wc_const.CONF_DHW_WOOD_COIL_ENABLED: True}
+_wc_off = _wc_month(_wc_wf.wood_settlement(_WC_NO_DETECT, False, 0.0), wood=True)
+_wc_on_cold = _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0), wood=True)
+R.check(
+    "wood with a price, a coil and the detector off is never estimated: no price in force, every interval unpriced, "
+    "no saving stated; with the detector on and no fire the saving stands, estimated",
+    _wc_wf.wood_fuel_sek_per_kwh(_WC_NO_DETECT) is None
+    and _wc_wf.saving_wood_cost({"wood_fuel": {"show_whatif": True}, **_wc_wf.wood_fuel_price(_WC_NO_DETECT)})
+    == "not_counted"
+    and _wc_off[0]["saving_wood_cost"] == "not_counted" and _wc_off[0]["savings_sek"] is None
+    and _wc_on_cold[0]["saving_wood_cost"] == "estimated" and _wc_on_cold[0]["savings_sek"] is not None,
+    repr((_wc_off[0], _wc_on_cold[0])),
+)
+# A wood house's month booked before its fuel line existed (no wood keys in its
+# snapshots, so no FUEL_BASIS_META) charged no firewood: it states no saving
+# rather than reading estimated. Null: the same month on a house without wood.
+_wc_old_wood, _wc_old_plain = _wc_month(None, wood=True), _wc_month(None, wood=False)
+R.check(
+    "a wood house's month booked before the fuel line states no saving and says not_counted; without wood "
+    "the same month keeps its saving and gains no wood key",
+    _wc_old_wood[0]["saving_wood_cost"] == "not_counted" and _wc_old_wood[0]["savings_sek"] is None
+    and _wc_old_plain[0]["savings_sek"] is not None and "saving_wood_cost" not in _wc_old_plain[0],
+    repr((_wc_old_wood[0], _wc_old_plain[0])),
+)
+_wc_basis_led = _wc_ledger.MonthlyLedger()
+_wc_basis_led.observe_spot_and_settle_savings(datetime(2026, 1, 9, tzinfo=timezone.utc), 1.0,
+                                              {"baseline_kw": 2.0, "power": 1.0, "wood_heated": False}, 1.0, 1.0)
+R.check(
+    "the fuel basis is one fold on the month's first booking, as the reference basis is",
+    _wc_basis_led.months["2026-01"]["meta"].get(_wc_ledger.FUEL_BASIS_META) == {"sum": 1.0, "count": 1},
+    repr(_wc_basis_led.months["2026-01"]["meta"]),
+)
+# Wood configured mid-month: the month's first bookings carried no wood keys, so
+# its later wood bookings stamp no fuel basis and the month states no saving.
+# Null: the same bookings with wood keys from the first.
+_wc_mid = (_wc_ledger.MonthlyLedger(), _wc_ledger.MonthlyLedger())
+for _i in range(400):
+    for _led, _late in zip(_wc_mid, (True, False)):
+        _snap = {} if _late and _i < 200 else _wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0)
+        _led.observe_spot_and_settle_savings(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * _i),
+                                             1.0, {"power": 1.6, "baseline_kw": 2.0, **_snap}, 0.4, 0.25)
+_wc_mid_rows = tuple(led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=True)[0]
+                     for led in _wc_mid)
+R.check(
+    "a month whose wood was configured after its first booking stamps no fuel basis and states no saving; "
+    "booked with wood from the first, the same month is estimated",
+    _wc_ledger.FUEL_BASIS_META not in _wc_mid[0].months["2026-01"]["meta"]
+    and _wc_mid_rows[0]["saving_wood_cost"] == "not_counted" and _wc_mid_rows[0]["savings_sek"] is None
+    and _wc_mid_rows[1]["saving_wood_cost"] == "estimated" and _wc_mid_rows[1]["savings_sek"] is not None,
+    repr(_wc_mid_rows),
+)
+# D12 row, wood removed after months were booked with it (review block on
+# 18a499c9f19c): a month's wood is its own record's, never the config in force
+# when it is read. The months: priced, unpriced, fireless and detector-off, and
+# mid-month ones marked by a fuel line, a wood-free pair or unpriced hours.
+# Each reads the same row with wood removed: label, fuel, saving and
+# calibration alike, and so does its receipt event. The floor month's meter
+# reads under its plan, so a meter basis would move its figures. Null: no wood
+# record, no label.
+def _wc_rows_led(led) -> tuple:
+    return tuple(led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=w)[0]
+                 for w in (True, False))
+
+
+_wc_gone_floor = _wc_ledger.MonthlyLedger()
+for _hour in range(24):
+    _wc_gone_floor.observe_spot_and_settle_savings(datetime(2026, 1, 9, _hour, tzinfo=timezone.utc), 1.0,
+                                                   {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True}, 0.8, 1.0)
+def _wc_mid_led(snapshot: dict):
+    """January booked plain for its first 200 quarter-hours, then with ``snapshot``:
+    wood configured mid-month, so no fuel basis, only the later bookings' marks."""
+    led = _wc_ledger.MonthlyLedger()
+    for i in range(400):
+        led.observe_spot_and_settle_savings(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * i),
+                                            1.0, {"power": 1.6, "baseline_kw": 2.0, **(snapshot if i >= 200 else {})},
+                                            0.4, 0.25)
+    return led
+
+
+_wc_gone = {
+    "mid_fireless": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0))),
+    "mid_unpriced": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0))),
+    "priced": (_wc_priced[0], _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0), wood=False)[0]),
+    "unpriced": (_wc_unpriced[0], _wc_month(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0), wood=False)[0]),
+    "fireless": (_wc_on_cold[0], _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0), wood=False)[0]),
+    "detector_off": (_wc_off[0], _wc_month(_wc_wf.wood_settlement(_WC_NO_DETECT, False, 0.0), wood=False)[0]),
+    "mid_month": _wc_rows_led(_wc_mid[0]),
+    "floor": _wc_rows_led(_wc_gone_floor),
+}
+R.check(
+    "a month booked with wood reads the same row once wood is removed: its label, fuel, saving and calibration "
+    "are its own record's; a month with no wood record carries no label without wood",
+    all(kept == gone and "saving_wood_cost" in gone for kept, gone in _wc_gone.values())
+    and _wc_gone["priced"][1]["saving_wood_cost"] == "estimated" and "wood" in _wc_gone["priced"][1]["fuel_sek"]
+    and _wc_gone["unpriced"][1]["saving_wood_cost"] == "not_counted"
+    and all(_wc_gone[name][1]["savings_sek"] is None for name in ("mid_fireless", "mid_unpriced", "mid_month"))
+    and _wc_gone["unpriced"][1]["savings_sek"] is None
+    and _wc_gone["floor"][1]["calibration_basis"] == "wood_floor"
+    and _wc_gone["floor"][1]["meter_calibration"] == 1.0
+    and tuple(_wc_receipt([_wc_gone[name][1]], {}).get("saving_wood_cost") for name in ("priced", "unpriced"))
+    == ("estimated", "not_counted")
+    and "saving_wood_cost" not in _wc_old_plain[0],
+    repr(_wc_gone),
+)
+# The open month is an estimate: its fuel scales by coverage_factor, as its two
+# columns do, so the saving subtracts the scaled fuel. Read mid-month the factor
+# is not 1, which every closed-month check above leaves unread.
+_wc_open_led = _wc_ledger.MonthlyLedger()
+for _i in range(400):
+    _wc_open_led.observe_spot_and_settle_savings(
+        datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * _i), 1.0,
+        {"power": 1.6, "baseline_kw": 2.0, **_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0)}, 0.4, 0.25)
+_wc_open_now = datetime(2026, 1, 5, 4, tzinfo=timezone.utc)
+_wc_open_factor = _wc_ledger.coverage_factor(_wc_open_led.months["2026-01"]["meta"], _wc_open_now)
+_wc_open_row = _wc_open_led.savings_months(_wc_open_now, wood_configured=True)[0]
+_wc_open_fuel = _wc_open_led.line("2026-01", _wc_ledger.FUEL_LINE_PREFIX + "wood")["sek"]
+R.check(
+    "the open month's fuel is scaled by its coverage factor, as its columns are, and its saving subtracts that",
+    _wc_open_row["estimated"] and _wc_open_factor is not None and abs(_wc_open_factor - 1.0) > 0.5
+    and _wc_open_row["fuel_sek"] == {"wood": round(_wc_open_fuel * _wc_open_factor, 2)}
+    and abs(_wc_open_row["savings_sek"] - (_wc_open_row["baseline_sek"] - _wc_open_row["actual_sek"]
+                                           - _wc_open_fuel * _wc_open_factor)) <= 0.011,
+    repr((_wc_open_factor, _wc_open_fuel, _wc_open_row)),
+)
+# The wood floor (design section 5, arm M1): every interval wood-heated, so
+# the calibration takes the floor branch. Over b x u x o it is never further
+# from the pump's power-level error b than the uncalibrated 1.0 where o <= u.
+# Nor is it further than the raw meter where the net displacement u - o >= |b - 1|.
+# The design's "u >= |b - 1|" omits o, and b=0.8, u=0.2, o=0.2 refutes it.
+def _wc_floor(b, u, o):
+    led = _wc_ledger.MonthlyLedger()
+    for hour in range(24):
+        led.observe_spot_and_settle_savings(datetime(2026, 1, 9, hour, tzinfo=timezone.utc), 1.0,
+                                            {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True}, b - u + o, 1.0)
+    return led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=True)[0]["meter_calibration"]
+
+
+_wc_floor_rows = [(b, u, o, _wc_floor(b, u, o)) for b in (0.8, 1.0, 1.2) for u in (0.0, 0.2) for o in (0.0, 0.2)]
+R.check(
+    "the wood floor is never further from b than the uncalibrated 1.0 where o <= u, nor than the raw meter "
+    "where u - o >= |b - 1|",
+    all(abs(c - b) <= abs(1.0 - b) + 1e-12 for b, u, o, c in _wc_floor_rows if o <= u)
+    and all(abs(c - b) <= abs(u - o) + 1e-12 for b, u, o, c in _wc_floor_rows if u - o >= abs(b - 1.0) - 1e-12),
+    repr(_wc_floor_rows),
+)
+_wc_half = _wc_ledger.MonthlyLedger()
+for _wc_entry in ([2.0, None], [None, 0.4]):
+    _wc_half.observe_spot_and_settle_savings(datetime(2026, 1, 9, tzinfo=timezone.utc), 1.0, {
+        "baseline_kw": 2.0, "power": 1.0, "wood_heated": True, "fuel": {"wood": _wc_entry}}, 1.0, 1.0)
+R.check(
+    "a fuel entry with only one of kW and price finite books no fuel line, only unpriced hours",
+    not any(name.startswith(_wc_ledger.FUEL_LINE_PREFIX) for name in _wc_half.months["2026-01"]["lines"])
+    and _wc_half.meta_mean("2026-01", "wood" + _wc_ledger.UNPRICED_META_SUFFIX) is not None,
+    repr(_wc_half.months["2026-01"]),
+)
+R.check(
+    "a house without wood publishes no firewood price key, and a wood house publishes it",
+    not _wc_wf.wood_furnace_on({}) and _wc_wf.wood_fuel_price({}) == {}
+    and _wc_wf.wood_fuel_price(_WC_WOOD_CFG) == {"wood_fuel_sek_per_kwh": _wc_wf.wood_fuel_sek_per_kwh(_WC_WOOD_CFG)},
+    repr((_wc_wf.wood_fuel_price({}), _wc_wf.wood_fuel_price(_WC_WOOD_CFG))),
+)
+R.check(
+    "savings_pct omits the figure at a baseline of exactly 0.01 SEK and states it just above",
+    _wc_ledger.savings_pct(0.01, 1.0) is None and _wc_ledger.savings_pct(0.0101, 1.0) is not None,
+    repr((_wc_ledger.savings_pct(0.01, 1.0), _wc_ledger.savings_pct(0.0101, 1.0))),
+)
+
+
 # ---------------------------------------------------------------------------
 # R11-MUTPIN-narrative: the narrative's two bounds, the noise floor of a
 # zero-energy line and a price list shorter than the schedule
@@ -2630,7 +2990,6 @@ for _stp_name, _stp_data in _AS_PRESENT.items():
         )
 
 
-
 R.section("R11-SEAM-product-text: a refusal carries no English text (#3798)")
 
 # A refusal reaches the user in their language only if nothing English is
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 8a8028c184..d7b2b71785 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,8 @@
 # v10.2.6: set_thermal_parameters hot-water refusal and entry_id, install-specific text, plan page capacity. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+coord_all_features # R11-OWNER-WOOD-COST-SAVING (owner ruling 2026-12-02): the fixture configures wood with no firewood price, so wood_fuel.saving_wood_cost reads "not_counted": the monthly_savings sensor gains saving_wood_cost "not_counted" and the payload gains wood_fuel_sek_per_kwh null. Both leaves are new, ADDED at this head, float-free, and inserted by hand into the committed file (a --record here rewrites solver value leaves this host computes differently, so none is re-recorded); no existing value moves and savings_months stays empty. No other fixture configures wood on the coordinator, so every other fixture is byte-identical to the merge base.
+config_flow # R11-OWNER-FLOW-METER-HEAT-P2: the metering page's compressor section gains the house circuit's flow sensor and supply and return probes (EntitySelectors, _STORED), so the seed and the seeded and plain renders each gain three fields; every moved leaf is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture sets the keys, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index 7d9cd5ff49..73890f1b01 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -1091,7 +1091,10 @@
   "heat_pump_switch_entity": "sensor.seed_heat_pump_switch_entity",
   "heat_pump_thermal_power_entity": "sensor.seed_heat_pump_thermal_power_entity",
   "holiday_calendar_entity": "sensor.seed_holiday_calendar_entity",
+  "house_flow_meter_entity": "sensor.seed_house_flow_meter_entity",
   "house_power_entity": "sensor.seed_house_power_entity",
+  "house_return_temp_entity": "sensor.seed_house_return_temp_entity",
+  "house_supply_temp_entity": "sensor.seed_house_supply_temp_entity",
   "immersion_feedback_enabled": true,
   "indoor_humidity_entity": "sensor.seed_indoor_humidity_entity",
   "indoor_temp_entity": "sensor.seed_indoor_temp_entity",
@@ -2239,6 +2242,30 @@
       "default": "'observe'",
       "required": "Optional",
       "selector": "SelectSelector"
+     },
+     "house_flow_meter_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor']}]"
+      },
+      "default": "'sensor.seed_house_flow_meter_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
+     },
+     "house_return_temp_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      },
+      "default": "'sensor.seed_house_return_temp_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
+     },
+     "house_supply_temp_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      },
+      "default": "'sensor.seed_house_supply_temp_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
      }
     },
     "required": "str",
@@ -5076,6 +5103,30 @@
      "default": "'observe'",
      "required": "Optional",
      "selector": "SelectSelector"
+    },
+    "house_flow_meter_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
+    },
+    "house_return_temp_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
+    },
+    "house_supply_temp_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
     }
    },
    "required": "str",
diff --git a/tests/golden/coord_all_features.json b/tests/golden/coord_all_features.json
index 91111ed8e0..3ff3db7e4b 100644
--- a/tests/golden/coord_all_features.json
+++ b/tests/golden/coord_all_features.json
@@ -617,6 +617,7 @@
    "slots": [],
    "type": null
   },
+  "wood_fuel_sek_per_kwh": null,
   "dhw_legionella_cycle_active": true
  },
  "forecast_outdoor": [
@@ -2195,6 +2196,7 @@
     "plan_replay": null,
     "receipts": [],
     "saving_includes_wood": true,
+    "saving_wood_cost": "not_counted",
     "savings_months": [],
     "waiting_for": "settled_savings_month"
    },
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 2a0d9fbded..dc5b3ea800 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -1228,7 +1228,7 @@ def _valve_batch_params_pins() -> dict[str, bool]:
                          buffer_tank_temperature=T_buf, wood_tank_temperature=30.0)
         try:
             return tmod._valve_two_zone_delivery(
-                p, s, 0.0, 0.0, loss, None, 5.0, (0.2, 0.2), dt, two)
+                p, s, 0.0, 0.0, loss, tmod.two_zone_flow_set(p, None, 5.0, (0.2, 0.2)), dt, two)
         except ZeroDivisionError:
             return (float("nan"),) * 5
 
@@ -3056,7 +3056,7 @@ def _sidD_sid(prior=None, n_settle=2, n_step=8, n_relax=12, dt=0.5, dts=None,
     powers = np.array([0.5] * n_settle + [4.0] * n_step + [0.0] * n_relax, float)
     dt_arr = np.full(n - 1, dt) if dts is None else np.asarray(dts, float)
     outd = np.zeros(n)
-    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, ms, ks, 20.0, outd[:-1],
+    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, (ms, ks), 20.0, outd[:-1],
                                                  powers[:-1], dt_arr, None), float)
     phases = ([sysid_mod.PHASE_SETTLING] * n_settle + [sysid_mod.PHASE_STEP] * n_step
               + [sysid_mod.PHASE_RELAX] * n_relax)
@@ -6090,8 +6090,9 @@ def _msv_valve_delivery(q_buf_loss, ext):
     import heatpump_optimizer.thermal_model as tm
     state = tm.ThermalState(upper_floor_temperature=20.5, slab_temperature=20.0,
                             buffer_tank_temperature=30.0, wood_tank_temperature=20.0)
-    out = tm._valve_two_zone_delivery(tm.ThermalParameters(), state, 0.0, ext, q_buf_loss, None, 0.0,
-                                      (1.0, 1.0), 0.25, True)
+    p = tm.ThermalParameters()
+    out = tm._valve_two_zone_delivery(p, state, 0.0, ext, q_buf_loss, tm.two_zone_flow_set(p, None, 0.0, (1.0, 1.0)),
+                                      0.25, True)
     return out[0], out[1]
 
 
@@ -6419,6 +6420,16 @@ def _topology_pins() -> dict[str, bool]:
     def labels(setup: dict, *places: str) -> list[str]:
         return [s["label"] for s in setup["slots"] if s["place"] in places]
 
+    def tank_rows(sections: dict[str, list[str]], label: str) -> list[str] | None:
+        """The rows under the heading render_text_summary opens with *label*."""
+        return next((rows for head, rows in sections.items()
+                     if head.startswith(f"{label}: ")), None)
+
+    # The one-zone fixture's buffer is not run as a store; the same setup
+    # with it flipped to one is the arm #4196 left titled "Buffer tank".
+    store_sec = _summary_sections(topology.render_text_summary(
+        dict(one, buffer=dict(one["buffer"], is_store=True))))
+
     valve_row = next(s for s in full["slots"]
                      if s["key"] == "mixing_valve_target_entity")
     # A house-meter gap priced by the production ranking, not a literal: the
@@ -6456,7 +6467,14 @@ def _topology_pins() -> dict[str, bool]:
         "a throttling valve is named with its mode and its slots":
             "  * Mixing valve: manual" in full_text.split("\n")
             and "none (delivery is not throttled)" not in full_text
-            and "Mixing valve" in one_sec["Buffer tank: 35 L"],
+            and "Mixing valve" in (tank_rows(one_sec, "System water") or []),
+        # render_text_summary: the tank heading's `if buf["is_store"]` arm
+        "a buffer run as a store heads Buffer tank, one that is not System water":
+            not one["buffer"]["is_store"]
+            and tank_rows(one_sec, "System water") is not None
+            and tank_rows(one_sec, "Buffer tank") is None
+            and "Mixing valve" in (tank_rows(store_sec, "Buffer tank") or [])
+            and tank_rows(store_sec, "System water") is None,
         # render_text_summary: `if gap_lines` (873)
         "a priced sensor gap adds the gap panel; an unpriced one does not":
             "Sensor-gap cost (empty slots, estimated extra / month)" in priced_text
diff --git a/tests/harness.py b/tests/harness.py
index 396b822a86..52a39f0266 100644
--- a/tests/harness.py
+++ b/tests/harness.py
@@ -12,6 +12,8 @@ runners in one directory would be worse than a small amount of duplication.
 """
 from __future__ import annotations
 
+import asyncio
+import inspect
 import os
 import sys
 from datetime import datetime, timedelta, timezone
@@ -27,6 +29,7 @@ sys.path.insert(0, os.path.join(_ROOT, "tests"))
 sys.path.insert(0, os.path.join(_ROOT, "custom_components"))
 
 from homeassistant.config_entries import ConfigEntryState
+from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
 
 UTC = timezone.utc
 
@@ -630,25 +633,56 @@ async def ha_setup_entry(integration, hass, entry) -> bool:
     if entry not in hass.config_entries.entries:
         hass.config_entries.entries.append(entry)
     entry.state = ConfigEntryState.SETUP_IN_PROGRESS
-    ok = await integration.async_setup_entry(hass, entry)
+    try:
+        ok = await integration.async_setup_entry(hass, entry)
+    except (ConfigEntryNotReady, ConfigEntryAuthFailed) as err:
+        # ``ConfigEntry.async_setup`` catches both, sets the state and runs
+        # ``_async_process_on_unload`` before the retry or the reauth flow, so
+        # a failed attempt's registrations never reach the next one (D1-s1-02).
+        # Re-raised: the manager's retry is not modelled, and a test asserts
+        # on the exception.
+        entry.state = (ConfigEntryState.SETUP_RETRY
+                       if isinstance(err, ConfigEntryNotReady)
+                       else ConfigEntryState.SETUP_ERROR)
+        await _process_on_unload(entry)
+        raise
     entry.state = ConfigEntryState.LOADED if ok else ConfigEntryState.SETUP_ERROR
     return ok
 
 
+async def _process_on_unload(entry) -> None:
+    """``ConfigEntry._async_process_on_unload``: pop each ``async_on_unload``
+    callback LIFO, schedule an awaitable it returns as an eager task, and await
+    those tasks before returning. Upstream bounds the wait at 10 s and logs a
+    failure; this raises it, which no passing upstream unload can trip."""
+    on_unload = getattr(entry, "_on_unload", None)
+    loop = asyncio.get_running_loop()
+    tasks = []
+    while on_unload:
+        job = on_unload.pop()()
+        if job is not None and inspect.isawaitable(job):
+            # ``loop=`` as ``homeassistant.util.async_.create_eager_task``
+            # passes it: on 3.13 an eager ``Task`` built without one reads
+            # ``None.is_running()`` and raises (the coverage lane's floor).
+            tasks.append(asyncio.Task(job, loop=loop, eager_start=True)
+                         if inspect.iscoroutine(job) else asyncio.ensure_future(job))
+    if tasks:
+        await asyncio.gather(*tasks)
+
+
 async def ha_unload_entry(integration, hass, entry) -> bool:
     """Unload an entry the way ``ConfigEntry.async_unload`` does (2024.6+).
 
-    On success the manager runs the ``async_on_unload`` callbacks, deletes
-    ``runtime_data`` and sets the state back to NOT_LOADED -- so a test that
-    reads ``entry.runtime_data`` after an unload gets the AttributeError a
-    stale reader would get in Home Assistant, not yesterday's coordinator.
+    On success the manager runs the ``async_on_unload`` callbacks in its order
+    (``_process_on_unload``: last registered first, a returned coroutine
+    awaited). It then deletes ``runtime_data`` and sets the state back to
+    NOT_LOADED. A test that reads ``entry.runtime_data`` after an unload so gets
+    the AttributeError a stale reader would get in Home Assistant, not
+    yesterday's coordinator.
     """
     ok = await integration.async_unload_entry(hass, entry)
     if ok:
-        for callback in list(getattr(entry, "_on_unload", ())):
-            callback()
-        if hasattr(entry, "_on_unload"):
-            entry._on_unload.clear()
+        await _process_on_unload(entry)
         if hasattr(entry, "runtime_data"):
             delattr(entry, "runtime_data")
         entry.state = ConfigEntryState.NOT_LOADED
diff --git a/tests/mutation_budgets.json b/tests/mutation_budgets.json
index 3a6af111f3..f1a0f4fbdb 100644
--- a/tests/mutation_budgets.json
+++ b/tests/mutation_budgets.json
@@ -1,5 +1,5 @@
 {
-  "_comment": "Two caps for two different things. max_survivor_fraction is a one-sided cap on the SAMPLED run's survivor rate (saturable: below 1.0, because a rate in [0,1] can never exceed 1.0). The unpinned-site count is the exact-count ratchet over the DETERMINISTIC inventory -- every candidate site the ratcheted operators generate across the whole tree -- and it is DERIVED, not stored: tests/mutation_table.py counts it here and at the ratchet base (the merge base; HEAD^1 on main) and refuses growth. A site carries a disposition under survivor_triage (a verdict) or killed_by (a driver that kills it), keyed 'FILE:SCOPE KIND DIGEST[#N]' -- the def around the line and sha1 of its `old` text, never its line number -- with both maps kept in key order. After a hand merge of this file, run `python3 tests/mutation_table.py --normalize`. See the header of tests/mutation_table.py.",
+  "_comment": "Two caps for two different things. max_survivor_fraction is a one-sided cap on the SAMPLED run's survivor rate (saturable: below 1.0, because a rate in [0,1] can never exceed 1.0). The unpinned-site count is the exact-count ratchet over the DETERMINISTIC inventory -- every candidate site the ratcheted operators generate across the whole tree -- and it is DERIVED, not stored: tests/mutation_table.py counts it here and at the ratchet base (the merge base; HEAD^1 on main) and refuses growth. A site carries a disposition under survivor_triage (a verdict) or killed_by (a driver that kills it), keyed 'FILE:SCOPE KIND DIGEST[#N]' -- the def around the line and sha1 of its `old` text, never its line number -- with both maps kept in key order. After a hand merge of this file, run `python3 tests/mutation_table.py --normalize`. See the header of tests/mutation_table.py. A second, committed cap, max_unpinned_sites, may only fall: `--record-total` writes the total down after a pin batch or a drain push lands, and tests/mutation_table.py refuses a head above it or a cap raised above the base's (total_cap_refusal).",
   "max_survivor_fraction": {
     "changed": 0.2,
     "full": 0.3
@@ -38,5 +38,6 @@
       ]
     }
   },
-  "reason": "The ratchet is the exact count of candidate sites with no disposition, derived at both ends and committed nowhere; a site leaves it only by carrying a disposition -- a `killed_by` driver, or a `survivor_triage` verdict (equivalent/gap) pinned to the exact `old` line. Keys moved from FILE:LINE KIND to a content anchor in fix/rca-ledger-anchors, re-derived on its merge of origin/main 4d31d55e on 2026-09-24: `--normalize` mapped all 103 dispositions (21 triage, 82 killed_by) with none unmapped, every entry's value unchanged, and the unpinned set identical under the old and the new code on that tree (3725 of 3828 candidates). The line-keyed re-derivation log main's `reason` had accumulated is superseded: it recorded re-keys this form no longer needs, and it stays in git history. The `last_measured` survivor_lines are a run's table and keep that run's FILE:LINE form. One property the triage entries share, stated here so no reason hides it: tests/entities.py's #1217 mark-staleness self-check reddens when any `survivor_triage`-marked line is mutated, because the mark's pin then names a mutant the tree no longer generates. That is a property of the RECORD, not a behavioural kill, so those sites are survivors here and not `killed_by` entries. The `gap` verdict records a MEASURED survivor and does NOT move the fraction: `survivor_gaps` counts every survivor no triage has called equivalent. The full scope drives neither tests/harness_headers.py nor tests/stress.py (SCOPE_DEFERRED, #1930 (a), R9-RC-NIGHTLY-DEFER): each measures the machine, so its own limits judged a comment-only null control on a shared runner and refused the lane -- harness_headers.py SIGXCPU rc=-24 (run 37108891698), stress.py's own cost budget at 8.0x against 7.9x (run 37189092011). That drop moves no cap here: the count it could have raised is not a stored number (RETIRED since #1577), and the `killed_by` rows naming the pair stay, because a row claims that a driver kills a site and the changed scope still runs that driver. What the drop leaves unre-verified this lane prints in its own census clause (`census_deferral_note`), which names both drivers and how many recorded dispositions name one."
+  "reason": "The ratchet is the exact count of candidate sites with no disposition, derived at both ends and committed nowhere; a site leaves it only by carrying a disposition -- a `killed_by` driver, or a `survivor_triage` verdict (equivalent/gap) pinned to the exact `old` line. Keys moved from FILE:LINE KIND to a content anchor in fix/rca-ledger-anchors, re-derived on its merge of origin/main 4d31d55e on 2026-09-24: `--normalize` mapped all 103 dispositions (21 triage, 82 killed_by) with none unmapped, every entry's value unchanged, and the unpinned set identical under the old and the new code on that tree (3725 of 3828 candidates). The line-keyed re-derivation log main's `reason` had accumulated is superseded: it recorded re-keys this form no longer needs, and it stays in git history. The `last_measured` survivor_lines are a run's table and keep that run's FILE:LINE form. One property the triage entries share, stated here so no reason hides it: tests/entities.py's #1217 mark-staleness self-check reddens when any `survivor_triage`-marked line is mutated, because the mark's pin then names a mutant the tree no longer generates. That is a property of the RECORD, not a behavioural kill, so those sites are survivors here and not `killed_by` entries. The `gap` verdict records a MEASURED survivor and does NOT move the fraction: `survivor_gaps` counts every survivor no triage has called equivalent. The full scope drives neither tests/harness_headers.py nor tests/stress.py (SCOPE_DEFERRED, #1930 (a), R9-RC-NIGHTLY-DEFER): each measures the machine, so its own limits judged a comment-only null control on a shared runner and refused the lane -- harness_headers.py SIGXCPU rc=-24 (run 37108891698), stress.py's own cost budget at 8.0x against 7.9x (run 37189092011). That drop moves no cap here: the count it could have raised is not a stored number (RETIRED since #1577), and the `killed_by` rows naming the pair stay, because a row claims that a driver kills a site and the changed scope still runs that driver. What the drop leaves unre-verified this lane prints in its own census clause (`census_deferral_note`), which names both drivers and how many recorded dispositions name one.",
+  "max_unpinned_sites": 779
 }
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.106299a9.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.106299a9.json
new file mode 100644
index 0000000000..d8d7894cd8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.106299a9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker GUARD_OFF 106299a9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if suggestion:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.4a4c5683.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.4a4c5683.json
deleted file mode 100644
index 8f06881d1b..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.4a4c5683.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker GUARD_OFF 4a4c5683",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if row.key == CONF_HOUSE_POWER_ENTITY:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.e08f5b3c.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.e08f5b3c.json
deleted file mode 100644
index e71151a9f5..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.e08f5b3c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker GUARD_OFF e08f5b3c",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if suggestion:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.9ec55059.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.9ec55059.json
deleted file mode 100644
index e29c7dfe3d..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.9ec55059.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window BOOLOP 9ec55059",
-  "killed_by": "tests/features_surface.py",
-  "old": "    if not sweep and is_idle_reading(dhw, command, blocked=blocked):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not sweep or is_idle_reading(dhw, command, blocked=blocked):`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.a9ffcdd5.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.a9ffcdd5.json
new file mode 100644
index 0000000000..7ae1d1252f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.a9ffcdd5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window BOOLOP a9ffcdd5",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if not sweep and idle:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not sweep or idle:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.a9ffcdd5.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.a9ffcdd5.json
new file mode 100644
index 0000000000..07b86ff94c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.a9ffcdd5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF a9ffcdd5",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if not sweep and idle:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.5ff77714.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.5ff77714.json
new file mode 100644
index 0000000000..335e3f8a3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.5ff77714.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold BOOLOP 5ff77714",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if span is not None and span.plan_idle:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if span is not None or span.plan_idle:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.5ff77714.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.5ff77714.json
new file mode 100644
index 0000000000..98127d3394
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.5ff77714.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 5ff77714",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if span is not None and span.plan_idle:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/is_plan_idle_reading.CMP_BOUND.1321b815.json b/tests/mutation_ledger/killed_by/draw_range.py/is_plan_idle_reading.CMP_BOUND.1321b815.json
new file mode 100644
index 0000000000..c5b499d529
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/is_plan_idle_reading.CMP_BOUND.1321b815.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:is_plan_idle_reading CMP_BOUND 1321b815",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        and IDLE_MARGIN * drawn_kw < min_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and IDLE_MARGIN * drawn_kw <= min_kw`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json
new file mode 100644
index 0000000000..dbb33c8a5c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 7b1c7c69",
+  "killed_by": "tests/features_plan.py",
+  "old": "    cut_end = np.minimum(e_idx, next_stop - 1)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cut_end = (e_idx)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.BOOLOP.860be674.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.BOOLOP.860be674.json
new file mode 100644
index 0000000000..6cc5c4b998
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.BOOLOP.860be674.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page BOOLOP 860be674",
+  "killed_by": "tests/features_model.py",
+  "old": "    if _separated(saved) and pump & {saved.get(k) for k in probes}:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if _separated(saved) or pump & {saved.get(k) for k in probes}:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.2eb00696.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.2eb00696.json
new file mode 100644
index 0000000000..cfbad4f4b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.2eb00696.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page GUARD_OFF 2eb00696",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not saved.get(flow):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.860be674.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.860be674.json
new file mode 100644
index 0000000000..df241fa7f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.860be674.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page GUARD_OFF 860be674",
+  "killed_by": "tests/features_model.py",
+  "old": "    if _separated(saved) and pump & {saved.get(k) for k in probes}:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.RETURN_DEL.40cfd3f7.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.RETURN_DEL.40cfd3f7.json
new file mode 100644
index 0000000000..ab9f3102fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.RETURN_DEL.40cfd3f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page RETURN_DEL 40cfd3f7",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return page",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.49fce280.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.49fce280.json
new file mode 100644
index 0000000000..cf04745ca0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.49fce280.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal BOOLOP 49fce280",
+  "killed_by": "tests/features_model.py",
+  "old": "    return {\"base\": \"house_flow_meter_direct_slab\"} if params.two_zone_enabled and params.slab_fed_direct else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return {\"base\": \"house_flow_meter_direct_slab\"} if params.two_zone_enabled or params.slab_fed_direct else {}`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.b27b7d00.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.b27b7d00.json
new file mode 100644
index 0000000000..3996c440d8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.b27b7d00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal BOOLOP b27b7d00",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not any(k in page or page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b0a6659c.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b0a6659c.json
new file mode 100644
index 0000000000..9e9b5ac1f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b0a6659c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal GUARD_OFF b0a6659c",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not all(map(saved.get, probes)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b27b7d00.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b27b7d00.json
new file mode 100644
index 0000000000..edf3aa4e1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b27b7d00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal GUARD_OFF b27b7d00",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=223."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.RETURN_DEL.49fce280.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.RETURN_DEL.49fce280.json
new file mode 100644
index 0000000000..74c3cc9215
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.RETURN_DEL.49fce280.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal RETURN_DEL 49fce280",
+  "killed_by": "tests/features_model.py",
+  "old": "    return {\"base\": \"house_flow_meter_direct_slab\"} if params.two_zone_enabled and params.slab_fed_direct else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.10006d13.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.10006d13.json
new file mode 100644
index 0000000000..ca48085f13
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.10006d13.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_probe_suggestions GUARD_OFF 10006d13",
+  "killed_by": "tests/features_model.py",
+  "old": "    if cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.80e8a794.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.80e8a794.json
new file mode 100644
index 0000000000..359f04c653
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.80e8a794.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_probe_suggestions GUARD_OFF 80e8a794",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.RETURN_DEL.929316b9.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.RETURN_DEL.929316b9.json
new file mode 100644
index 0000000000..baa45bab67
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.RETURN_DEL.929316b9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_probe_suggestions RETURN_DEL 929316b9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return {supply: cfg.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), ret: cfg.get(const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.CMP_BOUND.fb40cfc4.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.CMP_BOUND.fb40cfc4.json
new file mode 100644
index 0000000000..8806b3ef8e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.CMP_BOUND.fb40cfc4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw CMP_BOUND fb40cfc4",
+  "killed_by": "tests/features_model.py",
+  "old": "    if flow.value < MIN_RUN_FLOW_KG_S:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if flow.value <= MIN_RUN_FLOW_KG_S:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.63d18fab.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.63d18fab.json
new file mode 100644
index 0000000000..aca6f097d5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.63d18fab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw GUARD_OFF 63d18fab",
+  "killed_by": "tests/features_model.py",
+  "old": "    if cooling or not all(cfg.get(k) for k in HOUSE_HEAT_KEYS):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.c7df9da5.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.c7df9da5.json
new file mode 100644
index 0000000000..7da7cedc35
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.c7df9da5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw GUARD_OFF c7df9da5",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (flow.ok and supply.ok and returned.ok):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.fb40cfc4.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.fb40cfc4.json
new file mode 100644
index 0000000000..757868072f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.fb40cfc4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw GUARD_OFF fb40cfc4",
+  "killed_by": "tests/features_model.py",
+  "old": "    if flow.value < MIN_RUN_FLOW_KG_S:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.RETURN_DEL.3a4c761e.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.RETURN_DEL.3a4c761e.json
new file mode 100644
index 0000000000..774c71592b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.RETURN_DEL.3a4c761e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw RETURN_DEL 3a4c761e",
+  "killed_by": "tests/features_model.py",
+  "old": "    return thermal_output_kw(flow.value, supply.value, returned.value)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.BOOLOP.cc3a82cc.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.BOOLOP.cc3a82cc.json
new file mode 100644
index 0000000000..8fd8c6ea28
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.BOOLOP.cc3a82cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._book_fuel BOOLOP cc3a82cc",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if finite_float(kw_th) is not None and finite_float(cost) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if finite_float(kw_th) is not None or finite_float(cost) is not None:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.cc3a82cc.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.cc3a82cc.json
new file mode 100644
index 0000000000..7d5594ba3f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.cc3a82cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._book_fuel GUARD_OFF cc3a82cc",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if finite_float(kw_th) is not None and finite_float(cost) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.09a8694b.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.09a8694b.json
new file mode 100644
index 0000000000..8909663ee9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.09a8694b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns BOOLOP 09a8694b",
+  "killed_by": "tests/features_surface.py",
+  "old": "            wood and FUEL_BASIS_META not in meta)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`wood or FUEL_BASIS_META not in meta)`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
new file mode 100644
index 0000000000..2c4b00f97c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns GUARD_OFF 14271954",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if wood:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.RETURN_DEL.742b045c.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.RETURN_DEL.742b045c.json
new file mode 100644
index 0000000000..867b880e8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.RETURN_DEL.742b045c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns RETURN_DEL 742b045c",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return sum(fuel.values()), unpriced, extra",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.RETURN_DEL.355fcbc3.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.RETURN_DEL.355fcbc3.json
new file mode 100644
index 0000000000..75514a8444
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.RETURN_DEL.355fcbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.add_savings_settlement RETURN_DEL 355fcbc3",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.81ee8fec.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.81ee8fec.json
deleted file mode 100644
index 8d44386cea..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.81ee8fec.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.observe_spot_and_settle_savings BOOLOP 81ee8fec",
-  "killed_by": "tests/features.py",
-  "old": "        fee_per_kwh = float(fee) if isinstance(fee, (int, float)) and math.isfinite(fee) else 0.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`fee_per_kwh = float(fee) if isinstance(fee, (int, float)) or math.isfinite(fee) else 0.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.8a6d7305.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.8a6d7305.json
new file mode 100644
index 0000000000..a78426d8b8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.8a6d7305.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.observe_spot_and_settle_savings BOOLOP 8a6d7305",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if first and pending.get(\"wood_heated\") is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if first or pending.get(\"wood_heated\") is not None:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.GUARD_OFF.8a6d7305.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.GUARD_OFF.8a6d7305.json
new file mode 100644
index 0000000000..4288bc1460
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.GUARD_OFF.8a6d7305.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.observe_spot_and_settle_savings GUARD_OFF 8a6d7305",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if first and pending.get(\"wood_heated\") is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.80f46dd8.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.80f46dd8.json
deleted file mode 100644
index c2e328803a..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.80f46dd8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct CMP_BOUND 80f46dd8",
-  "killed_by": "tests/features.py",
-  "old": "    if baseline_sek <= 0.01:",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if baseline_sek < 0.01:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.c0466cd3.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.c0466cd3.json
new file mode 100644
index 0000000000..c426e0dcd3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.c0466cd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct CMP_BOUND c0466cd3",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if savings_sek is None or baseline_sek <= 0.01:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if savings_sek is None or baseline_sek < 0.01:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.80f46dd8.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.80f46dd8.json
deleted file mode 100644
index 6dee7a3b42..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.80f46dd8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct GUARD_OFF 80f46dd8",
-  "killed_by": "tests/features.py",
-  "old": "    if baseline_sek <= 0.01:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.c0466cd3.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.c0466cd3.json
new file mode 100644
index 0000000000..ee37948982
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.c0466cd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct GUARD_OFF c0466cd3",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    if savings_sek is None or baseline_sek <= 0.01:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/notifier.py/_event_data.RETURN_DEL.966ecd08.json b/tests/mutation_ledger/killed_by/notifier.py/_event_data.RETURN_DEL.966ecd08.json
new file mode 100644
index 0000000000..c2c35257ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/notifier.py/_event_data.RETURN_DEL.966ecd08.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/notifier.py:_event_data RETURN_DEL 966ecd08",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return {k: fields.get(k) for k in EVENT_DATA[event] if k in fields or k not in OPTIONAL_EVENT_DATA}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_planned_fuel_sek.BOOLOP.1d000525.json b/tests/mutation_ledger/killed_by/optimizer.py/_planned_fuel_sek.BOOLOP.1d000525.json
new file mode 100644
index 0000000000..0b3824e93a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_planned_fuel_sek.BOOLOP.1d000525.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_planned_fuel_sek BOOLOP 1d000525",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        if cost is not None and source in heat_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if cost is not None or source in heat_kw`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.extra_state_attributes.GUARD_OFF.ab677ef7.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.extra_state_attributes.GUARD_OFF.ab677ef7.json
new file mode 100644
index 0000000000..c7d54f9745
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.extra_state_attributes.GUARD_OFF.ab677ef7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor.extra_state_attributes GUARD_OFF ab677ef7",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        if (wood_cost := saving_wood_cost(data)) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.08744b80.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.08744b80.json
new file mode 100644
index 0000000000..57d0aec623
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.08744b80.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.book_measured CMP_BOUND 08744b80",
+  "killed_by": "tests/features_model.py",
+  "old": "        if heat_kw is not None and start is not None and end is not None and end > start and self.samples and (",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if heat_kw is not None and start is not None and end is not None and end >= start and self.samples and (`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.2bf601e8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.2bf601e8.json
new file mode 100644
index 0000000000..0f15f30767
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.2bf601e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.book_measured CMP_BOUND 2bf601e8",
+  "killed_by": "tests/features_model.py",
+  "old": "                last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 <= end - start:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 < end - start:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.681c2d3e.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.681c2d3e.json
new file mode 100644
index 0000000000..bf3983296c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.681c2d3e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series RETURN_DEL 681c2d3e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return rooms, outdoors, powers, dts, measured",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.a6fd9186.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.a6fd9186.json
deleted file mode 100644
index 595196937b..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.a6fd9186.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series RETURN_DEL a6fd9186",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    return rooms, outdoors, powers, dts",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_step.GUARD_OFF.57f53db8.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_step.GUARD_OFF.57f53db8.json
new file mode 100644
index 0000000000..441c77b54f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_step.GUARD_OFF.57f53db8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_step GUARD_OFF 57f53db8",
+  "killed_by": "tests/features_model.py",
+  "old": "        if house_heat_kw is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=29."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.76e8647a.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.76e8647a.json
new file mode 100644
index 0000000000..f9804ff124
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.76e8647a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST 76e8647a",
+  "killed_by": "tests/features_model.py",
+  "old": "METERED_CORRECTIONS = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`METERED_CORRECTIONS = 6`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.c0bd9796.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.c0bd9796.json
new file mode 100644
index 0000000000..99641f7e89
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.c0bd9796.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST c0bd9796",
+  "killed_by": "tests/features_model.py",
+  "old": "METERED_TOLERANCE = 1e-4",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`METERED_TOLERANCE = 0.0002e-4`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.BOOLOP.52cfcdc5.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.BOOLOP.52cfcdc5.json
new file mode 100644
index 0000000000..2eac7afb5b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.BOOLOP.52cfcdc5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step BOOLOP 52cfcdc5",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled or p.slab_fed_direct):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.40f9efc0.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.40f9efc0.json
new file mode 100644
index 0000000000..176f950d7c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.40f9efc0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND 40f9efc0",
+  "killed_by": "tests/features_model.py",
+  "old": "        model._step_house = MeteredStep(house_kw, house_kw > 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`model._step_house = MeteredStep(house_kw, house_kw >= 0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.aac37f39.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.aac37f39.json
new file mode 100644
index 0000000000..60ad3b30ea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.aac37f39.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND aac37f39",
+  "killed_by": "tests/features_model.py",
+  "old": "    model._step_house = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`model._step_house = MeteredStep(shortfall, False, abs(shortfall) >= METERED_TOLERANCE * house_kw, passes)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.b7a6830c.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.b7a6830c.json
new file mode 100644
index 0000000000..a3442f079e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.b7a6830c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND b7a6830c",
+  "killed_by": "tests/features_model.py",
+  "old": "    if delivered_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if delivered_kw < 0.0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.52cfcdc5.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.52cfcdc5.json
new file mode 100644
index 0000000000..e28a5bb8a3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.52cfcdc5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step GUARD_OFF 52cfcdc5",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.67af1ccd.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.67af1ccd.json
new file mode 100644
index 0000000000..125359491c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.67af1ccd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step GUARD_OFF 67af1ccd",
+  "killed_by": "tests/features_model.py",
+  "old": "            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.b7a6830c.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.b7a6830c.json
new file mode 100644
index 0000000000..dddcd4f47a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.b7a6830c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step GUARD_OFF b7a6830c",
+  "killed_by": "tests/features_model.py",
+  "old": "    if delivered_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.48ca4fb4.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.48ca4fb4.json
new file mode 100644
index 0000000000..5ddb9feed9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.48ca4fb4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step RETURN_DEL 48ca4fb4",
+  "killed_by": "tests/features_model.py",
+  "old": "    return result",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.c701ef27.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.c701ef27.json
new file mode 100644
index 0000000000..32bf4a1250
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.c701ef27.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step RETURN_DEL c701ef27",
+  "killed_by": "tests/features_model.py",
+  "old": "        return result",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
deleted file mode 100644
index f065606ce2..0000000000
--- a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 4cd94517",
-  "killed_by": "tests/features.py",
-  "old": "        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`drawn = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Each of the 2 sites under this anchor was killed."
-}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.805d6f10.json
similarity index 51%
rename from tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.805d6f10.json
index 4aad033554..78025ea6f2 100644
--- a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.805d6f10.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 67408c0f",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 805d6f10",
   "killed_by": "tests/features_model.py",
-  "old": "            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_slab)], flow_set, T_buf,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "            [(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)], flow_set, T_buf,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0) * emitter_factor, T_slab)], flow_set, T_buf,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.83e4daf1.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.83e4daf1.json
new file mode 100644
index 0000000000..6955e7d506
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.83e4daf1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 83e4daf1",
+  "killed_by": "tests/features_model.py",
+  "old": "        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab)) * emitter_factor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`drawn = (0.0) * emitter_factor`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_flow_set.RETURN_DEL.6d283db9.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_flow_set.RETURN_DEL.6d283db9.json
new file mode 100644
index 0000000000..37ae648950
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_flow_set.RETURN_DEL.6d283db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_flow_set RETURN_DEL 6d283db9",
+  "killed_by": "tests/features_model.py",
+  "old": "    return valve_flow_set(p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.225a550f.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
rename to tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.225a550f.json
index 3904ae430c..e739a15de3 100644
--- a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.225a550f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a7e43078",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP 225a550f",
   "killed_by": "tests/features_model.py",
-  "old": "        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_upper),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)) * emitter_factor, T_upper),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0) * emitter_factor, T_upper),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.37234d30.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
rename to tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.37234d30.json
index 23d9c9a5c6..cb2134ce68 100644
--- a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.37234d30.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a1b52744",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP 37234d30",
   "killed_by": "tests/features_model.py",
-  "old": "         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((0.0), T_slab)],`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "         (np.maximum(0.0, ua_floor * (flow_set - T_slab)) * emitter_factor, T_slab)],",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((0.0) * emitter_factor, T_slab)],`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/_detecting.RETURN_DEL.ca8d90d1.json b/tests/mutation_ledger/killed_by/wood_fuel.py/_detecting.RETURN_DEL.ca8d90d1.json
new file mode 100644
index 0000000000..6a25cf0d79
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/_detecting.RETURN_DEL.ca8d90d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:_detecting RETURN_DEL ca8d90d1",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return EntryConfig.from_mapping(config).external_heat_detection_enabled",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.GUARD_OFF.95145a79.json b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.GUARD_OFF.95145a79.json
new file mode 100644
index 0000000000..0ba93c3e2a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.GUARD_OFF.95145a79.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:saving_wood_cost GUARD_OFF 95145a79",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not saving_includes_wood(data):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.RETURN_DEL.20740565.json b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.RETURN_DEL.20740565.json
new file mode 100644
index 0000000000..cf0e94e2ac
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.RETURN_DEL.20740565.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:saving_wood_cost RETURN_DEL 20740565",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return \"estimated\" if data.get(WOOD_FUEL_PRICE_KEY) is not None else \"not_counted\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.9ec55059.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.9ec55059.json
rename to tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
index ac73f3be6d..b0b4af292a 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.9ec55059.json
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF 9ec55059",
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_price GUARD_OFF 6f9b02c9",
   "killed_by": "tests/features_surface.py",
-  "old": "    if not sweep and is_idle_reading(dhw, command, blocked=blocked):",
+  "old": "    if wood_furnace_on(config):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..4ce4722321
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_price RETURN_DEL a8227ccf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.BOOLOP.6858f3af.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.BOOLOP.6858f3af.json
new file mode 100644
index 0000000000..8568774363
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.BOOLOP.6858f3af.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_settlement BOOLOP 6858f3af",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not heating and _detecting(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not heating or _detecting(config):`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.6858f3af.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.6858f3af.json
new file mode 100644
index 0000000000..2513df1dec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.6858f3af.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_settlement GUARD_OFF 6858f3af",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not heating and _detecting(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.897815c3.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.897815c3.json
new file mode 100644
index 0000000000..ccce8a2577
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.897815c3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_settlement GUARD_OFF 897815c3",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not wood_furnace_on(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json b/tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json
new file mode 100644
index 0000000000..e4f413f550
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND 67af1ccd",
+  "old": "            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:",
+  "reason": "Equivalent, measured SURVIVED by `tools/audit/seat/mutant_run.py --probe --diff 11409a606b...HEAD --mutant 'custom_components/heatpump_optimizer/valve_store.py:543 CMP_BOUND'` against the R11-OWNER-FLOW-METER-HEAT-P2 block of tests/features.py. The tolerance test `abs(delivered - metered) <= METERED_TOLERANCE x metered` differs from `<` only at exact equality. For a nonzero metered kW that equality does not arise on float sums. For a zero metered kW, the zero factor delivers zero, and the `delivered_kw <= 0.0` arm stops the same pass. The second comparison (`<= 0.0` to `< 0.0`) differs only at a delivered mean of exactly 0 under a positive factor. That is unreachable: every forced pass starts from the opening state pass 0 delivered positive heat from, and its first sub-step draws k times that draw under the same positive tank bound. Every published state and MeteredStep is the same.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_table.py b/tests/mutation_table.py
index b8056e3a46..5223dfc716 100644
--- a/tests/mutation_table.py
+++ b/tests/mutation_table.py
@@ -835,6 +835,31 @@ def ratchet_refusal(base_count: int | None, unpinned: list[dict]) -> int | None:
     return 1 if len(unpinned) > base_count else None
 
 
+# The one-way total (carry of 2026-12-05): the stock's unpinned total is also
+# a committed cap in tests/mutation_budgets.json that may only fall. The
+# base-relative ratchet above refuses growth against the merge base; this cap
+# keeps what the pin-down batches and the drain pushes drained from coming
+# back across merges, and `--record-total` writes it down, never up.
+TOTAL_CAP = "max_unpinned_sites"
+
+
+def total_cap_refusal(budgets: dict, unpinned: list[dict],
+                      base_cap: int | None = None) -> str | None:
+    """Why this head breaks the total cap, or None.
+
+    Refused: a missing or non-integer cap (a removed cap is no cap), more
+    unpinned sites than it allows, or a cap above the base's."""
+    cap = budgets.get(TOTAL_CAP)
+    if isinstance(cap, bool) or not isinstance(cap, int) or cap < 0:
+        return f"{TOTAL_CAP}={cap!r} is not a count of sites"
+    if base_cap is not None and cap > base_cap:
+        return f"{TOTAL_CAP} rose from {base_cap} at the base to {cap}: it may only fall"
+    if len(unpinned) > cap:
+        return (f"{len(unpinned)} unpinned site(s) against {TOTAL_CAP}={cap}: "
+                f"pin or triage the excess")
+    return None
+
+
 def ratchet_base(scope: str, base: str) -> str | None:
     """The ref the ratchet compares against: the gate's, or HEAD^1 at HEAD.
 
@@ -1555,6 +1580,20 @@ def drain_pool(unpinned: list[dict], closures: dict, allow: list[str],
     anchors round-robin, so the n shards are disjoint and their union is the
     unsharded slice at that cap -- one seed's walk of the stock, in n runners.
     """
+    if shard is not None:
+        cap *= shard[1]
+    pool: list[dict] = []
+    for group in drain_order(unpinned, closures, allow, seed, survived):
+        if len(pool) + len(group) <= cap:
+            pool.extend(group)
+    return pool if shard is None else pin_shard(pool, *shard)
+
+
+def drain_order(unpinned: list[dict], closures: dict, allow: list[str],
+                seed: int, survived: dict | None = None) -> list[list[dict]]:
+    """The stock's drivable anchors in the order a drain walks them: each
+    whole anchor's sites carrying its `drivers`, ordered by a hash of (seed,
+    anchor), an anchor the survivor record holds on its `old` text last."""
     by_anchor: dict[str, list[dict]] = {}
     for s in unpinned:
         by_anchor.setdefault(s["anchor"], []).append(s)
@@ -1567,16 +1606,94 @@ def drain_pool(unpinned: list[dict], closures: dict, allow: list[str],
 
     order = sorted(by_anchor, key=lambda a: (measured(a), hashlib.sha1(
         f"{seed}:{a}".encode()).hexdigest()))
-    if shard is not None:
-        cap *= shard[1]
-    pool: list[dict] = []
+    out = []
     for anchor in order:
         group = by_anchor[anchor]
         drivers = drivers_for(group[0]["file"], closures, allow)
-        if not drivers or len(pool) + len(group) > cap:
+        if drivers:
+            out.append([dict(s, drivers=drivers) for s in group])
+    return out
+
+
+# The night's drain plan (owner order, 2026-12-02). Each shard used to run
+# every driver's baseline and null control before its first mutant -- about
+# 69 of its 270 minutes on run 47457229117 -- and drew --max sites a shard, of
+# which about one in six was evaluated. One `--make-plan` runner now pays the
+# baselines once and deals the night's anchors by their measured cost; a shard
+# given `--plan` drives its slice against those baselines. No plan, or one for
+# another head, and a shard draws and baselines exactly as before.
+PLAN_NAME = "plan.json"
+
+
+def anchor_cost(group: list[dict], seconds: dict[str, float],
+                reaches: dict[str, dict | None]) -> float:
+    """What `drive_pool` charges an anchor at admission: every site's sweep
+    over its shared drivers at `seconds`, less each pair its traced baseline
+    shows cannot kill (`reach_skip`, drive_pool's `free`)."""
+    return sum(seconds.get(s, 0.0) for m in group for s in m["drivers"]
+               if s not in EXCLUSIVE
+               and not (reaches.get(s) and reach_skip(reaches[s], m)))
+
+
+def plan_slices(groups: list[list[dict]], shards: int, capacity_s: float,
+                longest_s: float, seconds: dict[str, float],
+                reaches: dict[str, dict | None]
+                ) -> tuple[list[list[str]], list[float]]:
+    """Deal whole anchors, in drain order, to the least-loaded of `shards`
+    while its load stays within `capacity_s` (one shard's budget times its
+    workers, drive_pool's `overruns` spread). An anchor that fits no shard, or
+    holds a run longer than `longest_s` (the budget, which no worker splits),
+    is left for a later night. Returns each shard's anchors and charged
+    seconds."""
+    slices: list[list[str]] = [[] for _ in range(shards)]
+    loads = [0.0] * shards
+    for group in groups:
+        cost = anchor_cost(group, seconds, reaches)
+        runs = [seconds.get(s, 0.0) for s in group[0]["drivers"]]
+        k = min(range(shards), key=loads.__getitem__)
+        if loads[k] + cost > capacity_s or max(runs, default=0.0) > longest_s:
             continue
-        pool.extend(dict(s, drivers=drivers) for s in group)
-    return pool if shard is None else pin_shard(pool, *shard)
+        slices[k].append(group[0]["anchor"])
+        loads[k] += cost
+    return slices, loads
+
+
+def write_plan(out: Path, head: str, slices: list[list[str]],
+               loads: list[float], baseline: dict[str, "ScriptRun"],
+               reaches: dict[str, dict | None]) -> None:
+    out.mkdir(parents=True, exist_ok=True)
+    (out / PLAN_NAME).write_text(json.dumps({
+        "head": head, "slices": slices, "cost_s": [round(c) for c in loads],
+        "baselines": {s: [r.rc, r.failed, round(r.seconds, 1)]
+                      for s, r in sorted(baseline.items())},
+        "reaches": reaches}, sort_keys=True) + "\n")
+
+
+def load_plan(path: str | None, head: str,
+              shard: tuple[int, int] | None) -> tuple[dict | None, str]:
+    """(plan, "") for a plan of this head cut into this shard count, else
+    (None, why): the shard then draws and baselines as with no plan."""
+    if not path or shard is None:
+        return None, "no --plan"
+    try:
+        plan = json.loads(Path(path).read_text())
+        ok = (plan["head"] == head and len(plan["slices"]) == shard[1]
+              and isinstance(plan["baselines"], dict)
+              and isinstance(plan["reaches"], dict))
+    except (OSError, ValueError, KeyError, TypeError):
+        return None, f"{path} is absent or unreadable"
+    if not ok:
+        return None, (f"{path} is for head {str(plan.get('head'))[:10]} in "
+                      f"{len(plan.get('slices') or [])} shard(s), not this "
+                      f"head in {shard[1]}")
+    return plan, ""
+
+
+def plan_pool(plan: dict, k: int, groups: list[list[dict]]) -> list[dict]:
+    """Shard `k`'s sites, in the plan's order; an anchor the stock no longer
+    holds unpinned on this tree is simply absent."""
+    by_anchor = {g[0]["anchor"]: g for g in groups}
+    return [m for a in plan["slices"][k - 1] for m in by_anchor.get(a, [])]
 
 
 def write_drain(out: Path, entries: dict, head: str,
@@ -2392,14 +2509,37 @@ def null_edit(tree: Path, null: dict):
     measuring nothing.
     """
     path = tree / null["file"]
-    original = path.read_text()
-    lines = original.splitlines(True)
+    lines = path.read_text().splitlines(True)
     lines[null["line"] - 1] = null["new"] + "\n"
-    path.write_text("".join(lines))
+    with source_swapped(path, "".join(lines)):
+        yield path
+
+
+@contextlib.contextmanager
+def source_swapped(path: Path, text: str):
+    """`path` holding `text`, its original restored on exit, and its cached
+    bytecode dropped at both writes.
+
+    A `.pyc` is validated on its source's size and whole-second mtime. So a
+    same-width mutant written in the second its tree last ran executes the
+    cached original, and the restored original, run by a lazy baseline right
+    after, executes the mutant. CI's shard 1 read `features_inputs.py`'s
+    baseline red that way (R11-MUTATION-TABLE-BASELINE). Dropping the file's
+    own `.pyc` also covers a driver's `python3 -I` child, which ignores
+    PYTHONDONTWRITEBYTECODE, and keeps every other module's cache warm.
+    """
+    original = path.read_text()
+    _write_dropping_bytecode(path, text)
     try:
         yield path
     finally:
-        path.write_text(original)
+        _write_dropping_bytecode(path, original)
+
+
+def _write_dropping_bytecode(path: Path, text: str) -> None:
+    path.write_text(text)
+    for pyc in (path.parent / "__pycache__").glob(path.stem + ".*.pyc"):
+        pyc.unlink(missing_ok=True)
 
 
 def clone_tree(dest: Path) -> Path:
@@ -3889,6 +4029,19 @@ def main(argv: list[str] | None = None) -> int:
                          "write what it killed to OUT_DIR for "
                          "mutation-ledger-push; the ledger here is untouched "
                          "and survivors are listed in OUT_DIR/survivors.txt")
+    ap.add_argument("--make-plan", metavar="OUT_DIR",
+                    help="with --scope full, --shards and --budget-minutes: "
+                         "run every drain driver's traced baseline and the "
+                         "null control once, then deal the night's anchors "
+                         "to the shards by measured cost (plan_slices) and "
+                         "write OUT_DIR/plan.json for each shard's --plan")
+    ap.add_argument("--shards", type=int, metavar="N",
+                    help="with --make-plan: how many shards the plan deals")
+    ap.add_argument("--plan", metavar="PATH",
+                    help="with --drain and --shard: drive the slice a "
+                         "--make-plan of this head dealt this shard, against "
+                         "its baselines; absent or for another head, the "
+                         "shard draws and baselines as without it")
     ap.add_argument("--pool-seconds", metavar="PATH",
                     help="a prior nightly's persisted pool measurement "
                          "(pool_seconds), read to seed each driver's bound from "
@@ -3911,6 +4064,10 @@ def main(argv: list[str] | None = None) -> int:
                          "nothing, and drives a triaged or pinned site too -- "
                          "the step a human takes on that report, which "
                          "--pin-killed (diff-added sites only) cannot")
+    ap.add_argument("--record-total", action="store_true",
+                    help=f"write the unpinned total as {TOTAL_CAP} in "
+                         "tests/mutation_budgets.json and exit; refuses a "
+                         "raise (total_cap_refusal)")
     ap.add_argument("--normalize", action="store_true",
                     help="rewrite the ledger into its canonical form -- "
                          "content-anchored keys, sorted maps, no committed "
@@ -3951,10 +4108,20 @@ def main(argv: list[str] | None = None) -> int:
     except ValueError as exc:
         print(f"--shard {args.shard}: {exc}")
         return 2
+    if args.make_plan and (args.scope != "full" or not args.shards
+                           or args.budget_minutes is None or args.drain
+                           or args.pin_killed):
+        print("--make-plan plans the --drain shards: use it with --scope "
+              "full, --shards and --budget-minutes, without --drain")
+        return 2
+    if args.plan and not (args.drain and args.shard):
+        print("--plan is one shard's slice: use it with --drain and --shard")
+        return 2
     if args.record and args.budget_minutes is not None:
         print("--record sets a cap from a whole pool: not with --budget-minutes")
         return 2
-    deadline = (None if args.budget_minutes is None
+    # --make-plan's budget is the shards' it plans for, not its own clock.
+    deadline = (None if args.budget_minutes is None or args.make_plan
                 else time.monotonic() + 60 * args.budget_minutes)
     if args.carry_rows:
         carried, clash = carry_rows(*args.carry_rows)
@@ -4042,7 +4209,8 @@ def main(argv: list[str] | None = None) -> int:
         return 1
     added = added_unpinned(unpinned, base_sites or [], diff_sides(rbase))
     if ((ratchet_refusal(base_count, unpinned) == 1 or added)
-            and not (args.pin_killed or args.drain or args.anchor)):
+            and not (args.pin_killed or args.drain or args.anchor
+                     or args.make_plan)):
         for k, s in added_keys(added):
             print(f"    ADDED UNPINNED {k}: {s['old'].strip()[:72]}")
         print(f"MUTATION TABLE REFUSED -- {len(unpinned)} unpinned site(s) "
@@ -4057,6 +4225,28 @@ def main(argv: list[str] | None = None) -> int:
         for s in sorted(unpinned, key=lambda m: (m["file"], m["line"]))[:20]:
             print(f"    {triage_key(s)}: {s['old'].strip()[:72]}")
         return 1
+    base_caps = load_budgets_at(rbase) if rbase else None
+    over = total_cap_refusal(budgets, unpinned,
+                             base_caps.get(TOTAL_CAP) if base_caps else None)
+    if args.record_total:
+        # A first record (no cap yet) or a fall is written; anything else
+        # the cap refuses is refused here too.
+        if (over and TOTAL_CAP in budgets
+                and not over.startswith(f"{len(unpinned)} unpinned")):
+            print(f"RECORD TOTAL REFUSED -- {over}")
+            return 1
+        if isinstance(budgets.get(TOTAL_CAP), int) and len(unpinned) > budgets[TOTAL_CAP]:
+            print(f"RECORD TOTAL REFUSED -- {len(unpinned)} would raise "
+                  f"{TOTAL_CAP}={budgets[TOTAL_CAP]}; it may only fall")
+            return 1
+        budgets[TOTAL_CAP] = len(unpinned)
+        write_budgets(budgets)
+        print(f"RECORDED {TOTAL_CAP}={len(unpinned)}")
+        return 0
+    if over and not (args.pin_killed or args.drain or args.anchor
+                     or args.make_plan):
+        print(f"MUTATION TABLE REFUSED -- {over}")
+        return 1
     print(f"  {len(unpinned)} unpinned site(s) of {len(sites)} candidate "
           f"sites, {base_count} at the ratchet base {rbase}; the ledger agrees "
           f"with the deterministic inventory"
@@ -4088,6 +4278,7 @@ def main(argv: list[str] | None = None) -> int:
             if why_skip:
                 allow.remove(s)
                 print(f"  SKIP {s} ({why_skip})")
+    plan = None
     if args.pin_killed:
         pin_head = _rev(ROOT, "HEAD") or ""
         if args.scope == "changed":
@@ -4135,16 +4326,37 @@ def main(argv: list[str] | None = None) -> int:
             return 2
         files = [ROOT / pool[0]["file"]]
         print(f"ANCHOR -- {len(pool)} site(s) of {args.anchor}")
+    elif args.make_plan:
+        pool = [m for g in drain_order(unpinned, closures, allow, args.seed,
+                                       load_survivors()) for m in g]
+        whole = pool
+        print(f"DRAIN PLAN -- {len(pool)} drivable of {len(unpinned)} "
+              f"unpinned site(s) under --seed {args.seed}, for {args.shards} "
+              f"shard(s) of {args.budget_minutes:g} minutes")
+        if not pool:
+            print("\nDRAIN PLAN: nothing drivable; no plan written")
+            return 0
     elif args.drain:
         shard = parse_shard(args.shard)
         # The null control is the night's, drawn from the whole slice as in
         # --pin-killed: a shard whose files hold no whole-line comment is not
         # refused for a run-level artifact.
         survived = load_survivors()
-        whole = drain_pool(unpinned, closures, allow, args.seed,
-                           args.max * (shard[1] if shard else 1), survived=survived)
-        pool = drain_pool(unpinned, closures, allow, args.seed, args.max, shard,
-                          survived=survived)
+        plan, why = load_plan(args.plan, _rev(ROOT, "HEAD") or "", shard)
+        if plan is not None:
+            pool = whole = plan_pool(plan, shard[0], drain_order(
+                unpinned, closures, allow, args.seed, survived))
+            print(f"  plan: {len(pool)} site(s) dealt this shard, at "
+                  f"{plan['cost_s'][shard[0] - 1]} s of charged sweep; "
+                  f"baselines and null control from the plan")
+        else:
+            if args.plan:
+                print(f"  plan: not used ({why}); drawing as without one")
+            whole = drain_pool(unpinned, closures, allow, args.seed,
+                               args.max * (shard[1] if shard else 1),
+                               survived=survived)
+            pool = drain_pool(unpinned, closures, allow, args.seed, args.max,
+                              shard, survived=survived)
         print(f"DRAIN{f' SHARD {args.shard}' if shard else ''} -- {len(pool)} "
               f"of {len(unpinned)} unpinned site(s), whole anchors under "
               f"--seed {args.seed}, to drive; {len(survived)} recorded "
@@ -4160,7 +4372,7 @@ def main(argv: list[str] | None = None) -> int:
         return 0
 
     rng = random.Random(args.seed)
-    if not (args.pin_killed or args.drain or args.anchor):
+    if not (args.pin_killed or args.drain or args.anchor or args.make_plan):
         # A pull request draws only from the lines it wrote (`changed_lines`).
         touched = changed_lines(args.base) if args.scope == "changed" else None
         # The costly-pin cap binds the PR lane, whose lazy settles it bounds;
@@ -4200,13 +4412,16 @@ def main(argv: list[str] | None = None) -> int:
     # trees (`drive_baselines`), so it is never a process beside them, and its
     # stress.py run is EXCLUSIVE like any other (#1565).
     null = null_for(whole)
-    if null is None:
+    if plan is not None:
+        print("  null control: run by the plan's runner over every driver")
+    elif null is None:
         print("\nMUTATION TABLE REFUSED -- no full-line comment in any file "
               "in the pool, so the run has no null control and no verdict "
               "can be told apart from a driver reacting to the diff itself")
         return 1
-    print(f"  null control: {triage_key(null)}, a comment-only edit every "
-          f"driver in play must let survive")
+    else:
+        print(f"  null control: {triage_key(null)}, a comment-only edit every "
+              f"driver in play must let survive")
 
     work = Path(tempfile.mkdtemp(prefix="mutation-table-"))
     made: list[Path] = []
@@ -4271,19 +4486,39 @@ def main(argv: list[str] | None = None) -> int:
             print(f"  {s}: baseline and null control deferred until a mutant "
                   f"run of it is red")
         null_runs: dict[str, ScriptRun] = {}
-        baseline = drive_baselines([s for s in needed
-                                    if s not in deferred and s not in lazy],
-                                   jobs, run_baseline,
-                                   null_run=run_null, null_out=null_runs)
-        verdict = baseline_refusal(baseline, args.scope)
-        if verdict is not None:
-            return verdict
-        refusal = null_control_refusal(
-            triage_key(null), null_control_verdict(null_runs, baseline))
-        if refusal:
-            print(refusal)
-            return 1
-        print(f"  null control {triage_key(null)} survived every driver")
+        if plan is not None:
+            # The plan's runner refused or wrote these on this very head.
+            baseline = {s: ScriptRun(*plan["baselines"][s]) for s in needed}
+            reaches.update((s, plan["reaches"].get(s)) for s in needed)
+            own_s.update((s, r.seconds) for s, r in baseline.items())
+        else:
+            baseline = drive_baselines([s for s in needed
+                                        if s not in deferred and s not in lazy],
+                                       jobs, run_baseline,
+                                       null_run=run_null, null_out=null_runs)
+            verdict = baseline_refusal(baseline, args.scope)
+            if verdict is not None:
+                return verdict
+            refusal = null_control_refusal(
+                triage_key(null), null_control_verdict(null_runs, baseline))
+            if refusal:
+                print(refusal)
+                return 1
+            print(f"  null control {triage_key(null)} survived every driver")
+        if args.make_plan:
+            groups = drain_order(unpinned, closures, allow, args.seed,
+                                 load_survivors())
+            slices, loads = plan_slices(
+                groups, args.shards, 60 * args.budget_minutes * jobs,
+                60 * args.budget_minutes, own_s, reaches)
+            write_plan(Path(args.make_plan), _rev(ROOT, "HEAD") or "",
+                       slices, loads, baseline, reaches)
+            for k, (sl, c) in enumerate(zip(slices, loads), 1):
+                print(f"DRAIN PLAN SHARD {k}/{args.shards} -- "
+                      f"{sum(len(g) for g in groups if g[0]['anchor'] in sl)}"
+                      f" site(s) in {len(sl)} anchor(s), {c:.0f} s of "
+                      f"charged sweep of {60 * args.budget_minutes * jobs:.0f}")
+            return 0
 
         def settle_on(w: int, s: str) -> int | None:
             """A deferred or lazy driver's baseline and null run on tree `w`."""
@@ -4361,22 +4596,19 @@ def main(argv: list[str] | None = None) -> int:
                 reach_skipped.append((triage_key(mut), s))
                 outcomes[(id(mut), s)] = False
                 return False
-            path = trees[w] / mut["file"]
-            original = path.read_text()
             rows = {p: p.read_text() for p in
                     (trees[w] / rows_at / r for r in hidden[id(mut)])
                     if p.is_file()}
-            path.write_text(mutated[id(mut)])
-            for p in rows:
-                p.unlink()
-            try:
-                extra_args, extra_env = drive_spec(s, ref)
-                limit = driver_timeout(args.timeout, own_s.get(s, 0.0))
-                run = run_script(s, trees[w], limit, extra_args, extra_env)
-            finally:
-                path.write_text(original)
-                for p, text in rows.items():
-                    p.write_text(text)
+            with source_swapped(trees[w] / mut["file"], mutated[id(mut)]):
+                for p in rows:
+                    p.unlink()
+                try:
+                    extra_args, extra_env = drive_spec(s, ref)
+                    limit = driver_timeout(args.timeout, own_s.get(s, 0.0))
+                    run = run_script(s, trees[w], limit, extra_args, extra_env)
+                finally:
+                    for p, text in rows.items():
+                        p.write_text(text)
             if not run.timed_out:
                 # The budget's cost estimate: the dearest run seen.
                 seconds[s] = max(seconds.get(s, 0.0), run.seconds)
@@ -4421,10 +4653,11 @@ def main(argv: list[str] | None = None) -> int:
         # nightly restores (the `mutation-ledger` artifact carries a copy too).
         # A write that fails must not mask the run's own verdict, so it is
         # warned, not raised.
-        if args.drain:
+        if args.drain or args.make_plan:
             try:
                 write_pool_seconds({**prior_pool, **measured_pool},
-                                   Path(args.drain) / POOL_SECONDS_NAME,
+                                   Path(args.drain or args.make_plan)
+                                   / POOL_SECONDS_NAME,
                                    _rev(ROOT, "HEAD") or "")
             except OSError as exc:
                 print(f"  pool_seconds: not persisted ({exc})", file=sys.stderr)
diff --git a/tests/nightly_status.py b/tests/nightly_status.py
index 6a83fbeabe..ffbe910601 100644
--- a/tests/nightly_status.py
+++ b/tests/nightly_status.py
@@ -182,8 +182,9 @@ OK_CONCLUSIONS = frozenset({"success", "skipped", "neutral"})
 # `tests/entities.py` derives the same set from the workflow's own `if:`
 # conditions, so a lane added to the nightly and not added here is refused
 # there rather than watched by nobody.
-REQUIRED_LANES = ("mutation-ledger", "mutation-ledger-push", "mutation-nightly",
-                  "nightly-ha", "slow")
+REQUIRED_LANES = ("mutation-ledger", "mutation-ledger-plan",
+                  "mutation-ledger-push", "mutation-nightly", "nightly-gate",
+                  "nightly-gate-record", "nightly-ha", "slow")
 
 # The events a run may carry and still be read as a nightly, and the branch it
 # must be on. `schedule` is the nightly proper. `workflow_dispatch` is the
@@ -344,19 +345,64 @@ def failing_jobs(jobs: list[dict]) -> list[dict]:
     return [j for j in jobs if (j.get("conclusion") or "unknown") not in OK_CONCLUSIONS]
 
 
-def missing_lanes(jobs: list[dict]) -> list[str]:
+def missing_lanes(jobs: list[dict],
+                  satisfied: dict[str, str] | None = None) -> list[str]:
     """`REQUIRED_LANES` that did not actually run in this run.
 
     A matrix arm is `nightly-ha (stable)`, so the lane is the name up to the
     first ` (`. A job that FAILED has run; only a skip, or an absence, counts
-    as missing.
+    as missing -- unless `satisfied` names the lane: the nightly gate skipped
+    it and the green run it rests on was read (`gate_satisfied`).
     """
     ran = {
         j.get("name", "").split(" (")[0]
         for j in jobs
         if (j.get("conclusion") or "") not in ("skipped", "")
     }
-    return [lane for lane in REQUIRED_LANES if lane not in ran]
+    return [lane for lane in REQUIRED_LANES
+            if lane not in ran and lane not in (satisfied or {})]
+
+
+# The nightly change gate (tools/ci/nightly_gate.py) skips a lane whose inputs
+# have not moved since its last green run, and names that run in one notice
+# on its own job. A skipped lane is satisfied only by that recorded run, read
+# back: the job of the same name concluded `success` there, at the sha the
+# record names. A skip with no notice, an unreadable one, or a recorded run
+# that does not show the lane green stays MISSING, which is red.
+GATE_JOB = "nightly-gate"
+GATE_TITLE = "NIGHTLY GATE"
+
+
+def gate_notice(annotations: list[dict]) -> dict[str, dict]:
+    """The gate's {job: {"run", "sha"}} from its job's annotations, or {}."""
+    for a in annotations:
+        if a.get("title") == GATE_TITLE:
+            try:
+                got = json.loads(a.get("message", ""))
+            except ValueError:
+                return {}
+            return got if isinstance(got, dict) else {}
+    return {}
+
+
+def gate_satisfied(notice: dict[str, dict], recorded: dict[str, tuple[dict, list[dict]]]
+                   ) -> dict[str, str]:
+    """{lane: "run <id> at <sha>"} for each required lane every one of whose
+    gate entries is proven by its recorded run: `recorded[run id]` is that
+    run and its jobs, and the entry's job concluded `success` there at the
+    entry's sha."""
+    proven: dict[str, list[bool]] = {}
+    why: dict[str, str] = {}
+    for job, entry in notice.items():
+        lane = job.split(" (")[0]
+        run, jobs = recorded.get(str(entry.get("run")), ({}, []))
+        ok = (bool(run) and run.get("head_sha") == entry.get("sha")
+              and any(j.get("name") == job and j.get("conclusion") == "success"
+                      for j in jobs))
+        proven.setdefault(lane, []).append(ok)
+        why[lane] = f"run {entry.get('run')} at {str(entry.get('sha'))[:7]}"
+    return {lane: why[lane] for lane, oks in proven.items()
+            if lane in REQUIRED_LANES and all(oks)}
 
 
 def never_ran(workflow: dict | None, now: dt.datetime) -> tuple[str, int, list[str]]:
@@ -422,6 +468,7 @@ def verdict(
     max_age_nights: int = MAX_AGE_NIGHTS,
     workflow: dict | None = None,
     in_flight_jobs: list[dict] | None = None,
+    satisfied: dict[str, str] | None = None,
 ) -> tuple[str, int, list[str]]:
     """Classify. Returns (state, exit code, report lines).
 
@@ -538,7 +585,11 @@ def verdict(
         ]
         return FAILED, EXIT_RED, [headline, *where, *detail]
 
-    gone = missing_lanes(jobs)
+    gone = missing_lanes(jobs, satisfied)
+    where += [f"  {lane}: skipped by the nightly gate, its inputs unchanged "
+              f"since {how}, which ran it green"
+              for lane, how in sorted((satisfied or {}).items())
+              if lane in missing_lanes(jobs)]
     if gone:
         return ABSENT, EXIT_RED, [
             f"NIGHTLY {ABSENT}: nothing failed, but {', '.join(gone)} did not "
@@ -712,6 +763,32 @@ def collect(repo: str, workflow: str, token: str | None,
     return concluded, in_flight, jobs, record
 
 
+def read_gate(repo: str, jobs: list[dict], token: str | None) -> dict[str, str]:
+    """`gate_satisfied` for a run whose required lanes the gate skipped: its
+    notice, then each recorded run and its jobs. Any read that fails proves
+    nothing, so the lane stays MISSING."""
+    gate = next((j for j in jobs if j.get("name") == GATE_JOB
+                 and j.get("conclusion") == "success"), None)
+    if gate is None or not missing_lanes(jobs):
+        return {}
+    try:
+        payload = _get(f"{gate.get('check_run_url', '')}/annotations?per_page=50",
+                       token)
+    except Unreadable:
+        return {}
+    notice = gate_notice(payload if isinstance(payload, list) else [])
+    recorded: dict[str, tuple[dict, list[dict]]] = {}
+    for rid in {str(e.get("run")) for e in notice.values()
+                if isinstance(e, dict)}:
+        try:
+            recorded[rid] = (_get(f"{API}/repos/{repo}/actions/runs/{rid}", token),
+                             _jobs(repo, int(rid), token))
+        except (Unreadable, ValueError):
+            continue
+    return gate_satisfied({k: v for k, v in notice.items()
+                           if isinstance(v, dict)}, recorded)
+
+
 def main(argv: list[str] | None = None) -> int:
     ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
     ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY")
@@ -742,7 +819,7 @@ def main(argv: list[str] | None = None) -> int:
                 fly_jobs = None  # no jobs yet: supersedes nothing
         state, code, lines = verdict(
             concluded, in_flight, jobs, now, args.max_age_nights, record,
-            fly_jobs)
+            fly_jobs, read_gate(args.repo, jobs, os.environ.get("GITHUB_TOKEN")))
     except Unreadable as exc:
         state, code = UNREADABLE, EXIT_UNREADABLE
         lines = [
diff --git a/tests/replay.py b/tests/replay.py
index 9d6e773384..fa2ad64b04 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -2973,12 +2973,20 @@ SYSID_KERNELS = ("identify", "identify_slab", "_size_step_power", "_unadoptable"
 #: ``away`` holds the set_away override with a return ahead and the house
 #: below its recovery target (D14-s1-01: the recovery estimate); ``learner``
 #: opens the space-heating learners' gates, which the DHW-only fixture keeps
-#: shut, so the interval replay runs.
-KERNEL_ARMS = {"base": 3.0, "fallback": 3.0, "sysid": 6.0, "away": 3.0, "learner": 3.0}
-
-
-def kernel_routes(arm: str, hours: float) -> dict:
-    """Kernel calls per route over ``hours`` of the synthetic day, in this process."""
+#: shut, so the interval replay runs; ``whatif`` replays the owner's day,
+#: whose steady plan prices the fuse advisor's what-if reference days
+#: (``whatif.reference_days``), a seam the DHW-only day never reaches
+#: (D14-s3-03); its first cycle prices them, so half an hour (one cycle at the
+#: 30-minute step) reaches the seam. Each arm: (fixture, hours replayed).
+_SYNTHETIC = "synthetic-dhw-only.json"
+KERNEL_ARMS = {"base": (_SYNTHETIC, 3.0), "fallback": (_SYNTHETIC, 3.0),
+               "sysid": (_SYNTHETIC, 6.0), "away": (_SYNTHETIC, 3.0),
+               "learner": (_SYNTHETIC, 3.0),
+               "whatif": ("owner-2026-10-30-away.json", 0.5)}
+
+
+def kernel_routes(arm: str, fixture: str, hours: float) -> dict:
+    """Kernel calls per route over ``hours`` of ``fixture``'s day, in this process."""
     import threading
     from collections import Counter
 
@@ -3126,7 +3134,7 @@ def kernel_routes(arm: str, hours: float) -> dict:
         # power on a DHW-only day) are their business, not this arm's.
         cm.HeatPumpOptimizerCoordinator._learning_frozen = lambda self, *a, **k: None
         cm.HeatPumpOptimizerCoordinator._interval_space_power = lambda self: 3.0
-    src = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text())
+    src = json.loads((FIXTURES / fixture).read_text())
     start = datetime.fromisoformat(src["window"]["start"])
     src["window"]["end"] = (start + timedelta(hours=hours)).isoformat()
     with tempfile.TemporaryDirectory() as tmp:
@@ -3138,13 +3146,16 @@ def kernel_routes(arm: str, hours: float) -> dict:
             "sites": dict(sites.most_common(8)), "worker_sites": dict(worker_sites)}
 
 
-def kernel_checks() -> list[tuple[str, bool, str]]:
-    """Each arm in its own interpreter (patches never leak), run side by side."""
-    tz = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text()).get("time_zone") or "UTC"
+def kernel_checks(arms: tuple[str, ...] = tuple(KERNEL_ARMS)) -> list[tuple[str, bool, str]]:
+    """Each arm in its own interpreter (patches never leak), run side by side;
+    ``arms`` narrows the run to those arms' checks (``--kernel-checks``)."""
+    def tz(fixture):
+        return json.loads((FIXTURES / fixture).read_text()).get("time_zone") or "UTC"
+
     procs = {arm: subprocess.Popen(
         [sys.executable, str(Path(__file__).resolve()), "--kernels", arm],
         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
-        env=child_env(tz), cwd=ROOT) for arm in KERNEL_ARMS}
+        env=child_env(tz(KERNEL_ARMS[arm][0])), cwd=ROOT) for arm in arms}
     runs: dict[str, dict | None] = {}
     for arm, proc in procs.items():
         out, err = proc.communicate()
@@ -3152,11 +3163,12 @@ def kernel_checks() -> list[tuple[str, bool, str]]:
         runs[arm] = None if line is None else json.loads(line[len(MARK):])
         if line is None:
             print(f"  P10 arm {arm}: rc={proc.returncode}: {err.strip()[-600:]}")
-    return kernel_verdicts(runs)
+    verdicts = kernel_verdicts(runs)
+    return [verdicts[arm] for arm in arms]
 
 
-def kernel_verdicts(runs: dict[str, dict | None]) -> list[tuple[str, bool, str]]:
-    """The P10 barrier over the arms' counts (``None``: the arm did not run)."""
+def kernel_verdicts(runs: dict[str, dict | None]) -> dict[str, tuple[str, bool, str]]:
+    """The P10 barrier over the arms' counts (``None``: the arm did not run), by arm."""
     def got(arm, key):
         return ((runs.get(arm) or {}).get("counts") or {}).get(key, 0)
 
@@ -3171,34 +3183,45 @@ def kernel_verdicts(runs: dict[str, dict | None]) -> list[tuple[str, bool, str]]
         return seam in (run.get("worker_sites") or {}) or any(
             k.split(" ")[1] == seam for k in run.get("sites") or {})
 
-    return [
-        ("P10: on a replayed day no model kernel runs on the event loop or an "
-         "executor thread; every one runs in the process worker",
-         runs.get("base") is not None and got("base", "worker") > 0
-         and got("base", "loop") == 0 and got("base", "executor") == 0,
-         detail("base")),
-        ("P10: with the process route unusable the kernels land on the executor "
-         "(the #511 trade, counted), never on the loop",
-         runs.get("fallback") is not None and got("fallback", "executor") > 0
-         and got("fallback", "loop") == 0,
-         detail("fallback")),
-        ("P10: an armed system identification sizes, gates and fits its night "
-         "in the process worker, never on the loop",
-         runs.get("sysid") is not None and got("sysid", "phase:done") == 1
-         and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
-         and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
-         detail("sysid")),
-        ("P10: an away override's recovery estimate simulates the ramp in the "
-         "process worker, never on the loop (D14-s1-01)",
-         reached("away", "away.py:estimate_recovery_hours")
-         and got("away", "loop") == 0 and got("away", "executor") == 0,
-         detail("away")),
-        ("P10: the space-heating learners replay the elapsed interval in the "
-         "process worker, never on the loop",
-         reached("learner", "coordinator.py:_replay_interval")
-         and got("learner", "loop") == 0 and got("learner", "executor") == 0,
-         detail("learner")),
-    ]
+    return {
+        "base": (
+            "P10: on a replayed day no model kernel runs on the event loop or an "
+            "executor thread; every one runs in the process worker",
+            runs.get("base") is not None and got("base", "worker") > 0
+            and got("base", "loop") == 0 and got("base", "executor") == 0,
+            detail("base")),
+        "fallback": (
+            "P10: with the process route unusable the kernels land on the executor "
+            "(the #511 trade, counted), never on the loop",
+            runs.get("fallback") is not None and got("fallback", "executor") > 0
+            and got("fallback", "loop") == 0,
+            detail("fallback")),
+        "sysid": (
+            "P10: an armed system identification sizes, gates and fits its night "
+            "in the process worker, never on the loop",
+            runs.get("sysid") is not None and got("sysid", "phase:done") == 1
+            and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
+            and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
+            detail("sysid")),
+        "away": (
+            "P10: an away override's recovery estimate simulates the ramp in the "
+            "process worker, never on the loop (D14-s1-01)",
+            reached("away", "away.py:estimate_recovery_hours")
+            and got("away", "loop") == 0 and got("away", "executor") == 0,
+            detail("away")),
+        "learner": (
+            "P10: the space-heating learners replay the elapsed interval in the "
+            "process worker, never on the loop",
+            reached("learner", "coordinator.py:_replay_interval")
+            and got("learner", "loop") == 0 and got("learner", "executor") == 0,
+            detail("learner")),
+        "whatif": (
+            "P10: the fuse advisor's what-if prices its reference days in the "
+            "process worker, never on the loop (D14-s3-03)",
+            reached("whatif", "whatif.py:reference_days")
+            and got("whatif", "loop") == 0 and got("whatif", "executor") == 0,
+            detail("whatif")),
+    }
 
 
 def grade_ran(R, ran: list[tuple[Path, dict, dict[str, dict]]]) -> None:
@@ -3243,10 +3266,18 @@ def main(argv: list[str] | None = None) -> int:
     ap.add_argument("--one", type=Path, help=argparse.SUPPRESS)
     ap.add_argument("--inject-cost", choices=("cpu", "memory", "loop"), help=argparse.SUPPRESS)
     ap.add_argument("--kernels", choices=tuple(KERNEL_ARMS), help=argparse.SUPPRESS)
+    ap.add_argument("--kernel-checks", nargs="+", choices=tuple(KERNEL_ARMS), metavar="ARM",
+                    help="run only these P10 arms' checks; rc 1 when one fails")
     args = ap.parse_args(argv)
 
+    if args.kernel_checks:
+        verdicts = kernel_checks(tuple(args.kernel_checks))
+        for name, ok, detail in verdicts:
+            print(f"{'ok  ' if ok else 'FAIL'} {name}  [{detail}]")
+        return 0 if all(ok for _, ok, _ in verdicts) else 1
+
     if args.kernels:
-        print(MARK + json.dumps(kernel_routes(args.kernels, KERNEL_ARMS[args.kernels])))
+        print(MARK + json.dumps(kernel_routes(args.kernels, *KERNEL_ARMS[args.kernels])))
         return 0
 
     if args.one:
diff --git a/tests/run.sh b/tests/run.sh
index de1c5ba94b..ef78187067 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -614,6 +614,10 @@ lane_units() {
   # dev/audit/harnesses/features_freeze.py names for a span over the arbiter
   # and the supply gate.
   run "$PYTHON" tests/features_actuation.py
+  # The cycle seam script (R11-OWNER-FEATURES-SPLIT), the seam
+  # dev/audit/harnesses/features_freeze.py names for a span naming no
+  # production module but const, coordinator and the package.
+  run "$PYTHON" tests/features_cycle.py
   run "$PYTHON" tests/entities.py
   # The block-switch mutants, without features.py's solves (R9-SW-5). A
   # selectable script left out of every lane fails the gate twice: unwired
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 781194add3..38941d218c 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16943,
+ "class_excess_loc": 17017,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21529,
+ "module_excess_loc": 21619,
  "name_kept_members": 38,
- "recorded_at": "d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4",
- "seam_cut_total": 414,
+ "recorded_at": "53a7d0b2c4377239a35341e4a17fb4f36a944d29",
+ "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }
diff --git a/tools/audit/seat/beatd.py b/tools/audit/seat/beatd.py
index 5dc4227854..1bc461304d 100644
--- a/tools/audit/seat/beatd.py
+++ b/tools/audit/seat/beatd.py
@@ -29,7 +29,9 @@ RUN. `run` holds `S/beatd/beatd.lock` (a second run exits 75, `ALREADY
 RUNNING`). Each job runs on its own thread, in its own process group, under
 `S/beatd/<job>.lock` (held elsewhere: `outcome=locked`). At timeout_s the group
 gets SIGTERM, and SIGKILL 10 s later unless it has emptied, even when its
-leader exited on the SIGTERM (`outcome=timeout`). A class job holds
+leader exited on the SIGTERM (`outcome=timeout`); a group that refuses the
+signal (macOS answers EPERM for one whose leader is a zombie) counts as
+emptied, so the instance still ends with its PASS line. A class job holds
 `S/beatd/<class>.lock` for its whole run and waits at most class_wait_s for it,
 then records `outcome=busy`; its timeout_s clock starts once it holds the lock,
 so a wait never shortens its run (PASS `dur` still counts from before the wait). A lock file holds its owner's pid while held and
@@ -296,8 +298,8 @@ def kill_group(pgid: int, at: float) -> None:
             os.killpg(pgid, 0)
             time.sleep(0.1)
         os.killpg(pgid, signal.SIGKILL)
-    except ProcessLookupError:  # the group is empty
-        pass
+    except (ProcessLookupError, PermissionError):  # empty, or unsignalable: macOS EPERM
+        pass  # killed the pulse loop thread on 2026-12-03 (P-R11-BEATD-KILLPG-EPERM)
 
 
 def next_start(kind: str, prev: float, start: float, end: float, interval_s: float) -> float:
@@ -884,6 +886,64 @@ def case3(prog, w):
             nl_ok and nl_gone and "rc=-9 " in nl_p[0] and graced(nl_p)}
 
 
+def case3e(prog, w):
+    """(a)3e P-R11-BEATD-KILLPG-EPERM: os.killpg(pgid, 0) raising PermissionError inside
+    kill_group (macOS, a group whose leader is a zombie) ends the timed-out instance
+    with its PASS and the job's loop thread schedules it again. In-process, on prog's
+    own Beat, with only killpg's signal-0 probe stubbed; the TERM and KILL stay real.
+    Null control: the same arm raising ProcessLookupError, the pre-fix catch."""
+    import importlib.util
+    import shutil
+    import types
+
+    def arm(label: str, exc: type) -> tuple[int, bool]:
+        spec = importlib.util.spec_from_file_location(f"beatd_{label}_{os.getpid()}", prog)
+        mod = importlib.util.module_from_spec(spec)
+        spec.loader.exec_module(mod)
+        real = mod.os
+
+        class Os(types.ModuleType):
+            def __getattr__(self, k):
+                return getattr(real, k)
+
+            @staticmethod
+            def killpg(pgid, sig):
+                if sig == 0:
+                    raise exc(1, "stub")
+                return real.killpg(pgid, sig)
+        mod.os = Os("os")
+        s = w / f"s3e-{label}"
+        (s / "beatd").mkdir(parents=True)
+        b = mod.Beat(s, {"version": 1, "jobs": []}, s, shutil.which("git") or "git")
+        b.once = True  # no fresh(): the restart check would act on the checkout holding prog
+        err: list[BaseException] = []
+
+        def loop():
+            try:
+                b.loop(_job(label, ["/bin/sleep", "300"], timeout_s=1, interval_s=0), False)
+            except BaseException as e:  # the defect: the loop thread dies with it
+                err.append(e)
+        t = threading.Thread(target=loop, daemon=True)
+        t.start()
+        end = time.monotonic() + 30
+        while t.is_alive() and len(_passes(s, label)) < 2 and time.monotonic() < end:
+            time.sleep(0.1)
+        b.stop.set()
+        t.join(15)
+        for p in list(b.procs.values()):
+            try:
+                real.killpg(p.pid, signal.SIGKILL)
+            except OSError:
+                pass
+        p = _passes(s, label)
+        return len(p), not err and all(x.endswith("outcome=timeout") for x in p)
+    n, ok = arm("eperm", PermissionError)
+    n0, ok0 = arm("esrch", ProcessLookupError)
+    return {"an EPERM group probe ends the instance with PASS and the loop runs it again":
+            n >= 2 and ok,
+            "null: an ESRCH group probe does the same": n0 >= 2 and ok0}
+
+
 def case4(prog, w):
     """(a)4 a slow job does not delay a fast one; null: the fast job alone runs as often."""
     s = w / "s4"
@@ -1365,7 +1425,7 @@ def case9(prog, w):
     return res
 
 
-CASES = {"1": case1, "2": case2, "3": case3, "4": case4, "5": case5, "6": case6,
+CASES = {"1": case1, "2": case2, "3": case3, "3e": case3e, "4": case4, "5": case5, "6": case6,
          "6b": case6_beat, "7": case7, "7c": case7_cli, "8": case8, "9": case9}
 
 # One predicate change per case: (file, anchor, replacement, case, the check it must break).
@@ -1404,6 +1464,10 @@ MUTANTS = {
     "m3_no_heartbeat": (
         "beatd", "elif hb and now - beat >= hb:", "elif False:", "3",
         "a heartbeat job journals RUNNING past elapsed=0"),
+    "m3e_kill_group_eperm_uncaught": (
+        "beatd", "    except (ProcessLookupError, PermissionError):  # empty, or unsignalable",
+        "    except ProcessLookupError:  # empty, or unsignalable", "3e",
+        "an EPERM group probe ends the instance with PASS and the loop runs it again"),
     "m4_watch_as_periodic": (
         "beatd", '(end if kind == "watch" else max(prev, start))', "max(prev, start)", "4",
         "a watch job restarts interval_s after its instance ends"),
diff --git a/tools/audit/seat/verify_eight.py b/tools/audit/seat/verify_eight.py
index f1c6c650e3..7f5d81517f 100644
--- a/tools/audit/seat/verify_eight.py
+++ b/tools/audit/seat/verify_eight.py
@@ -87,18 +87,19 @@ def main(argv: list[str]) -> int:
             idx = s["line"] - 1
             assert lines[idx].rstrip("\n") == s["old"], (s["line"], s["kind"], repr(lines[idx]))
             lines[idx] = s["new"] + "\n"
-            ec.write_text("".join(lines))
+            # features.py imports the mutated module, so the write and its
+            # restore drop its cached bytecode (mutation_table.source_swapped).
             try:
-                p = subprocess.run([str(PY), "tests/features.py"], cwd=str(tree),
-                                   capture_output=True, text=True,
-                                   env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=2400)
+                with mt.source_swapped(ec, "".join(lines)):
+                    p = subprocess.run([str(PY), "tests/features.py"], cwd=str(tree),
+                                       capture_output=True, text=True,
+                                       env={**os.environ, "PYTHONPATH": "tests/hastub"},
+                                       timeout=2400)
                 real = [ln.strip() for ln in p.stdout.splitlines()
                         if ln.strip().startswith("FAIL ") and BASELINE not in ln]
             except Exception as exc:  # noqa: BLE001
                 real = [f"RUNERROR {exc}"]
             finally:
-                subprocess.run(["git", "-C", str(tree), "checkout", "--", EC],
-                               capture_output=True)
                 free.put(tree)
             res[(s["line"], s["kind"], s["new"])] = (
                 "KILLED -- " + "; ".join(real)) if real else "SURVIVES"
diff --git a/tools/ci/nightly_gate.py b/tools/ci/nightly_gate.py
new file mode 100644
index 0000000000..76757d0509
--- /dev/null
+++ b/tools/ci/nightly_gate.py
@@ -0,0 +1,442 @@
+#!/usr/bin/env python3
+"""Which nightly lanes run tonight (owner order, tvofi 2026-12-05).
+
+    python3 tools/ci/nightly_gate.py decide --record PATH --sha SHA \
+        --ha VERSION [--forced] [--github-output PATH]
+    python3 tools/ci/nightly_gate.py record --record PATH --out PATH \
+        --sha SHA --ha VERSION --run RUN_ID --ran LANE...
+
+The nightly runs a lane only when something it can break on has moved since
+the last green run of that lane. Two keys describe a night: origin/main's sha
+and the Home Assistant release the `nightly-ha (stable)` arm's image resolves
+to (`.github/actions/nightly-ha`, the one resolver). `decide` reads the last
+green night's record and answers, per lane, run or skip:
+
+* no record, an unreadable one, or `--forced` (a hand dispatch, or the gate
+  switched off): every lane runs;
+* the main sha AND the HA version both equal the record's: every lane skips
+  (`NIGHTLY UNCHANGED`);
+* otherwise a lane runs when `git diff --name-only <its last sha>..<sha>`
+  meets its inputs (`all_paths`: the measured closures `lane_paths` reads,
+  and what the lane's own jobs read, derived by `job_reads`), or its last sha
+  is unreadable or not an ancestor of this one; `nightly-ha (stable)` also runs when the HA
+  version moved or could not be resolved. A path outside every closure runs
+  no lane.
+
+Fails open to running, never to skipping. `record` is called only by a run
+whose lanes all concluded green or were skipped by this gate; it writes the
+lanes that ran at this sha and run, and carries each skipped lane's last
+green run forward, so a red night is never recorded and the next night
+reruns what it did not prove.
+"""
+from __future__ import annotations
+
+import argparse
+import ast
+import fnmatch
+import json
+import posixpath
+import re
+import subprocess
+import sys
+from pathlib import Path
+
+ROOT = Path(__file__).resolve().parents[2]
+LANES_FILE = "tools/ci/nightly_lanes.json"
+WORKFLOW = ".github/workflows/nightly.yml"
+
+# The gate lanes, named as the jobs `tests/nightly_status.py` reads; the
+# ledger's plan and push follow `mutation-ledger`.
+LANES = ("mutation-nightly", "mutation-ledger", "slow",
+         "nightly-ha (stable)", "nightly-ha (floor)")
+FOLLOWERS = {"mutation-ledger-plan": "mutation-ledger",
+             "mutation-ledger-push": "mutation-ledger"}
+HA_LANE = "nightly-ha (stable)"
+
+
+def lane_paths(lane: str, closures: dict, case_closures: dict,
+               declared: dict) -> tuple[set[str], list[str]]:
+    """(exact paths, globs) a lane's run depends on.
+
+    Measured where a closure exists: every script `declared` names for the
+    lane contributes its tests/closures.json closure and every file its
+    tests/case_closures.json header and cases index; a `drivers_of` glob takes
+    every recorded script whose closure reaches it (the mutation drivers).
+    The declared globs cover what has no measured closure, and `common` --
+    this gate and the workflow -- reaches every lane.
+    """
+    spec = declared["lanes"][lane]
+    table = closures.get("closures", {})
+    scripts = set(spec.get("scripts", []))
+    for pattern in spec.get("drivers_of", []):
+        scripts |= {s for s, files in table.items()
+                    if any(fnmatch.fnmatch(f, pattern) for f in files)}
+    exact: set[str] = set()
+    files = case_closures.get("files", [])
+    for s in scripts:
+        exact.add(s)
+        exact.update(table.get(s, []))
+        case = case_closures.get("scripts", {}).get(s)
+        if case:
+            idx = set(case.get("header", []))
+            for span in case.get("spans", {}).values():
+                idx.update(span if isinstance(span, list) else [])
+            exact.update(files[i] for i in idx if isinstance(i, int)
+                         and 0 <= i < len(files))
+    return exact, [*declared.get("common", []), *spec.get("paths", [])]
+
+
+# What a lane's own jobs read, derived (R11-CI-MUTATION-BUDGET review,
+# 2026-12-06). A script a job runs with no measured closure (tests/replay.py,
+# tests/rolling.py, tests/nightly_ha.py, tests/ha_floor.py,
+# tests/mutation_table.py) read paths no declared glob named, such as
+# tools/replay/export.py, so a move there ran no lane. The job's text names the
+# scripts; each is followed through its imports, resolved on every directory a
+# scanned file names (the way it extends sys.path), and its path literals, `/`
+# chains folded. A literal naming a directory that holds only files
+# (tests/replay, tools/replay) is read whole, as a glob, so a file added there
+# runs the lane too. Over-reach runs a lane for nothing; under-reach is the
+# defect, so every resolution errs wide.
+
+_PATH_TOKEN = re.compile(r"[\w./*-]+")
+_SYS_PATH = re.compile(r"sys\.path\.(?:append|insert)\((?:\s*0\s*,)?\s*[\"']([\w./-]+)[\"']")
+_IMPORT = re.compile(r"\b(?:from|import)\s+([\w.]+)")
+_PATH_CALLS = frozenset({"Path", "PurePath", "PurePosixPath", "open", "joinpath"})
+
+
+def lane_jobs(lane: str) -> list[str]:
+    """The workflow jobs a gate lane decides: its own (an HA arm's matrix
+    job) and its followers."""
+    return [lane.split(" (")[0], *(f for f, lead in FOLLOWERS.items() if lead == lane)]
+
+
+def job_text(workflow: str, job: str) -> str:
+    """One job's block of `workflow`, comment lines dropped."""
+    m = re.search(rf"^  {re.escape(job)}:[ \t]*$", workflow, re.M)
+    if not m:
+        raise ValueError(f"{WORKFLOW} has no job {job!r}")
+    end = re.search(r"^  [\w-]+:[ \t]*$", workflow[m.end():], re.M)
+    return _uncommented(workflow[m.end(): m.end() + end.start() if end else len(workflow)])
+
+
+def _uncommented(yml: str) -> str:
+    return "\n".join(ln for ln in yml.splitlines() if not ln.lstrip().startswith("#"))
+
+
+def tracked_files(root: Path = ROOT) -> set[str]:
+    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True,
+                         text=True, check=True)
+    return set(filter(None, out.stdout.split("\0")))
+
+
+def _chain(node) -> list[str]:
+    if isinstance(node, ast.Constant) and isinstance(node.value, str):
+        return [node.value]
+    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
+        return _chain(node.left) + _chain(node.right)
+    return []
+
+
+def _literals(tree) -> tuple[list[str], list[tuple[str, int, list[str]]]]:
+    """A module's path literals and imports. A path literal is a `/` chain
+    (folded to one, `ROOT / "tests" / "x.json"` -> tests/x.json) or a constant
+    handed to a path constructor or `open`; a constant handed to
+    `import_module` or `__import__` is an import. A bare string elsewhere (a
+    list of names, a message) is no read. One walk of the tree: the walk, not
+    the parse, was most of the cost."""
+    divs, lits, mods = [], [], []
+    for n in ast.walk(tree):
+        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
+            divs.append(n)
+        elif isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Constant) \
+                and isinstance(n.args[0].value, str):
+            f = n.func
+            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
+            if name in _PATH_CALLS:
+                lits.append(n.args[0].value.strip().removeprefix("./").strip("/"))
+            elif name in ("import_module", "__import__"):
+                mods.append((n.args[0].value, 0, []))
+        elif isinstance(n, ast.Import):
+            mods += [(a.name, 0, []) for a in n.names]
+        elif isinstance(n, ast.ImportFrom):
+            mods.append((n.module or "", n.level, [a.name for a in n.names]))
+    inner = {id(side) for n in divs for side in (n.left, n.right)}
+    lits += ["/".join(x for x in (p.strip().strip("/") for p in _chain(n)) if x)
+             for n in divs if id(n) not in inner]
+    return [x for x in lits if x], mods
+
+
+class TreeIndex:
+    """One tree's derivation state, built once and shared by every lane: the
+    tracked paths, every directory, the leaf directories, the files by base
+    name, and each module's scan. The five lanes share most of their modules
+    (custom_components, tests/hastub); scanning them once per lane was 654
+    reads and parses of 151 files per `all_paths`."""
+
+    def __init__(self, tracked: set[str], root: Path = ROOT):
+        self.tracked, self.root = tracked, root
+        self.scanned: dict[str, tuple[list, list]] = {}
+        self.every_dir = {a for p in tracked for a in _ancestry(posixpath.dirname(p))}
+        self.leaf = self.every_dir - {posixpath.dirname(d) for d in self.every_dir}
+        self.by_name: dict[str, list[str]] = {}
+        for p in tracked:
+            self.by_name.setdefault(posixpath.basename(p), []).append(p)
+
+    def scan(self, rel: str) -> tuple[list, list]:
+        if rel not in self.scanned:
+            self.scanned[rel] = _literals(ast.parse((self.root / rel).read_bytes()))
+        return self.scanned[rel]
+
+
+def _ancestry(d: str) -> list[str]:
+    out = []
+    while d:
+        out.append(d)
+        d = posixpath.dirname(d)
+    return out
+
+
+def _resolve(rel: str, scanned, roots: set[str], tracked: set[str]) -> list[str]:
+    """The tracked modules `rel`'s imports reach."""
+    out = []
+    for name, level, names in scanned[1]:
+        if level:
+            base = posixpath.dirname(rel)
+            for _ in range(level - 1):
+                base = posixpath.dirname(base)
+            bases = [base]
+        else:
+            bases = sorted(roots | {""})
+        stem_parts = [x for x in name.split(".") if x]
+        for base in bases:
+            stem = "/".join(x for x in [base, *stem_parts] if x)
+            out += [c for c in (f"{stem}.py", f"{stem}/__init__.py",
+                                *(f"{stem}/{n}.py" for n in names)) if c in tracked]
+    return out
+
+
+def static_reads(starts, index: TreeIndex, measured: dict,
+                 search=("tests/hastub",)) -> tuple[set[str], set[str]]:
+    """(files, leaf directories) the scripts `starts` read, transitively.
+
+    A script `measured` (tests/closures.json's table) records is its
+    measured closure and is not scanned. Imports resolve on every directory any scanned file names (the script
+    directories, `search`, and a literal naming a tracked directory), so a
+    `sys.path` insert is followed whatever form it takes. A literal is read
+    when it is a tracked path, the tail of one, or a file name in a
+    directory the scanned files name."""
+    tracked, every_dir, leaf, by_name = index.tracked, index.every_dir, index.leaf, index.by_name
+    roots, parsed, files = set(search), {}, set()
+    todo = {s for s in starts if s.endswith(".py") and s in tracked}
+    while todo:  # to a fixpoint: a new root can resolve an earlier import
+        for rel in todo & set(measured):
+            files |= {rel, *measured[rel]}
+            parsed[rel] = ([], [])
+        for rel in todo - set(measured):
+            parsed[rel] = index.scan(rel)
+            roots.add(posixpath.dirname(rel))
+            roots.update(lit for lit in parsed[rel][0] if lit in every_dir)
+        todo = {m for rel, scanned in parsed.items()
+                for m in _resolve(rel, scanned, roots, tracked)} - set(parsed)
+    files, leaves = files | set(parsed), set()
+    for lits, _ in parsed.values():
+        for lit in lits:
+            if lit in tracked:
+                files.add(lit)
+            elif lit in every_dir:
+                leaves.update({lit} & leaf)
+            elif "/" in lit:
+                files.update(p for p in by_name.get(posixpath.basename(lit), ())
+                             if p.endswith("/" + lit))
+            else:
+                files.update(p for p in (f"{d}/{lit}" if d else lit for d in roots | {""})
+                             if p in tracked)
+    return files, leaves
+
+
+def job_reads(lane: str, index: TreeIndex, workflow: str | None = None,
+              measured: dict | None = None) -> tuple[set[str], list[str]]:
+    """(files, globs) the jobs `lane` decides read: every tracked path their
+    text names, each local composite action they use, and every script among
+    them (or imported from a directory an inline `sys.path` names) followed
+    by `static_reads`, a measured script by its closure."""
+    root, tracked = index.root, index.tracked
+    if measured is None:
+        measured = (read_json(root / "tests/closures.json") or {}).get("closures", {})
+    flow = (root / WORKFLOW).read_text() if workflow is None else workflow
+    text = "\n".join(job_text(flow, job) for job in lane_jobs(lane))
+    for action in re.findall(r"uses:\s*\./(\.github/actions/[\w./-]+)", text):
+        text += "\n" + _uncommented((root / action.rstrip("/") / "action.yml").read_text())
+    named = {t.removeprefix("./").rstrip(".") for t in _PATH_TOKEN.findall(text)} & tracked
+    for d in _SYS_PATH.findall(text):
+        named |= {f"{d.strip('/')}/{m.replace('.', '/')}.py"
+                  for m in _IMPORT.findall(text)} & tracked
+    files, leaves = static_reads(sorted(named), index, measured)
+    return named | files, sorted(f"{d}/*" for d in leaves)
+
+
+def touches(changed: list[str], paths: tuple[set[str], list[str]]) -> list[str]:
+    exact, globs = paths
+    return [f for f in changed
+            if f in exact or any(fnmatch.fnmatch(f, g) for g in globs)]
+
+
+def valid_record(record) -> bool:
+    return (isinstance(record, dict) and isinstance(record.get("sha"), str)
+            and isinstance(record.get("lanes"), dict))
+
+
+def decide(record: dict | None, sha: str, ha: str, changed, paths: dict,
+           forced: bool = False) -> tuple[dict[str, tuple[bool, str]], bool]:
+    """({lane: (run, reason)}, unchanged) for every gate lane.
+
+    `changed(base)` is the paths main changed from `base` to `sha`, or None
+    when `base` is no ancestor of `sha` or unreadable. `paths[lane]` is
+    `lane_paths`' answer. Pure, so the null controls drive it directly.
+    """
+    if forced:
+        return {lane: (True, "forced") for lane in LANES}, False
+    if not valid_record(record):
+        return {lane: (True, "no readable last-run record") for lane in LANES}, False
+    if sha == record["sha"] and ha and ha == record.get("ha"):
+        return {lane: (False, "unchanged") for lane in LANES}, True
+    out: dict[str, tuple[bool, str]] = {}
+    for lane in LANES:
+        if lane == HA_LANE and (not ha or ha != record.get("ha")):
+            out[lane] = (True, f"Home Assistant {record.get('ha') or '?'} -> "
+                               f"{ha or 'unresolved'}")
+            continue
+        last = record["lanes"].get(lane)
+        base = last.get("sha") if isinstance(last, dict) else None
+        moved = changed(base) if isinstance(base, str) else None
+        if moved is None:
+            out[lane] = (True, "no green run recorded at an ancestor of this sha")
+            continue
+        hit = touches(moved, paths[lane])
+        out[lane] = ((True, f"{len(hit)} input(s) changed, e.g. {hit[0]}")
+                     if hit else (False, f"no input changed since {base[:10]}"))
+    return out, False
+
+
+def git_changed(base: str, sha: str, cwd: Path = ROOT):
+    """`changed` for `decide`, from git; None off the ancestry line."""
+    ok = subprocess.run(["git", "merge-base", "--is-ancestor", base, sha],
+                        cwd=cwd, capture_output=True)
+    if ok.returncode != 0:
+        return None
+    out = subprocess.run(["git", "diff", "--name-only", f"{base}..{sha}"],
+                         cwd=cwd, capture_output=True, text=True)
+    return out.stdout.split() if out.returncode == 0 else None
+
+
+def read_json(path) -> dict | None:
+    try:
+        data = json.loads(Path(path).read_text())
+    except (OSError, ValueError, TypeError):
+        return None
+    return data if isinstance(data, dict) else None
+
+
+def all_paths(root: Path = ROOT, cases: dict | None = None) -> dict:
+    """Every lane's paths from the tree's tables. `cases` replaces the
+    tests/case_closures.json read: that table is on tests/closure.py's INERT
+    list, so a gate script may not open it (#357's refusal)."""
+    declared = json.loads((root / LANES_FILE).read_text())
+    closures = read_json(root / "tests/closures.json") or {}
+    if cases is None:
+        cases = read_json(root / "tests/case_closures.json") or {}
+    flow = (root / WORKFLOW).read_text()
+    index = TreeIndex(tracked_files(root), root)
+    out = {}
+    for lane in LANES:
+        exact, globs = lane_paths(lane, closures, cases, declared)
+        files, leaves = job_reads(lane, index, flow, closures.get("closures", {}))
+        out[lane] = (exact | files, [*globs, *leaves])
+    return out
+
+
+def outputs(decision: dict, record: dict | None, unchanged: bool,
+            sha: str, ha: str) -> dict[str, str]:
+    """The workflow's step outputs, and the skipped lanes' satisfying runs
+    `tests/nightly_status.py` reads from the gate's notice."""
+    run = {lane: decision[lane][0] for lane in LANES}
+    run.update((f, run[lead]) for f, lead in FOLLOWERS.items())
+    lanes = record.get("lanes", {}) if valid_record(record) else {}
+    satisfied = {lane: lanes.get(lane if lane not in FOLLOWERS
+                                 else FOLLOWERS[lane]) | {"job": lane}
+                 for lane, go in run.items()
+                 if not go and isinstance(lanes.get(
+                     lane if lane not in FOLLOWERS else FOLLOWERS[lane]), dict)}
+    images = [a for a, lane in (("floor", "nightly-ha (floor)"),
+                                ("stable", HA_LANE)) if run[lane]]
+    return {"mutation_nightly": str(run["mutation-nightly"]).lower(),
+            "mutation_ledger": str(run["mutation-ledger"]).lower(),
+            "slow": str(run["slow"]).lower(),
+            "ha": str(bool(images)).lower(),
+            "ha_images": json.dumps(images),
+            "unchanged": str(unchanged).lower(),
+            "summary": (f"NIGHTLY UNCHANGED sha={sha} ha={ha}" if unchanged
+                        else "NIGHTLY GATE " + " ".join(
+                            f"{lane}={'run' if go else 'skip'}"
+                            for lane, go in run.items())),
+            "satisfied": json.dumps(satisfied, sort_keys=True)}
+
+
+def new_record(old: dict | None, sha: str, ha: str, run_id: str,
+               ran: list[str]) -> dict:
+    """The record after a green night: every lane that ran now rests on this
+    run; a skipped lane keeps its last green run. `ha` is recorded only when
+    the stable arm ran, or was skipped as unchanged."""
+    lanes = dict(old.get("lanes", {})) if valid_record(old) else {}
+    for lane in ran:
+        if lane in LANES:
+            lanes[lane] = {"sha": sha, "run": str(run_id)}
+    keep_ha = HA_LANE in ran or (valid_record(old) and old.get("ha") == ha)
+    return {"sha": sha, "ha": ha if keep_ha else "", "lanes": lanes}
+
+
+def main(argv: list[str] | None = None) -> int:
+    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
+    sub = ap.add_subparsers(dest="cmd", required=True)
+    d = sub.add_parser("decide")
+    d.add_argument("--record", required=True)
+    d.add_argument("--sha", required=True)
+    d.add_argument("--ha", default="")
+    d.add_argument("--forced", action="store_true")
+    d.add_argument("--github-output")
+    r = sub.add_parser("record")
+    r.add_argument("--record", required=True)
+    r.add_argument("--out", required=True)
+    r.add_argument("--sha", required=True)
+    r.add_argument("--ha", default="")
+    r.add_argument("--run", required=True)
+    r.add_argument("--ran", nargs="*", default=[])
+    args = ap.parse_args(argv)
+    record = read_json(args.record)
+    if args.cmd == "record":
+        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
+        Path(args.out).write_text(json.dumps(new_record(
+            record, args.sha, args.ha, args.run, args.ran),
+            indent=1, sort_keys=True) + "\n")
+        print(f"NIGHTLY RECORD sha={args.sha} ha={args.ha or '-'} "
+              f"ran={' '.join(args.ran) or '-'}")
+        return 0
+    # A forced night runs every lane, so it reads no lane table: the
+    # entities check runs this entry point forced, and the case table it
+    # would open is INERT (tests/closure.py), which would put all of tests/
+    # in that script's measured reach.
+    decision, unchanged = decide(record, args.sha, args.ha,
+                                 lambda base: git_changed(base, args.sha),
+                                 {} if args.forced else all_paths(), args.forced)
+    for lane, (go, why) in decision.items():
+        print(f"  {lane}: {'RUN' if go else 'skip'} -- {why}")
+    out = outputs(decision, record, unchanged, args.sha, args.ha)
+    print(out["summary"])
+    if args.github_output:
+        with open(args.github_output, "a", encoding="utf-8") as fh:
+            fh.writelines(f"{k}={v}\n" for k, v in out.items())
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/tools/ci/nightly_lanes.json b/tools/ci/nightly_lanes.json
new file mode 100644
index 0000000000..740d7c696c
--- /dev/null
+++ b/tools/ci/nightly_lanes.json
@@ -0,0 +1,43 @@
+{
+ "_comment": "The nightly change gate's lane inputs (tools/ci/nightly_gate.py lane_paths). `scripts` and `drivers_of` take measured closures from tests/closures.json and tests/case_closures.json; `paths` are globs declared for what no closure measures; nightly_gate.py job_reads adds, per lane, what its nightly.yml jobs read (their scripts followed through imports and path literals), so a path here that job_reads also derives is kept as a declared floor, never relied on alone. `common` reaches every lane: the workflow, this gate, and the pinned installs.",
+ "common": [
+  ".github/workflows/nightly.yml",
+  "tools/ci/nightly_gate.py",
+  "tools/ci/nightly_lanes.json",
+  "tests/requirements-*.txt"
+ ],
+ "lanes": {
+  "mutation-nightly": {
+   "drivers_of": ["custom_components/*"],
+   "paths": ["custom_components/*", "tests/mutation_table.py",
+             "tests/mutation_budgets.json", "tests/mutation_survivors.json",
+             "tests/mutation_ledger/*", "tests/closures.json",
+             "tests/hastub/*"]
+  },
+  "mutation-ledger": {
+   "drivers_of": ["custom_components/*"],
+   "paths": ["custom_components/*", "tests/mutation_table.py",
+             "tests/mutation_budgets.json", "tests/mutation_survivors.json",
+             "tests/mutation_ledger/*", "tests/closures.json",
+             "tests/hastub/*"]
+  },
+  "slow": {
+   "scripts": ["tests/env_drift.py", "tests/stress.py", "tests/features.py",
+               "tests/finite_boundary.py"],
+   "paths": ["tests/rolling.py", "tests/replay.py", "tests/replay/*",
+             "tests/harness.py", "tests/profiles.py", "tests/fixtures/*",
+             "tests/golden/*", "tests/stress_budgets.json",
+             "custom_components/*", "tests/hastub/*"]
+  },
+  "nightly-ha (stable)": {
+   "paths": ["custom_components/*", "hacs.json", ".github/actions/nightly-ha/*",
+             "tests/nightly_ha.py", "tests/ha_floor.py",
+             "tests/ha_floor_names.json", "tests/hastub/*"]
+  },
+  "nightly-ha (floor)": {
+   "paths": ["custom_components/*", "hacs.json", ".github/actions/nightly-ha/*",
+             "tests/nightly_ha.py", "tests/ha_floor.py",
+             "tests/ha_floor_names.json", "tests/hastub/*"]
+  }
+ }
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
