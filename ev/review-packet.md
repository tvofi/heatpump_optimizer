# Review packet #4206
head: efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f
base: 3fe682eb283976047bcb9c9900f2a87886bb389a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
arch-score / arch-score id=149549692818 queued
budget-raise-gate / budget-raise-gate id=149549692837 failure
cancel-superseded id=149547570290 queued
codeql id=149549694924 skipped
governance id=149549694916 skipped
hassfest id=149549696160 skipped
kernel-points id=149549695555 skipped
prelude id=149547569628 queued
tests id=149549695474 skipped
validate id=149549694971 skipped

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4206's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item a399ff24: dismissed:the per-PR task's scope governs, and `mutation-autofix` pins killed sites on the pull request
NOTE body item 4de8082a: dismissed:no new site to pin at this head
NOTE body item 7cd8a52e: dismissed:the relay applies the handoff, and the merge is described under `## Head
NOTE body item 64ef186b: dismissed:`mutation-autofix` pins killed sites on the pull request
NOTE body item e3fc5add: dismissed:the owner's ruling, triage s6-batch194 P616
CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
FIGURES: 0 resolved, 0 not verified, 0 refused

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
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_setup_peak_guard.GUARD_OFF.24dbc1db.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_setup_peak_guard.GUARD_OFF.24dbc1db.json
index 91332faeb1..37649e44b9 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_setup_peak_guard.GUARD_OFF.24dbc1db.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_setup_peak_guard.GUARD_OFF.24dbc1db.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_setup_peak_guard GUARD_OFF 24dbc1db",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_actuation.py",
   "old": "        if not entity:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.690970ce.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.690970ce.json
deleted file mode 100644
index 2f153a9270..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.690970ce.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF 690970ce",
-  "killed_by": "tests/features.py",
-  "old": "        if measured:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=17."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.90aed10b.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.90aed10b.json
new file mode 100644
index 0000000000..de736b91ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.90aed10b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF 90aed10b",
+  "killed_by": "tests/features_model.py",
+  "old": "        if sample.measured:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a6a12596.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a6a12596.json
new file mode 100644
index 0000000000..dc8f48c40a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a6a12596.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF a6a12596",
+  "killed_by": "tests/features_model.py",
+  "old": "        if (sample := cop_sample_for(_ctx_of(self)._config, heat_kw, observed_cop, bool(cop_curve_dhw))).measured is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._learning_view.CMP_BOUND.0f895c32.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._learning_view.CMP_BOUND.0f895c32.json
deleted file mode 100644
index 2ecdff7d03..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._learning_view.CMP_BOUND.0f895c32.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._learning_view CMP_BOUND 0f895c32",
-  "killed_by": "tests/env_drift.py",
-  "old": "            \"dhw_cooling_rate_learned\": self._dhw_learner.cooling_samples > 0,",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`\"dhw_cooling_rate_learned\": self._dhw_learner.cooling_samples >= 0,`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._learning_view.CMP_BOUND.bcc61af3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._learning_view.CMP_BOUND.bcc61af3.json
new file mode 100644
index 0000000000..25a64af6da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._learning_view.CMP_BOUND.bcc61af3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._learning_view CMP_BOUND bcc61af3",
+  "killed_by": "tests/env_drift.py",
+  "old": "            \"dhw_cooling_rate_learned\": self._dhw_learner.standby.samples > 0,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`\"dhw_cooling_rate_learned\": self._dhw_learner.standby.samples >= 0,`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.70566ae1.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.70566ae1.json
deleted file mode 100644
index 9bcb1d8dfd..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.70566ae1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_current_state GUARD_OFF 70566ae1",
-  "killed_by": "tests/features.py",
-  "old": "        if tank is not None and not combi and (frozen := await self._dhw_learner.async_learn_dynamics(tank)):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.dcec4c58.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.dcec4c58.json
new file mode 100644
index 0000000000..d7283fec41
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.dcec4c58.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_current_state GUARD_OFF dcec4c58",
+  "killed_by": "tests/features.py",
+  "old": "        if tank is not None and not combi and (frozen := await self._dhw_learner.async_learn_dynamics(tank, heat_energy.meter_of(self).dhw_heat_step(self._commanded_split()))):",
+  "reason": "Re-pointed by R11-RECUT-dhw-charge-heat, whose diff passes the counter's hot-water step on this line: `mutant_run.py --probe` GUARD_OFF (`if False:`) printed PROOF, killed by tests/features.py's R10-DEMAND-OVERBOOK block (a tank reading reaches the DHW learner, and the #3769 hand-off check)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_observe_heat_energy.BOOLOP.19f42b30.json b/tests/mutation_ledger/killed_by/coordinator.py/_observe_heat_energy.BOOLOP.19f42b30.json
new file mode 100644
index 0000000000..b8c5abd811
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_observe_heat_energy.BOOLOP.19f42b30.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_observe_heat_energy BOOLOP 19f42b30",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        probe_install(ctx._config).heat_sees_dhw and not (coord._immersion_active or coord._pump_signals.electric_heat.resistive_heat),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`probe_install(ctx._config).heat_sees_dhw or not (coord._immersion_active or coord._pump_signals.electric_heat.resistive_heat),`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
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
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/ChargeSettle.quiet.RETURN_DEL.d4e781c5.json b/tests/mutation_ledger/killed_by/dhw_learning.py/ChargeSettle.quiet.RETURN_DEL.d4e781c5.json
new file mode 100644
index 0000000000..f9c7e5b443
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/ChargeSettle.quiet.RETURN_DEL.d4e781c5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:ChargeSettle.quiet RETURN_DEL d4e781c5",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return not (heated_interval or settling or self.open)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.CMP_BOUND.97800c5a.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.CMP_BOUND.97800c5a.json
new file mode 100644
index 0000000000..c6db10ba22
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.CMP_BOUND.97800c5a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._learn_fall CMP_BOUND 97800c5a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "                                         weekend=fall.now.weekday() >= 5)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`weekend=fall.now.weekday() > 5)`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.7aa953dd.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.7aa953dd.json
new file mode 100644
index 0000000000..e582df0233
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.7aa953dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._learn_fall GUARD_OFF 7aa953dd",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if cleared or self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.TANK_DRAW, evidence=Evidence(charge_open=heated)) is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.GUARD_OFF.8c4a78f5.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.8c4a78f5.json
similarity index 82%
rename from tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.GUARD_OFF.8c4a78f5.json
rename to tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.8c4a78f5.json
index 462d99c27a..9614f4a523 100644
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.GUARD_OFF.8c4a78f5.json
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.8c4a78f5.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics GUARD_OFF 8c4a78f5",
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._learn_fall GUARD_OFF 8c4a78f5",
   "killed_by": "tests/features.py",
   "old": "        if not settling:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.apply_cooling_rate.CLAMP_DROP.e08bcac5.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.apply_cooling_rate.CLAMP_DROP.e08bcac5.json
