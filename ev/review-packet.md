# Review packet #4202
head: 524bdb66af902b6f6f6a9b201ccbdd0d3456af5b
base: 53a7d0b2c4377239a35341e4a17fb4f36a944d29

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148734251716 success
arch-score / arch-score id=148732907433 in_progress
budget-raise-gate / budget-raise-gate id=148732907511 failure
cancel-superseded id=148731562143 success
codeql id=148732909517 skipped
codeql / Analyze (actions) id=148732609010 success
codeql / Analyze (javascript-typescript) id=148732609416 success
codeql / Analyze (python) id=148732608918 success
governance id=148732910718 skipped
governance / env-matrix id=148732608779 queued
governance / instrument-self-tests id=148732608676 in_progress
governance / policy-docs id=148732608844 in_progress
governance / record id=148732611391 skipped
governance / wave-script id=148732608771 success
hassfest id=148732909689 skipped
hassfest / hassfest id=148732608757 success
kernel-points id=148732909937 skipped
prelude id=148731561593 success
tests id=148732910814 skipped
tests / briefs id=148732608876 in_progress
tests / closure-scope id=148732608802 in_progress
tests / mutation id=148732608697 in_progress
tests / nightly-status id=148732608734 failure
validate id=148732909753 skipped
validate / validate-hacs id=148732608733 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4202's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 148732608676: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 9c9c21e3: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 2b6ab7c0: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 17e604f4: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item cd1dfe98: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 142fcc22: dismissed:built in this pull request, the rest already on the roster
NOTE body item 2acc8dde: R11-OUTSIDE-HYBRID-SOURCE-P4: R11-OUTSIDE-HYBRID-SOURCE-P4 resolved on origin/handoff/audit-r11-roster
NOTE body item eb3c7eae: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item ee78bfbf: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 8 finding item(s): 8 routed, 0 unrouted, 0 bad destination(s)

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


## Review scope: delta (later round over the reviewed head ba7039eb5e59fec214e248be8c96bb8ec28eadca)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at ba7039eb5e59fec214e248be8c96bb8ec28eadca
Fix review: blocked ba7039eb5e59fec214e248be8c96bb8ec28eadca mutation-vacuous: valve_store.py priced_source survivors M10 (negative-cost guard) and M12 (capacity clip)

bus-nonce: 44aed27762e743a75ae38b1f964ec781

Round: 1 (first review of #4202; no --reviewed-head).

## Block

- mutation-vacuous: two hand mutants of lines this diff adds in `custom_components/heatpump_optimizer/valve_store.py` `priced_source` survive `tests/features_plan.py` (the killing script the body names for part 2), each run in its own worktree at the head:
  - M10 `priced = np.isfinite(cost) & (cost >= 0.0)` -> `priced = np.isfinite(cost)`: rc=0, 174 of 174 checks pass (`ev/mutant_M10.log`). Not equivalent: at the head `priced_source(src, cost=-1 every step, 24)` returns `(None, None)`; under the mutant it returns the source at full capacity with cost -1, so the objective is paid to burn fuel (`ev/survivors.py`, `ev/reviewer_runs.txt`). The docstring's own rule ("no finite, non-negative cost carries no capacity") has no check on its negative side: the body's CMP_BOUND kill at :352 pins only the 0 boundary.
  - M12 `np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)` -> no clip: rc=0, 174 of 174 pass (`ev/mutant_M12.log`). The function's result differs: capacity input alternating -3/2 gives `[0, 2, 0, 2]` at the head and `[-3, 2, -3, 2]` under the mutant. I did not show whether a solve's plan moves under it; the clip line has no killing check either way, so it is either deleted as dead or pinned.
  The body's "every drawn mutant is killed, no survivor" holds for the generator's operator set; these two are the reviewer's targeted mutants (`ev/reviewer_mutants.py`). Remedy: a check that a negative cost step carries no capacity (and is not in the fuel), and a check of the clip (or delete it if the kernel already treats non-positive capacity as off, and say so).

## Findings

- Follow-up: the terminal cap prices the end-of-horizon deficit at the source's price even where the plant cannot route the source's heat. On `mixing_valve_mode="none"` with free fuel, the source delivers 0.000 kWh on every row, yet the plan changes: single-zone 11.971 -> 7.688 pump kWh (the end deficit is booked as free), and on two-zone + capacity tariff + combi tank the free-fuel plan draws more pump kWh than mode off (6.935 vs 6.928, at 10, 35 and 1500 L) (`ev/d12_probe.log`, `ev/d12_probe.py`). Not reachable at this head (no production caller passes a source) and design 558aa60aa6 section 4 has part 3 refuse the no_valve layouts. That refusal is therefore what keeps `_source_capped` sound: part 3 must pin that a refused layout passes no `second_source` to `ForecastSeries`. Control: the probe's mode-none rows with the source at zero capacity are the mode-off solve bit for bit (null=True on all 96 rows). Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- Follow-up: design 558aa60aa6 section 5 names for part 2 "a map-on fixture whose terminal cap moves when the map moves" (`params.cop_map`). No check in the diff sets a COP map (`git diff merge-base...head -- tests/` has no `cop_map`). Untested, not a block in this round because part 2 is unreachable until part 3; owed before part 3 ships the source. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2
- Follow-up: the part-2 D12 matrix crosses layout, valve mode (manual and smart_write only), tank 100/750/3000 L and PV. Design section 4 also assigns part 2 the rows compressor_modulation each, mixing_valve_mode each, combi_tank, capacity tariff / grid fee, and tank volume min/default (config range 10-1500 L, default 35 L, a non-store tank; 3000 L is outside the config range). My probe ran the null and the free<=off criterion over tank 10/35/1500 x all four valve modes x two-zone x capacity tariff x combi tank (96 rows): the null holds on all 96; free<=off fails only on the mode-none rows of the finding above. compressor_modulation (`InstallCapability.on_off`) was not probed. Carry these rows into the tests with the fix for the block. Carry: R11-OUTSIDE-HYBRID-SOURCE-P2

## Evidence

- Head measured: ba7039eb5e59fec214e248be8c96bb8ec28eadca (`ev/HEAD.txt`); the PR head as read through the REST API is the same. merge-tree against origin/main exits 0. Roles diff empty, so the contract is current.
- Part E mutants (`ev/mutants_part_e.log`), each run against `tests/features_inputs.py`, all killed: M1 call site reverted to `probe.value > 30.0` (3 checks fail); M2 `plausible_c` without the unit (2 fail); M3 unitless 1 no longer read as on (1 fail); M4 `kw >= 0.1` (1 fail); M5 temperature-only exemption off (2 fail).
- Part 2 mutants against `tests/features_plan.py`, killed: M6 batch twin without fuel, M7 scalar objective without fuel, M8 terminal cap off, M9 replay without source, M11 `end_price` ignoring off-at-end. Survived: M10 and M12 (Block).
- Head runs: `tests/features_inputs.py` ALL 50 PASSED; `tests/features_plan.py` ALL 174 PASSED (4m42s).
- vacuous_probe: PASS, rule A 0, B 0, C 0 (6 line reverts). structure.py: class_excess_loc 16945 <= 16945 and module_excess_loc 21532 <= 21532, ratchet passes, both at zero headroom on the raised budget.
- reference_day with a free source equals no source (35 L none, 750 L manual): the reference never reads the source (`ev/reviewer_runs.txt`).
- VERSION, manifest version, notes heading and both claim files untouched; the only budget file moving is `tests/structure_budgets.json` (class_excess_loc +15, module_excess_loc +51), under the body's raise justification and mandate 6893738184. I did not hunt a further payment, because the verdict is blocked on code.
- Design dr2-nounit (section 3a) approves reading a unitless 1 as on. One consequence the body's "reads exactly as at the base" leaves out: a unitless integer-resolution flue probe reading exactly 1 now reads as a fire. This is a design choice, not a defect, so I do not block on it.
- CI: classify still printed `WAIT ba7039eb5e59fec214e248be8c96bb8ec28eadca pending: gate red: none` (rc 3) at every poll from 15:40 to the final read (`ev/classify_poll.log`, `ev/classify_final.txt`); `ev/check_runs.txt` holds the live check runs. I did not wait for CI, because a blocked verdict does not depend on it. Owed-red answers in the body (tests / mutation, budget-raise-gate) are present; their content is not checked here.
- Finder's harness: none (outside request #4001). The fixer's `dev/audit/harnesses/r11_outside_hybrid_source.py` priced arm was not re-run by this seat.

## Delta diff: git diff ba7039eb5e59fec214e248be8c96bb8ec28eadca 524bdb66af902b6f6f6a9b201ccbdd0d3456af5b
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index 9783a1d4c5..4b5b8f9124 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,28 @@
+## v10.2.5
+
+**Patch stamp: 13 merges since v10.2.4: fixes for installs without indoor learners, the DHW-path space solve and the card's charge slots, and a store seam move; the rest is CI and tooling.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4136 Installs without indoor learners (R11 D12 no-indoor learners).
+- #4174 The DHW-path space solve seeds are anchored on thermostat demand.
+- #4169 The card's charge slots are floored on the re-intake seeds.
+- #4170 The store's cell loaders move into their own seam.
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4161, #4162, #4189 mutation pins for the narrative, manual_plan and optimizer survivors.
+- #4180 a cheaper runs commit stage and the carries it leaves.
+- #4187 prompt-cache ordering for cloud fires.
+- #4188 CI ratchet hotfix (D09).
+- #4190 toolchain freshness, part 2.
+- #4191 CI rate budget, part 2.
+- #4171 record: delivery rows (autofix).
+
 ## v10.2.4
 
 **Patch stamp: 15 merges since v10.2.3 (`git log --first-parent --format=%s v10.2.3..HEAD | grep -c '#'`): a hybrid heat-source feature, hot-water and card-chart fixes for installs without those parts, and corrected user-facing text; the rest is CI and tooling.**
diff --git a/VERSION b/VERSION
index 06bcad3c61..9b36ab7e7d 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.4
+10.2.5
diff --git a/custom_components/heatpump_optimizer/boost.py b/custom_components/heatpump_optimizer/boost.py
index c4f2fad64b..54f573d406 100644
--- a/custom_components/heatpump_optimizer/boost.py
+++ b/custom_components/heatpump_optimizer/boost.py
@@ -1034,7 +1034,7 @@ def _dhw_floor(coord: Any, snap: Any, now: datetime, resume: bool = False) -> st
 
 
 def _space_floor(snap: Any, now: datetime, resume: bool = False) -> str | None:
-    room = getattr(snap.state, "room_temperature", None)
+    room = snap.room_c()
     room_k = RESUME_ROOM_K if resume else 0.0
     if (
         room is not None
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 7158a60588..d1d9406133 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -361,6 +361,7 @@ from .thermal_model import (
     is_sunlit_interval,
     heat_loss_entity_voids,
     learner_newton_step,
+    ROOMS_PARTIAL_FREEZE,
     learner_room_unread,
     mold_safe_room_floor,
     learner_unmetered,
@@ -1538,9 +1539,9 @@ async def _async_undo_factory_reset(coord: Any, snap: dict[str, Any]) -> bool:
 #: Which configured entity backs each published temperature -- the table
 #: `_thermal_view` builds its ``reading_ok`` map from. ``ThermalState`` has
 #: constructor defaults (55.0 tank, 40.0 buffer, 22.0 slab, 21.0 either
-#: floor, 5.0 outdoor) and a field is overwritten only when its entity read
-#: OK, so without this map nothing downstream can tell a measurement from a
-#: default that has never moved (#282).
+#: floor, 5.0 outdoor), and a field an entity did not read keeps one or takes
+#: a stand-in (``house_level``, ``tank_levels``): without this map nothing
+#: downstream can tell a measurement from either (#282).
 READING_SOURCES: dict[str, str] = {
     # The indoor thermometer is the upper zone, by the two-zone convention
     # `_update_current_state` states and applies.
@@ -2540,13 +2541,7 @@ def _seed_store(
     trajectory_attr: str,
     now: datetime,
 ) -> float | None:
-    """A tank's level for this cycle: the probe, else the plan's own estimate.
-
-    One seed path for every store (R10-BUFFER-OPENLOOP, D12-s1-01): an ok
-    reading wins; without one the previous plan's ``trajectory_attr`` at the
-    step covering ``now``; ``None`` when neither exists, and the caller then
-    leaves its field as it is rather than fabricate a level.
-    """
+    """A store's level, one seed path for each (R10-BUFFER-OPENLOOP): the probe, else the plan's own."""
     return reading.value if reading.ok else _open_loop_plan_value(result, trajectory_attr, now)
 
 
@@ -2560,8 +2555,7 @@ def combi_tank_seed(
 
     One node, so one seed for both fields: the buffer probe, else the hot water
     probe (the same water), else the previous plan's buffer trajectory, which
-    equals its DHW trajectory in combi. ``_seed_store`` over the DHW reading is
-    that last pair, so the seed path stays the one primitive.
+    equals its DHW trajectory in combi.
     """
     return buffer.value if buffer.ok else _seed_store(dhw, result, "buffer_temp_trajectory", now)
 
@@ -2575,8 +2569,6 @@ def tank_levels(
 ) -> tuple[float | None, float | None]:
     """This cycle's (hot water, buffer) levels; ``None`` leaves a field as it is.
 
-    Without an ok reading a tank is seeded from the previous plan's own
-    trajectory (open-loop propagation); no reading and no plan gives ``None``.
     A combi store is one node, so both carry its one level (carry 6: a measured
     tank wherever either probe reads it); otherwise each tank seeds alone.
     """
@@ -2589,6 +2581,15 @@ def tank_levels(
     )
 
 
+def house_level(indoor: InputReading, readings: Sequence[rooms.RoomReading], result: OptimizationResult | None,
+                two_zone: bool, now: datetime, held_c: float) -> float:
+    """The indoor reading, else ``rooms.house_c`` over the plan's trajectory of the sensor, else ``held_c``."""
+    if indoor.ok and indoor.value is not None:
+        return indoor.value
+    planned_c = _open_loop_plan_value(result, "upper_temp_trajectory" if two_zone else "room_temp_trajectory", now)
+    return rooms.house_c(readings, two_zone, held_c if planned_c is None else planned_c)
+
+
 def _diagnose_payload(coord: "HeatPumpOptimizerCoordinator") -> tuple[Any, ...]:
     """Picklable diagnose args; the coordinator itself is not picklable."""
     record = coord._last_interval_record
@@ -4142,11 +4143,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             defrosting=self._pump_signals.defrosting,
             opt_config=ctx._opt_config,
             draw=self._accuracy.draw,
-            disinfecting=getattr(
-                getattr(self._legionella, "disinfect", None), "memo", None
-            )
-            is True,
+            disinfecting=self._legionella.disinfect.memo is True,
             outdoor_c=frost_hold.outdoor_reading(self._input_health, lambda: forecast_outdoor_now(self._weather_forecast, dt_util.now()), ctx._config),
+            house_measured=self._reading_ok(CONF_INDOOR_TEMP_ENTITY)
+            or rooms.measured_c(rooms.readings_of(self), ctx._thermal_params.two_zone_enabled) is not None,
         )
 
     def diagnostics_state(self) -> CoordinatorDiagnostics:
@@ -5608,6 +5608,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # sample does not poison the following one with a stale baseline.
         self._last_house_sample = replace(_ctx_of(self)._current_state)
         self._last_house_sample_time = now
+        rooms.advance(self, _ctx_of(self)._thermal_params.two_zone_enabled)  # with the baseline, F1
         if previous_state is None or previous_time is None or power is None:
             return None
         dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
@@ -5642,7 +5643,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         observed = ctx._current_state.room_temperature
         # #2508: no room entity is the raw freeze, so it ranks before the
         # ventilation pass-through below and leaves no counter span clean.
-        raw = learner_room_unread(ctx._config) or self._learning_frozen(
+        raw = learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) or self._learning_frozen(
             CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
             sample=learning_freeze.Sample.SPACE_HEAT, evidence=_space_evidence(self, self._commanded_split()))
         heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, raw)
@@ -6491,10 +6492,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         prior = ctx._current_state
         state = replace(prior)
         indoor = reader.read(CONF_INDOOR_TEMP_ENTITY)
-        if indoor.ok:
-            state.room_temperature = indoor.value
-            # For two-zone: indoor sensor is typically upper floor
-            state.upper_floor_temperature = indoor.value
+        rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
+        # For two-zone: indoor sensor is typically upper floor
+        state.room_temperature = state.upper_floor_temperature = house_level(
+            indoor, rooms.readings_of(self), self._optimization_result,
+            _ctx_of(self)._thermal_params.two_zone_enabled, dt_util.now(), state.room_temperature)
 
         outdoor = reader.read(CONF_OUTDOOR_TEMP_ENTITY)
         if outdoor.ok:
@@ -6597,7 +6599,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             state.wood_tank_temperature = None
         _ctx_of(self).publish(self, state)
 
-        rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
 
         # The four heat-pump signals (v5.3.0), read through the same reader
         # as everything else, so all four appear in this cycle's health with
@@ -8992,12 +8993,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # An away setback sits deliberately below the normal floor this
         # tracker reads (the lowered floor lives only inside the solve's
         # snapshot/unwind envelope), so every vacation, and its recovery,
-        # would read as a comfort miss and wipe the learned bias: the
-        # comfort kind's own reasons. Same for a tripped window detector, a
-        # stale sensor or none (#2508: room and upper zone are 21.0 C
-        # defaults): not the curve's doing. No evidence on such days.
+        # would read as a comfort miss and wipe the learned bias: the comfort kind's own reasons. Same for
+        # a tripped window detector, a stale indoor sensor or none bar a whole room list (#2508): no evidence.
         if (self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.COMFORT)
-                or learner_room_unread(ctx._config)) is not None:
+                or learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled))) is not None:
             return
         hour = now.hour + now.minute / 60.0
         try:
@@ -9387,8 +9386,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # exists. Old snapshots still carrying the key are simply ignored.
 
     def _inputs_unhealthy(self) -> str | None:
-        """Why the snapshot inputs are unhealthy this tick, or ``None``."""
-        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY)
+        """Why the snapshot inputs are unhealthy this tick, or ``None``; a room list standing in for the indoor sensor is that sensor."""
+        room = learner_room_unread((ctx := _ctx_of(self))._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled))
+        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY) or (room if room == ROOMS_PARTIAL_FREEZE else None)
 
     async def _async_watch_learning_drift(self) -> None:
         """The #42 heartbeat: weekly snapshot, daily bias check, rollback."""
@@ -9775,11 +9775,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # measured temperature the one-step sample below uses. The window
         # is the sampling cadence itself — score only on the default
         # half-hour and every bucket whose lead is not a multiple of a
-        # coarser configured interval starves forever. A stale, frozen or
-        # unconfigured (#2508: the 21.0 C default) indoor sensor scores no
-        # room: none is a measurement, and an EWMA poisoned persists weeks.
+        # coarser configured interval starves forever. A stale, frozen or unconfigured indoor sensor bar a
+        # whole room list (#2508) scores no room: none is its measurement; an EWMA poisoned persists weeks.
         interval_h = ctx._config.optimization_interval / 60.0
-        actual_now = None if learner_room_unread(ctx._config) else ctx._current_state.room_temperature
+        actual_now = None if learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) else ctx._current_state.room_temperature
         indoor_frozen = self._learning_frozen(CONF_INDOOR_TEMP_ENTITY)
         if actual_now is not None and indoor_frozen is None:
             self._accuracy.score_lead_predictions(
@@ -9980,7 +9979,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         self._accuracy.note_promise(  # R9-UX-6: the day-ahead replay's promise, on the draw the pump takes
             solve_time, dt_h, trajectory, space, result.dhw_power_schedule, result.prices,
         )
-        for lead in LEAD_BUCKETS:
+        partial = learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) == ROOMS_PARTIAL_FREEZE
+        for lead in () if partial else LEAD_BUCKETS:  # no lead promise from a house a partial room list set
             idx = int(round(lead / dt_h))
             if 0 < idx < len(trajectory):
                 self._accuracy.note_lead_prediction(
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 9795233990..3f052c938c 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.4"
+  "version": "10.2.5"
 }
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index 75d2c5c105..671aaa67e4 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -367,6 +367,12 @@ class ArbiterInputs:
     draw: Any = None
     #: The outdoor reading the frost hold judges, °C (``frost_hold.outdoor_reading``); ``None`` is none.
     outdoor_c: float | None = None
+    #: ``state.room_temperature`` is measured, not ``coordinator.house_level``'s stand-in.
+    house_measured: bool = True
+
+    def room_c(self) -> float | None:
+        """The room the rails judge, °C; ``None`` is unknown, as a stand-in is (R11-D12-no-indoor-house)."""
+        return getattr(self.state, "room_temperature", None) if self.house_measured else None
 
 
 _NIGHT_SLOTS = tuple(_NIGHT_KEYS)
@@ -1449,22 +1455,19 @@ def _without_block(coord: Any, duty: str | None, now: datetime) -> str | None:
 
 
 def block_cold_lease(inp: ArbiterInputs, now: datetime, room_k: float = 0.0, outdoor_k: float = 0.0) -> bool:
-    """Whether the cold rail would hand space heat back.
-
-    Outdoor below :data:`COLD_RAIL_C` and the room below the plan's
-    temperature for this step — the pair :func:`_leased` consults, without
-    the lease timer. An unknown room or plan while it is that cold counts,
-    so a block cannot keep space heat off on a missing reading. The ``_k``
-    margins raise both: the resume test of ``boost.hold_off``.
-    """
+    """Whether the cold rail would hand space heat back: outdoor below :data:`COLD_RAIL_C`
+    and :func:`_below_plan`, without :func:`_leased`'s timer, so a block cannot keep space heat off on a missing reading.
+    The ``_k`` margins raise both: the resume test of ``boost.hold_off``."""
     outdoor = getattr(inp.state, "outdoor_temperature", None)
     if outdoor is None or float(outdoor) >= COLD_RAIL_C + outdoor_k:
         return False
-    room = getattr(inp.state, "room_temperature", None)
-    planned = _planned_room(None if inp.plan_stale else inp.plan, now)
-    if room is None or planned is None:
-        return True
-    return float(room) < float(planned) + room_k
+    return _below_plan(inp, None if inp.plan_stale else inp.plan, now, room_k)
+
+
+def _below_plan(inp: ArbiterInputs, plan: Any, now: datetime, room_k: float = 0.0) -> bool:
+    """The room under ``plan``'s set-point plus ``room_k`` for this step; an unknown room or plan counts as under."""
+    room, planned = inp.room_c(), _planned_room(plan, now)
+    return room is None or planned is None or float(room) < float(planned) + room_k
 
 
 def ran_kw(inp: ArbiterInputs) -> float:
