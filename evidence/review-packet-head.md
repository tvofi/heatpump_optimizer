# Review packet #4175
head: 81b547365806ec71fb1f2c0e18bc9bf340830108
base: 884ac91c80b41cb9b7d40d73830bf97e43f94684

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=150881386979 success
arch-score / arch-score id=150881068568 success
budget-raise-gate / budget-raise-gate id=150881068547 failure
cancel-superseded id=150880683793 success
codeql id=150881070151 skipped
codeql / Analyze (actions) id=150880894909 success
codeql / Analyze (javascript-typescript) id=150880894917 success
codeql / Analyze (python) id=150880894954 success
gate id=150881695060 failure
governance id=150881070267 skipped
governance / env-matrix id=150880894723 success
governance / instrument-self-tests id=150880894759 success
governance / policy-docs id=150880894745 success
governance / record id=150880896098 skipped
governance / wave-script id=150880894823 success
hassfest id=150881069642 skipped
hassfest / hassfest id=150880894669 success
kernel-points id=150881069720 skipped
pr-contract id=150881696308 skipped
prelude id=150880683402 success
sweep-self id=150882364409 skipped
tests id=150881070298 skipped
tests / arch-instrument id=150881226933 success
tests / briefs id=150880894776 success
tests / browser id=150881227006 success
tests / claims-autofix id=150887079599 skipped
tests / closure-scope id=150880894758 success
tests / closures id=150881226954 failure
tests / closures-autofix id=150893171747 success
tests / coverage id=150881227039 in_progress
tests / fast (3.14, 1/4) id=150881226974 success
tests / fast (3.14, 2/4) id=150881226968 success
tests / fast (3.14, 3/4) id=150881227007 success
tests / fast (3.14, 4/4) id=150881226972 success
tests / mutation id=150880894885 in_progress
tests / nightly-ha (floor) id=150881226977 success
tests / nightly-ha (stable) id=150881226868 success
tests / nightly-status id=150880894872 success
tests / replay id=150881226969 failure
tests / typing id=150881226940 success
validate id=150881069729 skipped
validate / validate-hacs id=150880894706 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4175's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at 81b547365806ec71fb1f2c0e18bc9bf340830108 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4175's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 06122236: dismissed:an environment limit, not a defect in the gate
NOTE body item c0bc90e9: dismissed:the contract's designed cost of a merge
NOTE body item b77b4338: dismissed:a brief wording slip, not a defect in the instrument
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/finite_boundary.py
             `tests/finite_boundary.py` is in the tree at this head
  ok         tests/cycle_lane.py
             `tests/cycle_lane.py` is in the tree at this head
  ok         tests/block_duty.py
             `tests/block_duty.py` is in the tree at this head
  ok         tests/boost_duration.py
             `tests/boost_duration.py` is in the tree at this head
  ok         tests/debug_collect.py
             `tests/debug_collect.py` is in the tree at this head
  ok         tests/deployment_shape.py
             `tests/deployment_shape.py` is in the tree at this head
  ok         tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         tests/open_meteo.py
             `tests/open_meteo.py` is in the tree at this head
  ok         tests/solar_alignment.py
             `tests/solar_alignment.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/wood_advisor.py
             `tests/wood_advisor.py` is in the tree at this head
  ok         tests/md_tables.mjs
             `tests/md_tables.mjs` is in the tree at this head
  ok         GOLDEN_MODE=strict PYTHONPATH=tests/hastub python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <the probe's --spec-out at this head> --report-only --cmd "sh -c 'python3 tests/features_inputs.py && python3 tests/config_flow_steps.py'"
             `tools/audit/seat/mutant_run.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <the probe's --spec-out at this head> --report-only --cmd "sh -c 'python3 tests/features_inputs.py && python3 tests/config_flow_steps.py'"
             `tests/config_flow_steps.py"` does not look like a path in this tree
  unverified python3 vacuous_probe.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_inputs.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff 06ec32cd4eb813ca492a43e1ff22a73c467993b7
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/env_drift.py --all origin/main
             `tests/env_drift.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md
             `tools/pr/prepr.sh` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs --pr-body BODY.md --head 3a7ac11e86944042708ee203cdff9961d1bacd47
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tools/audit/carry_audit.py check --body BODY.md --pr-group R11-OUTSIDE-COP-SOURCE-P2
             `tools/audit/carry_audit.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base 06ec32cd4eb813ca492a43e1ff22a73c467993b7 --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 38 resolved, 3 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.90584173.json b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.90584173.json
new file mode 100644
index 0000000000..8d9c20efd7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/FlowCurveBias.observe_cop.CMP_BOUND.90584173.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:FlowCurveBias.observe_cop CMP_BOUND 90584173",
+  "killed_by": "tests/features_inputs.py",
+  "ol