deleted file mode 100644
index 3d6d62891b..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.apply_cooling_rate.CLAMP_DROP.e08bcac5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.apply_cooling_rate CLAMP_DROP e08bcac5",
-  "killed_by": "tests/finite_boundary.py",
-  "old": "            np.clip(rate, DHW_COOLING_RATE_MIN, DHW_COOLING_RATE_MAX)",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: CLAMP_DROP (`(rate)`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_fold_draw_stats.CLAMP_DROP.10c0f544.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_fold_draw_stats.CLAMP_DROP.a732765d.json
similarity index 62%
rename from tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_fold_draw_stats.CLAMP_DROP.10c0f544.json
rename to tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_fold_draw_stats.CLAMP_DROP.a732765d.json
index 9ae2e541e1..8a36c3b41f 100644
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_fold_draw_stats.CLAMP_DROP.10c0f544.json
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_fold_draw_stats.CLAMP_DROP.a732765d.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_fold_draw_stats CLAMP_DROP 10c0f544",
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_fold_draw_stats CLAMP_DROP a732765d",
   "killed_by": "tests/guard_pins.py",
-  "old": "        intensity = max(0.0, temp_drop / dt_h - self._standby_rate(previous_temp))",
+  "old": "        intensity = max(0.0, temp_drop / dt_h - self.standby.at(previous_temp))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`intensity = (0.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_cooling.GUARD_OFF.08ecedb1.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_cooling.GUARD_OFF.08ecedb1.json
deleted file mode 100644
index 8e9eaade9d..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_cooling.GUARD_OFF.08ecedb1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_cooling GUARD_OFF 08ecedb1",
-  "killed_by": "tests/structure.py",
-  "old": "        if start_delta < DHW_COOLING_MIN_DELTA or end_delta < DHW_COOLING_MIN_DELTA:",
-  "reason": "Recorded by `mutation_table.py --drain` against 7311cc51318f72dc03409ed793b8e4c6772815e8: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_cooling.GUARD_OFF.551bc968.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_cooling.GUARD_OFF.551bc968.json
deleted file mode 100644
index d41703c3eb..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_cooling.GUARD_OFF.551bc968.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_cooling GUARD_OFF 551bc968",
-  "killed_by": "tests/structure.py",
-  "old": "        if dt_h < DHW_COOLING_MIN_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.BOOLOP.d04ce226.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.BOOLOP.d04ce226.json
new file mode 100644
index 0000000000..952f53f659
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.BOOLOP.d04ce226.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics BOOLOP d04ce226",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        readable = not occupied and self.charge_settle.quiet(heated_interval, settling)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`readable = not occupied or self.charge_settle.quiet(heated_interval, settling)`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.GUARD_OFF.4d89637e.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.GUARD_OFF.4d89637e.json
new file mode 100644
index 0000000000..815765799b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.GUARD_OFF.4d89637e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics GUARD_OFF 4d89637e",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if not took:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.9bcd7663~2.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.9bcd7663~2.json
new file mode 100644
index 0000000000..f0b237abde
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.9bcd7663~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics RETURN_DEL 9bcd7663#2",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            return occupied",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.9bcd7663~3.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.9bcd7663~3.json
new file mode 100644
index 0000000000..5c5112cd04
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.9bcd7663~3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics RETURN_DEL 9bcd7663#3",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            return occupied",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.b697a7f7.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.b697a7f7.json
new file mode 100644
index 0000000000..9c01025e49
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.b697a7f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics RETURN_DEL b697a7f7",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            return frozen",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_load_profile.CLAMP_DROP.b11d304f.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_load_profile.CLAMP_DROP.b11d304f.json
deleted file mode 100644
index 5272f1cc0f..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.async_load_profile.CLAMP_DROP.b11d304f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_load_profile CLAMP_DROP b11d304f",
-  "killed_by": "tests/features.py",
-  "old": "            self.cooling_samples = max(0, int(stored.get(\"cooling_samples\", 0)))",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against a15e3e33507bde9e566858ce32b2ded840edfa02: CLAMP_DROP (`self.cooling_samples = (0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.apply.CLAMP_DROP.e08bcac5.json b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.apply.CLAMP_DROP.e08bcac5.json
new file mode 100644
index 0000000000..a540b0ef6d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.apply.CLAMP_DROP.e08bcac5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.apply CLAMP_DROP e08bcac5",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "            np.clip(rate, DHW_COOLING_RATE_MIN, DHW_COOLING_RATE_MAX)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(rate)`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.async_learn.GUARD_OFF.08ecedb1.json b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.async_learn.GUARD_OFF.08ecedb1.json
new file mode 100644
index 0000000000..cab9cefa6f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.async_learn.GUARD_OFF.08ecedb1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn GUARD_OFF 08ecedb1",
+  "killed_by": "tests/structure.py",
+  "old": "        if start_delta < DHW_COOLING_MIN_DELTA or end_delta < DHW_COOLING_MIN_DELTA:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.async_learn.GUARD_OFF.551bc968.json b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.async_learn.GUARD_OFF.551bc968.json
new file mode 100644
index 0000000000..141db8e1b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.async_learn.GUARD_OFF.551bc968.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn GUARD_OFF 551bc968",
+  "killed_by": "tests/structure.py",
+  "old": "        if dt_h < DHW_COOLING_MIN_SAMPLE_HOURS:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.d15b8675.json b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.at.CLAMP_DROP.d15b8675.json
similarity index 55%
rename from tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.d15b8675.json
rename to tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.at.CLAMP_DROP.d15b8675.json
index f7d612696e..e64456b24e 100644
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.d15b8675.json
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.at.CLAMP_DROP.d15b8675.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._standby_rate CLAMP_DROP d15b8675",
-  "killed_by": "tests/features.py",
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.at CLAMP_DROP d15b8675",
+  "killed_by": "tests/features_model.py",
   "old": "            * max(0.0, previous_temp - self._params().tank_room_temp)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.load.CLAMP_DROP.32815ad9.json b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.load.CLAMP_DROP.32815ad9.json
new file mode 100644
index 0000000000..538e5c6712
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/StandbyCooling.load.CLAMP_DROP.32815ad9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.load CLAMP_DROP 32815ad9",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "            self.samples = max(0, int(stored.get(\"cooling_samples\", 0)))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.samples = (0)`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.d1bb532f.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.d1bb532f.json
new file mode 100644
index 0000000000..e98e6e3340
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.d1bb532f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._joins CMP_BOUND d1bb532f",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self.charged or heat.dhw_kwh > 0.0 or hours - self.held[0].dt_h <= DHW_CHARGE_SETTLE_HOURS",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return self.charged or heat.dhw_kwh >= 0.0 or hours - self.held[0].dt_h <= DHW_CHARGE_SETTLE_HOURS`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.GUARD_OFF.98274c5c.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.GUARD_OFF.98274c5c.json
new file mode 100644
index 0000000000..77461d4a14
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.GUARD_OFF.98274c5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._joins GUARD_OFF 98274c5c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if hours > DHW_COOLING_MAX_SAMPLE_HOURS:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.RETURN_DEL.d1bb532f.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.RETURN_DEL.d1bb532f.json
new file mode 100644
index 0000000000..28576fd37e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._joins.RETURN_DEL.d1bb532f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._joins RETURN_DEL d1bb532f",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self.charged or heat.dhw_kwh > 0.0 or hours - self.held[0].dt_h <= DHW_CHARGE_SETTLE_HOURS",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._release.CLAMP_DROP.2b9cb1aa.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._release.CLAMP_DROP.2b9cb1aa.json
new file mode 100644
index 0000000000..d0020545f4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._release.CLAMP_DROP.2b9cb1aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._release CLAMP_DROP 2b9cb1aa",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        out = [replace(h, temp_drop=h.temp_drop - (1.0 - share) * max(0.0, h.temp_drop - h.standby_k))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out = [replace(h, temp_drop=h.temp_drop - (1.0 - share) * (0.0))`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._release.RETURN_DEL.7edb83fa.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._release.RETURN_DEL.7edb83fa.json
new file mode 100644
index 0000000000..a9babc4295
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._release.RETURN_DEL.7edb83fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._release RETURN_DEL 7edb83fa",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.CLAMP_DROP.17ce02b6.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.CLAMP_DROP.17ce02b6.json
new file mode 100644
index 0000000000..a8db7a0b1e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.CLAMP_DROP.17ce02b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._share CLAMP_DROP 17ce02b6",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        booked_kwh = cap * sum(max(0.0, h.temp_drop - h.standby_k) for h in self.held)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`booked_kwh = cap * sum((0.0) for h in self.held)`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.CLAMP_DROP.59cf560a.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.CLAMP_DROP.59cf560a.json
new file mode 100644
index 0000000000..5c8375d950
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.CLAMP_DROP.59cf560a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._share CLAMP_DROP 59cf560a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return min(1.0, max(0.0, drawn_kwh) / booked_kwh)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (1.0)`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.RETURN_DEL.59cf560a.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.RETURN_DEL.59cf560a.json
new file mode 100644
index 0000000000..30782bd43b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge._share.RETURN_DEL.59cf560a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._share RETURN_DEL 59cf560a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return min(1.0, max(0.0, drawn_kwh) / booked_kwh)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.end.RETURN_DEL.8205e8c1.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.end.RETURN_DEL.8205e8c1.json
new file mode 100644
index 0000000000..fb5f156483
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.end.RETURN_DEL.8205e8c1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.end RETURN_DEL 8205e8c1",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self._release(1.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.BOOLOP.42312420.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.BOOLOP.42312420.json
new file mode 100644
index 0000000000..1121a2e822
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.BOOLOP.42312420.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step BOOLOP 42312420",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            if self.charged and not heat.dhw_kwh > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if self.charged or not heat.dhw_kwh > 0.0:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.BOOLOP.a139dc22.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.BOOLOP.a139dc22.json
new file mode 100644
index 0000000000..ea6b1edcf0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.BOOLOP.a139dc22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step BOOLOP a139dc22",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if self.held and self._joins(obs, heat):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if self.held or self._joins(obs, heat):`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.42312420.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.42312420.json
new file mode 100644
index 0000000000..cef7c573a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.42312420.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 42312420",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            if self.charged and not heat.dhw_kwh > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if self.charged and not heat.dhw_kwh >= 0.0:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.5904259b.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.5904259b.json
new file mode 100644
index 0000000000..b294e07d1c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.5904259b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 5904259b",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        self.held, self.charged, self.heat_kwh = [obs], heat.dhw_kwh > 0.0, heat.dhw_max_kwh",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`self.held, self.charged, self.heat_kwh = [obs], heat.dhw_kwh >= 0.0, heat.dhw_max_kwh`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.772838d6.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.772838d6.json
new file mode 100644
index 0000000000..3d0e80390a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.772838d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 772838d6",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            self.charged = self.charged or heat.dhw_kwh > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`self.charged = self.charged or heat.dhw_kwh >= 0.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.42312420.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.42312420.json
new file mode 100644
index 0000000000..810e0c6eab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.42312420.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step GUARD_OFF 42312420",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            if self.charged and not heat.dhw_kwh > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.69f247d5.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.69f247d5.json
new file mode 100644
index 0000000000..b5a3c40ab7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.69f247d5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step GUARD_OFF 69f247d5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if heat is None or abs(heat.hours - obs.dt_h) > SPAN_CLOSE_ALLOWANCE_H:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.79f82f21.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.79f82f21.json
new file mode 100644
index 0000000000..18deb73fa6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.79f82f21.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step GUARD_OFF 79f82f21",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if heat.quantum is None or cap * (obs.temp_drop - obs.standby_k) <= heat.quantum:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.a139dc22.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.a139dc22.json
new file mode 100644
index 0000000000..e656c0dec4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.GUARD_OFF.a139dc22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step GUARD_OFF a139dc22",
+  "killed_by": "tests/structure.py",
+  "old": "        if self.held and self._joins(obs, heat):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.RETURN_DEL.951db1dc.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.RETURN_DEL.951db1dc.json
new file mode 100644
index 0000000000..d1cad49da0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.RETURN_DEL.951db1dc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step RETURN_DEL 951db1dc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            return [], True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.RETURN_DEL.d53fb8d3.json b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.RETURN_DEL.d53fb8d3.json
new file mode 100644
index 0000000000..76c3b149be
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/UnflaggedCharge.step.RETURN_DEL.d53fb8d3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step RETURN_DEL d53fb8d3",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return out, True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/cop_sample_for.RETURN_DEL.717c6150.json b/tests/mutation_ledger/killed_by/flow_meter.py/cop_sample_for.RETURN_DEL.717c6150.json
new file mode 100644
index 0000000000..efeabf5434
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/cop_sample_for.RETURN_DEL.717c6150.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:cop_sample_for RETURN_DEL 717c6150",
+  "killed_by": "tests/features_model.py",
+  "old": "    return CopSample(install.cop_sample(observed_cop if install.cop_sensor else heat_kw, dhw), install.cop_sensor)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.dhw_heat_step.GUARD_OFF.48d373a1.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.dhw_heat_step.GUARD_OFF.48d373a1.json
new file mode 100644
index 0000000000..668e61accf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.dhw_heat_step.GUARD_OFF.48d373a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.dhw_heat_step GUARD_OFF 48d373a1",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if self._step is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.BOOLOP.6b3dc1f3.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.BOOLOP.6b3dc1f3.json
new file mode 100644
index 0000000000..d8886d0912
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.BOOLOP.6b3dc1f3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.observe_cycle BOOLOP 6b3dc1f3",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            if last_at == self.cycle[0] and heat_kwh >= last:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if last_at == self.cycle[0] or heat_kwh >= last:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.CMP_BOUND.6b3dc1f3.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.CMP_BOUND.6b3dc1f3.json
new file mode 100644
index 0000000000..4ef08fd109
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.CMP_BOUND.6b3dc1f3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.observe_cycle CMP_BOUND 6b3dc1f3",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            if last_at == self.cycle[0] and heat_kwh >= last:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if last_at == self.cycle[0] and heat_kwh > last:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.GUARD_OFF.51279350.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.GUARD_OFF.51279350.json
new file mode 100644
index 0000000000..90de961138
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.GUARD_OFF.51279350.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.observe_cycle GUARD_OFF 51279350",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if sees_dhw and heat_kwh is not None and last is not None and last_at is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.GUARD_OFF.6b3dc1f3.json b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.GUARD_OFF.6b3dc1f3.json
new file mode 100644
index 0000000000..6df853080f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/HeatEnergyMeter.observe_cycle.GUARD_OFF.6b3dc1f3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.observe_cycle GUARD_OFF 6b3dc1f3",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            if last_at == self.cycle[0] and heat_kwh >= last:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CLAMP_DROP.743bc7a0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CLAMP_DROP.743bc7a0.json
new file mode 100644
index 0000000000..06f0ac7b50
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CLAMP_DROP.743bc7a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps CLAMP_DROP 743bc7a0",
+  "killed_by": "tests/features_plan.py",
+  "old": "            extra = np.clip(np.asarray(power_caps_extra, dtype=float)[:n_steps], 0.0, None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`extra = (np.asarray(power_caps_extra, dtype=float)[:n_steps])`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.934404a3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.934404a3.json
deleted file mode 100644
index 4b5fa8a08e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.934404a3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF 934404a3",
-  "killed_by": "tests/features.py",
-  "old": "            if extra.size < n_steps:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b1d590d7.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b1d590d7.json
deleted file mode 100644
index 510f1dd34d..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b1d590d7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF b1d590d7",
-  "killed_by": "tests/env_drift.py",
-  "old": "        if throttling or power_caps_extra is not None or space_blocked:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b32fb946.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b32fb946.json
deleted file mode 100644
index 015eae204e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b32fb946.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF b32fb946",
-  "killed_by": "tests/manual_plan.py",
-  "old": "            if power_caps is None:",
-  "reason": "Recorded by hand against 45e75b85 plus this commit's tests/manual_plan.py test_quiet_window_arms, in a detached copy with the mutant applied. The comment-only null control, a comment prepended to the mutated file, left all manual-plan checks passing. GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 to rc=1: the script aborted (traceback, no closing summary)."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.decb5e4f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.decb5e4f.json
new file mode 100644
index 0000000000..f4f42499e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.decb5e4f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF decb5e4f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if throttling or power_caps_extra is not None or space_blocked or off_mask is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.dea5464e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.dea5464e.json
new file mode 100644
index 0000000000..b8be00bef8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.dea5464e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps GUARD_OFF dea5464e",
+  "killed_by": "tests/features_plan.py",
+  "old": "            if runs.off_under_floor(None, [new_cap], floor) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_idle_caps.RETURN_DEL.7f15ba7c.json b/tests/mutation_ledger/killed_by/optimizer.py/_idle_caps.RETURN_DEL.7f15ba7c.json
new file mode 100644
index 0000000000..dae72b9002
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_idle_caps.RETURN_DEL.7f15ba7c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_idle_caps RETURN_DEL 7f15ba7c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return caps if under is None or caps is None else np.where(under, 0.0, caps)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/power_guard.py/GuardState.dormant_reason.GUARD_OFF.aac03ce8.json b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.dormant_reason.GUARD_OFF.aac03ce8.json
new file mode 100644
index 0000000000..6276f14afb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.dormant_reason.GUARD_OFF.aac03ce8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/power_guard.py:GuardState.dormant_reason GUARD_OFF aac03ce8",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        if not meter:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/power_guard.py/GuardState.dormant_reason.RETURN_DEL.e9ce6f22.json b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.dormant_reason.RETURN_DEL.e9ce6f22.json
new file mode 100644
index 0000000000..77290367b5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.dormant_reason.RETURN_DEL.e9ce6f22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/power_guard.py:GuardState.dormant_reason RETURN_DEL e9ce6f22",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        return None if self.lever else \"nothing to hold back (no hot water, no heat-curve surface)\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/power_guard.py/GuardState.update.GUARD_OFF.de1e4eb0.json b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.update.GUARD_OFF.de1e4eb0.json
new file mode 100644
index 0000000000..62fcf2a2f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.update.GUARD_OFF.de1e4eb0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/power_guard.py:GuardState.update GUARD_OFF de1e4eb0",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        if not self.lever:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/power_guard.py/GuardState.warn_if_dormant.GUARD_OFF.9f7dded8.json b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.warn_if_dormant.GUARD_OFF.9f7dded8.json
new file mode 100644
index 0000000000..3c3ecd0e94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/power_guard.py/GuardState.warn_if_dormant.GUARD_OFF.9f7dded8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/power_guard.py:GuardState.warn_if_dormant GUARD_OFF 9f7dded8",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        if why:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/power_guard.py/has_lever.RETURN_DEL.558e0e24.json b/tests/mutation_ledger/killed_by/power_guard.py/has_lever.RETURN_DEL.558e0e24.json
new file mode 100644
index 0000000000..80499d6139
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/power_guard.py/has_lever.RETURN_DEL.558e0e24.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/power_guard.py:has_lever RETURN_DEL 558e0e24",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return dhw_enabled_from_config(config) or any(config.get(key) for key in CURVE_SURFACE_KEYS)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CLAMP_DROP.e98f51af.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CLAMP_DROP.e98f51af.json
new file mode 100644
index 0000000000..e37bdcbca9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CLAMP_DROP.e98f51af.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor CLAMP_DROP e98f51af",
+  "killed_by": "tests/features_plan.py",
+  "old": "    n = max(mask.size, under.size)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`n = (mask.size)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CMP_BOUND.28646166.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CMP_BOUND.28646166.json
new file mode 100644
index 0000000000..a831bddc37
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CMP_BOUND.28646166.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor CMP_BOUND 28646166",
+  "killed_by": "tests/features_plan.py",
+  "old": "    under = np.asarray(caps, dtype=float) < float(floor) - _SLACK",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`under = np.asarray(caps, dtype=float) <= float(floor) - _SLACK`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.35b4dd3f.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.35b4dd3f.json
new file mode 100644
index 0000000000..93f62abdf5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.35b4dd3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor GUARD_OFF 35b4dd3f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if floor is None or caps is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.5d1059f2.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.5d1059f2.json
new file mode 100644
index 0000000000..4f7ac37af0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.5d1059f2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor GUARD_OFF 5d1059f2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not bool(np.any(under)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.RETURN_DEL.6c0ada26.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.RETURN_DEL.6c0ada26.json
new file mode 100644
index 0000000000..2d0040aa64
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.RETURN_DEL.6c0ada26.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor RETURN_DEL 6c0ada26",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return np.pad(mask, (0, n - mask.size)) | np.pad(under, (0, n - under.size))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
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
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.d7923b87.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.d7923b87.json
new file mode 100644
index 0000000000..9f5cea44be
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/DhwProfileLearner.async_learn_dynamics.RETURN_DEL.d7923b87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics RETURN_DEL d7923b87",
+  "old": "        return None",
+  "reason": "Equivalent (RETURN_DEL, `return None` -> `pass`): the statement is the last one in async_learn_dynamics, after an `if not took:` whose arm only awaits, so deleting it lets the coroutine fall off its end and return None -- the same value on every input. It stands for the typing ruler (mypy --strict's `return` check on a `-> str | None` function). R11-RECUT-dhw-charge-heat's drive of the diff's mutants with tests/features_inputs.py: SURVIVED, beside every UnflaggedCharge mutant killed but the triaged float-equality bounds.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/StandbyCooling.async_learn.CMP_BOUND.e116537e.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/StandbyCooling.async_learn.CMP_BOUND.e116537e.json
new file mode 100644
index 0000000000..86bef5fe1d
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/StandbyCooling.async_learn.CMP_BOUND.e116537e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.async_learn CMP_BOUND e116537e",
+  "old": "            if observed < self.rate",
+  "reason": "Equivalent (CMP_BOUND, `<` to `<=`): the arms differ only at observed == self.rate, where both fold (1 - alpha) * rate + alpha * observed to the same rate whichever alpha the comparison picks (DHW_COOLING_ALPHA_DOWN or DHW_COOLING_ALPHA_UP); only the last-ulp rounding of the two products can differ, which no behaviour reads. The below-rate arm is pinned by tests/features.py's 'a quieter cooling reading closes a quarter of the gap each time' (ALPHA_DOWN, ratio 0.75). The line moved unchanged from DhwProfileLearner into StandbyCooling in R11-RECUT-dhw-charge-heat (#4173), which re-keyed it as an added site; its repair's drive with tests/features_inputs.py: SURVIVED.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json
new file mode 100644
index 0000000000..485e23772e
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json
@@ -0,0 +1,8 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._joins CMP_BOUND 98274c5c",
+  "due": "2027-01-11",
+  "old": "        if hours > DHW_COOLING_MAX_SAMPLE_HOURS:",
+  "owner": "debt:D3-s3",
+  "reason": "Gap at float equality only (CMP_BOUND, `>` to `>=`): the arms differ only when the held intervals' hours plus this one's sum to exactly DHW_COOLING_MAX_SAMPLE_HOURS, a sum of utc_elapsed_seconds quotients. Both strict sides are pinned in tests/features.py's #3769 block: the 'long' shape (a 6.7 h charge, released as booked without the counter) and every shorter episode (joined); the block kills GUARD_OFF, RETURN_DEL and CONST_SWAP on this guard. R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED, with every other drawn mutant of UnflaggedCharge killed but the dataclass defaults.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
new file mode 100644
index 0000000000..e80801666d
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
@@ -0,0 +1,8 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 69f247d5",
+  "due": "2027-01-11",
+  "old": "        if heat is None or abs(heat.hours - obs.dt_h) > SPAN_CLOSE_ALLOWANCE_H:",
+  "owner": "debt:D3-s3",
+  "reason": "Gap at float equality only (CMP_BOUND, `>` to `>=`): the arms differ only when the meter's step hours and the learner's interval differ by exactly SPAN_CLOSE_ALLOWANCE_H (3 min), two quotients of utc_elapsed_seconds by 3600 taken at different instants of one cycle. tests/features.py's #3769 block drives the aligned side (equal hours) and the unread side (None); R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
new file mode 100644
index 0000000000..f5f36da988
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
@@ -0,0 +1,8 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 79f82f21",
+  "due": "2027-01-11",
+  "old": "        if heat.quantum is None or cap * (obs.temp_drop - obs.standby_k) <= heat.quantum:",
+  "owner": "debt:D3-s3",
+  "reason": "Gap at float equality only (CMP_BOUND, `<=` to `<`): the arms differ only when a fall's beyond-standby booking equals the counter's smallest step exactly, a product of the tank capacity and a temperature difference against a counter's own step. tests/features.py's #3769 block drives both strict sides: a 0.01 kWh step under every booking (held) and a 5 kWh step over it ('coarse', booked as without the counter); R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED.",
+  "verdict": "gap"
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
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json
deleted file mode 100644
index 77ff5adf79..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps CMP_BOUND 934404a3",
-  "old": "            if extra.size < n_steps:",
-  "reason": "`extra.size <= n_steps` differs only at size == n_steps, where the mutant concatenates a zero-length `np.full`: the same float64 values. `extra` is already a fresh array (`np.clip(np.asarray(...), 0.0, None)` allocates), so not even the copy-versus-view difference exists; the result is value-identical. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
-  "verdict": "equivalent"
-}


## Review scope: delta (later round over the reviewed head c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562
Fix review: blocked c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562 red-check: tests / mutation is red at the head because three of this PR's own survivor_triage gap rows have no owner and no due date

bus-nonce: 19be3ca1a8c709a91145ef8f05f59a1d

## Block

`tests / mutation`, which is in the set `merge_train.py owed-reds` prints, concluded failure at this head (check run 149474145114). The lane refused before drawing any mutant:

`MUTATION TABLE REFUSED -- survivor_triage or tests/mutation_survivors.json is malformed or unrouted`

The three rows it names are this PR's own files. Each is absent from origin/main and present in the three-dot diff:

- `tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json`
- `tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json`
- `tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json`

Each is a `gap` verdict carrying only `anchor`, `old`, `reason` and `verdict`. Since #4130 (survivor routing) merged into main, and this head merges it through a5dbe3d3a0, an accepted gap must name an `owner` and a `due` date in YYYY-MM-DD form. The red came from the main merge meeting the branch's rows, and no file conflicted. I reproduced it locally in seconds at the head: `python3 tests/mutation_table.py --routing` exits 1 with `69 gap, 3 gap unowned` and the same six refusal lines (ev/mutation_routing.head.log).

The live head abebc0dd5c (one `ci: merge main`) carries these three files byte-for-byte, so the red is still there. `review_carry.py c101e2d4d4 abebc0dd5` prints CARRY (ev/review_carry.head-move.log), so this verdict applies to that head too.

Repair: add an `owner` (the D3 seat `mutation_table.py --routing` routes `dhw_learning.py` to) and a `due` to each of the three rows. Then answer the red under `## Red checks`. The cheaper detector is `mutation_table.py --routing`, which takes seconds and runs before the handoff.

## Review

This is round 4: the PR has been reviewed at 22cf2576f5 and 78ad8f4d40, and this is the second later round. From the fourth round a re-cut is owed (fix-review.md), so the orchestrator should weigh a re-cut against a fifth round.

The scope is `delta` over 78ad8f4d40. The previous verdict was `merge` with no findings, so no earlier finding is left to resolve. `review_carry.py 78ad8f4d40 c101e2d4d4` prints FRESH-REVIEW, because of the claim file and two authored commits (ev/review_carry.prev.log):

- c306a4f16b moves the COP-sample choice from `coordinator._fold_cop_evidence` to the new `flow_meter.cop_sample_for`. It is production code.
- 3b4adefa17 re-pins the moved sites in the mutation ledger.

The rest is main merges. The production delta is a behaviour-preserving refactor. The one effect it drops is that `probe_install` no longer runs before the blended/modelled early returns, and that function's only use there was its return value. I mutated four sites in it, and each was killed by tests/features_model.py, so the delta puts no reviewed code at a non-obvious risk and the scope is not widened. Apart from the red above, the delta would pass.

## Findings

(none beyond the block)

## Evidence

- RESULT head: the dispatched head is c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562 (ev/HEAD.txt). REST `pulls/4206 .head.sha` now reads abebc0dd5c180059bc2c8400feec026e7e49e9e1, which is a main merge only, and review_carry says CARRY.
- RESULT test: `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head printed `ALL 182 FEATURE CHECKS (MODEL SEAM) PASSED`, and the new `cop_sample_for judges ...` check is ok (ev/features_model.head.log).
- RESULT mutants: I made each change by hand in a worktree at the head and ran tests/features_model.py, then restored the tree:
  - M1: `cop_sample_for`'s precedence swapped (heat for a sensor, COP otherwise). 9 checks fail.
  - M2: `CopSample.sensor` forced False. 8 checks fail, including the new check.
  - M3: the coordinator's NO_COP/NO_HEAT refusal codes swapped. 5 checks fail.
  - M4: the health watch's sensor flag forced False. 2 checks fail.
  - 4 of 4 killed (ev/mutant_M1..M4.log).
- RESULT probe: `vacuous_probe.py --head c101e2d4d4 --base a5dbe3d3a0` against the live body prints `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)` (ev/vacuous_probe.log).
- RESULT ratchet: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/structure.head.log). c306a4f16b lowers class_excess_loc, max_class_loc and module_excess_loc by 1 each. The cause is that `_fold_cop_evidence` loses its `install = probe_install(...)` line. That logic moved to a module function beside `cop_evidence`, which folds by the same precedence, so the decrease comes from a real move.
- RESULT merge: `git merge-tree --write-tree origin/main c101e2d4d4` exits 0, so there is no conflict. The ledger driver resolved tests/structure_budgets.json and tests/closures.json (ev/merge_tree.log).
- RESULT version: the three-dot diff leaves VERSION and manifest.json untouched, and leaves the RELEASE_NOTES.md heading unchanged.
- RESULT CI: `merge_train.py classify c101e2d4d4 --pr 4206` printed `WAIT ... pending: gate red: none` (rc 3) on three runs (ev/classify.trail). The check runs at the head (ev/check_runs.head.tsv) show `tests / mutation`, `gate`, `budget-raise-gate` and `nightly-status` failed, with other runs in progress. The mutation failure is reproduced above and does not depend on how the classify wait ends. Its log tail is in ev/ci_mutation_149474145114.tail.log.
- RESULT packet: `review_packet.py` returned rc 1 with `head-ready` unreadable (classify over GraphQL, which this session refuses), `moved-head` (the head is abebc0dd5c) and `required-red: gate`.
- Not re-run, because they are outside the delta scope (fix-review.md step 12): steps 2-4, 6 and 14 over the code the earlier rounds reviewed.

## Delta diff: git diff c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562 efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 62152fe5fd..b2d781211c 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -5789,11 +5789,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     ) -> bool:
         """Redistribute the heat loss between the two zones (item 31).
 
-        Only reachable with a real lower-floor sensor. Without one the lower zone
-        is inferred from the floor return water, and the inference is derived
-        from the same sensor as the slab -- so the regressor has no independent
-        variance and fitting against it would be fitting against the model's own
-        prior. Item 30 is what makes this measurable at all.
+        Only reachable with a real lower-floor sensor: without one the lower zone is
+        the floor return-water estimate, derived from the slab's own sensor, so it
+        would fit the model's own prior. Frozen with no indoor entity, as the house
+        learner is (``learner_room_unread``): the replay couples the lower zone to an
+        upper one started at the house state, the 21.0 stand-in. Item 30 makes it measurable.
 
         The split, not the level. ``house_heat_loss_scale`` multiplies both zones
         and is fitted from the upper one; this ratio multiplies only the lower.
@@ -5809,12 +5809,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         params = ctx._thermal_params
         observed = ctx._current_state.lower_floor_temperature
 
-        # A configured sensor is the whole precondition. `_update_current_state`
-        # falls back to the return-temp estimate when it is missing or stale, and
-        # that estimate carries no information about this coefficient.
         if not params.two_zone_enabled or not ctx._config.lower_floor_temp_entity:
             return False
-        heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, self._learning_frozen(
+        heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, learner_room_unread(
+            ctx._config, rooms.whole_since(self, params.two_zone_enabled)) or self._learning_frozen(
             CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
             sample=learning_freeze.Sample.SPACE_HEAT, evidence=_space_evidence(self, self._commanded_split()),
         ))
diff --git a/dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py b/dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py
new file mode 100644
index 0000000000..1500be21f9
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py
@@ -0,0 +1,131 @@
+#!/usr/bin/env python3
+"""D12-p3: the two-zone lower-floor loss learner on an install with NO indoor sensor.
+
+Metric (one line): lower_floor_loss_ratio (and _lower_floor_loss_samples = accepted Newton updates) after N
+learner cycles, each one real HeatPumpOptimizerCoordinator._update_current_state() -- which runs
+_async_learn_interval -> _close_fabric_interval -> _async_learn_lower_floor_loss (coordinator.py:5740) -- on a
+plant whose TRUE lower-floor ratio is 1.0 (the model's own; every sensor reads a truth trajectory stepped by a
+frozen copy of the coordinator's own ThermalModel, so a perfectly informed learner owes ratio == 1.000).
+Count key: coord._lower_floor_loss_ratio / coord._lower_floor_loss_samples (production's own fields; the ratio is
+published as data["lower_floor_loss_ratio"], coordinator.py:7751) and the replay's start upper temperature,
+spied on coordinator._replay_step (unmodified, args recorded).
+Slab: the replay's start slab is set to the truth's (an oracle slab sensor, all arms alike); not the axis.
+Arms (two-zone, lower-floor sensor, outdoor -3, P kW commanded, plant at its steady state under P, 0.5 h cycles,
+night, no wind/sun):
+  indoor            indoor sensor reads the true upper floor          -> null control: ratio stays 1.000
+  no_indoor         CONF_INDOOR_TEMP_ENTITY unset                     -> replay starts from upper=21.0 stand-in
+  no_indoor_rooms   no indoor, CONF_ROOM_TEMPERATURE_ENTITIES reading the true upper floor (room-list axis)
+  no_lower_sensor   no indoor, no CONF_LOWER_FLOOR_TEMP_ENTITY        -> config gate (coordinator.py:5768)
+  indoor_no_lower   indoor sensor, no lower sensor                     -> config gate
+Perturbation: --power P sets the true upper floor (1.15 kW -> ~19.0 C; 1.29 -> ~21.0; 1.43 -> ~23.0). The no_indoor
+ratio moves away from 1.0 with the sign of 21.0 - true upper; at ~21.0 the stand-in happens to be right and
+no_indoor matches the null; the indoor null stays at 1.000 throughout.
+Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_floor_no_indoor.py [--power 1.15] [--cycles 96] [--solve]
+--solve: reach -- the published ratio and one real solve's planned kWh at the learned ratio vs ratio 1.0."""
+import asyncio, copy, importlib.util, logging, os, sys
+from dataclasses import replace
+from datetime import timedelta
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+argv = sys.argv[1:]
+def opt(n, d):
+    return float(argv[argv.index(n) + 1]) if n in argv else d
+P, N, SOLVE = opt("--power", 1.15), int(opt("--cycles", 96)), "--solve" in argv
+sys.argv = sys.argv[:1]
+spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
+S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
+from harness import FakeState
+from homeassistant.util import dt as dt_util
+from heatpump_optimizer import const as c, coordinator as C
+from heatpump_optimizer.thermal_model import ThermalState
+logging.disable(logging.CRITICAL)
+
+seen = []
+_orig_step = C._replay_step
+def spy(model, state, *a, **k):
+    seen.append((state.upper_floor_temperature, state.room_temperature))
+    return _orig_step(model, state, *a, **k)
+C._replay_step = spy
+
+OUT, DT = -3.0, 0.5
+def arm(name, indoor, lower, rooms):
+    cfg = {**S.GEN_BASE, "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
+    cfg.pop(c.CONF_DHW_TANK_VOLUME); cfg.pop(c.CONF_DHW_TEMP_ENTITY)
+    states = {"sensor.outdoor": S.T(OUT)}
+    if not indoor:
+        cfg.pop(c.CONF_INDOOR_TEMP_ENTITY)
+    if lower:
+        cfg[c.CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"
+    if rooms:
+        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
+    hass, coord = S.build(cfg, states, entry_id=f"lfni_{name}")
+    assert coord._ctx._thermal_params.two_zone_enabled
+    truth_model = copy.deepcopy(coord._thermal_model)
+    # The truth sits at the plant's own steady state under P (stationary: every interval is the same sample).
+    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                         slab_temperature=24.0, outdoor_temperature=OUT)
+    for _ in range(3000):
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
+                                          dt_hours=DT, hour_of_day=1.0)
+    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+    up0 = truth.upper_floor_temperature
+    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
+    seen.clear()
+    prev = None
+    for i in range(N):
+        hass.states.set("sensor.outdoor", S.T(OUT))
+        if indoor:
+            hass.states.set("sensor.indoor", S.T(round(truth.upper_floor_temperature, 3)))
+        if lower:
+            hass.states.set("sensor.lower", S.T(round(truth.lower_floor_temperature, 3)))
+        if rooms:
+            for r, d in (("climate.r1", -0.1), ("climate.r2", 0.1)):
+                hass.states.set(r, FakeState("heat", attributes={"current_temperature": round(truth.upper_floor_temperature + d, 3),
+                                                                 "temperature": 21.0, "hvac_action": "heating"}))
+        dt_util.freeze(t)
+        # Oracle slab (every arm alike): the interval's start state carries the TRUE slab, as a slab sensor
+        # would; the slab is not the axis, and without this the null control replays a seeded slab.
+        if coord._last_house_sample is not None and prev is not None:
+            coord._last_house_sample = replace(coord._last_house_sample, slab_temperature=prev.slab_temperature)
+        coord._current_action = {"power": P}
+        asyncio.run(coord._update_current_state())
+        # truth advances one interval under the same commanded power, at the learner's own hour/weather
+        prev = truth
+        w = coord._current_weather()
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1],
+                                          solar_radiation=0.0, dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
+        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+        t += timedelta(hours=DT)
+    ratio, samples = coord._lower_floor_loss_ratio, coord._lower_floor_loss_samples
+    model_u = coord._thermal_model._zone_loss(0.0, 0.0)[1]  # the lower-floor U the solve's model integrates with
+    solve = ""
+    if SOLVE and samples:
+        # Reach: one real _async_update_data at the learned ratio, then again with the ratio at its default (1.0);
+        # the clock is held, so no interval closes and no learner runs between the two.
+        def plan():
+            data = asyncio.run(coord._async_update_data())
+            res = coord._optimization_result
+            return (data or {}).get("lower_floor_loss_ratio"), round(sum(res.power_schedule) * coord._ctx._opt_config.dt_hours, 3)
+        pub_l, kwh_l = plan()
+        coord._apply_lower_floor_loss_ratio(1.0)
+        pub_d, kwh_d = plan()
+        coord._apply_lower_floor_loss_ratio(ratio)
+        solve = f"\tpublished_ratio={pub_l}\tplan_kwh@learned={kwh_l}\tplan_kwh@ratio1={kwh_d} (published {pub_d})"
+    dt_util.freeze(None)
+    starts = sorted({round(u, 2) for u, _ in seen})
+    print(f"CELL {name}\tratio={ratio:.4f}\tupdates={samples}\treplays={len(seen)}"
+          f"\treplay_upper_start={starts[:3]}{'...' if len(starts) > 3 else ''}"
+          f"\tmodel_room={coord._ctx._current_state.room_temperature:.2f}\ttrue_upper={up0:.2f}->{truth.upper_floor_temperature:.2f}\ttrue_lower={truth.lower_floor_temperature:.2f}"
+          f"\thouse_scale={coord._house_heat_loss_scale:.4f}\tmodel_lower_U={model_u:.4f}{solve}")
+    return ratio, samples, up0
+
+res = {}
+for name, ind, low, rooms in (("indoor", True, True, False), ("no_indoor", False, True, False),
+                              ("no_indoor_rooms", False, True, True), ("no_lower_sensor", False, False, False),
+                              ("indoor_no_lower", True, False, False)):
+    res[name] = arm(name, ind, low, rooms)
+for name, (r, s, up) in res.items():
+    print(f"RESULT {name}_ratio={r:.4f} count (power={P} true_upper={up:.2f} cycles={N})")
+    print(f"RESULT {name}_updates={s} count")
+print(f"RESULT no_indoor_ratio_error_vs_null={res['no_indoor'][0] - res['indoor'][0]:+.4f} count")
diff --git a/dev/programme/delivery/4216.md b/dev/programme/delivery/4216.md
new file mode 100644
index 0000000000..bcde6b683c
--- /dev/null
+++ b/dev/programme/delivery/4216.md
@@ -0,0 +1 @@
+- [#4216](https://github.com/tvofi/heatpump_optimizer/pull/4216) — **open**, R11-D12-NO-INDOOR-LOWER-FLOOR: lower floor without an indoor sensor (R11-D12-NO-INDOOR-LOWER-FLOOR)
diff --git a/tests/closures.json b/tests/closures.json
index 01ac3e6647..aaa98e1089 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -4704,6 +4704,7 @@
    "dev/audit/rounds/round10/D8/verify_indep_active_now.py",
    "dev/audit/rounds/round11/D12-survey-p3/axes_probe.py",
    "dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py",
+   "dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py",
    "dev/audit/rounds/round11/D12-survey-p3/peak_guard_lever.py",
    "dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py",
    "dev/audit/rounds/round3/D0/arms_decomposition.py",
diff --git a/tests/features.py b/tests/features.py
index 039b77597a..31b0cad58e 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -54043,17 +54043,6 @@ R.check(
     "passes getattr(ctx, '_config', None), and a host modelling only the "
     "fields it reads must not be frozen",
 )
-_t2_lo_no_indoor = _t2_house(
-    two_zone=True, lower=19.9, indoor_temp_entity=None,
-)
-_t2_drive(_t2_lo_no_indoor, "_async_learn_lower_floor_loss")
-R.check(
-    "#2508 guard: the lower-floor learner still learns with no indoor entity "
-    "(its observable is the lower zone's own sensor)",
-    _t2_lo_no_indoor._lower_floor_loss_samples == 1,
-    f"samples {_t2_lo_no_indoor._lower_floor_loss_samples} reason "
-    f"{_t2_lo_no_indoor._learner_freezes.last!r}",
-)
 
 # #2508's other room readers: #16's lead-time accuracy and #2's curve-comfort
 # margin also read ``room_temperature`` behind a ``_learning_frozen`` that
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 4e77f67126..0e5aaee0ed 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106383,
+ "lines": 106372,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_model.py b/tests/features_model.py
index 8ba3997374..7f2998c9e6 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -594,6 +594,45 @@ R.check(
 )
 
 
+# R11-D12-no-indoor-lower-floor (P3-G1, 66fcb7282b64): the lower-floor learner's replay
+# couples the lower zone to an upper one started at the house state, the 21.0 stand-in
+# with no indoor entity, so it takes the house learner's freeze, a room list or not.
+def _nl_lower(**row):
+    c = _nl_coord(**row)
+    interval = _nl_at(c, c._close_fabric_interval)
+    clean = _nl_at(c, lambda: _nl_aio.run(c._async_learn_lower_floor_loss(interval)))
+    return c._lower_floor_loss_samples, c._learner_freezes.last, clean
+
+
+_NL_LOWER_ROWS = {  # indoor x lower-floor sensor x list x zones
+    "two-zone, indoor, no list": dict(opening=None, now=None, indoor=True, two_zone=True),
+    "two-zone, indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True, two_zone=True),
+    "two-zone, no indoor, no list": dict(opening=None, now=None, two_zone=True),
+    "two-zone, no indoor, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
+    "two-zone, indoor, no lower sensor": dict(opening=None, now=None, indoor=True, two_zone=True,
+                                              lower_floor_temp_entity=None),
+    "two-zone, no indoor, list whole, no lower sensor": dict(opening=_NL_20, now=_NL_20, two_zone=True,
+                                                             lower_floor_temp_entity=None),
+    "one zone, indoor": dict(opening=None, now=None, indoor=True, lower_floor_temp_entity="sensor.lower"),
+    "one zone, no indoor, list whole": dict(opening=_NL_20, now=_NL_20, lower_floor_temp_entity="sensor.lower"),
+}
+_nl_lower_rows = {k: _nl_lower(**v) for k, v in _NL_LOWER_ROWS.items()}
+_NL_LOWER_OFF = (0, None, False)  # the learner's own config gate: not run, nothing recorded
+R.check(
+    "R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an "
+    "indoor entity, a list or not, and freeze not_configured without one, a whole list or not; "
+    "no lower-floor sensor, or one zone, never runs it",
+    _nl_lower_rows == {
+        "two-zone, indoor, no list": (1, None, True), "two-zone, indoor, list whole": (1, None, True),
+        "two-zone, no indoor, no list": (0, _NL_UNCONF, False),
+        "two-zone, no indoor, list whole": (0, _NL_UNCONF, False),
+        "two-zone, indoor, no lower sensor": _NL_LOWER_OFF,
+        "two-zone, no indoor, list whole, no lower sensor": _NL_LOWER_OFF,
+        "one zone, indoor": _NL_LOWER_OFF, "one zone, no indoor, list whole": _NL_LOWER_OFF,
+    },
+    "\n".join(f"{k}: {v}" for k, v in _nl_lower_rows.items()),
+)
+
 # F1: the list's bit advances with the fabric baseline, in ``_close_fabric_interval``,
 # and nowhere else: a refresh that reads the list between two closes moves neither.
 def _nl_f1():
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json
index 7ad65d412e..485e23772e 100644
--- a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._joins CMP_BOUND 98274c5c",
+  "due": "2027-01-11",
   "old": "        if hours > DHW_COOLING_MAX_SAMPLE_HOURS:",
+  "owner": "debt:D3-s3",
   "reason": "Gap at float equality only (CMP_BOUND, `>` to `>=`): the arms differ only when the held intervals' hours plus this one's sum to exactly DHW_COOLING_MAX_SAMPLE_HOURS, a sum of utc_elapsed_seconds quotients. Both strict sides are pinned in tests/features.py's #3769 block: the 'long' shape (a 6.7 h charge, released as booked without the counter) and every shorter episode (joined); the block kills GUARD_OFF, RETURN_DEL and CONST_SWAP on this guard. R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED, with every other drawn mutant of UnflaggedCharge killed but the dataclass defaults.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
index 4d85e68467..e80801666d 100644
--- a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 69f247d5",
+  "due": "2027-01-11",
   "old": "        if heat is None or abs(heat.hours - obs.dt_h) > SPAN_CLOSE_ALLOWANCE_H:",
+  "owner": "debt:D3-s3",
   "reason": "Gap at float equality only (CMP_BOUND, `>` to `>=`): the arms differ only when the meter's step hours and the learner's interval differ by exactly SPAN_CLOSE_ALLOWANCE_H (3 min), two quotients of utc_elapsed_seconds by 3600 taken at different instants of one cycle. tests/features.py's #3769 block drives the aligned side (equal hours) and the unread side (None); R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
index 90314d6d42..f5f36da988 100644
--- a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 79f82f21",
+  "due": "2027-01-11",
   "old": "        if heat.quantum is None or cap * (obs.temp_drop - obs.standby_k) <= heat.quantum:",
+  "owner": "debt:D3-s3",
   "reason": "Gap at float equality only (CMP_BOUND, `<=` to `<`): the arms differ only when a fall's beyond-standby booking equals the counter's smallest step exactly, a product of the tank capacity and a temperature difference against a counter's own step. tests/features.py's #3769 block drives both strict sides: a 0.01 kWh step under every booking (held) and a 5 kWh step over it ('coarse', booked as without the counter); R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED.",
   "verdict": "gap"
 }
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 6599ac2d86..f9ed3b0d76 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16886,
+ "class_excess_loc": 16884,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,11 +12,11 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7586,
+ "max_class_loc": 7584,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21594,
+ "module_excess_loc": 21592,
  "name_kept_members": 38,
  "recorded_at": "cb2072352a6ec1632474f33f0fc38860b1055dea",
  "seam_cut_total": 415,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