@@ -1493,10 +1496,7 @@ def _leased(inp: ArbiterInputs, held: ArbiterState, duty: str | None, now: datet
     cap = COLD_LEASE_MINUTES if cold else LEASE_MINUTES
     if now - held.dhw_since <= timedelta(minutes=cap):
         return duty
-    room = getattr(inp.state, "room_temperature", None)
-    planned = _planned_room(inp.plan, now)
-    warm = room is not None and planned is not None and float(room) >= float(planned)
-    return duty if warm else None
+    return None if _below_plan(inp, inp.plan, now) else duty
 
 
 def _differs(slot: str, observed: Any, value: Any) -> bool:
@@ -1695,7 +1695,7 @@ def _report_write(
     duty_ledger.note_write(held, now, slot, str(_slot_entity(inp.config, slot)), mode, reason)
     target = pump_mode.SINGLE_DUTY.get(mode)
     if command is not None and target is not None and inp.plan is not None:
-        room, tank = getattr(inp.state, "room_temperature", None), getattr(inp.state, "dhw_temperature", None)
+        room, tank = inp.room_c(), getattr(inp.state, "dhw_temperature", None)  # a stand-in house is no demand
         planned = _planned_room(inp.plan, now)
         context = replace(
             context,
diff --git a/custom_components/heatpump_optimizer/rooms.py b/custom_components/heatpump_optimizer/rooms.py
index 1720a019e7..2e30341f1d 100644
--- a/custom_components/heatpump_optimizer/rooms.py
+++ b/custom_components/heatpump_optimizer/rooms.py
@@ -10,8 +10,8 @@ Phase 2 adds the floor lift: a room short of its own target raises the
 solve's comfort floor, through the margin array the solver already takes, by
 no more than the house's own band (:func:`resolve`, :func:`floor_limits`).
 
-Module state: two per-coordinator side tables, the last cycle's readings and
-the lift the last solve was given, ``boost.py``'s ``WeakKeyDictionary``
+Module state: three per-coordinator side tables, the last cycle's readings,
+whether the list was whole at the fabric baseline, and the lift the last solve was given, ``boost.py``'s ``WeakKeyDictionary``
 pattern, so the coordinator gains no attribute. A room reading never enters ``InputHealth``: one dead thermostat
 among twenty is this list's to report, as a dropped room, and never an input
 problem or a stale input.
@@ -91,6 +91,26 @@ def summarize(readings: Sequence[RoomReading]) -> RoomSummary | None:
     )
 
 
+def house_c(readings: Sequence[RoomReading], two_zone: bool, fallback_c: float) -> float:
+    """The house's temperature where no indoor thermometer reads, degC
+    (R11-D12-no-indoor-house).
+
+    The summary's mean. Under the quorum, with no list, or on a two-zone
+    model, ``fallback_c``: the previous plan's own value for now (as a tank
+    without a probe is seeded), else the value held. A two-zone house is its
+    upper floor, and the list does not say which floor a room is on
+    (:func:`gate`'s ``two_zone``).
+    """
+    measured = measured_c(readings, two_zone)
+    return fallback_c if measured is None else measured
+
+
+def measured_c(readings: Sequence[RoomReading], two_zone: bool) -> float | None:
+    """The summary's mean, degC; None under the quorum, with no list, or on a two-zone model."""
+    summary = None if two_zone else summarize(readings)
+    return None if summary is None else summary.mean_c
+
+
 _READINGS: WeakKeyDictionary[Any, tuple[RoomReading, ...]] = WeakKeyDictionary()
 
 
@@ -104,6 +124,39 @@ def readings_of(owner: Any) -> tuple[RoomReading, ...]:
     return _READINGS.get(owner, ())
 
 
+def whole_c(readings: Sequence[RoomReading], two_zone: bool) -> float | None:
+    """The whole list's mean, degC: the learners' evidence where no indoor
+    thermometer reads (R11-D12-no-indoor-learners). None with no list, on a
+    two-zone model (:func:`house_c`), or while any room is unusable: a mean
+    over the rooms that read moves when one drops out, with no heat behind it."""
+    temps = [usable_c(r) for r in readings]
+    if two_zone or not temps or None in temps:
+        return None
+    return sum(t for t in temps if t is not None) / len(temps)
+
+
+#: Per owner, whether the list was whole at the open interval's baseline and
+#: at the one after it, which :func:`advance` moves beside the fabric baseline.
+_WHOLE: WeakKeyDictionary[Any, tuple[bool, bool]] = WeakKeyDictionary()
+
+
+def advance(owner: Any, two_zone: bool) -> None:
+    """Move ``owner``'s baseline bit with its fabric baseline: the interval
+    now closing opened at the previous bit. The first, with no baseline before
+    it, opens at this one: nothing replays from no baseline."""
+    now = whole_c(readings_of(owner), two_zone) is not None
+    _WHOLE[owner] = (_WHOLE.get(owner, (now, now))[1], now)
+
+
+def whole_since(owner: Any, two_zone: bool) -> bool | None:
+    """Whether ``owner``'s list is whole now and was at the closing
+    interval's opening; None where it cannot be (no list, two-zone)."""
+    readings = readings_of(owner)
+    if two_zone or not readings:
+        return None
+    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]
+
+
 def published(readings: Sequence[RoomReading], lift: HeldLift | None = None) -> RoomsView:
     """The payload's ``rooms`` block; no key at all with no list, so an
     install that configures none publishes exactly what it did before.
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index cd334fe61f..9e0e75a467 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -711,10 +711,10 @@ class CurrentCOPSensor(HeatPumpOptimizerSensorBase):
 class IndoorTempSensor(_PayloadNumberMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase):
     """Indoor temperature — unavailable while the thermometer does not read.
 
-    The coordinator still writes ``ThermalState.room_temperature``'s 21.0 °C
-    constructor default into the payload when no indoor entity is configured
-    (A3(e)). Publishing that number as an available temperature sensor is
-    indistinguishable from a room that really is at 21.0 °C. Availability
+    Without the reading the coordinator writes ``coordinator.house_level``'s
+    stand-in into the payload -- the room list's mean, the plan's own
+    trajectory or ``ThermalState``'s 21.0 °C default (A3(e)) -- which is not
+    this thermometer's reading, so it is not published as one. Availability
     follows the same ``reading_ok`` key as the upper-floor sensor: both are
     the indoor thermometer.
     """
@@ -1073,8 +1073,8 @@ class UpperFloorTempSensor(_PayloadNumberMixin, _MeasuredTemperatureMixin, HeatP
     """The upper zone's temperature — which is the indoor thermometer.
 
     There is no separate upper-floor input. The coordinator sets
-    ``upper_floor_temperature = indoor.value`` in the same branch that sets
-    ``room_temperature``, on the integration's stated two-zone convention
+    ``upper_floor_temperature`` to the value it sets ``room_temperature`` to
+    (``coordinator.house_level``), on the integration's stated two-zone convention
     that the indoor sensor is the upper floor, and no ``UPPER_FLOOR_TEMP``
     configuration key exists anywhere in the package. So this entity has
     always published, to the last decimal, the value Indoor Temperature
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 50b19b3a39..04d54e7822 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -1605,12 +1605,13 @@ def levels_clamped(config: Any) -> bool:
 UNMETERED_POWER_FREEZE = "unmetered_power"
 
 #: Freeze reason when the house-heat-loss learner has no observed room
-#: (#2508): the indoor temperature entity is not configured, so
-#: ``ThermalState.room_temperature`` is still its 21.0 C constructor default.
+#: (#2508): the indoor temperature entity is not configured.
 INDOOR_UNCONFIGURED_FREEZE = f"not_configured:{const.CONF_INDOOR_TEMP_ENTITY}"
+#: ... and, with a room list, while a room is unusable at either end of the interval.
+ROOMS_PARTIAL_FREEZE = "rooms_partial"
 
 
-def learner_room_unread(config: Any) -> str | None:
+def learner_room_unread(config: Any, rooms_whole: bool | None = None) -> str | None:
     """The house-learner freeze when no indoor temperature entity is configured.
 
     ``_learning_frozen`` passes an unconfigured slot on purpose, and must: an
@@ -1618,25 +1619,22 @@ def learner_room_unread(config: Any) -> str | None:
     and the slots it protects there (power, outdoor, thermal power) are
     regressors the replay can do without. The house heat-loss learner's
     observed variable IS the room, so its absence removes the measurement
-    rather than one term of it -- ``_update_current_state`` writes
-    ``room_temperature`` only under ``if indoor.ok``, leaving the constructor
-    default to be replayed and compared as if it had been read. A configured
-    slot is left to ``_learning_frozen``, which freezes on any unusable
-    reading of it.
+    rather than one term of it, bar ``rooms_whole`` (``rooms.whole_since``:
+    the list's whole mean, ``room_temperature``, at both ends of the interval;
+    None with no list, two-zone, or a caller not reading it, ``sysid``). A
+    configured slot is left to ``_learning_frozen``, which freezes on any
+    unusable reading of it.
 
     ``None`` is "no configuration to inspect", not "empty configuration": a
     caller that cannot see the entry answers ``None`` rather than inventing a
     freeze, so a host modelling only the fields a seam reads (the sysid
     harness) is not silently frozen.
     """
-    if config is None:
+    if config is None or (config or {}).get(const.CONF_INDOOR_TEMP_ENTITY):
         return None
-    cfg = config or {}
-    return (
-        INDOOR_UNCONFIGURED_FREEZE
-        if not cfg.get(const.CONF_INDOOR_TEMP_ENTITY)
-        else None
-    )
+    if rooms_whole is None:
+        return INDOOR_UNCONFIGURED_FREEZE
+    return None if rooms_whole else ROOMS_PARTIAL_FREEZE
 
 
 def learner_unmetered(config: Any) -> str | None:
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index f27770c6d3..fd47cb6c0c 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.4";
+const CARD_VERSION = "10.2.5";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/harnesses/r10_seat_selftests_mutants.py b/dev/audit/harnesses/r10_seat_selftests_mutants.py
index 746df5646f..5df40c08da 100644
--- a/dev/audit/harnesses/r10_seat_selftests_mutants.py
+++ b/dev/audit/harnesses/r10_seat_selftests_mutants.py
@@ -71,8 +71,8 @@ MUTANTS = [
     # re-dispatches without moving, and refuses a stub with no pin.
     ("cloud_dispatch-1", "cloud_dispatch.py", "pin=_snapshot(repo_dir, ref, prompt))",
      'pin=_tip(repo_dir, ref) or "0" * 40)'),
-    ("cloud_dispatch-2", "cloud_dispatch.py", 'nonce) + " " + FOOTER_BAN + "\\n"\n            f"Your full brief',
-     'nonce) + "\\n"\n            f"Your full brief'),
+    ("cloud_dispatch-2", "cloud_dispatch.py", "return (_role_block(role) + _seat_line(role, repo, pr, head, topic, nonce)",
+     "return (_seat_line(role, repo, pr, head, topic, nonce)"),
     ("cloud_dispatch-3", "cloud_dispatch.py", "            return parent[0]\n", "            pass\n"),
     ("cloud_dispatch-4", "cloud_dispatch.py", "if publish_ref and not is_head(pin):", "if False:"),
     # r10-flow-design-stages-p2 B: a group's carries reach its PROMPT.md.
diff --git a/dev/audit/harnesses/r11_dhw_seeds_sweep.py b/dev/audit/harnesses/r11_dhw_seeds_sweep.py
new file mode 100644
index 0000000000..64d192820d
--- /dev/null
+++ b/dev/audit/harnesses/r11_dhw_seeds_sweep.py
@@ -0,0 +1,143 @@
+#!/usr/bin/env python3
+"""R11-REINTAKE-dhw-seeds (D0-s1-01): the DHW path's space seed set, swept over every DHW cell of round 11's D0-s1.
+
+WHY IT EXISTS. ``HeatPumpOptimizer._solve_space`` anchors the DHW path's
+first space multi-start on the smooth price guess, where the space-only path
+anchors on the reference thermostat's demand. Every candidate seed set of
+PR #4174 (variants B, A, C, D, m-q) was measured with this sweep and none
+both closed the finder's cells and stayed inside main's five-start work, so
+main's set stands. A later change to that seed set runs it at its checkout
+and at its merge base and diffs the two.
+
+  cells    every cell of dev/audit/rounds/round11/D0/s1/cells.py whose arm
+           solves with hot water (dhw-6h, dhw-24h, dhw-48h, twozone-dhw-24h,
+           pinned-dhw-24h, wood-coil, coord_dhw, coord_all_features: 64 cells).
+           Per cell, one ROW line: ncand0, the candidates of the first
+           ``optimizer:_multi_start_minimize`` call; f0, that call's objective
+           at the x it returns; gap0, f0 less race.py's recorded best feasible
+           challenger for that call (out/<cell>.json, baseline 92d38ecb, equal
+           at main 0718b3c629 to every printed digit for the finder's cells);
+           obj, the shipped OptimizationResult.objective_value; cpu, the
+           process seconds of the cell's solve (provisional: shared box).
+  fixtures the golden fixtures env_drift.py names as moved, each solved by
+           tests/golden.py's capture: one OBJ line, the objective_value of
+           every optimize() call the capture makes.
+
+Count key: the shipped objective_value and the first call's objective at the
+x production returns, never an input attribute. Compare two runs with
+``cmp`` (prints per-cell deltas and the up/down/same counts; a delta under
+1e-6 counts as same).
+
+Run:   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cells [substring] > head.txt
+       PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py fixtures away_setback,horizon_48h
+       python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cmp base.txt head.txt
+Null control: the same command at the merge base (git worktree), whose rows
+the head's are diffed against; a DHW-off cell is not in the sweep because
+the DHW-off path's starts are byte-identical (env_drift.py --all).
+Writes nothing.
+"""
+import os
+
+for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
+    os.environ.setdefault(_v, "1")
+
+import json
+import sys
+import time
+from pathlib import Path
+
+
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+ROOT = repo_root(__file__)
+D0S1 = ROOT / "dev/audit/rounds/round11/D0/s1"
+DHW_ARMS = ("dhw-6h", "dhw-24h", "dhw-48h", "twozone-dhw-24h", "pinned-dhw-24h", "wood-coil",
+            "coord_dhw", "coord_all_features")
+
+
+def cells(flt: str) -> None:
+    sys.path[:0] = [str(D0S1)]
+    import cells as cellmod
+    import race
+
+    for cell in cellmod.cells():
+        if cell.split("/")[2] not in DHW_ARMS or flt not in cell:
+            continue
+        rec = json.loads((D0S1 / "out" / (cell.replace("/", "__") + ".json")).read_text())["calls"][0]
+        t = time.process_time()
+        cap, _, res = race.capture_cell(cell)
+        cpu = time.process_time() - t
+        call = cap.calls[0]
+        f0 = race.fval(call, call["x"])
+        gap = f0 - rec["f_best"] if "f_best" in rec else float("nan")
+        print(f"ROW {cell} ncand0={len(call['candidates'])} f0={f0:.6f} gap0={gap:.6f} "
+              f"obj={res.objective_value:.6f} cpu={cpu:.1f}", flush=True)
+
+
+def fixtures(names: str) -> None:
+    sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
+    import golden
+    from heatpump_optimizer import optimizer as om
+
+    seen = []
+    orig = om.HeatPumpOptimizer.optimize
+
+    def rec(self, *a, **k):
+        r = orig(self, *a, **k)
+        seen.append(r)
+        return r
+
+    om.HeatPumpOptimizer.optimize = rec
+    for name in names.split(","):
+        seen.clear()
+        golden.capture(name, golden.SCENARIOS[name])
+        print(f"OBJ {name} " + " ".join(f"{r.objective_value:.6f}" for r in seen), flush=True)
+
+
+def load(path: str) -> dict[str, dict[str, str]]:
+    out = {}
+    for line in Path(path).read_text().splitlines():
+        if line.startswith("ROW "):
+            parts = line.split()
+            out[parts[1]] = dict(x.split("=", 1) for x in parts[2:])
+    return out
+
+
+def cmp(base: str, head: str) -> None:
+    a, b = load(base), load(head)
+    rows = [(k, float(a[k]["obj"]), float(b[k]["obj"]), float(a[k]["cpu"]), float(b[k]["cpu"]))
+            for k in a if k in b]
+    for k, o0, o1, _, _ in rows:
+        print(f"{k:55s} n {a[k]['ncand0']}->{b[k]['ncand0']} gap0 {float(a[k]['gap0']):+.4f}->"
+              f"{float(b[k]['gap0']):+.4f} obj {o0:.4f}->{o1:.4f} d={o1 - o0:+.4f}")
+    d = [o1 - o0 for _, o0, o1, _, _ in rows]
+    print(f"RESULT cells={len(d)} count")
+    print(f"RESULT obj_down={sum(x < -1e-6 for x in d)} count")
+    print(f"RESULT obj_up={sum(x > 1e-6 for x in d)} count")
+    print(f"RESULT obj_same={sum(abs(x) <= 1e-6 for x in d)} count")
+    print(f"RESULT sum_dobj={sum(d):+.4f} objective")
+    print(f"RESULT cpu_base={sum(r[3] for r in rows):.1f} s provisional")
+    print(f"RESULT cpu_head={sum(r[4] for r in rows):.1f} s provisional")
+
+
+if __name__ == "__main__":
+    mode = sys.argv[1] if len(sys.argv) > 1 else "cells"
+    if mode == "cells":
+        cells(sys.argv[2] if len(sys.argv) > 2 else "")
+    elif mode == "fixtures":
+        fixtures(sys.argv[2])
+    elif mode == "cmp":
+        cmp(sys.argv[2], sys.argv[3])
+    else:
+        sys.exit(f"unknown mode {mode}")
diff --git a/dev/audit/harnesses/r11_no_indoor_learners.py b/dev/audit/harnesses/r11_no_indoor_learners.py
new file mode 100644
index 0000000000..bac52b56f3
--- /dev/null
+++ b/dev/audit/harnesses/r11_no_indoor_learners.py
@@ -0,0 +1,157 @@
+"""R11-D12-no-indoor-learners: what the learners take as evidence with no indoor sensor.
+
+    PYTHONPATH=tests/hastub:tests:. python3 dev/audit/harnesses/r11_no_indoor_learners.py
+
+Part 1 is the designer's probe (design/r11-d12-no-indoor-learners ec9e6994aa,
+design.md Appendix, revisions 1 and 2), over the real ``rooms``, the house
+learner's fold and residual guard, ``AccuracyTracker`` and ``SnapshotRing``.
+It measures candidate rules, not the tree, so it reads alike at both ends:
+H = ``rooms.house_c`` (half quorum), F = the whole list usable, else no
+evidence, P = the plan stand-in.
+
+Part 2 is the companion applying the tree's own rule to the probe's list
+cases: a live coordinator with no indoor entity, one 0.5 h dark interval whose
+list read the case's opening set at its baseline and its closing set now, the
+rooms 21 C about the probe's offsets, 0.1 K cooler at the close, the house the
+list's ``house_c`` mean at each end (17 C at the stand-in's fallback). Per
+case: house heat-loss folds, the freeze recorded, a curve day recorded, the
+one-step sample's measured temperature, a lead promise scored. The indoor
+install is the null control. At the merge base every no-indoor case learns
+nothing (not_configured); at the head a whole list learns and every other
+case reads rooms_partial.
+"""
+from __future__ import annotations
+
+import asyncio
+from dataclasses import replace
+from datetime import datetime, timedelta, timezone
+
+from harness import FakeEntry, FakeHass
+from homeassistant.util import dt as dt_util
+
+from custom_components.heatpump_optimizer import coordinator as cm
+from custom_components.heatpump_optimizer import rooms
+from custom_components.heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
+from custom_components.heatpump_optimizer.coordinator import HOUSE_LOSS_MAX_RESIDUAL, _loss_residual_rejected
+from custom_components.heatpump_optimizer.curve_learning import worst_zone_margin_k
+from custom_components.heatpump_optimizer.fabric_learning import HOUSE_LOSS_MAX_STEP, fold_house_heat_loss
+from custom_components.heatpump_optimizer.snapshots import SnapshotRing
+from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalState
+
+
+def room_list(n, read, offsets, shift=0.0):
+    return [rooms.RoomReading(f"sensor.r{i}", 20.0 + shift + offsets[i],
+                              problem=None if i in read else "unavailable") for i in range(n)]
+
+
+def full(readings):
+    s = rooms.summarize(readings)
+    return None if s is None or s.valid_count != len(readings) else s.mean_c
+
+
+def rule(name, readings, plan_c):
+    if name == "H":
+        return rooms.house_c(readings, False, plan_c)
+    if name == "F":
+        return full(readings)
+    return plan_c
+
+
+p = ThermalParameters()
+DT, DTH = 15.0, 0.5
+offs20 = [-1.5 + 3.0 * i / 19 for i in range(20)]
+CASES = {  # name: (n, read at interval start, read at end, offsets)
+    "one room, read": (1, {0}, {0}, [0.0]),
+    "one room, unread (no quorum)": (1, set(), set(), [0.0]),
+    "20 rooms, all read": (20, set(range(20)), set(range(20)), offs20),
+    "20 rooms, 11 read, same set": (20, set(range(9, 20)), set(range(9, 20)), offs20),
+    "20 rooms, all read then 19 (coldest drops)": (20, set(range(0, 20)), set(range(1, 20)), offs20),
+    "20 rooms, 9 read (no quorum)": (20, set(range(11, 20)), set(range(11, 20)), offs20),
+    "2 rooms, 1 read (quorum, flips)": (2, {0}, {1}, [-1.0, 1.0]),
+}
+print("== part 1: the designer's probe (candidate rules)")
+print(f"HOUSE_LOSS_MAX_RESIDUAL={HOUSE_LOSS_MAX_RESIDUAL} HOUSE_LOSS_MAX_STEP={HOUSE_LOSS_MAX_STEP}")
+print("case | rule | residual K | rejected | scale after one fold from 1.0")
+for truth in (0.0, -0.3):
+    print(f"-- the house ends {truth:+.1f} K off the plan's prediction (the learning signal)")
+    for case, (n, r0, r1, offs) in CASES.items():
+        a, b = room_list(n, r0, offs), room_list(n, r1, offs, truth)
+        for name in "HFP":
+            e0, e1 = rule(name, a, 20.0), rule(name, b, 20.0)
+            if e0 is None or e1 is None:
+                print(f"{case} | {name} | none | - | 1.0 (no evidence)")
+                continue
+            res = e1 - e0  # the house exactly as predicted: any residual is the evidence's
+            rej = _loss_residual_rejected(res, "probe")
+            fold = None if rej else fold_house_heat_loss(1.0, p, res, DT, DTH)
+            print(f"{case} | {name} | {res:+.3f} | {rej} | {('%.4f' % fold[1]) if fold else '-'}")
+
+t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
+print("lead | rule | sigma after 48 scores (true |err| 0.6)")
+for name in "HFP":
+    acc = AccuracyTracker()
+    for k in range(48):
+        when = t0 + timedelta(hours=k)
+        acc.note_lead_prediction(when, 3.0, 21.0)
+        acc.score_lead_predictions(when, {"H": 20.4, "F": 20.4, "P": 21.0}[name], window_hours=0.5)
+    print(f"lead | {name} | {acc.sigma(3.0):.3f}")
+print("curve | rule | margin K (floor 20.0)")
+for name, v in (("indoor (null control)", 20.2), ("H/F rooms mean", 20.2), ("P plan stand-in", 20.5)):
+    print(f"curve | {name} | {worst_zone_margin_k((v, v, v), 20.0):+.2f}")
+print("drift | rule | bias | alarm day | rollback justified | trust")
+for name, actual in (("today (None)", None), ("F rooms mean", 20.4), ("P plan stand-in", 21.0)):
+    acc, ring, day_alarm = AccuracyTracker(), SnapshotRing(), None
+    for d in range(6):
+        for k in range(48):
+            acc.record(AccuracySample(when=t0 + timedelta(days=d, minutes=30 * k), predicted_power_kw=None,
+                                      actual_power_kw=None, predicted_temp=21.0, actual_temp=actual))
+        if ring.observe_bias(t0 + timedelta(days=d, hours=23), acc.temperature_bias(), True) and ring.alarmed:
+            day_alarm = d + 1
+    print(f"drift | {name} | {acc.temperature_bias()} | {day_alarm} | {ring.auto_rollback_justified} | {acc.trust():.2f}")
+
+# -- part 2: the tree's own rule on the same cases ----------------------------
+T1 = datetime(2026, 2, 1, 3, 0, 0, tzinfo=timezone.utc)  # dark: the house learner replays dark intervals only
+STATE = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
+                     slab_temperature=27.0, outdoor_temperature=-5.0)
+DATA = {"tibber_token": "x", "weather_entity": "weather.home", "outdoor_temp_entity": "sensor.outdoor",
+        "curve_learning_enabled": True}
+
+
+def at(when, call):
+    dt_util.freeze(when)
+    try:
+        return call()
+    finally:
+        dt_util.freeze(None)
+
+
+def drive(opening, closing, indoor):
+    """One interval of a live coordinator; what each learner took from it."""
+    cfg = dict(DATA, **({"indoor_temp_entity": "sensor.indoor"} if indoor else {}))
+    if closing:
+        cfg["room_temperature_entities"] = [r.entity_id for r in closing]
+    c = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
+    c._current_state = replace(STATE, room_temperature=21.0 if indoor else rooms.house_c(opening, False, 17.0))
+    rooms.record(c, opening)
+    at(T1 - timedelta(hours=0.5), c._close_fabric_interval)
+    rooms.record(c, closing)
+    house = 20.9 if indoor else rooms.house_c(closing, False, 17.0)
+    c._current_state = replace(STATE, room_temperature=house, upper_floor_temperature=house)
+    c._current_action, c._mode = {"power": 2.0}, cm.MODE_AUTO
+    at(T1, lambda: c._track_curve_comfort(T1))
+    c._accuracy.note_lead_prediction(T1, 3.0, house + 0.6)
+    c._pending_prediction = {"when": T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
+    at(T1, c._record_accuracy)
+    interval = at(T1, c._close_fabric_interval)
+    at(T1, lambda: asyncio.run(c._async_learn_house_heat_loss(interval)))
+    sample = c._accuracy.samples[-1].actual_temp if c._accuracy.samples else None
+    return (c._house_heat_loss_samples, c._learner_freezes.last, c._curve_day_worst is not None,
+            None if sample is None else round(sample, 3), not c._accuracy.lead_pending)
+
+
+print("== part 2: the tree's rule on the same list cases (no indoor entity, house = house_c)")
+print("case | folds | freeze | curve day | sample actual | lead scored")
+print(f"indoor (null control) | {' | '.join(map(str, drive([], [], True)))}")
+for case, (n, r0, r1, offs) in CASES.items():
+    opening, closing = room_list(n, r0, offs, 1.0), room_list(n, r1, offs, 0.9)
+    print(f"{case} | {' | '.join(map(str, drive(opening, closing, False)))}")
diff --git a/dev/audit/harnesses/r11_prompt_cache_prefix.py b/dev/audit/harnesses/r11_prompt_cache_prefix.py
new file mode 100644
index 0000000000..1b93c94d12
--- /dev/null
+++ b/dev/audit/harnesses/r11_prompt_cache_prefix.py
@@ -0,0 +1,67 @@
+#!/usr/bin/env python3
+"""R11-PROMPT-CACHE: the shared-prefix length, in bytes, of two rendered seats of one role.
+
+    python3 -I dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>
+
+Loads <checkout>/tools/audit/seat/cloud_dispatch.py (any revision: it calls `render`
+alone) and renders two reviewers and two fixers whose every seat input differs (repo,
+PR, head, nonce, topic, brief, model, environment), each as the whole prompt (the flag
+path's event) and as the published stub (the event a fired seat opens with). A prompt
+cache prefix is shared only while the request text is byte-identical from its start,
+so the figure is the count of leading UTF-8 bytes the two events share.
+
+The null control is printed beside every pair: the same seat rendered twice shares its
+whole length, so a measurement that could not tell two seats apart would print a
+`shared` equal to `whole`.
+"""
+from __future__ import annotations
+
+import argparse
+import importlib.util
+import sys
+from pathlib import Path
+
+HEADS = ("0123456789abcdef" * 2 + "01234567", "fedcba9876543210" * 2 + "fedcba98")
+SEATS = (dict(env_id="env_x", model="opus", repo="owner/name", pr="7", topic="t-1", nonce="abc123" * 4,
+              brief="One.\n"),
+         dict(env_id="env_y", model="sonnet", repo="other/repo", pr="81", topic="u-2", nonce="def456" * 4,
+              brief="Two, longer.\n"))
+
+
+def load(tree: Path):
+    path = tree / "tools/audit/seat/cloud_dispatch.py"
+    spec = importlib.util.spec_from_file_location("cloud_dispatch_measured", path)
+    mod = importlib.util.module_from_spec(spec)
+    sys.modules[spec.name] = mod
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def shared(x: bytes, y: bytes) -> int:
+    return next((i for i, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
+
+
+def event(cd, role: str, head: str, seat: dict, stub: bool) -> bytes:
+    kw = dict(seat)
+    if role == "fixer":
+        kw["pr"], kw["nonce"] = "", ""
+    if stub:
+        kw.update(publish_ref=f"dispatch/{role}-{kw['topic']}", pin=head)
+    return cd.render(role, head, **kw)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"].encode()
+
+
+def main(argv: list[str]) -> int:
+    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
+    ap.add_argument("--tree", required=True, type=Path)
+    cd = load(ap.parse_args(argv).tree.resolve())
+    for role in ("reviewer", "fixer"):
+        for stub in (False, True):
+            a, b = (event(cd, role, h, s, stub) for h, s in zip(HEADS, SEATS))
+            same = event(cd, role, HEADS[0], SEATS[0], stub)
+            print(f"{role:8} {'stub ' if stub else 'whole'} shared={shared(a, b):5d} "
+                  f"lens={len(a)},{len(b)} null(same seat twice): shared={shared(a, same)} whole={len(a)}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index f7473265be..f427d36b8a 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.4' measured='10.2.4'",
+  "result": "documented='10.2.5' measured='10.2.5'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index db5a591d31..b3c187c296 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.4' measured='10.2.4' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.5' measured='10.2.5' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
diff --git a/dev/programme/delivery/4136.md b/dev/programme/delivery/4136.md
new file mode 100644
index 0000000000..754d526a21
--- /dev/null
+++ b/dev/programme/delivery/4136.md
@@ -0,0 +1 @@
+- [#4136](https://github.com/tvofi/heatpump_optimizer/pull/4136) — **open**, R11 D12 no-indoor learners (R11-D12-no-indoor-learners)
diff --git a/dev/programme/delivery/4162.md b/dev/programme/delivery/4162.md
new file mode 100644
index 0000000000..6776719c9d
--- /dev/null
+++ b/dev/programme/delivery/4162.md
@@ -0,0 +1 @@
+- [#4162](https://github.com/tvofi/heatpump_optimizer/pull/4162) — **open**, R11-MUTPIN-manual-plan: pin the manual_plan mutation survivors (R11-MUTPIN-manual-plan)
diff --git a/dev/programme/delivery/4174.md b/dev/programme/delivery/4174.md
new file mode 100644
index 0000000000..e7ce49a451
--- /dev/null
+++ b/dev/programme/delivery/4174.md
@@ -0,0 +1 @@
+- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **open**, Anchor DHW-path space solve seeds on thermostat demand (R11-REINTAKE-dhw-seeds)
diff --git a/dev/programme/delivery/4187.md b/dev/programme/delivery/4187.md
new file mode 100644
index 0000000000..38cc64da33
--- /dev/null
+++ b/dev/programme/delivery/4187.md
@@ -0,0 +1 @@
+- [#4187](https://github.com/tvofi/heatpump_optimizer/pull/4187) — **open**, R11-PROMPT-CACHE: r11 prompt cache (R11-PROMPT-CACHE)
diff --git a/dev/programme/delivery/4190.md b/dev/programme/delivery/4190.md
new file mode 100644
index 0000000000..e626092ae5
--- /dev/null
+++ b/dev/programme/delivery/4190.md
@@ -0,0 +1 @@
+- [#4190](https://github.com/tvofi/heatpump_optimizer/pull/4190) — **open**, R11-TOOLCHAIN-FRESHNESS (part 2): r11 toolchain freshness p2 (R11-TOOLCHAIN-FRESHNESS)
diff --git a/dev/programme/delivery/4191.md b/dev/programme/delivery/4191.md
new file mode 100644
index 0000000000..8ca3407a12
--- /dev/null
+++ b/dev/programme/delivery/4191.md
@@ -0,0 +1 @@
+- [#4191](https://github.com/tvofi/heatpump_optimizer/pull/4191) — **open**, R11-CI-RATE-BUDGET-P2: r11 ci rate budget p2 (R11-CI-RATE-BUDGET-P2)
diff --git a/tests/block_duty.py b/tests/block_duty.py
index 960b54ba85..215f27a42b 100644
--- a/tests/block_duty.py
+++ b/tests/block_duty.py
@@ -671,20 +671,20 @@ def main() -> int:
         lambda: boost_mod.block_release_reason(_Coord(cold), "space", NOW, cold)
         == boost_mod.RELEASE_COLD,
     )
-    rail = SimpleNamespace(state=SimpleNamespace(
+    rail = _snap(state=SimpleNamespace(
         outdoor_temperature=arb.COLD_RAIL_C, room_temperature=18.0,
-    ), plan_stale=False, plan=plan)
-    below = SimpleNamespace(state=SimpleNamespace(
+    ), plan=plan)
+    below = _snap(state=SimpleNamespace(
         outdoor_temperature=arb.COLD_RAIL_C - 0.1, room_temperature=18.0,
-    ), plan_stale=False, plan=plan)
+    ), plan=plan)
     check(
         "the cold rail is strict below its threshold",
         lambda: arb.block_cold_lease(rail, NOW) is False
         and arb.block_cold_lease(below, NOW) is True,
     )
-    missing = SimpleNamespace(state=SimpleNamespace(
+    missing = _snap(state=SimpleNamespace(
         outdoor_temperature=-11.0, room_temperature=None,
-    ), plan_stale=False, plan=plan)
+    ), plan=plan)
     check(
         "a missing room below the rail counts",
         lambda: arb.block_cold_lease(missing, NOW) is True,
@@ -898,9 +898,8 @@ def main() -> int:
         "a DHW block turns both into space",
         lambda: arb._without_block(dhw_only_block, "both", NOW) == "space",
     )
-    equal = SimpleNamespace(
+    equal = _snap(
         state=SimpleNamespace(outdoor_temperature=-11.0, room_temperature=21.0),
-        plan_stale=False,
         plan=SimpleNamespace(timestamps=[NOW], optimal_setpoints=[21.0]),
     )
     check(
diff --git a/tests/closures.json b/tests/closures.json
index 7dc62d4425..af7f13f949 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3307,6 +3307,7 @@
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pump_schedule.py",
@@ -3319,6 +3320,7 @@
    "custom_components/heatpump_optimizer/running_signal.py",
    "custom_components/heatpump_optimizer/runs.py",
    "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/silent_mode.py",
    "custom_components/heatpump_optimizer/slab_seed.py",
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/snapshots.py",
@@ -3478,6 +3480,7 @@
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_model.py",
+   "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
@@ -3504,7 +3507,9 @@
    "tests/hastub/homeassistant/helpers/update_coordinator.py",
    "tests/hastub/homeassistant/loader.py",
    "tests/hastub/homeassistant/util/__init__.py",
-   "tests/hastub/homeassistant/util/dt.py"
+   "tests/hastub/homeassistant/util/dt.py",
+   "tests/plants.py",
+   "tests/profiles.py"
   ],
   "tests/features_plan.py": [
    "custom_components/heatpump_optimizer/__init__.py",
@@ -6201,6 +6206,7 @@
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
    "dev/audit/harnesses/r11_denominator_planted.py",
+   "dev/audit/harnesses/r11_dhw_seeds_sweep.py",
    "dev/audit/harnesses/r11_fabric_alpha_tie.py",
    "dev/audit/harnesses/r11_fast_shards_balance.py",
    "dev/audit/harnesses/r11_fast_shards_mutants.py",
@@ -6218,6 +6224,7 @@
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
+   "dev/audit/harnesses/r11_no_indoor_learners.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
    "dev/audit/harnesses/r11_outside_hybrid_source.py",
    "dev/audit/harnesses/r11_outside_runs_residue.py",
@@ -6228,6 +6235,7 @@
    "dev/audit/harnesses/r11_owner_fault_text.py",
    "dev/audit/harnesses/r11_owner_step_kick.py",
    "dev/audit/harnesses/r11_plan_page_inventory.py",
+   "dev/audit/harnesses/r11_prompt_cache_prefix.py",
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
    "dev/audit/harnesses/r11_relay_3358_skip.py",
    "dev/audit/harnesses/r11_seam_config_silent_prefill.py",
diff --git a/tests/entities.py b/tests/entities.py
index 6a386e49eb..dea45895c0 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -5369,9 +5369,6 @@ P6_CONSUMER_MODULES = {
 #: Seed fields the flow's own install legitimately leaves at the constructor
 #: default across solves, each with the reason. Not a place to park a finding.
 P6_SEED_DEFAULTS_DECLARED = {
-    "room_temperature": "no indoor thermometer: tvofi's A3(e) ruling (D8-s2-01, F7.3)",
-    "upper_floor_temperature": "no indoor thermometer: tvofi's A3(e) ruling (D8-s2-01, F7.3)",
-    "lower_floor_temperature": "no indoor thermometer: tvofi's A3(e) ruling (D8-s2-01, F7.3)",
     "buffer_tank_temperature": "the flow's install configures no buffer tank",
     "solar_radiation": "the run's clock is 00:00 UTC in January, where 0 W/m2 is the truth",
 }
diff --git a/tests/features_actuation.py b/tests/features_actuation.py
index afaacd9166..27f05d24aa 100644
--- a/tests/features_actuation.py
+++ b/tests/features_actuation.py
@@ -1977,6 +1977,164 @@ R.check(
 )
 
 
+# --- R11-D12-no-indoor-house: the cold rails with no indoor reading ---------
+R.section("R11-D12-no-indoor-house: the cold rails with no indoor reading")
+from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_cycle, _nh_plan  # noqa: E402
+
+# The pump arbiter's cold rails (Carry 0): below COLD_RAIL_C an unknown room
+# counts as cold. With neither an indoor reading nor a room quorum the house is
+# house_level's stand-in -- here the plan's own 21.0, equal to its set-point, so
+# a rail reading it as a room sees no deficit. ``ArbiterInputs.house_measured``
+# is that unknown. Matrix: indoor present/absent x room quorum yes/no, at
+# -15 degC outside with a plan at 21.0. On two zones no room quorum measures
+# the house, since the rooms are no floor's. Each cell drives block_cold_lease,
+# boost's space floor and the hot-water lease past its cap from one real cycle.
+from heatpump_optimizer import pump_arbiter as _nh_pa  # noqa: E402
+from heatpump_optimizer import boost as _nh_boost  # noqa: E402
+_NH_ROOMS_NOQUORUM = {"climate.a": 17.0, "climate.b": None, "climate.c": None}
+
+
+def _nh_rails(indoor, rooms, two_zone=False, outdoor=-15.0, plan_c=21.0):
+    c = _nh_cycle(indoor, rooms, two_zone=two_zone, outdoor=outdoor,
+                  plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
+    inp = c.arbiter_inputs()
+    held = _nh_pa.ArbiterState()
+    held.dhw_since = _NH_NOW - timedelta(hours=2)
+    return (inp.house_measured, _nh_pa.block_cold_lease(inp, _NH_NOW),
+            _nh_boost.block_release_reason(c, "space", _NH_NOW, inp), _nh_pa._leased(inp, held, "dhw", _NH_NOW))
+
+
+_nh_rail_cells = {
+    "indoor 22, quorum": _nh_rails(22.0, _NH_ROOMS_COLD),
+    "indoor 22, no quorum": _nh_rails(22.0, _NH_ROOMS_NOQUORUM),
+    "indoor 20, quorum": _nh_rails(20.0, _NH_ROOMS_WARM),
+    "absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM),
+    "absent, quorum cold": _nh_rails(None, _NH_ROOMS_COLD),
+    "absent, no quorum": _nh_rails(None, _NH_ROOMS_NOQUORUM),
+    "absent, no rooms": _nh_rails(None, None),
+    "two-zone, absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM, two_zone=True),
+    "two-zone, indoor 22": _nh_rails(22.0, _NH_ROOMS_WARM, two_zone=True),
+}
+R.check(
+    "R11-D12-no-indoor-house: the cold rails read a stand-in house as unknown -- below -10 degC "
+    "the lease hands space heat back, the space block releases cold and the hot-water lease ends; "
+    "an indoor reading (either quorum) and a room quorum stay the room they measure",
+    _nh_rail_cells == {
+        "indoor 22, quorum": (True, False, None, "dhw"),
+        "indoor 22, no quorum": (True, False, None, "dhw"),
+        "indoor 20, quorum": (True, True, _nh_boost.RELEASE_COLD, None),
+        "absent, quorum warm": (True, False, None, "dhw"),
+        "absent, quorum cold": (True, True, _nh_boost.RELEASE_COLD, None),
+        "absent, no quorum": (False, True, _nh_boost.RELEASE_COLD, None),
+        "absent, no rooms": (False, True, _nh_boost.RELEASE_COLD, None),
+        "two-zone, absent, quorum warm": (False, True, _nh_boost.RELEASE_COLD, None),
+        "two-zone, indoor 22": (True, False, None, "dhw"),
+    },
+    str(_nh_rail_cells),
+)
+
+
+# Carry 978065f9 (R11-D12-no-indoor-learners): the duty-switch learner opens
+# an episode only on a space write with target_demand, the room under the plan.
+# A stand-in house is no room: with no indoor reading and no quorum the cycle
+# holds 21.0, and a plan at 22.0 would read that as demand. The room is
+# ``ArbiterInputs.room_c``, as the rails read it.
+def _nh_demand(indoor, rooms, two_zone=False):
+    c = _nh_cycle(indoor, rooms, two_zone=two_zone)
+    c._optimization_result = _nh_plan([22.0] * 8, start=_NH_NOW - timedelta(minutes=15))
+    held = _nh_pa.ArbiterState()
+    held.written["mode"] = (_nh_pa.pump_mode.MODE_HEAT, _NH_NOW)
+    seen, real = [], _nh_pa.duty_switch.note_mode_write
+    _nh_pa.duty_switch.note_mode_write = lambda learner, now, old, mode, ctx: seen.append(ctx.target_demand)
+    try:
+        _nh_pa._report_write(None, _nh_boost.held_for(c), held, c.arbiter_inputs(), "mode", None, _NH_NOW,
+                             _nh_pa.PumpCommand(mode=_nh_pa.pump_mode.MODE_HEAT, dhw_setpoint=None, space_setpoint=30.0))
+    finally:
+        _nh_pa.duty_switch.note_mode_write = real
+    return seen
+
+
+_nh_demands = {
+    "indoor 21": _nh_demand(21.0, None), "indoor 23": _nh_demand(23.0, None),
+    "absent, quorum cold": _nh_demand(None, _NH_ROOMS_COLD), "absent, quorum warm": _nh_demand(None, _NH_ROOMS_WARM),
+    "absent, no quorum": _nh_demand(None, _NH_ROOMS_NOQUORUM), "absent, no rooms": _nh_demand(None, None),
+    "two-zone, absent, quorum cold": _nh_demand(None, _NH_ROOMS_COLD, two_zone=True),
+}
+R.check(
+    "R11-D12-no-indoor-learners: the duty-switch learner's space demand reads a measured room under the "
+    "plan's 22.0 (indoor 21, a cold quorum) and none from a warm one or from the 21.0 stand-in (no "
+    "quorum, no rooms, two zones)",
+    _nh_demands == {
+        "indoor 21": [True], "indoor 23": [False], "absent, quorum cold": [True], "absent, quorum warm": [False],
+        "absent, no quorum": [False], "absent, no rooms": [False], "two-zone, absent, quorum cold": [False],
+    },
+    str(_nh_demands),
+)
+
+
+# arbiter_inputs reads the disinfection memo by attribute (the payment for the
+# house_measured line): True only on a True memo, never on None.
+_nh_dis = _nh_cycle(None, None)
+_nh_memo = {}
+for _nh_m in (None, False, True):
+    _nh_dis._legionella.disinfect.memo = _nh_m
+    _nh_memo[_nh_m] = _nh_dis.arbiter_inputs().disinfecting
+R.check(
+    "R11-D12-no-indoor-house: the arbiter's disinfecting flag is the legionella guard's memo, True only on True",
+    _nh_memo == {None: False, False: False, True: True},
+    str(_nh_memo),
+)
+
+# Boost's room floor (the space block releases at 15.0 + 0.3 degC) at 5 degC
+# outside: a plan at 15.0 is the stand-in with no quorum, not a room at the floor.
+_NH_ROOMS_FLOOR = {"climate.a": 15.0, "climate.b": 15.2}
+_nh_floor = {k: _nh_rails(i, r, outdoor=5.0, plan_c=15.0)[2] for k, i, r in (
+    ("indoor 15", 15.0, _NH_ROOMS_NOQUORUM), ("absent, quorum at the floor", None, _NH_ROOMS_FLOOR),
+    ("absent, no quorum", None, _NH_ROOMS_NOQUORUM))}
+R.check(
+    "R11-D12-no-indoor-house: boost's room floor releases the space block on a measured house at "
+    "the floor (indoor or room quorum), never on the plan's stand-in",
+    _nh_floor == {"indoor 15": _nh_boost.RELEASE_ROOM, "absent, quorum at the floor": _nh_boost.RELEASE_ROOM,
+                  "absent, no quorum": None},
+    str(_nh_floor),
+)
+
+# The merge with main's resume margins (boost.RESUME_ROOM_K, RESUME_OUTDOOR_K):
+# a held-off space block resumes only past each threshold plus its margin, and
+# the stand-in house stays unknown there too. Cells (resume, plain): the room
+# floor 0.2 K above its line (plan 15.5 at 5 degC); the cold lease 0.3 K over a
+# 21.0 plan at -15 degC; and 0.5 K above the cold rail with a warm room.
+def _nh_resume(indoor, rooms, outdoor, plan_c):
+    c = _nh_cycle(indoor, rooms, outdoor=outdoor, plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
+    inp = c.arbiter_inputs()
+    return tuple(_nh_boost.block_release_reason(c, "space", _NH_NOW, inp, resume=r) for r in (True, False))
+
+
+_NH_RAIL_NEAR = _nh_pa.COLD_RAIL_C + 0.5
+_nh_resumes = {
+    "floor, indoor 15.5": _nh_resume(15.5, None, 5.0, 15.5),
+    "floor, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, 5.0, 15.5),
+    "cold, indoor 21.3": _nh_resume(21.3, None, -15.0, 21.0),
+    "cold, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, -15.0, 21.0),
+    "near rail, indoor 23": _nh_resume(23.0, None, _NH_RAIL_NEAR, 21.0),
+    "near rail, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, _NH_RAIL_NEAR, 21.0),
+}
+R.check(
+    "R11-D12-no-indoor-learners x resume margins: a held-off space block's resume test widens a measured "
+    "room's floor and cold lease by their margins, never reads the stand-in as a room at the floor, and "
+    "below the widened rail reads it as unknown (cold)",
+    _nh_resumes == {
+        "floor, indoor 15.5": (_nh_boost.RELEASE_ROOM, None),
+        "floor, absent, no quorum": (None, None),
+        "cold, indoor 21.3": (_nh_boost.RELEASE_COLD, None),
+        "cold, absent, no quorum": (_nh_boost.RELEASE_COLD, _nh_boost.RELEASE_COLD),
+        "near rail, indoor 23": (None, None),
+        "near rail, absent, no quorum": (_nh_boost.RELEASE_COLD, None),
+    },
+    str(_nh_resumes),
+)
+
+
 
 R.section("R11-SEAM-product-text: the diagnose button's refusal carries no worker text (#3798)")
 # The button's twin of the diagnose_interval action's check in
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 018a81c64b..07a5f328e8 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -300,6 +300,200 @@ R.check(
 )
 
 
+# --- R11-D12-no-indoor-house: with no indoor reading, what the house is ------
+# P2-G1 (D12 survey pass 2): with no indoor reading ``state.room_temperature``
+# kept ThermalState's 21.0 default, and the solve's start, the room lift's
+# house, the space-pump rail and away's recovery read it as the house.
+# ``coordinator.house_level`` is now the one seed. It takes the indoor reading.
+# Without one it takes the room list's mean under its quorum (``rooms.house_c``,
+# single zone only). Without that it takes the previous plan's trajectory of
+# the indoor sensor, as a tank is seeded, and with none of them the value held.
+R.section("R11-D12-no-indoor-house: the house with no indoor reading")
+from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
+from heatpump_optimizer import rooms as _nh_rooms  # noqa: E402
+from heatpump_optimizer import away as _nh_away  # noqa: E402
+from heatpump_optimizer.inputs import InputReading as _NhReading  # noqa: E402
+from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_await, _nh_cycle, _nh_plan  # noqa: E402
+
+
+def _nh_room(entity, temp, target, problem=None):
+    """One room thermostat's reading, in heat mode."""
+    return _nh_rooms.RoomReading(entity_id=entity, temperature_c=temp, target_c=target,
+                                 hvac_mode="heat", problem=problem)
+
+
+_NH_OK = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0)
+_NH_ABSENT = _NhReading(key="indoor", entity_id=None, problem="not_configured")
+_NH_STALE = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0, problem="stale")
+_NH_COLD = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", 17.5, 22.0))
+_NH_WARM = (_nh_room("climate.a", 22.5, 22.0), _nh_room("climate.b", 23.0, 22.0))
+_NH_NOQUORUM = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", None, 22.0, problem="stale"),
+                _nh_room("climate.c", None, 22.0, problem="unavailable"))
+
+
+_NH_PLAN = _nh_plan([20.0, 20.4, 20.8])
+_NH_PLAN_2Z = _nh_plan([20.0, 20.4, 20.8], upper=[19.5, 19.7, 19.9])
+_NH_AT = _NH_NOW + timedelta(minutes=20)
+_nh_rows = {
+    "indoor ok, rooms cold": _nh_cm.house_level(_NH_OK, _NH_COLD, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, rooms cold": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, rooms warm": _nh_cm.house_level(_NH_ABSENT, _NH_WARM, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, one room": _nh_cm.house_level(_NH_ABSENT, _NH_COLD[:1], None, False, _NH_AT, 21.5),
+    "stale, rooms cold": _nh_cm.house_level(_NH_STALE, _NH_COLD, None, False, _NH_AT, 21.5),
+    "absent, no quorum, plan": _nh_cm.house_level(_NH_ABSENT, _NH_NOQUORUM, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, no quorum, no plan": _nh_cm.house_level(_NH_ABSENT, _NH_NOQUORUM, None, False, _NH_AT, 21.5),
+    "absent, no rooms, plan": _nh_cm.house_level(_NH_ABSENT, (), _NH_PLAN, False, _NH_AT, 21.5),
+    "stale, no rooms, no plan": _nh_cm.house_level(_NH_STALE, (), None, False, _NH_AT, 21.5),
+    "two-zone, rooms cold, plan": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN_2Z, True, _NH_AT, 21.5),
+    "two-zone, plan without floors": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN, True, _NH_AT, 21.5),
+    "two-zone, rooms cold, no plan": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, None, True, _NH_AT, 21.5),
+    "two-zone, indoor ok": _nh_cm.house_level(_NH_OK, _NH_COLD, _NH_PLAN_2Z, True, _NH_AT, 21.5),
+}
+R.check(
+    "R11-D12-no-indoor-house: the house is the indoor reading; without one the rooms' mean "
+    "under quorum on one zone; without that the previous plan's sensor trajectory at the "
+    "covering step (the upper floor's on a two-zone model); else the value held, never a default",
+    _nh_rows == {
+        "indoor ok, rooms cold": 19.0, "absent, rooms cold": 17.25, "absent, rooms warm": 22.75,
+        "absent, one room": 17.0, "stale, rooms cold": 17.25, "absent, no quorum, plan": 20.4,
+        "absent, no quorum, no plan": 21.5, "absent, no rooms, plan": 20.4,
+        "stale, no rooms, no plan": 21.5, "two-zone, rooms cold, plan": 19.7,
+        "two-zone, plan without floors": 21.5, "two-zone, rooms cold, no plan": 21.5,
+        "two-zone, indoor ok": 19.0,
+    },
+    str(_nh_rows),
+)
+
+
+_nh_cyc = {
+    "indoor 21, rooms cold": _nh_cycle(21.0, _NH_ROOMS_COLD),
+    "absent, rooms cold": _nh_cycle(None, _NH_ROOMS_COLD),
+    "absent, rooms warm": _nh_cycle(None, _NH_ROOMS_WARM),
+    "stale indoor, rooms cold": _nh_cycle(21.0, _NH_ROOMS_COLD, stale=True),
+    "absent, no rooms, plan": _nh_cycle(None, None, plan=_nh_plan([20.0, 20.6])),
+    "absent, no rooms, no plan": _nh_cycle(None, None),
+    "two-zone, rooms cold, no plan": _nh_cycle(None, _NH_ROOMS_COLD, two_zone=True),
+}
+R.check(
+    "R11-D12-no-indoor-house: one real input read writes the house to the room and the upper "
+    "floor; the climate entity's flag stays the indoor thermometer's (False with no fresh "
+    "reading); indoor 21 is the null control, 21.0 with no source the unchanged default",
+    {k: c._nh_err is None and c._nh for k, c in _nh_cyc.items()} == {
+        "indoor 21, rooms cold": (21.0, 21.0, True),
+        "absent, rooms cold": (17.25, 17.25, False),
+        "absent, rooms warm": (22.75, 22.75, False),
+        "stale indoor, rooms cold": (17.25, 17.25, False),
+        "absent, no rooms, plan": (20.0, 20.0, False),
+        "absent, no rooms, no plan": (21.0, 21.0, False),
+        "two-zone, rooms cold, no plan": (21.0, 21.0, False),
+    },
+    str({k: (c._nh_err, c._nh) for k, c in _nh_cyc.items()}),
+)
+
+# Readers. The solve's start state and the room lift's house (lift on and off):
+# rooms 17/17.5 against 22.5/23 with no indoor sensor must move both.
+
+
+def _nh_solve(c):
+    midnight = _NH_NOW.replace(hour=0)
+    c._prices = [{"total": 0.6 + 0.5 * (h % 12) / 12.0, "level": "NORMAL",
+                  "starts_at": (midnight + timedelta(hours=h)).isoformat()} for h in range(48)]
+    _nh_await(c, "async_run_optimization")
+    r = c._optimization_result
+    held = _nh_rooms.lift_of(c)
+    return (None if r is None else round(r.room_temp_trajectory[0], 2),
+            None if held is None else (round(held.anchor_c, 2), held.gate))
+
+
+_nh_solves = {
+    name: _nh_solve(_nh_cycle(indoor, rooms, room_lift_enabled=lift))
+    for name, indoor, rooms, lift in (
+        ("absent, cold, lift on", None, _NH_ROOMS_COLD, True),
+        ("absent, warm, lift on", None, _NH_ROOMS_WARM, True),
+        ("absent, cold, lift off", None, _NH_ROOMS_COLD, False),
+        ("indoor 21, cold, lift on", 21.0, _NH_ROOMS_COLD, True),
+    )
+}
+R.check(
+    "R11-D12-no-indoor-house: the solve starts from the rooms' mean with no indoor sensor, "
+    "and the lift anchors on it (house less the 19.0 floor); lift off gates 'disabled'; the "
+    "indoor reading wins with rooms cold",
+    _nh_solves == {
+        "absent, cold, lift on": (17.25, (-1.75, None)),
+        "absent, warm, lift on": (22.75, (3.75, None)),
+        "absent, cold, lift off": (17.25, (0.0, "disabled")),
+        "indoor 21, cold, lift on": (21.0, (2.0, None)),
+    },
+    str(_nh_solves),
+)
+
+# Away's recovery estimate reads the published state: a cold house needs hours,
+# a warm one none.
+_nh_rec = {
+    k: _nh_away.estimate_recovery_hours(
+        _nh_cyc[k]._thermal_model, getattr(_nh_cyc[k], "_ctx", _nh_cyc[k])._current_state, 21.0, 5.0)
+    for k in ("absent, rooms cold", "absent, rooms warm")
+}
+R.check(
+    "R11-D12-no-indoor-house: away's recovery estimate reads the rooms' house: hours from "
+    "17.25 degC, none from 22.75 degC",
+    _nh_rec["absent, rooms cold"] > 0.0 and _nh_rec["absent, rooms warm"] == 0.0,
+    str(_nh_rec),
+)
+
+# The space-pump rail: no heat planned, 5 degC outside; a house near the 19.0
+# floor keeps the pump on, a warm one lets it trim; no pump mapped, no write.
+
+
+def _nh_rail(rooms, pump=True):
+    # An idle plan covering now (rooms present, so it seeds nothing).
+    c = _nh_cycle(None, rooms, plan=_nh_plan([20.0] * 8, start=_NH_NOW - timedelta(minutes=15)),
+                  **({"space_circulation_pump_entity": "switch.space"} if pump else {}))
+    calls = []
+
+    async def _spy(hass, entry, config, which, on, reason):
+        calls.append((which, on, reason))
+
+    real = _nh_cm.circulation.command
+    _nh_cm.circulation.command = _spy
+    try:
+        _nh_await(c, "_async_drive_pumps")
+    finally:
+        _nh_cm.circulation.command = real
+    return [(on, reason.split(" within")[0].split(";")[0]) for which, on, reason in calls if which == _nh_cm.circulation.SPACE]
+
+
+_nh_rail_rows = {
+    "cold": _nh_rail(_NH_ROOMS_COLD), "warm": _nh_rail(_NH_ROOMS_WARM),
+    "no pump": _nh_rail(_NH_ROOMS_COLD, pump=False),
+}
+R.check(
+    "R11-D12-no-indoor-house: the space-pump rail reads the rooms' house: on near the floor, "
+    "trimmed when warm, nothing written with no pump mapped",
+    _nh_rail_rows == {
+        "cold": [(True, "a zone is")],
+        "warm": [(False, "provably idle and warm")],
+        "no pump": [],
+    },
+    str(_nh_rail_rows),
+)
+
+# The curve learner's comfort evidence: a whole room list stands in for the
+# indoor sensor (R11-D12-no-indoor-learners), one unusable room does not.
+_nh_curve = {}
+for _nh_k, _nh_ind, _nh_rl in (("absent", None, _NH_ROOMS_COLD), ("indoor 21", 21.0, _NH_ROOMS_COLD),
+                               ("absent, a room unread", None, {**_NH_ROOMS_COLD, "climate.c": None})):
+    _nh_c = _nh_cycle(_nh_ind, _nh_rl, curve_learning_enabled=True)
+    _nh_curve[_nh_k] = _nh_c._curve_day_worst
+R.check(
+    "R11-D12-no-indoor-house: the curve learner records the day's margin from the whole room "
+    "list with no indoor sensor (17.25 less the 19.0 floor), from the indoor reading with one, "
+    "and nothing while a room of the list is unread",
+    _nh_curve == {"absent": -1.75, "indoor 21": 2.0, "absent, a room unread": None},
+    str(_nh_curve),
+)
+
+
 R.section("R11-D12-wood-plant Part A: the mix law's no-mix guard and the rises the pump's own heat explains")
 # Design 3047aee6 (approved at 7a6cec5d) W1a and W6b-d. The owner is external_heat (the guard in
 # ExternalHeatDetector._update_displacement, the flags through refused_rises); the coordinator only
@@ -916,6 +1110,13 @@ R.check(
     and _pe_inputs.plausible_c("power_entity", 1e6, "W")
     and _pe_inputs.InputReading(key="k", entity_id=None).unit is None,
 )
+R.check(
+    "part E: FLUE_RANGE_C's upper end is inside the window, a hair above it "
+    "is not (#4202)",
+    _pe_read(str(_in_const.FLUE_RANGE_C[1]), None).ok
+    and _pe_read(str(_in_const.FLUE_RANGE_C[1] + 0.5), None).problem
+    == "implausible",
+)
 R.check(
     "part E: a power sensor reads on above 100 W: 12 kW and 12000 W on, "
     "31 W and 0.031 kW of standby off (#4001)",
diff --git a/tests/features_model.py b/tests/features_model.py
index 7ff5366f26..d40b09bc6c 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -399,6 +399,317 @@ R.check("a baseline key reads as its bucket and curve, writes back as itself, an
         and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
         f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")
 
+
+# --- R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor --
+# Design ec9e6994aa: with no indoor entity, a single-zone model and a room list,
+# the house learner, curve comfort, the one-step and lead-time accuracy, and the
+# drift watch's input health read the whole list's mean. They do so only while
+# every room reads usably at both ends of the interval (``rooms.whole_since``).
+# Else the rooms-partial freeze; no list or two-zone keeps not_configured.
+R.section("R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor")
+import asyncio as _nl_aio  # noqa: E402
+from datetime import datetime as _NlDatetime, timedelta  # noqa: E402
+
+from harness import UTC as _NL_UTC  # noqa: E402
+from plants import _t2_coord  # noqa: E402
+from homeassistant.util import dt as _nl_dt  # noqa: E402
+from heatpump_optimizer import coordinator as _nl_cm  # noqa: E402
+from heatpump_optimizer import rooms as _nl_rooms  # noqa: E402
+from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NL_KEY  # noqa: E402
+from heatpump_optimizer.optimizer import OptimizationResult as _NlResult  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalState as _NlState  # noqa: E402
+from heatpump_optimizer import sysid as _nl_sysid  # noqa: E402
+from heatpump_optimizer import thermal_model as _nl_tm  # noqa: E402
+from heatpump_optimizer.snapshots import BIAS_TRIP_DAYS as _NL_TRIP  # noqa: E402
+
+
+def _nl_plan(room, start):
+    """A plan whose room trajectory is ``room`` from ``start``, 15 min steps."""
+    n = len(room)
+    return _NlResult(
+        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
+        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
+        optimal_setpoints=list(room), status="optimal",
+    )
+
+
+_NL_PARTIAL, _NL_UNCONF = _nl_tm.ROOMS_PARTIAL_FREEZE, _nl_tm.INDOOR_UNCONFIGURED_FREEZE
+
+
+def _nl_list(temps):
+    """A room list: a float reads, None is a stale room."""
+    return tuple(_nl_rooms.RoomReading(entity_id=f"climate.r{i}", temperature_c=t, target_c=22.0, hvac_mode="heat",
+                                 problem=None if t is not None else "stale")
+                 for i, t in enumerate(temps))
+
+
+# The list cases, at the design's two ends: one room and twenty.
+_NL_ONE, _NL_ONE_OFF = _nl_list([20.9]), _nl_list([None])
+_NL_20 = _nl_list([20.4, 21.4] * 10)
+_NL_20_11 = _nl_list([20.4, 21.4] * 5 + [20.9] + [None] * 9)
+_NL_20_9 = _nl_list([20.4, 21.4] * 4 + [20.9] + [None] * 11)
+_nl_whole = {
+    "one read": _nl_rooms.whole_c(_NL_ONE, False), "one unread": _nl_rooms.whole_c(_NL_ONE_OFF, False),
+    "20 whole": _nl_rooms.whole_c(_NL_20, False), "11 of 20 (quorum)": _nl_rooms.whole_c(_NL_20_11, False),
+    "9 of 20": _nl_rooms.whole_c(_NL_20_9, False), "20 whole, two-zone": _nl_rooms.whole_c(_NL_20, True),
+    "no list": _nl_rooms.whole_c((), False),
+}
+R.check(
+    "R11-D12-no-indoor-learners: rooms.whole_c is the whole list's mean, and rooms.house_c's "
+    "when whole; None with one room unusable, quorum met or not, on a two-zone model, or no list",
+    {k: None if v is None else round(v, 9) for k, v in _nl_whole.items()} == {
+        "one read": 20.9, "one unread": None, "20 whole": 20.9, "11 of 20 (quorum)": None,
+        "9 of 20": None, "20 whole, two-zone": None, "no list": None,
+    } and _nl_whole["20 whole"] == _nl_rooms.house_c(_NL_20, False, 0.0)
+    and _nl_rooms.house_c(_NL_20_11, False, 0.0) is not None,
+    str(_nl_whole),
+)
+_nl_pred = {
+    (indoor, whole): _nl_tm.learner_room_unread({"indoor_temp_entity": "sensor.indoor"} if indoor else {}, whole)
+    for indoor in (True, False) for whole in (None, True, False)
+}
+R.check(
+    "R11-D12-no-indoor-learners: learner_room_unread: an indoor entity answers None whatever the "
+    "list; without one, no list evidence (None) is not_configured, whole None, partial rooms_partial; "
+    "config None invents nothing",
+    _nl_pred == {(True, None): None, (True, True): None, (True, False): None,
+                 (False, None): _NL_UNCONF, (False, True): None, (False, False): _NL_PARTIAL}
+    and _nl_tm.learner_room_unread(None, False) is None,
+    str(_nl_pred),
+)
+
+_NL_T1 = _NlDatetime(2026, 2, 1, 3, 0, 0, tzinfo=_NL_UTC)  # dark: the house learner replays only dark intervals
+_NL_STATE = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
+                         slab_temperature=27.0, outdoor_temperature=-5.0)
+_NL_TWO_ZONE = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
+                "lower_floor_temp_entity": "sensor.lower"}
+
+
+def _nl_coord(opening, now, *, indoor=False, two_zone=False, **config):
+    """A coordinator one interval (0.5 h to _NL_T1) after a baseline at which the list
+    read ``opening``; it reads ``now`` at _NL_T1. The house is the whole mean, as
+    ``house_level`` writes it, else 20.9 (the indoor reading, or a stand-in)."""
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", "curve_learning_enabled": True, **(_NL_TWO_ZONE if two_zone else {}), **config}
+    if indoor:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+    if now:
+        cfg[_NL_KEY] = [r.entity_id for r in now]
+    c = _t2_coord(**cfg)
+    c._current_state = replace(_NL_STATE)
+    _nl_rooms.record(c, opening or ())
+    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
+    try:
+        c._close_fabric_interval()  # the baseline, and the list's bit beside it (F1)
+    finally:
+        _nl_dt.freeze(None)
+    _nl_rooms.record(c, now or ())
+    house = _nl_rooms.whole_c(now or (), two_zone)
+    observed = 20.9 if house is None else house
+    c._current_state = replace(_NL_STATE, room_temperature=observed, upper_floor_temperature=observed)
+    c._current_action = {"power": 2.0}
+    c._mode = _nl_cm.MODE_AUTO
+    return c
+
+
+def _nl_at(c, call):
+    _nl_dt.freeze(_NL_T1)
+    try:
+        return call()
+    finally:
+        _nl_dt.freeze(None)
+
+
+def _nl_outputs(c):
+    """Every output the design names, for one coordinator, at _NL_T1."""
+    ctx = getattr(c, "_ctx", c)
+    out = {"health": c._inputs_unhealthy()}
+    # Curve comfort: a day's margin recorded or not (before the close, as the cycle runs it).
+    _nl_at(c, lambda: c._track_curve_comfort(_NL_T1))
+    out["curve"] = c._curve_day_worst is not None
+    # One-step sample and lead score: a promise 0.6 K warm settles now.
+    c._accuracy.note_lead_prediction(_NL_T1, 3.0, ctx._current_state.room_temperature + 0.6)
+    c._pending_prediction = {"when": _NL_T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
+    _nl_at(c, c._record_accuracy)
+    sample = c._accuracy.samples[-1] if c._accuracy.samples else None
+    out["sample"] = None if sample is None or sample.actual_temp is None else round(sample.actual_temp, 6)
+    out["lead scored"] = not c._accuracy.lead_pending
+    # The house learner, last: its interval is the one the rig closed.
+    interval = _nl_at(c, c._close_fabric_interval)
+    clean = _nl_at(c, lambda: _nl_aio.run(c._async_learn_house_heat_loss(interval)))
+    out["house"] = (c._house_heat_loss_samples, c._learner_freezes.last, clean)
+    out["sysid"] = _nl_sysid.hold_reason(getattr(c, "_pump_signals", None), None, ctx._config, _NL_T1)
+    return out
+
+
+_NL_ROWS = {  # the design's D12 matrix rows 1-10
+    "1 indoor, no list": dict(opening=None, now=None, indoor=True),
+    "2 indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True),
+    "2 indoor, list partial": dict(opening=_NL_20_11, now=_NL_20_11, indoor=True),
+    "3 no indoor, no list": dict(opening=None, now=None),
+    "4 one room read": dict(opening=_NL_ONE, now=_NL_ONE),
+    "5 one room unread": dict(opening=_NL_ONE, now=_NL_ONE_OFF),
+    "6 20 rooms whole": dict(opening=_NL_20, now=_NL_20),
+    "7 11 of 20 (quorum)": dict(opening=_NL_20_11, now=_NL_20_11),
+    "8 9 of 20": dict(opening=_NL_20_9, now=_NL_20_9),
+    "9 whole now, partial at baseline": dict(opening=_NL_20_11, now=_NL_20),
+    "10 two-zone, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
+}
+_nl_rows = {k: _nl_outputs(_nl_coord(**v)) for k, v in _NL_ROWS.items()}
+_NL_LEARNS = {"health": None, "curve": True, "sample": 20.9, "lead scored": True, "house": (1, None, True)}
+_NL_HELD = {"health": _NL_PARTIAL, "curve": False, "sample": None, "lead scored": False,
+            "house": (0, _NL_PARTIAL, False), "sysid": _NL_UNCONF}
+_NL_UNSET = {"health": None, "curve": False, "sample": None, "lead scored": False,
+             "house": (0, _NL_UNCONF, False), "sysid": _NL_UNCONF}
+R.check(
+    "R11-D12-no-indoor-learners: the D12 matrix (indoor x list x quorum x zones), each output: "
+    "an indoor install learns from its sensor whatever the list (rows 1-2); no indoor and no "
+    "list, or two-zone, stays not_configured with healthy inputs (3, 10); one room or twenty "
+    "whole at both ends learn from the mean -- house fold, curve day, one-step sample 20.9, lead "
+    "scored, span clean (4, 6); one room unusable, quorum met or not, or partial at the baseline "
+    "learn nothing and the day is unhealthy (5, 7-9; 9 leaves the counter span unclean, F2); the "
+    "experiment holds as not_configured on every no-indoor row (R2)",
+    _nl_rows == {
+        "1 indoor, no list": {**_NL_LEARNS, "sysid": None},
+        "2 indoor, list whole": {**_NL_LEARNS, "sysid": None},
+        "2 indoor, list partial": {**_NL_LEARNS, "sysid": None},
+        "3 no indoor, no list": _NL_UNSET,
+        "4 one room read": {**_NL_LEARNS, "sysid": _NL_UNCONF},
+        "5 one room unread": _NL_HELD,
+        "6 20 rooms whole": {**_NL_LEARNS, "sysid": _NL_UNCONF},
+        "7 11 of 20 (quorum)": _NL_HELD,
+        "8 9 of 20": _NL_HELD,
+        "9 whole now, partial at baseline": _NL_HELD,
+        "10 two-zone, list whole": _NL_UNSET,
+    },
+    "\n".join(f"{k}: {v}" for k, v in _nl_rows.items()),
+)
+
+
+# F1: the list's bit advances with the fabric baseline, in ``_close_fabric_interval``,
+# and nowhere else: a refresh that reads the list between two closes moves neither.
+def _nl_f1():
+    c = _nl_coord(_NL_20, _NL_20)  # a whole baseline
+    seen = {"baseline whole": (_nl_rooms.whole_since(c, False), c._last_house_sample_time)}
+    _nl_rooms.record(c, _NL_20_11)  # a refresh reads a room unusable, no close
+    seen["refresh, partial"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_rooms.record(c, _NL_20)  # the next refresh, whole again: the baseline was not moved
+    seen["refresh, whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_rooms.record(c, _NL_20_11)
+    _nl_at(c, c._close_fabric_interval)  # a close on a partial list
+    _nl_rooms.record(c, _NL_20)
+    seen["closed partial, now whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_at(c, c._close_fabric_interval)  # the interval closing now opened partial
+    seen["one more close"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_dt.freeze(_NL_T1 + timedelta(hours=0.5))
+    try:
+        c._close_fabric_interval()
+    finally:
+        _nl_dt.freeze(None)
+    seen["two closes whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    return seen
+
+
+_nl_f1_seen = _nl_f1()
+_NL_T0 = _NL_T1 - timedelta(hours=0.5)
+R.check(
+    "R11-D12-no-indoor-learners F1: the list's baseline bit and the house sample advance "
+    "together, at a close only: a refresh reading a room unusable and then whole again leaves "
+    "the baseline whole; a close on a partial list makes the next interval partial until a "
+    "close on a whole one opens the interval after it",
+    _nl_f1_seen == {
+        "baseline whole": (True, _NL_T0), "refresh, partial": (False, _NL_T0),
+        "refresh, whole": (True, _NL_T0), "closed partial, now whole": (True, _NL_T1),
+        "one more close": (False, _NL_T1),
+        "two closes whole": (True, _NL_T1 + timedelta(hours=0.5)),
+    },
+    str(_nl_f1_seen),
+)
+
+
+# Row 11: lead filing (design-verdict 326001f137, fixer note 1). At rooms partial the
+# solve files no room lead promise; the tank's lead record and the day-ahead
+# replay's promise are filed as on every other install (the replay's measured
+# line is the one-step sample, which the gate above already withholds).
+def _nl_file(opening, now, **kw):
+    c = _nl_coord(opening, now, **kw)
+    c._dhw_probe_temperature = lambda: 50.0
+    mid = _NL_T1.replace(hour=0)  # PROMISE_HOUR: the solve that files the day's promise
+    plan = replace(_nl_plan([20.9] * 100, mid), dhw_temp_trajectory=[50.0 + 0.01 * i for i in range(100)])
+    _nl_at(c, lambda: c._file_lead_predictions(plan, mid))
+    return (len(c._accuracy.lead_pending), list(c._dhw_accuracy.lead_pending), sorted(c._accuracy.promises))
+
+
+_nl_files = {k: _nl_file(**_NL_ROWS[k]) for k in (
+    "1 indoor, no list", "3 no indoor, no list", "6 20 rooms whole", "7 11 of 20 (quorum)",
+    "9 whole now, partial at baseline")}
+_nl_tank, _nl_promise = _nl_files["1 indoor, no list"][1], _nl_files["1 indoor, no list"][2]
+R.check(
+    "R11-D12-no-indoor-learners row 11: at rooms partial no room lead promise is filed; an "
+    "indoor install, a no-list install and a whole list file every bucket; the tank's lead "
+    "record and the replay's promise are identical on every row",
+    {k: v[0] for k, v in _nl_files.items()} == {
+        "1 indoor, no list": 5, "3 no indoor, no list": 5, "6 20 rooms whole": 5,
+        "7 11 of 20 (quorum)": 0, "9 whole now, partial at baseline": 0}
+    and len(_nl_tank) == 5 and len(_nl_promise) == 1
+    and all(v[1] == _nl_tank and v[2] == _nl_promise for v in _nl_files.values()),
+    str({k: (v[0], len(v[1]), v[2]) for k, v in _nl_files.items()}),
+)
+
+
+# Row 12 (R1): the drift watch. A model 0.6 K warm against a whole list for six
+# days alarms and justifies the rollback. One partial heartbeat (the first,
+# before any sample, which takes the weekly snapshot) still alarms. The snapshot
+# is then tagged unhealthy, which best_restore skips, and no rollback is
+# justified (fixer note 2: indoor parity). The indoor install is
+# the null control; no list and no indoor is today's: no sample, no alarm.
+def _nl_drift(opening, now, partial_first=False, **kw):
+    c = _nl_coord(opening, now, **kw)
+    c._snapshots_loaded = True
+    alarm_day = None
+    for d in range(6):
+        for k in range(12):
+            at = _NL_T1 + timedelta(days=d, hours=2 * k)
+            c._pending_prediction = {"when": at - timedelta(minutes=30), "predicted_temp": 21.5, "power": 2.0}
+            _nl_dt.freeze(at)
+            try:
+                if partial_first and d == 0 and k == 0:
+                    _nl_rooms.record(c, _NL_20_11)
+                if k in (0, 11):  # two heartbeats a day: the day's health is worst-of-day
+                    _nl_aio.run(c._async_watch_learning_drift())
+                    _nl_rooms.record(c, now or ())
+                c._record_accuracy()
+            finally:
+                _nl_dt.freeze(None)
+        if alarm_day is None and c._snapshot_ring.alarmed:
+            alarm_day = d + 1
+    ring = c._snapshot_ring
+    bias = c._accuracy.temperature_bias()
+    return (None if bias is None else round(bias, 6), alarm_day, ring.auto_rollback_justified,
+            [(snap["healthy"], snap["unhealthy_input"]) for snap in ring.snapshots])
+
+
+_nl_drifts = {
+    "indoor (null control)": _nl_drift(None, None, indoor=True),
+    "no indoor, no list (today)": _nl_drift(None, None),
+    "20 rooms whole": _nl_drift(_NL_20, _NL_20),
+    "20 rooms, one partial heartbeat": _nl_drift(_NL_20, _NL_20, partial_first=True),
+}
+R.check(
+    "R11-D12-no-indoor-learners row 12: the drift watch alarms on day "
+    f"{_NL_TRIP} on a whole list as on an indoor sensor, rollback justified, snapshot healthy; "
+    "a partial heartbeat alarms with the snapshot tagged rooms_partial and no rollback; no "
+    "list and no indoor never alarms",
+    _nl_drifts == {
+        "indoor (null control)": (0.6, _NL_TRIP, True, [(True, None)]),
+        "no indoor, no list (today)": (None, None, False, [(True, None)]),
+        "20 rooms whole": (0.6, _NL_TRIP, True, [(True, None)]),
+        "20 rooms, one partial heartbeat": (0.6, _NL_TRIP, False, [(False, _NL_PARTIAL)]),
+    },
+    str(_nl_drifts),
+)
+
+
 from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
 from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
 
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 5c13941d12..67387e8e2c 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -4024,6 +4024,10 @@ _hs_WS, _hs_Src = _dsp_om.WeatherSeries, _dsp_om.SecondSource
 _hs_vs = SimpleNamespace(priced_source=_dsp_om.priced_source, end_price=_dsp_om.end_price)
 
 _HS_N = 48
+# A fuel price inside the pump's own heat-price range on this forecast, so the
+# plan mixes the two. At 0.3 the plan leaves the source idle and its fuel is
+# solver residue, 2e-6 on one BLAS kernel and 0.0 on another (#4202).
+_HS_MID_COST = 0.1
 _hs_steps = np.arange(_HS_N)
 _hs_out = -5.0 + 3.0 * np.sin(2 * np.pi * _hs_steps / 96.0)
 _hs_prices = 1.0 + 0.8 * np.sin(2 * np.pi * (_hs_steps - 30) / 96.0)
@@ -4076,13 +4080,6 @@ R.check(
     and _hs_nocost.source_fuel_cost is None
     and _hs_vs.priced_source(_hs_Src(capacity_kw=np.zeros(_HS_N), design_spread_k=5.0), np.ones(_HS_N), _HS_N) == (None, None),
 )
-_hs_mid = _hs_solve(0.3)
-R.check(
-    "part 2: the fuel is never in predicted_cost, which stays the electricity the plan buys (#4001)",
-    _hs_mid.source_fuel_cost > 0.0 and _hs_free.predicted_cost == 0.0
-    and abs(_hs_mid.source_fuel_cost - 0.3 * 0.25 * sum(_hs_mid.source_kw_schedule)) < 1e-9,
-    f"fuel {_hs_mid.source_fuel_cost} predicted {_hs_mid.predicted_cost}",
-)
 
 # The scalar objective and its batch twin, captured on the solve's own horizon.
 _hs_h = []
@@ -4097,12 +4094,20 @@ def _hs_capture(self, h):
 _dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_capture
 try:
     _hs_cap_opt = _hs_opt()
-    _hs_cap_opt.optimize(inputs=_dsp_om.SolveInputs(
-        state=_hs_state(), forecast=_hs_series(0.3), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+    _hs_mid = _hs_cap_opt.optimize(inputs=_dsp_om.SolveInputs(
+        state=_hs_state(), forecast=_hs_series(_HS_MID_COST), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
 finally:
     _dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_real_space_only
 _hs_hz = _hs_h[0]
-_, _hs_obj, _hs_objb, _ = _hs_cap_opt._solve_objectives(_hs_hz)
+_, _hs_obj, _hs_objb, _hs_paid = _hs_cap_opt._solve_objectives(_hs_hz)
+R.check(
+    "part 2: the fuel is never in predicted_cost, which stays the electricity the plan buys (#4001)",
+    sum(_hs_mid.power_schedule) > 0.0 and _hs_mid.source_fuel_cost > 0.1
+    and _hs_mid.predicted_cost == float(_hs_paid(np.asarray(_hs_mid.power_schedule)))
+    and _hs_free.predicted_cost == 0.0
+    and abs(_hs_mid.source_fuel_cost - _HS_MID_COST * 0.25 * _hs_math.fsum(_hs_mid.source_kw_schedule)) < 1e-9,
+    f"pump {sum(_hs_mid.power_schedule)} fuel {_hs_mid.source_fuel_cost} predicted {_hs_mid.predicted_cost}",
+)
 _hs_rng = np.random.default_rng(4001)
 _hs_mat = _hs_rng.uniform(0.0, 3.0, size=(6, _HS_N))
 _hs_mat[0] = 0.0
@@ -4130,7 +4135,7 @@ R.check(
     "and unchanged where it is dearer (#4001)",
     0.0 < _hs_tc_cheap(*_hs_cold) < _hs_tc_plain(*_hs_cold)
     and _hs_tc_dear(*_hs_cold) == _hs_tc_plain(*_hs_cold)
-    and _hs_vs.end_price(_hs_hz.second_source, _hs_hz.source_cost) == 0.3
+    and _hs_vs.end_price(_hs_hz.second_source, _hs_hz.source_cost) == _HS_MID_COST
     and _hs_vs.end_price(None, None) is None,
     f"cheap {_hs_tc_cheap(*_hs_cold)} plain {_hs_tc_plain(*_hs_cold)}",
 )
@@ -4160,10 +4165,27 @@ _hs_ps, _hs_pc = _hs_vs.priced_source(
     _hs_Src(capacity_kw=np.full(_HS_N - 2, 0.5), design_spread_k=5.0), _hs_ps_cost[:-3], _HS_N)
 _hs_end_cap = np.full(_HS_N, 2.0)
 _hs_end_cap[-1] = 0.0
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
 R.check(
     "part 2: a step with no cost, or past the forecast, carries no source capacity and no cost; "
+    "a capacity below zero is published as none, a cost below zero carries no capacity and no fuel; "
     "the terminal cap reads the last step's cost, and only where the source is on there (#4001)",
     _hs_ps is not None and _hs_ps.capacity_kw[0] == 0.0 and _hs_pc[0] == 0.0
+    and _hs_neg.capacity_kw[2] == 0.0 and _hs_neg.capacity_kw[3] == 1.5
+    and _hs_negc.capacity_kw[4] == 0.0 and _hs_negc_c[4] == 0.0
+    and _hs_negc.capacity_kw[5] == 1.5 and _hs_negc_c[5] == 0.4
+    and _hs_negc_all == (None, None)
     and _hs_ps.capacity_kw[1] == 0.5 and _hs_pc[1] == 0.4
     and not _hs_ps.capacity_kw[_HS_N - 3:].any() and not _hs_pc[_HS_N - 3:].any()
     and _hs_vs.end_price(_hs_Src(capacity_kw=np.full(_HS_N, 2.0), design_spread_k=5.0), _hs_ps_cost) == 0.7
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 824370906b..ed674f8c1e 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.4
+# claims-for: 10.2.5
 #
-# v10.2.4: hybrid heat source, hot-water and card-chart fixes for installs without those parts, user-facing text fixes. The stamp empties the list; the
+# v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 436155f96b..a2bb36e5ea 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,9 +62,9 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.4
+# claims-for: 10.2.5
 #
-# v10.2.4: hybrid heat source, hot-water and card-chart fixes for installs without those parts, user-facing text fixes. The stamp empties the list; the
+# v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 5d25454392..320e17b599 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -3638,7 +3638,7 @@ def _lrn_curve(margin, bias):
     lr.bias, lr.comfortable_days, lr.resets = bias, 5, 0
     with mock.patch.object(coordinator_mod, "worst_zone_margin_k", lambda temps, floor: margin), \
          mock.patch.object(c, "_learning_frozen", lambda *a, **k: None), \
-         mock.patch.object(coordinator_mod, "learner_room_unread", lambda cfg: None):
+         mock.patch.object(coordinator_mod, "learner_room_unread", lambda cfg, whole=None: None):
         c._curve_day = _LRN_T0.date().isoformat()
         c._track_curve_comfort(_LRN_T0)
     return round(lr.bias, 6), lr.comfortable_days, lr.resets
diff --git a/tests/manual_plan.py b/tests/manual_plan.py
index e8e6837c68..d81b0f17e9 100644
--- a/tests/manual_plan.py
+++ b/tests/manual_plan.py
@@ -336,6 +336,91 @@ def test_channel_semantics(R: Results) -> None:
     # 02:00-03:00 slot's [8, 9, 10, 11]).
 
 
+def _raises_plan_error(call) -> str:
+    """'ManualPlanError', 'none', or the other exception's type name."""
+    try:
+        call()
+    except ManualPlanError:
+        return "ManualPlanError"
+    except Exception as err:  # noqa: BLE001 - named in the check's detail
+        return type(err).__name__
+    return "none"
+
+
+def test_boundaries(R: Results) -> None:
+    """Each edge the parser, expiry and window clamp decide on, from both sides."""
+    R.section("Boundaries: slot shape, adjacency, expiry instant, window edge")
+    ref = START
+    two, three, four = (START + timedelta(hours=h) for h in (2, 3, 4))
+
+    # Slots given as datetime objects (a coordinator restore, a test caller)
+    # are taken as-is, not refused for not being ISO strings.
+    try:
+        objs = parse_channel([{"start": two, "end": three}], ref)
+    except ManualPlanError as err:
+        objs = f"refused: {err}"
+    R.check("datetime slot bounds are accepted unchanged", objs == [(two, three)], f"got {objs!r}")
+
+    # A non-sequence is refused, never iterated: an empty mapping or string
+    # iterates to nothing and would read as "off for the whole period".
+    for label, raw in (("an empty mapping", {}), ("an empty string", ""), ("a number", 5)):
+        got = _raises_plan_error(lambda raw=raw: parse_channel(raw, ref))
+        R.check(f"{label} as a channel is a ManualPlanError", got == "ManualPlanError", f"got {got}")
+
+    # Back-to-back slots share an instant without overlapping.
+    try:
+        adjacent = parse_channel([_slot(3, 4), _slot(2, 3)], ref)
+    except ManualPlanError as err:
+        adjacent = f"refused: {err}"
+    R.check(
+        "back-to-back slots (one ends where the next starts) are accepted",
+        adjacent == [(two, three), (three, four)],
+        f"got {adjacent!r}",
+    )
+
+    # Expiry is inclusive: at the expiry instant the override no longer applies.
+    ov = ManualOverride(space_slots=None, dhw_slots=[], expires_at=four)
+    R.check("is_expired at the expiry instant", ov.is_expired(four) is True)
+    R.check("not expired one second before it", ov.is_expired(four - timedelta(seconds=1)) is False)
+
+    # A single step with no step_length falls back to a 15-minute step.
+    try:
+        one = ov.channel_pins(CHANNEL_DHW, [two])
+    except Exception as err:  # noqa: BLE001 - the regression is a crash
+        one = f"{type(err).__name__}: {err}"
+    R.check("a one-step horizon gets one pin, forced off", one == [0.0], f"got {one!r}")
+
+    # build_override refuses an expiry equal to now; one second later is kept.
+    got = _raises_plan_error(
+        lambda: build_override(dhw_slots=None, space_slots=None, expires_at=ref, now=ref)
+    )
+    R.check("expires_at == now is refused as not in the future", got == "ManualPlanError", f"got {got}")
+    later = build_override(
+        dhw_slots=None, space_slots=None, expires_at=ref + timedelta(seconds=1), now=ref
+    )
+    R.check("expires_at one second after now is kept", later.expires_at == ref + timedelta(seconds=1))
+
+    # An expiry exactly on the window edge is kept as the caller wrote it (its
+    # own offset, which to_dict persists); only one past the edge is clamped.
+    utc_now = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
+    plus1 = timezone(timedelta(hours=1))
+    edge = (utc_now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)).astimezone(plus1)
+    on_edge = build_override(dhw_slots=None, space_slots=None, expires_at=edge, now=utc_now)
+    R.check(
+        "an expiry on the window edge keeps the caller's offset",
+        on_edge.to_dict()["expires_at"] == edge.isoformat(),
+        f"stored {on_edge.to_dict()['expires_at']} for {edge.isoformat()}",
+    )
+    past = build_override(
+        dhw_slots=None, space_slots=None, expires_at=edge + timedelta(seconds=1), now=utc_now
+    )
+    R.check(
+        "an expiry one second past the edge is clamped to the edge",
+        past.expires_at == edge and past.expires_at.utcoffset() == timedelta(0),
+        f"stored {past.expires_at.isoformat()}",
+    )
+
+
 def test_serialization(R: Results) -> None:
     R.section("Serialisation round-trip")
     now = START
@@ -1693,6 +1778,7 @@ def _run() -> int:
     R = Results("Manual plan override")
     test_parsing(R)
     test_channel_semantics(R)
+    test_boundaries(R)
     test_serialization(R)
     test_pins_change_schedule(R)
     test_off_window_over_pins(R)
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
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.b2c499b3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.6d1fcf75.json
similarity index 63%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.b2c499b3.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.6d1fcf75.json
index 55b577cd7f..b26ec768ea 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.b2c499b3.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.6d1fcf75.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._inputs_unhealthy RETURN_DEL b2c499b3",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._inputs_unhealthy RETURN_DEL 6d1fcf75",
   "killed_by": "tests/features.py",
-  "old": "        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY)",
+  "old": "        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY) or (room if room == ROOMS_PARTIAL_FREEZE else None)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.2151c6b7.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.2151c6b7.json
deleted file mode 100644
index d31f7a4ed3..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.2151c6b7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_current_state GUARD_OFF 2151c6b7",
-  "killed_by": "tests/features.py",
-  "old": "        if indoor.ok:",
-  "reason": "Recorded by `mutation_table.py --drain` against 994695e06c4c2b78d6420f82c322188317817f91: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/house_level.BOOLOP.cdd50aa0.json b/tests/mutation_ledger/killed_by/coordinator.py/house_level.BOOLOP.cdd50aa0.json
new file mode 100644
index 0000000000..9331a42251
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/house_level.BOOLOP.cdd50aa0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:house_level BOOLOP cdd50aa0",
+  "killed_by": "tests/entities.py",
+  "old": "    if indoor.ok and indoor.value is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if indoor.ok or indoor.value is not None:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/house_level.GUARD_OFF.cdd50aa0.json b/tests/mutation_ledger/killed_by/coordinator.py/house_level.GUARD_OFF.cdd50aa0.json
new file mode 100644
index 0000000000..7fc5de2bfc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/house_level.GUARD_OFF.cdd50aa0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:house_level GUARD_OFF cdd50aa0",
+  "killed_by": "tests/features.py",
+  "old": "    if indoor.ok and indoor.value is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/house_level.RETURN_DEL.e1eafedf.json b/tests/mutation_ledger/killed_by/coordinator.py/house_level.RETURN_DEL.e1eafedf.json
new file mode 100644
index 0000000000..2e3a19dc0d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/house_level.RETURN_DEL.e1eafedf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:house_level RETURN_DEL e1eafedf",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    return rooms.house_c(readings, two_zone, held_c if planned_c is None else planned_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.6eb51406.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.6eb51406.json
new file mode 100644
index 0000000000..78b730b864
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.6eb51406.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.channel_pins CMP_BOUND 6eb51406",
+  "killed_by": "tests/manual_plan.py",
+  "old": "                if len(step_starts) > 1",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`>` to `>=`) is killed by tests/manual_plan.py test_boundaries, check \"a one-step horizon gets one pin, forced off\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.a62fd3c7.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.a62fd3c7.json
new file mode 100644
index 0000000000..1e7425c6f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.a62fd3c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.channel_pins CMP_BOUND a62fd3c7",
+  "killed_by": "tests/manual_plan.py",
+  "old": "            in_slot = any(start < step_end and end > ref_at for start, end in spans)",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`in_slot = any(start <= step_end and end > ref_at for start, end in spans)`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=6. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.RETURN_DEL.5a8ea1a0.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.RETURN_DEL.5a8ea1a0.json
new file mode 100644
index 0000000000..d07dd20ddf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.RETURN_DEL.5a8ea1a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.channel_pins RETURN_DEL 5a8ea1a0",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        return pins",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.is_expired.CMP_BOUND.3514ea5b.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.is_expired.CMP_BOUND.3514ea5b.json
new file mode 100644
index 0000000000..8419c6e8b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.is_expired.CMP_BOUND.3514ea5b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.is_expired CMP_BOUND 3514ea5b",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`>=` to `>`) is killed by tests/manual_plan.py test_boundaries, check \"is_expired at the expiry instant\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/_parse_dt.GUARD_OFF.91757f64.json b/tests/mutation_ledger/killed_by/manual_plan.py/_parse_dt.GUARD_OFF.91757f64.json
new file mode 100644
index 0000000000..9273a73a76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/_parse_dt.GUARD_OFF.91757f64.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:_parse_dt GUARD_OFF 91757f64",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if isinstance(value, datetime):",
+  "reason": "R11-MUTPIN-manual-plan: GUARD_OFF (`if False:`) is killed by tests/manual_plan.py test_boundaries, check \"datetime slot bounds are accepted unchanged\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.72f713eb.json b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.72f713eb.json
new file mode 100644
index 0000000000..53abf158b5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.72f713eb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:build_override CMP_BOUND 72f713eb",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if _instant(expires_ref) > _instant(cap):",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`>` to `>=`) is killed by tests/manual_plan.py test_boundaries, check \"an expiry on the window edge keeps the caller's offset\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
new file mode 100644
index 0000000000..272e9003da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:build_override CMP_BOUND bc7e64fc",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if _instant(expires_ref) <= _instant(now):",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`<=` to `<`) is killed by tests/manual_plan.py test_boundaries, check \"expires_at == now is refused as not in the future\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.CMP_BOUND.ddcba4cb.json b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.CMP_BOUND.ddcba4cb.json
new file mode 100644
index 0000000000..ca3306c04d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.CMP_BOUND.ddcba4cb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:parse_channel CMP_BOUND ddcba4cb",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        if next_start < prev_end:",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`<` to `<=`) is killed by tests/manual_plan.py test_boundaries, check \"back-to-back slots (one ends where the next starts) are accepted\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.1375fd1e.json b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.1375fd1e.json
new file mode 100644
index 0000000000..cff8f852c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.1375fd1e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 1375fd1e",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if not isinstance(raw, (list, tuple)):",
+  "reason": "R11-MUTPIN-manual-plan: GUARD_OFF (`if False:`) is killed by tests/manual_plan.py test_boundaries, check \"an empty mapping as a channel is a ManualPlanError\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.6aa15d4b.json b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.6aa15d4b.json
new file mode 100644
index 0000000000..b33b2c2467
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.6aa15d4b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 6aa15d4b",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        if not isinstance(item, dict) or \"start\" not in item or \"end\" not in item:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/ArbiterInputs.room_c.RETURN_DEL.0012e396.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/ArbiterInputs.room_c.RETURN_DEL.0012e396.json
new file mode 100644
index 0000000000..a42e59cd52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/ArbiterInputs.room_c.RETURN_DEL.0012e396.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:ArbiterInputs.room_c RETURN_DEL 0012e396",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        return getattr(self.state, \"room_temperature\", None) if self.house_measured else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.CMP_BOUND.6d079d7c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.CMP_BOUND.6d079d7c.json
new file mode 100644
index 0000000000..4333d29ed5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.CMP_BOUND.6d079d7c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_below_plan CMP_BOUND 6d079d7c",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return room is None or planned is None or float(room) < float(planned) + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return room is None or planned is None or float(room) <= float(planned) + room_k`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.RETURN_DEL.6d079d7c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.RETURN_DEL.6d079d7c.json
new file mode 100644
index 0000000000..9ced7731d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.RETURN_DEL.6d079d7c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_below_plan RETURN_DEL 6d079d7c",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return room is None or planned is None or float(room) < float(planned) + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json
deleted file mode 100644
index 8a43c15c08..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased CMP_BOUND 32ebc689",
-  "killed_by": "tests/features_actuation.py",
-  "old": "    warm = room is not None and planned is not None and float(room) >= float(planned)",
-  "reason": "Pinned by R11-MUTPIN-pump-arbiter: CMP_BOUND (`warm = room is not None and planned is not None and float(room) > float(planned)`) fails tests/features_actuation.py's check \"a room exactly at the plan's temperature keeps the DHW-only lease past it; one 0.1 K below is handed Heating + DHW\" (mutant_run.py --spec: KILLED at the head, SURVIVED at the merge base, NULL survived both)."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.8ff2fa8e.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.8ff2fa8e.json
new file mode 100644
index 0000000000..922c876b03
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.8ff2fa8e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased RETURN_DEL 8ff2fa8e",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return None if _below_plan(inp, inp.plan, now) else duty",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.984eaf99.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.984eaf99.json
deleted file mode 100644
index 952e87e692..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.984eaf99.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased RETURN_DEL 984eaf99",
-  "killed_by": "tests/features.py",
-  "old": "    return duty if warm else None",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 67a0cb9816565113447bb54415989090706435b4: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json
deleted file mode 100644
index b15bbb3d26..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease CMP_BOUND fadaa6f5",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return float(room) < float(planned) + room_k",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return float(room) <= float(planned) + room_k`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.49b19d1c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.49b19d1c.json
deleted file mode 100644
index 82f3940d41..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.49b19d1c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease GUARD_OFF 49b19d1c",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if room is None or planned is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.ab195197.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.ab195197.json
new file mode 100644
index 0000000000..54c70ca26e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.ab195197.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease RETURN_DEL ab195197",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return _below_plan(inp, None if inp.plan_stale else inp.plan, now, room_k)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json
deleted file mode 100644
index c079a7d993..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease RETURN_DEL fadaa6f5",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return float(room) < float(planned) + room_k",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/house_c.RETURN_DEL.eb645a30.json b/tests/mutation_ledger/killed_by/rooms.py/house_c.RETURN_DEL.eb645a30.json
new file mode 100644
index 0000000000..a353496457
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/house_c.RETURN_DEL.eb645a30.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:house_c RETURN_DEL eb645a30",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return fallback_c if measured is None else measured",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/measured_c.RETURN_DEL.d53db1e2.json b/tests/mutation_ledger/killed_by/rooms.py/measured_c.RETURN_DEL.d53db1e2.json
new file mode 100644
index 0000000000..672e1c8b93
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/measured_c.RETURN_DEL.d53db1e2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:measured_c RETURN_DEL d53db1e2",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return None if summary is None else summary.mean_c",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_c.GUARD_OFF.1366f7a1.json b/tests/mutation_ledger/killed_by/rooms.py/whole_c.GUARD_OFF.1366f7a1.json
new file mode 100644
index 0000000000..0ced834a40
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_c.GUARD_OFF.1366f7a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_c GUARD_OFF 1366f7a1",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if two_zone or not temps or None in temps:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_c.RETURN_DEL.4dd3dc3c.json b/tests/mutation_ledger/killed_by/rooms.py/whole_c.RETURN_DEL.4dd3dc3c.json
new file mode 100644
index 0000000000..636d160ace
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_c.RETURN_DEL.4dd3dc3c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_c RETURN_DEL 4dd3dc3c",
+  "killed_by": "tests/features_model.py",
+  "old": "    return sum(t for t in temps if t is not None) / len(temps)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_since.BOOLOP.525c1328.json b/tests/mutation_ledger/killed_by/rooms.py/whole_since.BOOLOP.525c1328.json
new file mode 100644
index 0000000000..1e91490458
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_since.BOOLOP.525c1328.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_since BOOLOP 525c1328",
+  "killed_by": "tests/features_model.py",
+  "old": "    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return whole_c(readings, two_zone) is not None or _WHOLE.get(owner, (True, True))[0]`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.48542026.json b/tests/mutation_ledger/killed_by/rooms.py/whole_since.GUARD_OFF.729eab53.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.48542026.json
rename to tests/mutation_ledger/killed_by/rooms.py/whole_since.GUARD_OFF.729eab53.json
index 61fb50145d..05208873fe 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.48542026.json
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_since.GUARD_OFF.729eab53.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread GUARD_OFF 48542026",
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_since GUARD_OFF 729eab53",
   "killed_by": "tests/features.py",
-  "old": "    if config is None:",
+  "old": "    if two_zone or not readings:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_since.RETURN_DEL.525c1328.json b/tests/mutation_ledger/killed_by/rooms.py/whole_since.RETURN_DEL.525c1328.json
new file mode 100644
index 0000000000..c44b97f091
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_since.RETURN_DEL.525c1328.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_since RETURN_DEL 525c1328",
+  "killed_by": "tests/features_model.py",
+  "old": "    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.1fc518c3.json b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.1fc518c3.json
new file mode 100644
index 0000000000..e645830a05
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.1fc518c3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread GUARD_OFF 1fc518c3",
+  "killed_by": "tests/features_model.py",
+  "old": "    if rooms_whole is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.32a3fe8f.json b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.32a3fe8f.json
new file mode 100644
index 0000000000..dd8958d681
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.32a3fe8f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread GUARD_OFF 32a3fe8f",
+  "killed_by": "tests/features_model.py",
+  "old": "    if config is None or (config or {}).get(const.CONF_INDOOR_TEMP_ENTITY):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.RETURN_DEL.bc58b88f.json b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.RETURN_DEL.bc58b88f.json
new file mode 100644
index 0000000000..0bc9386f14
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.RETURN_DEL.bc58b88f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread RETURN_DEL bc58b88f",
+  "killed_by": "tests/features_model.py",
+  "old": "    return None if rooms_whole else ROOMS_PARTIAL_FREEZE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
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
diff --git a/tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json b/tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
deleted file mode 100644
index 73c90bc6e1..0000000000
--- a/tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:build_override CMP_BOUND bc7e64fc",
-  "old": "    if _instant(expires_ref) <= _instant(now):",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against e30b24bbc45afd1174f64f7051d05021e31b6a89: CMP_BOUND (`if _instant(expires_ref) < _instant(now):`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index 52fc17430f..a90f642238 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -734,11 +734,6 @@
     "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
     "run": "47803733511"
   },
-  "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 1375fd1e": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    if not isinstance(raw, (list, tuple)):",
-    "run": "47457229117"
-  },
   "custom_components/heatpump_optimizer/mixing_valve.py:recommend_target CMP_BOUND ceef2c96": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
diff --git a/tests/plants.py b/tests/plants.py
index e4cf0d8457..3e7a3c50d9 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -1,6 +1,6 @@
 """Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).
 
-Every statement below moved here byte-identical from tests/features.py; each extraction appends its statements in their order there.
+Every statement below moved here byte-identical from tests/features.py or a seam script; each extraction appends its statements in their order there.
 Nothing here runs a check, reads `R`, or patches a production module at import.
 """
 from __future__ import annotations
@@ -845,3 +845,70 @@ def _hsr_opt(cost, clamp, p_min, loss=0.4):
     params.dhw_enabled, params.house_heat_loss_scale = False, loss
     return _hsr_om.HeatPumpOptimizer(
         _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))
+
+
+# R11-D12-no-indoor-house: the no-indoor coordinator rig, read by the inputs and actuation seams.
+import asyncio as _nh_aio  # noqa: E402
+from harness import FakeEntry as _NhEntry, FakeHass as _NhHass, FakeState as _NhState  # noqa: E402
+from homeassistant.util import dt as _nh_dt  # noqa: E402
+from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
+from heatpump_optimizer.optimizer import OptimizationResult as _NhResult  # noqa: E402
+from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NH_KEY  # noqa: E402
+
+#: The rig's instant and solve: floor 19.0, day target 21.0 at noon.
+_NH_NOW = datetime(2026, 2, 1, 12, 0, 0, tzinfo=UTC)
+
+
+def _nh_await(c, method):
+    """Run one coordinator coroutine at _NH_NOW; keep what escaped it on ``c._nh_err``."""
+    _nh_dt.freeze(_NH_NOW)
+    c._nh_err = None
+    try:
+        _nh_aio.run(getattr(c, method)())
+    except Exception as err:  # noqa: BLE001
+        c._nh_err = err
+    finally:
+        _nh_dt.freeze(None)
+    return c
+
+
+def _nh_plan(room, upper=(), start=_NH_NOW):
+    """A previous plan carrying room (and floor) trajectories from ``start``."""
+    n = len(room)
+    return _NhResult(
+        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
+        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
+        optimal_setpoints=list(room), status="optimal",
+        upper_temp_trajectory=list(upper), lower_temp_trajectory=list(upper),
+    )
+
+
+
+def _nh_cycle(indoor=None, rooms=None, *, stale=False, two_zone=False, plan=None, outdoor=5.0, **config):
+    """One ``_update_current_state`` at _NH_NOW; ``indoor`` None leaves the slot unmapped."""
+    states = {"sensor.outdoor": _NhState(f"{outdoor}", unit="°C", last_updated=_NH_NOW)}
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
+    if indoor is not None:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+        states["sensor.indoor"] = _NhState(
+            f"{indoor}", unit="°C", last_updated=_NH_NOW - timedelta(days=30 if stale else 0))
+    if rooms is not None:
+        cfg[_NH_KEY] = list(rooms)
+        for entity, temp in rooms.items():
+            states[entity] = _NhState("heat", last_updated=_NH_NOW, attributes={
+                "current_temperature": temp, "temperature": 22.0, "hvac_action": "heating"})
+    c = _nh_cm.HeatPumpOptimizerCoordinator(
+        _NhHass(states), _NhEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **cfg}))
+    c._snapshots_loaded = True
+    if two_zone:
+        getattr(c, "_ctx", c)._thermal_params.two_zone_enabled = True
+    c._optimization_result = plan
+    _nh_await(c, "_update_current_state")
+    s = getattr(c, "_ctx", c)._current_state
+    c._nh = (s.room_temperature, s.upper_floor_temperature, c._reading_ok(_nh_cm.CONF_INDOOR_TEMP_ENTITY))
+    return c
+
+
+_NH_ROOMS_COLD = {"climate.a": 17.0, "climate.b": 17.5}
+_NH_ROOMS_WARM = {"climate.a": 22.5, "climate.b": 23.0}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 1a4009ed2d..fada689e9f 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16945,
+ "class_excess_loc": 16944,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7589,
+ "max_class_loc": 7588,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21532,
+ "module_excess_loc": 21530,
  "name_kept_members": 38,
- "recorded_at": "f2a3169d89d66f764ceba209680bf5c5fc6ef2ad",
+ "recorded_at": "d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }
diff --git a/tools/audit/seat/churn_guard.py b/tools/audit/seat/churn_guard.py
index 15784593a6..1bd540cd37 100644
--- a/tools/audit/seat/churn_guard.py
+++ b/tools/audit/seat/churn_guard.py
@@ -47,7 +47,11 @@ THE LINES, highest score first, then by number:
 is new or changed, again when remind = (now - first) // REMIND_S grows, and `ep` grows on each
 unflagged -> flagged transition, so every printed line is unique (beat_jobs.event dedupes on
 the whole history). An unreadable read prints exactly one `churn: UNREADABLE <what>` line,
-exit 2, and writes no memory: never partial lines.
+exit 2, and writes no memory: never partial lines. A gh read refused for its rate limit (a
+429, or a 403 naming a rate limit: gh_read.refusal_wait, which reads the reset) is the same
+one line, `<what>: rate limited, no read before <UTC>`, and writes only `not_before` into the
+memory; a pass before it prints `churn: UNREADABLE held: rate limited, no read before <UTC>`,
+exit 2, with no read at all, and the first pass at or past it reads and drops the key.
 
 THE ACTION (design section 3). A CHURN-CP line whose newest verdict is `merge <live head40>`,
 with no open `train-stop` (merge_train.open_train_stops, the sweep's own read) and a live
@@ -73,6 +77,7 @@ from pathlib import Path
 SEAT = Path(__file__).resolve().parent
 if str(SEAT) not in sys.path:
     sys.path.insert(0, str(SEAT))
+import gh_read  # noqa: E402  the rate rule's one owner: refusal_wait
 import roster_lib  # noqa: E402
 
 WINDOW_S, DAY_S = 72 * 3600, 24 * 3600
@@ -87,16 +92,36 @@ VERDICT = re.compile(r"Fix review: (merge|blocked) ([0-9a-f]{40})(?: ([A-Za-z][\
 TMP_REF = "refs/churn"
 TAIL = 120             # the characters of a failed read's output an UNREADABLE line quotes
 NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")  # `merge` values that resolve nothing
+NOT_BEFORE = "not_before"  # the memory key a rate-limit refusal writes: the epoch before which a pass reads nothing
 
 
 class Unreadable(Exception):
     pass
 
 
+class RateLimited(Unreadable):
+    """A read GitHub refused for its rate limit (gh_read.refusal_wait): no read before `wait_s` passes."""
+    def __init__(self, what: str, wait_s: float):
+        super().__init__(f"{what}: rate limited")
+        self.wait_s = wait_s
+
+
+def refused(what: str, out: str, run) -> None:
+    """Raise RateLimited when a gh read's output is a rate-limit refusal; else return. A status
+    line is matched at a line's start (gh_read.GH_STATUS), which a page's compact JSON never holds."""
+    wait = gh_read.refusal_wait(out, run)
+    if wait is not None:
+        raise RateLimited(what, wait)
+
+
 def _t(iso: str) -> float:
     return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
 
 
+def _utc(epoch: float) -> str:
+    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
+
+
 # ------------------------------------------------------------------ the pure core
 def parse_verdict(subject: str):
     """(kind, head40, class) of a verdict commit subject, or None."""
@@ -274,6 +299,7 @@ def gh_pages(run, path: str, what: str, pick=lambda got: got) -> list:
     items, page = [], 1
     while True:
         rc, out = run(["gh", "api", f"{path}per_page=100&page={page}"])
+        refused(what, out, run)
         try:
             got = pick(json.loads(out)) if rc == 0 else None
             if not isinstance(got, list):
@@ -397,9 +423,18 @@ def scan(repo: str, checkout: str, memory: str, roster_ref, now: float, run=sh,
     except (OSError, ValueError) as e:
         out(f"churn: UNREADABLE memory {memory}: {e}")
         return 2
+    held = mem.pop(NOT_BEFORE, now)
+    if now < held:  # a rate-limit refusal's reset not yet passed: no read at all
+        out(f"churn: UNREADABLE held: rate limited, no read before {_utc(held)}")
+        return 2
     try:
         cache = dict(mem.get("checks", {}))
         world = read_world(repo, checkout, roster_ref, cache, now, run)
+    except RateLimited as e:
+        until = now + e.wait_s
+        out(f"churn: UNREADABLE {e}, no read before {_utc(until)}")
+        save(memory, dict(mem, **{NOT_BEFORE: until}))
+        return 2
     except Unreadable as e:
         out(f"churn: UNREADABLE {e}")
         return 2
@@ -410,13 +445,18 @@ def scan(repo: str, checkout: str, memory: str, roster_ref, now: float, run=sh,
         out(f"LEVEL {ln}")
     for ln in emitted + events:
         out(ln)
+    save(memory, mem)
+    return 0
+
+
+def save(memory: str, mem: dict) -> None:
+    """Write the memory atomically, under a directory it creates."""
     d = os.path.dirname(os.path.abspath(memory))
     os.makedirs(d, exist_ok=True)
     fd, tmp = tempfile.mkstemp(dir=d, prefix=".churn.")
     with os.fdopen(fd, "w") as fh:
         json.dump(mem, fh, sort_keys=True)
     os.replace(tmp, memory)
-    return 0
 
 
 def replay(fixture: str, now: float, out=print) -> int:
diff --git a/tools/audit/seat/churn_guard_selftest.py b/tools/audit/seat/churn_guard_selftest.py
index bcf625f012..7241b22df9 100644
--- a/tools/audit/seat/churn_guard_selftest.py
+++ b/tools/audit/seat/churn_guard_selftest.py
@@ -291,6 +291,92 @@ def cases(cg) -> "dict[str, bool]":
     res.update(self_test_reader(cg))
     res.update(self_test_ci_priority())
     res.update(self_test_replay(cg))
+    res.update(self_test_backoff(cg))
+    return res
+
+
+def self_test_backoff(cg) -> "dict[str, bool]":
+    """A rate-limit refusal (R11-CI-RATE-BUDGET-P2): the reset read once, no read before it, the next
+    pass held with zero calls; any other failure is today's UNREADABLE line; a pass at the reset reads."""
+    res = {}
+    NOT_BEFORE = "not_before"  # the memory's key, literal: the persisted format a renamed constant must not move
+    utc = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))  # noqa: E731
+    primary = "{\"message\":\"API rate limit exceeded for user ID 1.\"}\ngh: API rate limit exceeded for user ID 1. (HTTP 403)\n"
+    refusals = {"a primary-limit 403": (primary, 900), "a 429": ("gh: HTTP 429\n", 900),
+                "a secondary-limit 403": ("gh: You have exceeded a secondary rate limit. (HTTP 403)\n", 60)}
+    others = {"a permission 403": "gh: Resource not accessible by integration (HTTP 403)\n",
+              "a 404": "gh: Not Found (HTTP 404)\n", "a 502": "gh: HTTP 502\n",
+              "a transport error": 'Get "https://api.github.com/x": net/http: timeout\n', "no output": ""}
+
+    def fake(answer, rc=1):
+        calls, reset = [], int(time.time()) + 900
+
+        def run(argv, cwd=None):
+            calls.append(argv)
+            if argv == ["gh", "api", "rate_limit"]:
+                return 0, json.dumps({"resources": {"core": {"limit": 5000, "remaining": 0, "reset": reset}}})
+            return rc, answer
+        return run, calls
+
+    def scan(run, mem_path, now=NOW):
+        lines = []
+        rc = cg.scan("o/r", "/no/checkout", str(mem_path), "origin/main", now, run,
+                     lambda: (lambda: [], lambda r: None), lines.append)
+        return rc, lines
+    with tempfile.TemporaryDirectory() as d:
+        for name, (text, wait) in refusals.items():
+            mem = Path(d) / f"m-{len(res)}.json"
+            mem.write_text(json.dumps({"checks": {"x": []}, "prs": {"7": {"ep": 1, "flagged": False}}}))
+            run, calls = fake(text)
+            rc, lines = scan(run, mem)
+            kept = json.loads(mem.read_text())
+            until = kept.get(NOT_BEFORE, 0)
+            res[f"backoff: {name} on the open pull requests is one UNREADABLE line naming the reset, rc 2"] = (
+                rc == 2 and len(lines) == 1
+                and lines[0] == f"churn: UNREADABLE open pull requests: rate limited, no read before {utc(until)}")
+            res[f"backoff: {name} reads rate_limit at most once and nothing after it"] = (
+                calls[:1] != [] and calls[0][:2] == ["gh", "api"] and "/pulls?" in calls[0][2]
+                and calls[1:] in ([], [["gh", "api", "rate_limit"]]))
+            res[f"backoff: {name} persists not-before = now + {wait} s, the memory otherwise kept"] = (
+                wait - 2 <= until - NOW <= wait + 1 and {k: v for k, v in kept.items() if k != NOT_BEFORE}
+                == {"checks": {"x": []}, "prs": {"7": {"ep": 1, "flagged": False}}})
+            run2, calls2 = fake(text)
+            rc2, lines2 = scan(run2, mem, NOW + wait - 5)
+            res[f"backoff: after {name}, a pass before the reset is one held line and zero calls"] = (
+                rc2 == 2 and calls2 == [] and lines2 == [f"churn: UNREADABLE held: rate limited, no read before {utc(until)}"]
+                and json.loads(mem.read_text()) == kept)
+        for name, text in others.items():
+            mem = Path(d) / f"o-{len(res)}.json"
+            run, calls = fake(text)
+            rc, lines = scan(run, mem)
+            res[f"backoff null: {name} is today's UNREADABLE line, no rate_limit read, no memory"] = (
+                rc == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE open pull requests: rc=1 ")
+                and "rate limited" not in lines[0] and len(calls) == 1 and not mem.exists())
+        body = json.dumps([{"title": "gh: API rate limit exceeded for user ID 1. (HTTP 403)"}])
+        run, calls = fake(body, rc=0)
+        res["backoff null: a page read with rc 0 whose body quotes a rate-limit status line is read, not refused"] = (
+            cg.gh_pages(run, "p?", "w") == json.loads(body) and len(calls) == 1)
+        run, calls = fake(primary)
+        try:
+            cg.check_reds("o/r", sha(1), {}, run)
+            got = None
+        except cg.Unreadable as e:  # an Unreadable that is no RateLimited fails the case, never crashes it
+            got = (str(e), 899 <= getattr(e, "wait_s", -1) <= 900)
+        res["backoff: a refused check-runs read raises RateLimited naming it, rate_limit read once"] = (
+            got == (f"check-runs {sha(1)[:12]}: rate limited", True) and len(calls) == 2)
+        real, seen = cg.read_world, []
+        cg.read_world = lambda *a: (seen.append(a), {"reds": REDS, "prs": [mk(n=7, verdicts=blocks(3))]})[1]
+        try:
+            for when, name in ((NOW + 100, "exactly at the reset"), (NOW + 101, "past the reset")):
+                mem = Path(d) / f"r-{len(res)}.json"
+                mem.write_text(json.dumps({NOT_BEFORE: NOW + 100}))
+                rc, lines = scan(lambda *a, **k: (1, ""), mem, when)
+                res[f"backoff: a pass {name} reads, levels and clears not-before"] = (
+                    rc == 0 and len(seen) == 1 and (lines or [""])[0].startswith("LEVEL CHURN #7 ")
+                    and NOT_BEFORE not in json.loads(mem.read_text()))
+                seen.clear()
+        finally:
+            cg.read_world = real
     return res
 
 
@@ -681,6 +767,18 @@ MUTANTS = {
                "action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"),
     "tried_pair": ("        if pair in tried:\n            return tails\n", "",
                    "action: a second pass at the same (n, head40) adds nothing"),
+    "rate_classify": ("        raise RateLimited(what, wait)\n", "        pass\n",
+                      "backoff: a primary-limit 403 on the open pull requests is one UNREADABLE line naming the reset, rc 2"),
+    "rate_reset_arith": ("until = now + e.wait_s", "until = now",
+                         "backoff: after a primary-limit 403, a pass before the reset is one held line and zero calls"),
+    "rate_held": ("    if now < held:", "    if False:",
+                  "backoff: after a 429, a pass before the reset is one held line and zero calls"),
+    "rate_held_boundary": ("    if now < held:", "    if now <= held:",
+                           "backoff: a pass exactly at the reset reads, levels and clears not-before"),
+    "rate_cleared": ("held = mem.pop(NOT_BEFORE, now)", "held = mem.get(NOT_BEFORE, now)",
+                     "backoff: a pass past the reset reads, levels and clears not-before"),
+    "rate_persisted": ("        save(memory, dict(mem, **{NOT_BEFORE: until}))\n", "",
+                       "backoff: after a secondary-limit 403, a pass before the reset is one held line and zero calls"),
 }
 
 
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index e45ade0e92..832a1fdc9f 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -21,8 +21,11 @@ payload is rendered by the same `publish_seat` as the flag path's --publish, so
 is that path's byte for byte, and is published, with its prompt, on origin as
 `dispatch/<role>-<topic>` (PAYLOAD.json, PROMPT.md); the one line printed is that
 ref name. A published payload's event is a stub, never the prompt itself (the
-runner echoes the event; R10-FLY-CACHE-PROMPTS): the seat line, the footer ban,
-and the commit holding PROMPT.md, pinned by SHA, never by the moving ref. The
+runner echoes the event; R10-FLY-CACHE-PROMPTS): the role's block (`_role_block`:
+the footer ban, setup, identity, role file and pack, byte-identical for every seat of
+the role, R11-PROMPT-CACHE), SEAT_MARKER, the seat line, and the commit holding
+PROMPT.md, pinned by SHA, never by the moving ref; PROMPT.md is the seat's own text
+below the marker (`seat_text`), so stub block and PROMPT.md are the whole prompt. The
 prompt is committed first, alone, and PAYLOAD.json on top of it, since a commit
 cannot name its own SHA. --publish
 does the same on the flag path, to `dispatch/<role>-<topic>`, else
@@ -222,11 +225,64 @@ def resolve_model(role: str, group: dict, *, carry_only: bool = False, record_pr
     raise Refusal(f"{group.get('group')} rules no model for its {role} (roster model.{key}): pass --model")
 
 
+SEAT_WHO = {"reviewer": "CLOUD REVIEWER", "fixer": "CLOUD FIXER", "probe": "CLOUD PROBE",
+            "designer": "CLOUD DESIGNER", "design-reviewer": "CLOUD DESIGN REVIEWER"}
+
+#: The line ending a role's constant block (R11-PROMPT-CACHE, tvofi 2026-12-09). A prompt
+#: cache prefix is shared only while the request is byte-identical from its start, so every
+#: event opens with the block `_role_block` builds from the role alone (the footer ban, the
+#: setup and identity, the role file and the policy pack it reads first, the role's standing
+#: lines) and only after this line names the seat: its PR, head, nonce, topic, key and brief.
+SEAT_MARKER = "----- Above: the same for every seat of this role. Below: this seat's own text. -----"
+
+#: The role file each role reads, the second thing after its pack (the setup line's).
+ROLE_READ = {
+    "reviewer": "Role: read dev/governance/roles/fix-review.md and its rules from main, and follow them exactly.",
+    "fixer": ("Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your "
+              "own cut from origin/main."),
+    "designer": "Role: read dev/governance/roles/designer.md from main, and follow it exactly. Write no production code.",
+    "design-reviewer": ("Role: read dev/governance/roles/design-review.md from main, and follow it exactly. Rerun "
+                        "nothing; there is no code."),
+    "probe": "Role: a read-only probe; change no tracked file and send no code to any ref.",
+}
+
+
+def _role_block(role: str) -> str:
+    """The text every seat of `role` opens with, byte for byte, ending in SEAT_MARKER: it
+    reads no seat input (no repo, PR, head, nonce, topic or brief), so two seats of one
+    role fired within the cache lifetime share it as a cached prefix, and the pack the
+    setup line renders at one main sha extends it."""
+    pin = (f"Before any commit, pin the seat identity: `git config user.name {SEAT_NAME} && git config "
+           f"user.email {SEAT_EMAIL}`. ") if role in COMMITTING_ROLES else ""
+    setup = ("Setup: `git fetch --unshallow --tags origin`. " + pin + "The session-start `toolchain:` line "
+             "says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with "
+             "`eval \"$(bash .claude/hooks/session-start.sh --env-lines)\"`. Then run "
+             f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "
+             "Heavy work may still run in the background, with Monitor and no timeout. " + WAIT_LINE)
+    if role in PACK_ROLE:
+        setup += (f" Read your policy once, verbatim, before anything below: `python3 -I tools/policy/role_pack.py "
+                  f"render {PACK_ROLE[role]} --out $HOME/role-pack.md`, then that file in place of your role "
+                  "contract and INSTRUMENTS.md; on REFUSE read those files as before.")
+    lines = [f"{SEAT_WHO[role]} seat. Never send push notifications. " + FOOTER_BAN, setup, ROLE_READ[role]]
+    if role in ("fixer", "reviewer"):
+        lines += [KERNELS_LINE, FOREGROUND_LINE]
+    if role in OWED_REDS_ROLES:
+        lines.append(OWED_REDS_LINE)
+    lines += [f"Never work around a hook or a refusal; {STOP_CHANNEL}.", FRUGAL_LINE, SEAT_MARKER]
+    return "\n".join(lines) + "\n"
+
+
+def seat_text(text: str) -> str:
+    """The per-seat text of a rendered event or prompt: what follows SEAT_MARKER's line,
+    which is what a published PROMPT.md holds (the stub carries the block); a text with no
+    marker is returned whole."""
+    head, sep, tail = text.partition("\n" + SEAT_MARKER + "\n")
+    return tail if sep else text
+
+
 def _seat_line(role: str, repo: str, pr: str, head: str, topic: str, nonce: str) -> str:
-    who = {"reviewer": "CLOUD REVIEWER", "fixer": "CLOUD FIXER", "probe": "CLOUD PROBE",
-           "designer": "CLOUD DESIGNER", "design-reviewer": "CLOUD DESIGN REVIEWER"}[role]
     subject = f"PR #{pr} of {repo}, at head {head}" if pr else f"{repo}, topic {topic}, at head {head}"
-    first = f"{who} seat for {subject}."
+    first = f"{SEAT_WHO[role]} seat for {subject}."
     if nonce:
         first += f" Bus nonce: {nonce}."
     return first + " Never send push notifications."
@@ -238,25 +294,15 @@ def _pointer(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, r
     trigger, so the whole prompt there was paid for several times over; PROMPT.md is
     paid once. `pin` is a SHA, never `ref`: a re-dispatch moves the ref, and a
     running seat's brief may not move with it."""
-    return (_seat_line(role, repo, pr, head, topic, nonce) + " " + FOOTER_BAN + "\n"
+    return (_role_block(role) + _seat_line(role, repo, pr, head, topic, nonce) + "\n"
             f"Your full brief is PROMPT.md at commit {pin} of {ref} (`git fetch origin {pin} && "
-            f"git show {pin}:PROMPT.md`); read it first and follow it exactly.\n")
+            f"git show {pin}:PROMPT.md`); read it once the setup line above is done, and follow it exactly: "
+            "it states your stop channel.\n")
 
 
 def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, brief: str,
             design: str = "", reviewed_head: str = "", verdict: tuple = ()) -> str:
-    first = _seat_line(role, repo, pr, head, topic, nonce) + " " + FOOTER_BAN
-    pin = (f"Before any commit, pin the seat identity: `git config user.name {SEAT_NAME} && git config "
-           f"user.email {SEAT_EMAIL}`. ") if role in COMMITTING_ROLES else ""
-    setup = ("Setup: `git fetch --unshallow --tags origin`. " + pin + "The session-start `toolchain:` line "
-             "says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with "
-             "`eval \"$(bash .claude/hooks/session-start.sh --env-lines)\"`. Then run "
-             f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "
-             "Heavy work may still run in the background, with Monitor and no timeout. " + WAIT_LINE)
-    if role in PACK_ROLE:
-        setup += (f" Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render "
-                  f"{PACK_ROLE[role]} --out $HOME/role-pack.md`, then that file in place of your role "
-                  "contract and INSTRUMENTS.md; on REFUSE read those files as before.")
+    first = _seat_line(role, repo, pr, head, topic, nonce)
     if role == "reviewer":
         # DISPATCH AT THE HANDOFF (Carry 0): no pull request exists yet, so the reviewer reads the
         # body at handoff-body/<topic>, renders no packet and waits on no CI, and returns its
@@ -289,15 +335,14 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
                    f"If the review is not complete then, push `Fix review: blocked {head} ci-wait: <the last "
                    "classify line>` as below.\n")
         body = (
-            "Role: read dev/governance/roles/fix-review.md and its rules from main, and follow them "
-            f"exactly. Fetch the {'handoff' if at_handoff else 'PR'} head with `git fetch origin {head}`; " + where +
+            f"Fetch the {'handoff' if at_handoff else 'PR'} head with `git fetch origin {head}`; " + where +
             (f"This is a later round over the reviewed head {reviewed_head}: its scope is the packet's "
              "`## Review scope` line, the delta and the previous verdict's findings when it reads `delta`, "
              "widened only to the exact already-reviewed code a production (custom_components/) delta puts "
              "at non-obvious risk that CI would not detect, the verdict naming path and risk; an "
              "instrument, test, policy or body delta never widens it (fix-review.md step 12). " if reviewed_head else "") +
             "Verify each claim adversarially: mutate the fix and check the tests fail, and check "
-            "every figure in the body at this head. " + KERNELS_LINE + " Check that it merges with origin/main "
+            "every figure in the body at this head. Check that it merges with origin/main "
             "(`git merge-tree --write-tree origin/main <head>`); block on main only when that reports a "
             "conflict, never on a head that is behind main but merges cleanly (the train re-proves it on "
             "the current main). " + wait_ci +
@@ -332,11 +377,10 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             f"pushes `Fix review: blocked {head} seat-refused: <the refusing line>`; never end your turn while "
             "a background poll runs. After the push, read the ref back with "
             f"`git ls-remote origin refs/heads/probe/{ref_key}-{nonce.strip()[:8]}`, and push again if it does "
-            "not print your commit. " + FOREGROUND_LINE)
+            "not print your commit.")
     elif role == "fixer":
         body = (
-            "Role: read dev/governance/roles/fixer.md from main, and follow it exactly, "
-            f"in a worktree of your own cut from origin/main. Fetch {head} for the base you were given.\n"
+            f"Fetch {head} for the base you were given.\n"
             f"Output: push each verified step, fast-forward only, to refs/heads/{WIP_NS}/{topic} before "
             f"any wait on a background run, so an idle container loses nothing; never step-push to "
             f"handoff/{topic}, whose move updates the pull request. Hand off at your first clean "
@@ -363,11 +407,10 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             "the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body "
             "stops the same way. Push nothing "
             "else, open no pull request and write no delivery row. A return push carries only your own "
-            "result: no system-file dumps, no environment output. " + KERNELS_LINE + " " + FOREGROUND_LINE)
+            "result: no system-file dumps, no environment output.")
     elif role == "designer":
         body = (
-            "Role: read dev/governance/roles/designer.md from main, and follow it exactly. The base "
-            f"is {head} (`git fetch origin {head}`); name it in the note. Write no production code.\n"
+            f"The base is {head} (`git fetch origin {head}`); name it in the note.\n"
             f"Output: write the note as design.md in a directory of your own and run `bash "
             f"tools/audit/seat/bus.sh push-design {topic} <design.md>`, which pushes "
             f"refs/heads/design/{topic}; that push is the return signal, and the design/{topic} tip "
@@ -381,10 +424,9 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
                f"on top of design/{topic}, and do not restart." if verdict else ""))
     elif role == "design-reviewer":
         body = (
-            "Role: read dev/governance/roles/design-review.md from main, and follow it exactly. "
             f"Review the design at refs/heads/design/{topic}, SHA {design}: "
             f"`git fetch origin {design}` and open a detached worktree there. The base the note names "
-            f"is judged against {head}. Rerun nothing; there is no code.\n"
+            f"is judged against {head}.\n"
             f"Output: write verdict.md, whose first line is exactly `Design review: approve {design}` or "
             f"`Design review: revise {design} <class>` (the class is lower-case letters and dashes), "
             f"and run `bash tools/audit/seat/bus.sh push-design-verdict {topic} <verdict.md>`, which "
@@ -397,19 +439,15 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             + (round_context(topic, design, verdict) if verdict else ""))
     else:
         body = (
-            "Role: a read-only probe. Measure what the brief below asks against the tree at "
-            f"{head} (`git fetch origin {head}`); change no tracked file and send no code to any ref.\n"
+            "Measure what the brief below asks against the tree at "
+            f"{head} (`git fetch origin {head}`).\n"
             f"Output: write your result as a body file and run `bash tools/audit/seat/body_push.sh "
             f"{topic} <result.md>`, which pushes refs/heads/handoff-body/{topic}; that push is the "
             "return signal. A return push carries only your own result tokens. Your stop channel: a stop (a "
             "refusal, a hook, a setup REFUSE, an environment failure, a question) writes that body holding the "
             "refusing command and its last lines, and pushes it the same way.")
-    if role in OWED_REDS_ROLES:
-        body += "\n" + OWED_REDS_LINE
     refs = f"your return refs and refs/heads/{WIP_NS}/{topic} and refs/heads/{WIP_NS}/{topic}-body" if role == "fixer" else "your return refs"
-    tail = (f"Never write to any branch except {refs}. Never work around a hook or a refusal; "
-            f"{STOP_CHANNEL}.")
-    text = "\n".join([first, setup, body, tail, FRUGAL_LINE]) + "\n"
+    text = _role_block(role) + "\n".join([first, body, f"Never write to any branch except {refs}."]) + "\n"
     if brief:
         text += "\nBrief (snapshotted when this payload was rendered):\n" + brief.rstrip("\n") + "\n"
     return text
@@ -420,8 +458,8 @@ def render(role: str, head: str, *, env_id: str, model: str, repo: str, pr: str
            design: str = "", pin: str = "", reviewed_head: str = "", verdict: tuple = (),
            group: str = "") -> dict:
     """The payload; with `publish_ref`, its event is the stub naming PROMPT.md at commit
-    `pin` of that ref (`publish_seat`). The event's first line, the stub's or the whole
-    prompt's, ends with the seat key (`token_ledger.header`: `group`, the role, the model,
+    `pin` of that ref (`publish_seat`). Either opens with the role's block (`_role_block`), and
+    the seat line after SEAT_MARKER, the stub's or the whole prompt's, ends with the seat key (`token_ledger.header`: `group`, the role, the model,
     the seat's dispatch name), which the token ledger keys the seat's usage by: every cloud
     seat is fired with a `render` event, so no cloud dispatch path writes an unkeyed one."""
     if role not in ROLES:
@@ -450,14 +488,15 @@ def render(role: str, head: str, *, env_id: str, model: str, repo: str, pr: str
         raise Refusal("a published seat's stub needs the 40-hex commit holding its PROMPT.md")
     text = (_pointer(role, repo, pr, head, topic, nonce, publish_ref, pin) if publish_ref
             else _prompt(role, repo, pr, head, topic, nonce, brief, design, reviewed_head, verdict))
-    # The key ends the first line of the event, stub or whole prompt alike: the event is the
+    # The key ends the seat line, the first after SEAT_MARKER, of the event, stub or whole prompt alike: the event is the
     # seat's first user message, the one line token_ledger.read_transcript reads it from.
     try:
         key = token_ledger.header(group=group, role=role, model=model, seat=f"{role}-{topic or 'rev-' + pr}")
     except token_ledger.Refusal as e:
         raise Refusal(str(e))
-    first, _, rest = text.partition("\n")  # the first line's end: line 2 stays the setup line
-    text = f"{first} {key}\n{rest}"
+    block, rest = text[:len(text) - len(seat_text(text))], seat_text(text)
+    first, _, rest = rest.partition("\n")  # the seat line's end: the block above it stays byte-identical
+    text = f"{block}{first} {key}\n{rest}"
     payload = {"job_config": {"ccr": {
         "environment_id": env_id,
         "session_context": {
@@ -689,12 +728,14 @@ def dispatch_ref(role: str, topic: str, pr: str) -> str:
 
 
 def publish_seat(repo_dir: str, ref: str, role: str, head: str, **args) -> dict:
-    """Publish the seat's whole prompt as PROMPT.md on `ref`, then the payload firing it
-    on top; return that payload, whose event is the stub pinning the prompt's commit.
+    """Publish the seat's own text (`seat_text`: the prompt below SEAT_MARKER, its first
+    line the keyed seat line `cloud_relay.sh` reads) as PROMPT.md on `ref`, then the payload
+    firing it on top; return that payload, whose event is the stub pinning the prompt's
+    commit and carrying the role's block, so the stub and PROMPT.md are the whole prompt.
     The prompt renders first, so every `render` refusal, the host-path one on the
     published PROMPT.md included, pushes nothing; the stub adds only a ref, which
     `_tip` judges before its first read."""
-    prompt = render(role, head, **args)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
+    prompt = seat_text(render(role, head, **args)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"])
     payload = render(role, head, **args, publish_ref=ref, pin=_snapshot(repo_dir, ref, prompt))
     _publish(repo_dir, ref, {"PAYLOAD.json": json.dumps(payload), "PROMPT.md": prompt})
     return payload
@@ -1232,6 +1273,10 @@ def _group_checks(check) -> None:
             git(work, "fetch", "-q", str(origin), "refs/heads/" + line)
             return git(work, "show", "FETCH_HEAD:" + name)
 
+        def whole(line):  # the prompt a published seat reads: its stub's block, then PROMPT.md
+            stub = json.loads(fetched(line, "PAYLOAD.json"))["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
+            return stub[:len(stub) - len(seat_text(stub))] + fetched(line, "PROMPT.md")
+
         line = dispatch()
         check("a group dispatch prints one short line, the ref name",
               line == "dispatch/fixer-r10-x" and "\n" not in line and " " not in line)
@@ -1262,7 +1307,7 @@ def _group_checks(check) -> None:
         check("a design reviewer with no design/<group> to review is refused, for that reason",
               reason("R10-BIG", "design-reviewer") == "no design/r10-big on origin to review")
         ref = dispatch("R10-BIG", "designer")
-        dtext = fetched(ref, "PROMPT.md")
+        dtext = whole(ref)
         check("a designer's ref is dispatch/designer-<group>, pins the base SHA and names its contract",
               ref == "dispatch/designer-r10-big" and tip in dtext
               and "dev/governance/roles/designer.md" in dtext)
@@ -1274,7 +1319,7 @@ def _group_checks(check) -> None:
               "design-verdict/" not in dtext)
         git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/r10-big")
         rref = dispatch("R10-BIG", "design-reviewer")
-        rtext = fetched(rref, "PROMPT.md")
+        rtext = whole(rref)
         check("a design reviewer pins the design tip and the base, names its contract and its one ref",
               rref == "dispatch/design-reviewer-r10-big" and f"Design review: approve {tip}" in rtext
               and tip in rtext and "dev/governance/roles/design-review.md" in rtext
@@ -1370,15 +1415,18 @@ def _group_checks(check) -> None:
               pin and f"of {line} (`git fetch origin {pin} && git show {pin}:PROMPT.md`)" in ptr
               and "FETCH_HEAD" not in ptr and git(work, "show", f"{pin}:PROMPT.md") == msg
               and git(work, "rev-parse", "FETCH_HEAD^").strip() == pin)
-        check("the stub keeps the seat line and the footer ban inline; PROMPT.md is the whole prompt",
-              ptr.startswith("CLOUD FIXER seat for owner/name, topic r10-x, at head " + tip + ".")
-              and FOOTER_BAN in ptr and msg.startswith("CLOUD FIXER") and msg not in ptr)
-        check("the stub payload is far smaller than the prompt: under 1 KB whole less its seat key, the brief absent, "
+        check("the stub opens with the fixer's block (the footer ban in it) and then the seat line; PROMPT.md is the "
+              "seat's own text, opening with the same seat line (cloud_relay.sh reads its first line)",
+              ptr.startswith(_role_block("fixer")) and FOOTER_BAN in ptr
+              and seat_text(ptr).startswith("CLOUD FIXER seat for owner/name, topic r10-x, at head " + tip + ".")
+              and msg.startswith("CLOUD FIXER seat for owner/name, topic r10-x") and msg not in ptr)
+        check("the stub's own text is far smaller than the prompt: under 1 KB less its seat key, the brief absent, "
               "the SHA present",
-              len(fetched(line, "PAYLOAD.json")) - len(" " + (token_ledger.HEADER.search(ptr) or re.search("$", ptr)).group(0))
+              len(seat_text(ptr)) - len(" " + (token_ledger.HEADER.search(ptr) or re.search("$", ptr)).group(0))
               < 1024 < len(msg) and "Fix the thing" not in ptr and pin in ptr)
-        check("without --publish the flag path is unchanged: the whole prompt in its event, nothing published",
-              rc0 == 0 and content(plain.getvalue()) == msg)
+        check("without --publish the flag path is unchanged: the whole prompt in its event, nothing published; it is "
+              "the stub's block and PROMPT.md, byte for byte (R11-PROMPT-CACHE)",
+              rc0 == 0 and content(plain.getvalue()) == _role_block("fixer") + msg)
         check("the roster brief is inlined and the roster tip is the head",
               "Fix the thing in tools/x.py." in msg and tip in msg)
         check("a group with no carry, consumer or enumeration renders its brief and `After:` alone (the null control)",
@@ -1386,13 +1434,13 @@ def _group_checks(check) -> None:
                                                               "Legacy.\n\nAfter: none\n"))
         # CARRY 4 (tvofi 2026-11-01 card 2): the live consumers and the class enumeration, generated.
         ptext = fetched(dispatch("R10-PROD"), "PROMPT.md")
-        pkey = token_ledger.parse_header(ptext.splitlines()[0])
+        pkey = token_ledger.parse_header(ptext.splitlines()[0])  # PROMPT.md is the seat text: line 1 is the seat line
         pstub = content(fetched("dispatch/fixer-r10-prod", "PAYLOAD.json"))
         check("a group seat's prompt keys it, on its first line, by group, role, model and dispatch name, and its "
               "stub, the seat's first user message, ends its first line with the same key (R11-PRE-TOKEN-LEDGER; "
               "review/3898: the stub carried none)",
               pkey is not None and (pkey["group"], pkey["role"], pkey["seat"]) == ("R10-PROD", "fixer", "fixer-r10-prod")
-              and token_ledger.parse_header(pstub.splitlines()[0]) == pkey)
+              and token_ledger.parse_header(seat_text(pstub).splitlines()[0]) == pkey)
         check("a fixer's brief lists the live consumers (after-edged and file-sharing) as the only valid Carry targets, not the done one",
               "Valid `Carry:` targets (live consumers of R10-PROD: groups after it or sharing its files): R10-CONS, R10-SHARE\n" in ptext
               and "R10-DONEC" not in ptext.split("Valid `Carry:` targets")[1])
@@ -2063,9 +2111,49 @@ def self_test() -> int:
           and "role_pack.py" not in prompts["probe"])
     check("the fixer reads its role file, not CLAUDE.md, which the harness already loaded",
           "dev/governance/roles/fixer.md" in prompts["fixer"] and "CLAUDE.md" not in prompts["fixer"])
-    check("every role's prompt ends its first line with its seat key: the role, the model, the dispatch name",
-          all(token_ledger.parse_header(t.splitlines()[0]) == {"group": "-", "role": r, "dimension": "-", "model": "m-1",
+    check("every role's prompt ends its seat line, the first after the marker, with its seat key: the role, the "
+          "model, the dispatch name",
+          all(token_ledger.parse_header(seat_text(t).splitlines()[0]) == {"group": "-", "role": r, "dimension": "-", "model": "m-1",
                                                                  "seat": f"{r}-t-1"} for r, t in prompts.items()))
+    # R11-PROMPT-CACHE: two seats of one role share the event's bytes up to and including the
+    # marker line and differ only after it, whatever the seat inputs; a role-constant edit
+    # moves that prefix for every seat of its role and for no other role (the null control).
+    def seats(role: str) -> list:
+        a = dict(env_id="env_x", model="m-1", repo="owner/name", pr="7", topic="t-1", nonce="abc123", brief="One.\n",
+                 design=head)
+        b = dict(env_id="env_y", model="m-2", repo="other/repo", pr="" if role != "reviewer" else "81",
+                 topic="u-2", nonce="def456", brief="Two.\n", design="f" * 40, group="G-2")
+        h2 = "fedcba9876543210" * 2 + "fedcba98"
+        ev = lambda h, kw, **x: render(role, h, **kw, **x)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
+        return [(ev(head, a), ev(h2, b)), (ev(head, a, publish_ref="dispatch/x-1", pin=head),
+                                           ev(h2, b, publish_ref="dispatch/y-2", pin=h2))]
+
+    def shared(x: str, y: str) -> int:
+        return next((i for i, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
+
+    def block_end(t: str) -> int:  # 0 where the marker is missing, which the checks below then fail on
+        at = t.find("\n" + SEAT_MARKER + "\n")
+        return at + len(SEAT_MARKER) + 2 if at >= 0 else 0
+    pairs = {r: seats(r) for r in ROLES}
+    check("two seats of one role, every role, whole prompt and stub alike, share every byte up to and including "
+          "the marker line, and first differ in the seat line right after it (R11-PROMPT-CACHE)",
+          all(x[:block_end(x)] == y[:block_end(y)] == _role_block(r)
+              and block_end(x) <= shared(x, y) < x.index("\n", block_end(x))
+              for r, ps in pairs.items() for x, y in ps))
+    check("and the five roles' blocks are five distinct texts, each with the marker line once, last",
+          len({_role_block(r) for r in ROLES}) == len(ROLES)
+          and all(_role_block(r).count(SEAT_MARKER) == 1 and _role_block(r).endswith(SEAT_MARKER + "\n") for r in ROLES))
+    moved = {}
+    for r in ROLES:
+        kept = ROLE_READ[r]
+        ROLE_READ[r] = kept + " (edited)"
+        try:
+            moved[r] = {q: [shared(x, x0) < block_end(x0) for (x, _), (x0, _) in zip(seats(q), pairs[q])] for q in ROLES}
+        finally:
+            ROLE_READ[r] = kept
+    check("null control: a role-constant edit (its ROLE_READ line) moves the prefix before the marker of every seat "
+          "of that role, whole prompt and stub, and of no other role's",
+          all(moved[r][q] == [q == r, q == r] for r in ROLES for q in ROLES))
     gen = "Part 1 of 2: build carries 0-4; the others are later parts dispatched at this part's handoff; answer none of them"
     check("a hand brief re-dispatching a split part inherits the part line its ref's prompt held (R11-PRE-TOOLCHAIN-PIN "
           "repair a546de28d0), once",
@@ -2207,13 +2295,16 @@ def self_test() -> int:
         pin = "fedcba9876543210" * 2 + "fedcba98"
         ptr = render(role, head, **base, **a, publish_ref=ref, pin=pin)["job_config"]["ccr"]["events"][0][
             "data"]["message"]["content"]
-        check(f"a published {role}'s event is a stub: the seat line, the footer ban and PROMPT.md at the pinned SHA",
-              ptr.startswith(_seat_line(role, "owner/name", a["pr"], head, a["topic"], a["nonce"]))
+        check(f"a published {role}'s event is a stub: the role's block (the footer ban in it), the seat line and "
+              "PROMPT.md at the pinned SHA",
+              ptr.startswith(_role_block(role))
+              and seat_text(ptr).startswith(_seat_line(role, "owner/name", a["pr"], head, a["topic"], a["nonce"]))
               and f"git fetch origin {pin} && git show {pin}:PROMPT.md" in ptr and f"of {ref} " in ptr
               and sum(FOOTER_BAN in x for x in ptr.splitlines()) == 1 and len(ptr) < len(prompts[role]))
         whole = render(role, head, **base, **a)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
-        check(f"a published {role}'s stub ends its first line with the seat key its whole prompt carries",
-              token_ledger.parse_header(ptr.splitlines()[0]) == token_ledger.parse_header(whole.splitlines()[0])
+        check(f"a published {role}'s stub ends its seat line with the seat key its whole prompt carries there",
+              token_ledger.parse_header(seat_text(ptr).splitlines()[0])
+              == token_ledger.parse_header(seat_text(whole).splitlines()[0])
               is not None)
         check(f"a published {role} with no 40-hex pin is refused", refused(role, publish_ref=ref, pin="")
               and refused(role, publish_ref=ref, pin=ref) and not refused(role, publish_ref=ref, pin=pin))
diff --git a/tools/audit/seat/instruments/churn_guard.py.md b/tools/audit/seat/instruments/churn_guard.py.md
index a72269bb92..f321ed4bfd 100644
--- a/tools/audit/seat/instruments/churn_guard.py.md
+++ b/tools/audit/seat/instruments/churn_guard.py.md
@@ -32,7 +32,7 @@
   hold, is RANK_TOP here and not cp-hotfix there, and the guard follows
   `dispatch_rank` (the gate's definition). Exit 2 with exactly one `churn:
   UNREADABLE <what>` line, no memory written, on any failed read (`owed-reds` rc
-  2 included: RR is never silently 0). Limits: H72 counts only commits that
+  2 included: RR is never silently 0). A gh read refused for its rate limit (a 429, or a 403 naming one: `gh_read.refusal_wait`, its reset from the response or the free `rate_limit`, 60 s for a secondary limit) ends the pass at that read with the same one line, `<what>: rate limited, no read before <UTC>`, and writes only `not_before` into the memory; each pass before it prints `churn: UNREADABLE held: rate limited, no read before <UTC>` and makes no read (R11-CI-RATE-BUDGET-P2). No caller loops in-process, so nothing sleeps: the beat row's next 900 s pass is the retry. Limits: H72 counts only commits that
   survive on the live head, so a force-push that rewrites history lowers it (the
   activity API counts pushes exactly, #4067 12 there against 14 at 600 s, but
   cannot replay and costs a read per pull request); the exposed CHURN-CP set is
diff --git a/tools/audit/seat/instruments/cloud_dispatch.py.md b/tools/audit/seat/instruments/cloud_dispatch.py.md
index ace6a9f087..b6c6c82c5e 100644
--- a/tools/audit/seat/instruments/cloud_dispatch.py.md
+++ b/tools/audit/seat/instruments/cloud_dispatch.py.md
@@ -24,9 +24,10 @@
   (fast-forwarded, an identical tree adds nothing, a render refusal pushes
   nothing) and prints that ref name, the one line a standing trigger is fired
   with. A published payload's event is a stub, not the prompt (the runner
-  echoes the event into the orchestrator): the seat line and the footer ban
-  inline, and PROMPT.md at the commit that holds it, pinned by SHA and never
-  by the moving ref (PROMPT.md is committed alone, PAYLOAD.json on top);
+  echoes the event into the orchestrator): the role's block, then the seat line,
+  and PROMPT.md at the commit that holds it, pinned by SHA and never
+  by the moving ref (PROMPT.md is committed alone, PAYLOAD.json on top; it holds
+  the seat's own text below the marker, its first line the keyed seat line);
   `--publish`
   on the flag path publishes to `dispatch/<role>-<topic>`, else
   `dispatch/<role>-rev-<PR>`, the same way; `dev/audit/harnesses/r10_flow_dispatch_mutants.py`
@@ -74,6 +75,24 @@
   Until a session's setup script writes the profile that sets nothing a caller
   set, a cloud seat runs `tests/entities.py` with `env -u BASH_ENV`.
 
+The prompt cache (R11-PROMPT-CACHE, tvofi 2026-12-09): a cached prefix is shared
+only while the request text is byte-identical from its start, so every event, whole
+prompt or stub, opens with `_role_block(role)`, which reads no seat input: the
+footer ban, the setup line with the seat identity and the `role_pack.py` pack read
+first, the role file, the role's standing lines, then the `SEAT_MARKER` line; the
+seat line with its key, PR, head, nonce, topic and the brief or its pointer follow.
+Two seats of one role whose checkouts are at one main sha therefore share the event
+and the pack they render. `--self-test` checks that two seats of every role share
+every byte through the marker and first differ in the seat line, and that editing
+one role's constant line moves the prefix of every seat of that role and of no other.
+`dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>` prints the shared
+prefix of two reviewers and two fixers at any revision. **A fire batch goes out
+within the cache lifetime of its first fire**: the seats of one role are fired back to
+back, all within 5 min of the first (the cache lifetime `WAIT_LINE` stays under), so
+each later seat reads the block and the pack from the cache the first fire wrote; the
+pacer admits `FIRES_PER_WINDOW` fires at once and so never spreads a batch, and a
+batch larger than that is held by the pacer and starts a new cache lifetime.
+
 Design roles (decision 0014): `--role designer` and `--role design-reviewer`
 take the roster group id as the topic (`dispatch/designer-<group>`,
 `dispatch/design-reviewer-<group>`); only L and XL groups are accepted. The
diff --git a/tools/audit/seat/instruments/token_ledger.py.md b/tools/audit/seat/instruments/token_ledger.py.md
index 1dfa3b1b37..bb90cd59c9 100644
--- a/tools/audit/seat/instruments/token_ledger.py.md
+++ b/tools/audit/seat/instruments/token_ledger.py.md
@@ -4,8 +4,9 @@
   of every seat, apart, keyed by group, role, dimension, model and seat
   (R11-PRE-TOKEN-LEDGER; the process convergence audit d5d7ff81, section 6 row
   a4). Its rules and null controls are the script's docstring; the commands are:
-  - **The key a dispatch writes** (`cloud_dispatch.render` ends the first line of
-    every cloud event with it, the published stub included; a local spawn writes
+  - **The key a dispatch writes** (`cloud_dispatch.render` ends the seat line, the
+    first after the role's constant block and its `SEAT_MARKER` line, of every cloud
+    event with it, the published stub included; a local spawn writes
     it as its brief's first line, which no rule checks, so an unkeyed spawn's row
     is `seat=-` and `check_scopes.py --round` prints its refusal unread):
 
diff --git a/tools/audit/seat/scorecard.py b/tools/audit/seat/scorecard.py
index 9734385d6d..058dfd150c 100644
--- a/tools/audit/seat/scorecard.py
+++ b/tools/audit/seat/scorecard.py
@@ -27,6 +27,14 @@ THE LINES (rule, then the null control the self-test holds it to):
            counts green here and red in A_run.
   A_run    share of the same runs whose run conclusion is success.
            NULL: the same run counts red.
+  A_prod   share of the same runs whose PRODUCT verdict is green, and A_mach of those whose
+  A_mach   MACHINERY is: `tools/ci/gate.py` `status`, loaded by path, over the run's cached
+           listing, each job at its latest attempt, under the push class (R11-CARRY-TOOLCHAIN
+           part B). A run concluded success is green in both without a listing (the shortcut
+           equals the function on its listing, a skipped instrument-self-tests included); a run
+           with no listing, or whose verdict is unread, is `unread`, reported and not guessed.
+           NULL: a success window prints 100% in both; a run red only in a machinery job
+           counts green in A_prod and red in A_mach.
   Y_rev    over the last 50 pull requests by first verdict (the earliest verdict by `t`,
            whatever the order of verdicts.json): share whose first verdict is `merge`.
            NULL: a bus of merge verdicts only prints 100%.
@@ -74,6 +82,7 @@ import argparse
 import ast
 import collections
 import csv
+import importlib.util
 import io
 import json
 import re
@@ -86,6 +95,9 @@ sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script'
 import round_metrics  # noqa: E402
 
 WINDOW_RUNS = 20
+#: The one rule splitting a run's jobs into PRODUCT and MACHINERY (tools/ci is no package).
+GATE_PY = Path(__file__).resolve().parent.parent.parent / "ci" / "gate.py"  # never raises in a temp copy
+GREEN, UNREAD = "green", "unread"  # gate.py's own words, which `status` returns
 WINDOW_PRS = 50
 WINDOW_MERGES = 50
 WINDOW_CANCEL = 50
@@ -112,8 +124,13 @@ def load_family(text: str) -> list:
     return ast.literal_eval(text[i:j].split("=", 1)[1].strip())
 
 
-def line_a(runs: list, gate: dict) -> list[str]:
-    ok = [r for r in sorted(runs, key=lambda r: r["t"]) if r["c"] in ("success", "failure")][-WINDOW_RUNS:]
+def concluded(runs: list) -> list:
+    """A's window: the last WINDOW_RUNS main runs concluded success or failure, oldest first."""
+    return [r for r in sorted(runs, key=lambda r: r["t"]) if r["c"] in ("success", "failure")][-WINDOW_RUNS:]
+
+
+def line_a(ok: list, gate: dict) -> list[str]:
+    """A_gate and A_run over A's window `ok` (`concluded`)."""
     if not ok:
         return ["A_gate  unread (no concluded main run)", "A_run   unread (no concluded main run)"]
     g = collections.Counter("success" if r["c"] == "success" else gate.get(r["id"], "unread") for r in ok)
@@ -124,6 +141,49 @@ def line_a(runs: list, gate: dict) -> list[str]:
             f"A_run   {run_ok}/{len(ok)} = {pct(run_ok, len(ok))}"]
 
 
+def load_gate(path: Path = GATE_PY):
+    """`tools/ci/gate.py` loaded by path, or None when it does not load (its pair lines print unread)."""
+    try:
+        spec = importlib.util.spec_from_file_location("ci_gate", path)
+        mod = importlib.util.module_from_spec(spec)
+        spec.loader.exec_module(mod)
+    except (OSError, ImportError, SyntaxError, AttributeError):  # AttributeError: no spec for the path
+        return None
+    return mod
+
+
+def latest_jobs(doc: dict) -> dict:
+    """A cached listing (every attempt) as `status`'s input: each job name at its latest attempt,
+    (status, conclusion). The cache keeps no status: a job with no conclusion is unfinished."""
+    best = {j["name"]: j for j in sorted(doc["jobs"], key=lambda j: j.get("run_attempt") or 0)}  # the latest wins
+    return {n: ("completed" if j.get("conclusion") else "in_progress", j.get("conclusion")) for n, j in best.items()}
+
+
+def run_pairs(d: Path, status) -> dict:
+    """Run id -> (PRODUCT, MACHINERY) of its cached listing; runs.json holds main's push runs."""
+    out: dict = {}
+    for f in sorted((d / "jobs").glob("jobs_*.json")) if (d / "jobs").is_dir() else []:
+        try:
+            out[int(f.stem.split("_")[1])] = status(latest_jobs(json.loads(f.read_text())), "push")
+        except (OSError, TypeError, KeyError, IndexError, ValueError):
+            continue
+    return out
+
+
+def line_prod(ok: list, pairs: dict | None) -> list[str]:
+    """A_prod and A_mach over A's window `ok` (`concluded`), from `run_pairs`' pairs (None: no gate.py)."""
+    if pairs is None or not ok:
+        why = "tools/ci/gate.py does not load" if pairs is None else "no concluded main run"
+        return [f"A_prod  unread ({why})", f"A_mach  unread ({why})"]
+    out = []
+    for i, name in enumerate(("A_prod", "A_mach")):
+        v = collections.Counter(GREEN if r["c"] == "success" else pairs.get(r["id"], (UNREAD, UNREAD))[i] for r in ok)
+        read = len(ok) - v[UNREAD]
+        out.append(f"{name}  {v[GREEN]}/{read} read = {pct(v[GREEN], read)}  (unread {v[UNREAD]} of {len(ok)})"
+                   if read else f"{name}  0/0 read  (unread {v[UNREAD]} of {len(ok)})")
+    return out
+
+
 def line_review(verdicts: list, fam: list | None) -> list[str]:
     first: dict = {}
     for v in sorted(verdicts, key=lambda v: v["t"]):  # the first verdict is the earliest by t, whatever the file order
@@ -248,7 +308,8 @@ def rd(path: Path):
         return None
 
 
-def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run=sh_out, now: float | None = None) -> list[str]:
+def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run=sh_out, now: float | None = None,
+           gate_py: Path = GATE_PY) -> list[str]:
     out: list[str] = []
     now = time.time() if now is None else now
 
@@ -261,7 +322,11 @@ def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run
 
     runs = load("runs.json")
     gate = round_metrics.gate_conclusions(d)
-    out += line_a(runs, gate) if runs else ["A_gate  unread (runs.json)", "A_run   unread (runs.json)"]
+    ok = concluded(runs) if runs else None
+    out += line_a(ok, gate) if runs else ["A_gate  unread (runs.json)", "A_run   unread (runs.json)"]
+    ci = load_gate(gate_py)
+    out += (line_prod(ok, run_pairs(d, ci.status) if ci else None) if runs
+            else ["A_prod  unread (runs.json)", "A_mach  unread (runs.json)"])
     v = load("verdicts.json")
     ytxt = rd(d.parent / "study" / "work" / "yield.py")
     try:
@@ -294,7 +359,7 @@ def line_round(d: Path, repo: Path | None, now: float) -> list[str]:
 def main(argv: list[str]) -> int:
     if argv[:1] == ["--self-test"]:
         import scorecard_selftest
-        return scorecard_selftest.run(Path(__file__), mutants="--no-mutants" not in argv)
+        return scorecard_selftest.run(Path(__file__), GATE_PY, mutants="--no-mutants" not in argv)
     ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
     ap.add_argument("cmd", choices=["report"])
     ap.add_argument("--dir", required=True, type=Path)
diff --git a/tools/audit/seat/scorecard_selftest.py b/tools/audit/seat/scorecard_selftest.py
index 5c6abf5e86..8856b2227f 100644
--- a/tools/audit/seat/scorecard_selftest.py
+++ b/tools/audit/seat/scorecard_selftest.py
@@ -37,21 +37,54 @@ FAM = [("carry-bookkeeping", r"carry"), ("code", r"code")]
 TRAIN_CLEAN = "BATCH #1001 #1002\nMERGED #1001\nMERGED #1002\n"
 
 
-def cases(sc) -> dict[str, bool]:
+def cases(sc, gate_py: Path) -> dict[str, bool]:
     r: dict[str, bool] = {}
     # A_gate / A_run
     rs = runs([("success", 1)] * 4 + [("failure", 5)])
-    ag, ar = sc.line_a(rs, {5: "success"})  # only a non-gate job failed
+    ag, ar = sc.line_a(sc.concluded(rs), {5: "success"})  # only a non-gate job failed
     r["A_gate null: a run failing only outside the gate job counts green"] = "5/5 read = 100%" in ag
     r["A_run null: the same run counts red"] = ar.startswith("A_run   4/5 = 80%")
-    ag, _ = sc.line_a(rs, {5: "failure"})
+    ag, _ = sc.line_a(sc.concluded(rs), {5: "failure"})
     r["A_gate planted: a run whose gate job failed counts red"] = "4/5 read = 80%" in ag
-    ag, _ = sc.line_a(rs, {})
+    ag, _ = sc.line_a(sc.concluded(rs), {})
     r["A_gate: a failed run with no job listing is unread, not guessed"] = "4/4 read = 100%" in ag and "unread 1 of 5" in ag
-    ag, ar = sc.line_a(runs([("cancelled", 9)] + [("success", 1)] * 2), {})
+    ag, ar = sc.line_a(sc.concluded(runs([("cancelled", 9)] + [("success", 1)] * 2)), {})
     r["A_*: a cancelled run is not a concluded run"] = "2/2" in ag and "2/2" in ar
-    ag, ar = sc.line_a(runs([("failure", 100 + i) for i in range(5)] + [("success", i) for i in range(20)]), {})
+    ag, ar = sc.line_a(sc.concluded(runs([("failure", 100 + i) for i in range(5)] + [("success", i) for i in range(20)])), {})
     r["A_*: only the last 20 concluded runs are read"] = "20/20 read = 100%" in ag and "20/20 = 100%" in ar
+    # A_prod / A_mach: gate.py's `status` per cached run (R11-CARRY-TOOLCHAIN part B)
+    pr, ma = sc.line_prod(sc.concluded(rs), {5: ("green", "red")})  # a run red only in machinery
+    r["A_prod planted: a run red only in machinery counts green in A_prod"] = "5/5 read = 100%" in pr
+    r["A_mach planted: the same run counts red in A_mach"] = ma.startswith("A_mach  4/5 read = 80%")
+    pr, ma = sc.line_prod(sc.concluded(rs), {5: ("red", "green")})
+    r["A_prod planted: a run red in a product job counts red, and green in A_mach"] = \
+        pr.startswith("A_prod  4/5 read = 80%") and ma.startswith("A_mach  5/5 read = 100%")
+    pr, ma = sc.line_prod(sc.concluded(runs([("success", i) for i in range(25)])), {})
+    r["A_prod, A_mach null: a success window prints 100% with no listing"] = \
+        pr.startswith("A_prod  20/20 read = 100%") and ma.startswith("A_mach  20/20 read = 100%")
+    pr, ma = sc.line_prod(sc.concluded(rs), {})
+    r["A_prod: a failed run with no job listing is unread, not guessed"] = "4/4 read" in pr and "unread 1 of 5" in pr and "unread 1 of 5" in ma
+    r["A_prod: no gate.py, every pair line unread"] = all("unread (tools/ci/gate.py" in x for x in sc.line_prod(sc.concluded(rs), None))
+    r["A_prod: no concluded run, every pair line unread"] = all("unread (no concluded main run)" in x for x in sc.line_prod([], {}))
+    ci = sc.load_gate(gate_py)
+    if ci is None:
+        r["A_prod: tools/ci/gate.py loads by path"] = False
+    else:
+        full = [{"name": n, "conclusion": "success", "run_attempt": 1} for n in (*ci.REQUIRED["push"], *ci.MACHINERY_JOBS)]
+        skip = [dict(j, conclusion="skipped") if j["name"] == "governance / instrument-self-tests" else j for j in full]
+        r["[dr11] a success run with a skipped instrument-self-tests: the shortcut equals the function"] = \
+            ci.status(sc.latest_jobs({"jobs": skip}), "push") == ("green", "green")
+        r["[dr11] null: a skipped required product job reads red, never not-applicable"] = \
+            ci.status(sc.latest_jobs({"jobs": [dict(j, conclusion="skipped") if j["name"] == "tests / typing" else j
+                                               for j in full]}), "push")[0] == "red"
+        rerun = full + [{"name": "tests / typing", "conclusion": "failure", "run_attempt": 0}]
+        r["A_prod: a job is read at its latest attempt"] = ci.status(sc.latest_jobs({"jobs": rerun}), "push") == ("green", "green")
+        r["A_prod null: the same job red at its latest attempt reads red"] = \
+            ci.status(sc.latest_jobs({"jobs": [dict(j, run_attempt=2) for j in rerun if j["conclusion"] == "failure"] + full}),
+                      "push")[0] == "red"
+        r["A_prod: a cached job with no conclusion is unfinished, so unread"] = \
+            ci.status(sc.latest_jobs({"jobs": [dict(j, conclusion=None) if j["name"] == "tests / typing" else j
+                                               for j in full]}), "push")[0] == "unread"
     # Y_rev / M_first
     bus = verdicts([(i, "merge", "none") for i in range(60)])
     y, m = sc.line_review(bus, FAM)
@@ -145,10 +178,14 @@ def cases(sc) -> dict[str, bool]:
         (Path(td) / "study" / "work" / "yield.py").write_text(f"FAMILY = {FAM!r}\ndef fam(c):\n    pass\n")
         (Path(td) / "train.log").write_text(TRAIN_CLEAN)
         (Path(td) / "sweep.txt").write_text("dispatch recycle\n")
-        out = sc.report(d, Path(td) / "train.log", None, Path(td) / "sweep.txt")
-        r["report: ten lines' worth over a planted state dir (S unread without a checkout)"] = \
-            len(out) == 10 and not any("unread (" in x for x in out if x[:2] not in ("S ", "R ")) and out[0].startswith("A_gate  5/5")
+        out = sc.report(d, Path(td) / "train.log", None, Path(td) / "sweep.txt", gate_py=gate_py)
+        r["report: twelve lines' worth over a planted state dir (S unread without a checkout)"] = \
+            len(out) == 12 and not any("unread (" in x for x in out if x[:2] not in ("S ", "R ")) and out[0].startswith("A_gate  5/5")
         r["report: A_gate reads the job named gate, not the last job listed"] = out[0].startswith("A_gate  5/5 read = 100%") and out[1].startswith("A_run   4/5")
+        r["report: A_prod and A_mach read the cached listing through gate.py's status"] = \
+            out[2].startswith("A_prod  4/4 read = 100%  (unread 1 of 5") and out[3].startswith("A_mach  4/5 read = 80%")
+        r["report null: a gate.py that does not load prints the pair lines unread"] = \
+            all("unread (tools/ci/gate.py" in x for x in sc.report(d, Path(td) / "train.log", None, None, gate_py=Path(td) / "no.py")[2:4])
         r["report: K reads the sweep record it is given"] = "K 1 " in out[-2] and "K unread" not in out[-2]
         r["report: without a checkout the round lines are one unread R line"] = out[-1].startswith("R       unread (")
         empty = sc.report(Path(td) / "none", Path(td) / "none.log", None, None)
@@ -161,6 +198,12 @@ def cases(sc) -> dict[str, bool]:
 MUTANTS = {
     "A_gate reads the run conclusion": ('"success" if r["c"] == "success" else gate.get(r["id"], "unread")', 'r["c"]', "A_gate null"),
     "A_gate window": ("WINDOW_RUNS = 20", "WINDOW_RUNS = 21", "only the last 20"),
+    "A_prod reads MACHINERY": ("enumerate((\"A_prod\", \"A_mach\"))", "zip((1, 0), (\"A_prod\", \"A_mach\"))",
+                               "A_prod planted: a run red only"),
+    "A_prod shortcut off": ('GREEN if r["c"] == "success" else', 'GREEN if False else', "A_prod, A_mach null"),
+    "A_prod unread guessed": ('pairs.get(r["id"], (UNREAD, UNREAD))[i]', 'pairs.get(r["id"], (GREEN, GREEN))[i]', "A_prod: a failed run with no job"),
+    "latest attempt": ('key=lambda j: j.get("run_attempt") or 0)', 'key=lambda j: -(j.get("run_attempt") or 0))', "A_prod: a job is read at its latest"),
+    "no conclusion unfinished": ('"completed" if j.get("conclusion") else "in_progress"', '"completed"', "A_prod: a cached job with no conclusion"),
     "A_run counts cancelled green": ('sum(r["c"] == "success" for r in ok)', 'sum(r["c"] != "cancelled" for r in ok)', "A_run null"),
     "Y_rev not merge": ('first_merge = sum(v["kind"] == "merge"', 'first_merge = sum(v["kind"] != "merge"', "Y_rev null"),
     "Y_rev window": ("WINDOW_PRS = 50", "WINDOW_PRS = 51", "Y_rev null"),
@@ -188,7 +231,7 @@ MUTANTS = {
 }
 
 
-def run(path: Path, mutants: bool = True) -> int:
+def run(path: Path, gate_py: Path, mutants: bool = True) -> int:
     bad: list[str] = []
 
     def show(res: dict[str, bool]) -> None:
@@ -197,7 +240,7 @@ def run(path: Path, mutants: bool = True) -> int:
             if not ok:
                 bad.append(name)
 
-    show(cases(load(path)))
+    show(cases(load(path), gate_py))
     if mutants:
         src = path.read_text()
         here = Path(__file__).resolve()
@@ -210,7 +253,8 @@ def run(path: Path, mutants: bool = True) -> int:
                 (Path(td) / path.name).write_text(src.replace(old, new))
                 (Path(td) / here.name).write_text(here.read_text())
                 (Path(td) / "round_metrics.py").write_text(path.with_name("round_metrics.py").read_text())
-                p = subprocess.run([sys.executable, "-I", str(Path(td) / here.name)], capture_output=True, text=True, timeout=120)
+                p = subprocess.run([sys.executable, "-I", str(Path(td) / here.name), str(gate_py)],
+                                   capture_output=True, text=True, timeout=120)
             killed = p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines())
             print(("ok   " if killed else "FAIL ") + f"mutant killed: {name} (by '{case}')")
             if not killed:
@@ -219,5 +263,5 @@ def run(path: Path, mutants: bool = True) -> int:
     return 1 if bad else 0
 
 
-if __name__ == "__main__":  # a mutant copy runs its cases only
-    sys.exit(run(Path(__file__).with_name("scorecard.py"), mutants=False))
+if __name__ == "__main__":  # a mutant copy runs its cases only, given the real gate.py's path
+    sys.exit(run(Path(__file__).with_name("scorecard.py"), Path(sys.argv[1]), mutants=False))
diff --git a/tools/audit/seat/token_ledger.py b/tools/audit/seat/token_ledger.py
index c836eab0e9..8bb364e8db 100644
--- a/tools/audit/seat/token_ledger.py
+++ b/tools/audit/seat/token_ledger.py
@@ -17,8 +17,9 @@ model=M seat=S` (`header`; `-` for a field that does not apply) into the seat's
 first message, at a line's start or after a space. `collect` reads it from the
 first user message of each transcript, and from no later one. The paths that
 write it: every cloud seat is fired with a `cloud_dispatch.render` event, and
-`render` ends that event's first line with the key, the stub `publish_seat`
-fires included. Residue, by category: a local seat spawned by a host session's
+`render` ends that event's seat line, the first after cloud_dispatch.SEAT_MARKER
+(the role's constant block comes first, R11-PROMPT-CACHE), with the key, the stub
+`publish_seat` fires included. Residue, by category: a local seat spawned by a host session's
 Agent tool, whose first message the spawning session writes and no rule keys;
 its row is `seat=-`, and check_scopes --round prints its refusal unread while
 the graded window holds one (`ledger_unread`).
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index dc8712e860..8e45a3a3b5 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -12787,17 +12787,23 @@
     "tools/audit/seat/round_metrics.py",
     "tools/audit/seat/scorecard.py",
     "tools/audit/seat/scorecard_selftest.py",
-    "tools/audit/seat/topic_grammar.py"
+    "tools/audit/seat/topic_grammar.py",
+    "tools/ci/gate.py",
+    "tools/ci/ghapi.py",
+    "tools/ci/prelude.py",
+    "tools/ci/shards.py"
    ],
    "probes": [
     ".",
     "dev/governance/dimensions/D8.md",
     "tools",
     "tools/audit",
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/ci"
    ],
    "dirs": [
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/ci"
    ],
    "index": false,
    "objects": false,
diff --git a/tools/ci/shards.py b/tools/ci/shards.py
index 84179e4874..75561f48f2 100644
--- a/tools/ci/shards.py
+++ b/tools/ci/shards.py
@@ -131,7 +131,6 @@ READERS = {
     "tools/pr/ci_predict.py": "label",
     "tools/pr/merge_main_bot.py": "fixture",
     "tools/pr/prepr.sh": "fixture",
-    "tools/release/stamp.py": "fixture",
 }
 
 
diff --git a/tools/release/stamp.py b/tools/release/stamp.py
index 6bf02bd365..ac4c4a94ee 100755
--- a/tools/release/stamp.py
+++ b/tools/release/stamp.py
@@ -18,10 +18,14 @@ claim file turned main red. So every rule below is a refusal, not a warning:
 
   1. The working tree is a checkout of origin/main (fetched), clean except for
      RELEASE_NOTES.md -- the stamper writes the notes section by hand first.
-  2. The `gate` job of HEAD's `ci.yml` push run has completed and succeeded
-     (R10-CI-LAYOUT P2b, B3: on push gate.py owes every job whose failure
-     reddened the old Tests push run, coverage-ratchet included; ci-ratchet
-     is report-only, gate.py's PUSH_REPORT_ONLY), so a release never publishes ahead of the unscoped gate; a
+  2. The PRODUCT verdict of HEAD's `ci.yml` push run is green: `tools/ci/gate.py`
+     `status` over the run's latest jobs, every job the push class requires
+     less MACHINERY_JOBS (coverage-ratchet included; ci-ratchet is report-only,
+     gate.py's PUSH_REPORT_ONLY), so a release never publishes ahead of the
+     unscoped product checks, and a main red only in a machinery job (the
+     `gate` job then red too) stamps (R11-CARRY-TOOLCHAIN part B, design
+     a37706d599 section 2 "Status"). `--gate-check [SHA]` prints the pair,
+     PRODUCT and MACHINERY, per run at a sha and writes nothing. A
      HEAD with no ci.yml push run predates the umbrella and is read off its
      Tests push run instead (`tests_run_fallback`). --allow-red
      overrides, loudly, for a red main whose cause is already understood.
@@ -126,6 +130,7 @@ from __future__ import annotations
 
 import argparse
 import contextlib
+import importlib.util
 import inspect
 import io
 import json
@@ -213,7 +218,6 @@ TESTS_WORKFLOW = "Tests"
 TESTS_WORKFLOW_FILE = "tests.yml"
 CI_WORKFLOW = "CI"
 CI_WORKFLOW_FILE = "ci.yml"
-GATE_JOB = "gate"
 GATE_RUN_LIMIT = 5
 GATE_TIMEOUT_S = 30.0
 # The deploy-key push. The URL is derived from REPO, never read off or written
@@ -771,21 +775,32 @@ def is_ci_run(run: dict) -> bool:
             or (run.get("path") or "").rsplit("/", 1)[-1] == CI_WORKFLOW_FILE)
 
 
-def gate_runs(payload: dict, jobs_of, limit: int = GATE_RUN_LIMIT) -> "list[dict] | None":
-    """B3: each of HEAD's newest five ci.yml push runs reduced to its `gate`
-    job -- that job's own status and conclusion, never the run's, whose other
-    jobs gate already judged -- or None when HEAD has no ci.yml push run (a
-    pre-umbrella HEAD, the fallback's). A completed run whose jobs name no
-    gate concluded "no gate job": not green."""
-    ci = [r for r in (payload.get("workflow_runs") or []) if is_ci_run(r)][:limit]
-    if not ci:
+def ci_gate():
+    """`tools/ci/gate.py`, loaded by path (tools/ci is no package): its `status` is the one rule
+    splitting a run's jobs into PRODUCT and MACHINERY, so rule 2 keeps no copy of either set."""
+    spec = importlib.util.spec_from_file_location("ci_gate", ROOT / "tools" / "ci" / "gate.py")
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def product_runs(payload: dict, jobs_of, ci, limit: int = GATE_RUN_LIMIT) -> "list[dict] | None":
+    """Each of HEAD's newest five ci.yml push runs reduced to its PRODUCT verdict, `ci.status`
+    over the run's latest jobs under the push class (MACHINERY beside it, read by --gate-check),
+    or None when HEAD has no ci.yml push run (a pre-umbrella HEAD, the fallback's). Green is
+    final and red is final, whatever the run still runs; unread is pending while the run runs and
+    concluded "product unread", not green, once it completed."""
+    ci_runs = [r for r in (payload.get("workflow_runs") or []) if is_ci_run(r)][:limit]
+    if not ci_runs:
         return None
     out = []
-    for r in ci:
-        g = [j for j in jobs_of(r.get("id")) if j.get("name") == GATE_JOB]
-        st = g[0].get("status") if g else r.get("status")
-        concl = g[0].get("conclusion") if g else ("no gate job" if st == "completed" else None)
-        out.append({"status": st, "conclusion": concl, "databaseId": r.get("id")})
+    for r in ci_runs:
+        prod, mach = ci.status({j.get("name"): (j.get("status"), j.get("conclusion"))
+                                for j in jobs_of(r.get("id"))}, "push")
+        done = prod != ci.UNREAD or r.get("status") == "completed"
+        out.append({"status": "completed" if done else r.get("status"),
+                    "conclusion": ("success" if prod == ci.GREEN else f"product {prod}") if done else None,
+                    "product": prod, "machinery": mach, "databaseId": r.get("id")})
     return out
 
 
@@ -1252,43 +1267,90 @@ def self_test() -> int:
     check("rule 2: a source that cannot answer refuses, it does not raise",
           not unreadable[0] and "could not read the gate" in unreadable[1])
 
-    # B3 (R10-CI-LAYOUT P2b): HEAD's ci.yml push run is judged by its `gate`
-    # job, never by the run's conclusion; a HEAD with no ci.yml push run is
-    # the fallback's, read off Tests as before.
+    # Part B of R11-CARRY-TOOLCHAIN (design a37706d599 section 2 "Status"): HEAD's ci.yml push
+    # run is judged by its PRODUCT verdict, gate.py's `status` over the run's latest jobs, never by
+    # the run's conclusion nor by the `gate` job, which MACHINERY also reddens; a HEAD with no
+    # ci.yml push run is the fallback's, read off Tests as before.
     def world(runs: list[dict], jobs: dict) -> dict:
         def get(path: str) -> dict:
             if path == runs_path("cafe"):
                 return {"workflow_runs": runs}
             rid = int(path.split("/actions/runs/")[1].split("/")[0])
-            return {"jobs": jobs.get(rid, [])}
+            return {"jobs": jobs[rid]}  # a run the world does not hold is a read failure, never an empty listing
         return {"gh": get, "rest": get}
 
     ci_run = {"id": 41, "name": "CI", "path": ".github/workflows/ci.yml", "status": "completed",
               "conclusion": "failure"}
     tests_ok = {"id": 40, "name": "Tests", "path": ".github/workflows/tests.yml", "status": "completed",
                 "conclusion": "success"}
+    ci = ci_gate()
 
-    def job(concl, name=GATE_JOB, status="completed"):
+    def job(concl, name="gate", status="completed"):
         return {"name": name, "status": status, "conclusion": concl}
-    g_ok = tests_gate("cafe", fetchers=world([ci_run], {41: [job("success"), job("failure", "tests / nightly-ha")]}))
-    check("B3: the ci.yml push run's gate success is green, whatever the run concluded", g_ok[0])
-    g_red = tests_gate("cafe", fetchers=world([ci_run], {41: [job("failure")]}))
-    check("B3: a red push gate (a red coverage-ratchet reddens it) refuses, naming the gate",
-          not g_red[0] and "gate" in g_red[1] and "failure" in g_red[1])
-    check("B3: a gate that did not succeed is never green: RATE-LIMITED (a failed job), skipped, "
-          "cancelled, absent",
+
+    def listing(**over):  # every job a push run owes, green, then `over` (name -> conclusion, a job, or None: absent)
+        js = {n: job("success", n) for n in (*ci.REQUIRED["push"], *ci.MACHINERY_JOBS, "gate")}
+        js.update({n: None if v is None else v if isinstance(v, dict) else job(v, n) for n, v in over.items()})
+        return [j for j in js.values() if j is not None]
+    mach_red = listing(**{"tests / closures": "failure", "gate": "failure"})
+    g_mach = tests_gate("cafe", fetchers=world([ci_run], {41: mach_red}))
+    check("part B: a push run red only in machinery (tests / closures, so gate red) stamps: PRODUCT green",
+          g_mach[0])
+    g_ok = tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / nightly-ha": "failure"})}))
+    check("part B null: a green product with a red job no class requires is green, whatever the run concluded",
+          g_ok[0])
+    g_red = tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / coverage-ratchet": "failure"})}))
+    check("part B: a red product job (a red coverage-ratchet) refuses, naming PRODUCT red",
+          not g_red[0] and "product red" in g_red[1])
+    check("part B: a product that is not green is never green: failed, skipped, absent, cancelled",
           not any(tests_gate("cafe", fetchers=world([ci_run], {41: js}))[0]
-                  for js in ([job("failure")], [job("skipped")], [job("cancelled")], [job("success", "tests / fast (3.14)")])))
-    check("B3: a gate still running is not green",
-          not tests_gate("cafe", fetchers=world([dict(ci_run, status="in_progress")],
-                                                 {41: [job(None, status="in_progress")]}))[0])
-    check("B3: once HEAD has a ci.yml push run, a green Tests run there does not stand in for a red gate",
-          not tests_gate("cafe", fetchers=world([ci_run, tests_ok], {41: [job("failure")]}))[0])
+                  for js in (listing(**{"tests / typing": "failure"}), listing(**{"tests / typing": "skipped"}),
+                             listing(**{"tests / typing": None}), listing(**{"tests / typing": "cancelled"}))))
+    check("part B: a product job still running in a running run is pending, not green, not settled",
+          tests_gate("cafe", fetchers=world([dict(ci_run, status="in_progress")],
+                                            {41: listing(**{"tests / typing": job(None, "tests / typing", "in_progress")})}))
+          == (False, "no completed ci.yml push run's PRODUCT for HEAD yet; 1 run(s) still in progress"))
+    check("part B: a completed run whose product is unread is concluded, not green",
+          tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / typing": None})}))
+          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product unread']"))
+    check("part B: once HEAD has a ci.yml push run, a green Tests run there does not stand in for a red product",
+          tests_gate("cafe", fetchers=world([ci_run, tests_ok], {41: listing(**{"tests / typing": "failure"})}))
+          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product red']"))
+    check("part B null: an empty listing (no product job read) is not green",
+          tests_gate("cafe", fetchers=world([ci_run], {41: []}))
+          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product unread']"))
     fb = tests_gate("cafe", fetchers=world([tests_ok], {}))
     check("fallback: a pre-umbrella HEAD (no ci.yml push run) is read off its Tests push run",
           fb[0] and "Tests run" in fb[1])
     check("fallback null: a pre-umbrella HEAD whose Tests run is red refuses",
           not tests_gate("cafe", fetchers=world([dict(tests_ok, conclusion="failure")], {}))[0])
+    # the check flag: the pair per run at a sha, read-only, exit 0 on every read
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check("cafe", fetchers=world([ci_run], {41: mach_red}))
+    check("part B check flag: prints PRODUCT and MACHINERY per run and exits 0",
+          rc == 0 and out.getvalue() == "stamp: gate-check cafe run=41 PRODUCT green MACHINERY red\n")
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check("cafe", which=lambda name: None, fetchers={"rest": _no_gh})
+    check("part B check flag: an unreadable source prints its reason and still exits 0, writing nothing",
+          rc == 0 and out.getvalue().startswith("stamp: gate-check cafe unread (could not read the gate"))
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check_ref("main", run=lambda *a: "cafe\n" if a == ("git", "rev-parse", "main") else "",
+                            fetchers=world([ci_run], {41: mach_red}))
+    check("part B check flag: the ref is resolved by git rev-parse, then read",
+          rc == 0 and out.getvalue() == "stamp: gate-check cafe run=41 PRODUCT green MACHINERY red\n")
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check("cafe", fetchers=world([tests_ok], {}))
+    seen: list = []
+    rc_main = main(["--gate-check", "abc123"], check=lambda ref: seen.append(ref) or 0)
+    rc_bare = main(["--gate-check"], check=lambda ref: seen.append(ref) or 0)
+    check("part B check flag: main takes --gate-check before the --bump/--title requirement, the ref as given, HEAD bare",
+          rc_main == 0 and rc_bare == 0 and seen == ["abc123", "HEAD"])
+    check("part B check flag null: a pre-umbrella HEAD has no pair",
+          rc == 0 and out.getvalue() == "stamp: gate-check cafe no ci.yml push run (pre-umbrella: rule 2 reads Tests)\n")
 
     # R10-FLY-GH-READ-RETRY carry 6: rule 2's two sources read under gh_read's
     # rule. Each source is driven through its own production function with a
@@ -1495,7 +1557,7 @@ def self_test() -> int:
           _pr.count("args.push_key, args.known_hosts") == 2)
     # rindex: main() is the last function, and these literals also occur in
     # this check's own source above it.
-    _pre = _push_src[_push_src.rindex("    args = ap.parse_args()"):]
+    _pre = _push_src[_push_src.rindex("    args = ap.parse_args(argv)"):]
     _pre = _pre[:_pre.index("    # Rule 1: a fetched, clean checkout")]
     check("push: the key is checked before rule 1, and a problem refuses",
           "problem = push_key_problem(args.push_key, args.known_hosts)" in _pre
@@ -1878,7 +1940,7 @@ def self_test() -> int:
 
     # Where main() calls it, and the null control: --dry-run returns before
     # the commit, so it writes nothing and never reaches the self-check.
-    _main_src = _push_src[_push_src.rindex("    args = ap.parse_args()"):]
+    _main_src = _push_src[_push_src.rindex("    args = ap.parse_args(argv)"):]
     check("claims self-check: main publishes only through publish_stamp, after the tag",
           -1 < _main_src.find('sh("git", "tag", f"v{nxt}")')
           < _main_src.find("return publish_stamp(args, nxt, head)")
@@ -2210,23 +2272,43 @@ def get_rest(path: str, opener=None, sleep=time.sleep) -> dict:
     return json.loads(raw.decode("utf-8"))
 
 
-def tests_gate(head: str, which=shutil.which, fetchers: dict | None = None) -> tuple[bool, str]:
-    """Rule 2's evidence, from gh or from REST: HEAD's ci.yml push `gate`
-    (gate_runs), else the pre-umbrella fallback. Never raises: a source that
-    cannot answer is a not-green verdict carrying its reason, so --allow-red
-    governs 'the gate says red' and 'nothing here can read the gate' alike."""
+def read_gate(head: str, which=shutil.which, fetchers: dict | None = None):
+    """(payload, product runs or None, None), or (None, None, why) when the source cannot answer:
+    rule 2's one read, from gh or from REST. Never raises."""
     source = gate_source(which)
     get = (fetchers or {"gh": get_gh, "rest": get_rest})[source]
     try:
         payload = get(runs_path(head))
-        runs = gate_runs(payload, lambda rid: get(jobs_path(rid)).get("jobs") or [])
+        return payload, product_runs(payload, lambda rid: get(jobs_path(rid)).get("jobs") or [], ci_gate()), None
     except Exception as exc:  # every failure to read is a verdict, never a crash
         stderr = getattr(exc, "stderr", None)  # gh's own complaint, when it is gh
         detail = stderr.strip().splitlines()[-1] if stderr else f"{type(exc).__name__}: {exc}"
-        return False, f"could not read the gate for HEAD via {source}: {detail}"
+        return None, None, f"could not read the gate for HEAD via {source}: {detail}"
+
+
+def tests_gate(head: str, which=shutil.which, fetchers: dict | None = None) -> tuple[bool, str]:
+    """Rule 2's evidence: HEAD's ci.yml push PRODUCT (product_runs), else the pre-umbrella
+    fallback. Never raises: a source that cannot answer is a not-green verdict carrying its
+    reason, so --allow-red governs 'the product is red' and 'nothing here can read it' alike."""
+    payload, runs, why = read_gate(head, which, fetchers)
+    if why:
+        return False, why
     if runs is None:
         return gate_verdict(tests_run_fallback(payload))
-    return gate_verdict(runs, "ci.yml push run's gate")
+    return gate_verdict(runs, "ci.yml push run's PRODUCT")
+
+
+def gate_check(head: str, which=shutil.which, fetchers: dict | None = None) -> int:
+    """--gate-check: the pair, PRODUCT and MACHINERY, of each of HEAD's ci.yml push runs, one
+    line each. Read-only: it writes nothing and exits 0 on every read, an unreadable one included."""
+    _, runs, why = read_gate(head, which, fetchers)
+    if why:
+        print(f"stamp: gate-check {head} unread ({why})")
+    elif runs is None:
+        print(f"stamp: gate-check {head} no ci.yml push run (pre-umbrella: rule 2 reads Tests)")
+    for r in runs or []:
+        print(f"stamp: gate-check {head} run={r['databaseId']} PRODUCT {r['product']} MACHINERY {r['machinery']}")
+    return 0
 
 
 # --- the D6 register, re-recorded before the commit (rule "register") --------
@@ -2932,7 +3014,12 @@ def stamp_hold(armed: bool, key: str | None = None, known_hosts: str | None = No
                   "old enough, or delete it by hand", file=sys.stderr)
 
 
-def main() -> int:
+def gate_check_ref(ref: str, run=None, **read) -> int:
+    """--gate-check's entry: the ref resolved by git (`run`, default `sh`), then `gate_check`."""
+    return gate_check((run or sh)("git", "rev-parse", ref).strip(), **read)
+
+
+def main(argv: "list[str] | None" = None, check=gate_check_ref) -> int:
     ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
     ap.add_argument("--bump", choices=("patch", "minor", "major"),
                     help="patch or minor; major refuses, pointing at --round-close (decision 0016)")
@@ -2954,10 +3041,15 @@ def main() -> int:
     ap.add_argument("--no-flush", action="store_true",
                     help="do not dispatch the record beat for a window that owes rows; rule 5 "
                          "decides alone")
+    ap.add_argument("--gate-check", nargs="?", const="HEAD", metavar="SHA",
+                    help="print PRODUCT and MACHINERY of each ci.yml push run at SHA (default HEAD); "
+                         "writes nothing, takes no other flag")
     ap.add_argument("--self-test", action="store_true")
-    args = ap.parse_args()
+    args = ap.parse_args(argv)
     if args.self_test:
         return self_test()
+    if args.gate_check is not None:
+        return check(args.gate_check)
     if not (args.bump or args.round_close is not None) or not args.title:
         ap.error("--bump or --round-close, and --title, are required (or --self-test)")
     why = title_refusal(args.title)
@@ -2995,7 +3087,7 @@ def stamp_run(args) -> int:
     if any(not l.endswith("RELEASE_NOTES.md") for l in dirty):
         raise Refuse(1, f"working tree has changes beyond RELEASE_NOTES.md: {dirty}")
 
-    # Rule 2: HEAD's unscoped gate is green, read through gh or through REST.
+    # Rule 2: HEAD's unscoped PRODUCT is green, read through gh or through REST.
     # One verdict, one refusal, one override, whichever source answered.
     green, why = tests_gate(head)
     if not green:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
