# Review packet #4206
head: 78ad8f4d40fb12983db645ce1b3a071c8f56d74e
base: 6ece58f66ebfe19fca2fc3d76ff3616821c59c79

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=149100563936 queued
prelude id=149100564442 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4206's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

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
index 0000000000..7ad65d412e
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge._joins.CMP_BOUND.98274c5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge._joins CMP_BOUND 98274c5c",
+  "old": "        if hours > DHW_COOLING_MAX_SAMPLE_HOURS:",
+  "reason": "Gap at float equality only (CMP_BOUND, `>` to `>=`): the arms differ only when the held intervals' hours plus this one's sum to exactly DHW_COOLING_MAX_SAMPLE_HOURS, a sum of utc_elapsed_seconds quotients. Both strict sides are pinned in tests/features.py's #3769 block: the 'long' shape (a 6.7 h charge, released as booked without the counter) and every shorter episode (joined); the block kills GUARD_OFF, RETURN_DEL and CONST_SWAP on this guard. R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED, with every other drawn mutant of UnflaggedCharge killed but the dataclass defaults.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
new file mode 100644
index 0000000000..4d85e68467
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.69f247d5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 69f247d5",
+  "old": "        if heat is None or abs(heat.hours - obs.dt_h) > SPAN_CLOSE_ALLOWANCE_H:",
+  "reason": "Gap at float equality only (CMP_BOUND, `>` to `>=`): the arms differ only when the meter's step hours and the learner's interval differ by exactly SPAN_CLOSE_ALLOWANCE_H (3 min), two quotients of utc_elapsed_seconds by 3600 taken at different instants of one cycle. tests/features.py's #3769 block drives the aligned side (equal hours) and the unread side (None); R11-RECUT-dhw-charge-heat's fixer drive over that block: SURVIVED.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
new file mode 100644
index 0000000000..90314d6d42
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_learning.py/UnflaggedCharge.step.CMP_BOUND.79f82f21.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:UnflaggedCharge.step CMP_BOUND 79f82f21",
+  "old": "        if heat.quantum is None or cap * (obs.temp_drop - obs.standby_k) <= heat.quantum:",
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


## Review scope: delta (later round over the reviewed head 22cf2576f590139f11cb6e6973a7e020fd7e55a0)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 22cf2576f590139f11cb6e6973a7e020fd7e55a0
Fix review: blocked 22cf2576f590139f11cb6e6973a7e020fd7e55a0 mutation-vacuous: 35 rule-C line reverts unanswered in the body, 4 measured killed

bus-nonce: f0cef7f34a52feb5d1cdd0bf9c87bdde

## Block

Round 2. This is a later round over the reviewed head 89c63c1f74, so the packet's `## Review scope` reads `delta`.

The previous verdict's only finding is not resolved. It blocked as mutation-vacuous because 36 rule-C line reverts went unanswered.

At this head, `vacuous_probe.py --head 22cf2576f590139f11cb6e6973a7e020fd7e55a0 --base 12c3eaaad8` (the merge base) is run against the PR body as it reads at this head. It prints `VACUOUS-PROBE: FAIL -- 13 changed production file(s); rule A 0, B 0, C 35 (35 line revert(s), 0 hand-owed)` (ev/vacuous_probe.mergebase.log).

The count went from 36 to 35 because of commit 704b86c8b9, which removes the heat_energy.py:497 site. The body's `## Mutation proof` is unchanged from the reviewed head. It still answers the lines as a group ("each answered by that head's own `## Mutation proof`"), with no per-line `<file>:<line> LINE_REVERT` killed-by result or disposition. By the round note, an unanswered line is a mutation-vacuous block for a reviewer.

Commit 3c42179e56's message claims kills at dhw_learning.py:520, :697, :737 and coordinator.py:6436. I measured all four killed (see Evidence), but the body does not record them, so the probe still reads them as unanswered.

The 35 unanswered reverts, as the probe names them at this head:

config_flow.py:1930, config_flow.py:1931, config_flow.py:3531, coordinator.py:1133, coordinator.py:1221, coordinator.py:3337, coordinator.py:3929, coordinator.py:5304, coordinator.py:5339, coordinator.py:5341, coordinator.py:5359, coordinator.py:5360, coordinator.py:5367, coordinator.py:5395, coordinator.py:6436, coordinator.py:6675, coordinator.py:7757, coordinator.py:7758, coordinator.py:7759, coordinator.py:7791, coordinator.py:9206, dhw_learning.py:498, dhw_learning.py:499, dhw_learning.py:520, dhw_learning.py:697, dhw_learning.py:737, flow_meter.py:227, flow_meter.py:241, heat_energy.py:479, optimizer.py:2596, optimizer.py:4113, optimizer.py:4122, optimizer.py:5282, thermal_model.py:1391, thermal_model.py:1392.

No survivor was measured, so this block lists line reverts the body leaves unanswered, not survivors.

Remedy: record in the body a killed-by or a disposition for each `<file>:<line> LINE_REVERT`. Start with the four measured below. Then re-run the probe until it prints C 0.

## Findings

(none beyond the block)

## Evidence

- RESULT head: the live PR head reads 22cf2576f590139f11cb6e6973a7e020fd7e55a0 over REST (`pulls/4206 .head.sha`), and the body's `## Head` names it (ev/HEAD.txt, ev/body.head.md).
- RESULT delta 89c63c1f74..22cf2576f590139f11cb6e6973a7e020fd7e55a0: there are three first-parent merges of origin/main or the code head, plus two authored commits:
  - 3c42179e56 is tests only: +22 lines in tests/features_model.py.
  - 704b86c8b9 changes custom_components/heatpump_optimizer/heat_energy.py:497. `observe_cycle` now passes `heat.value if heat.ok else None` instead of `heat_kwh`, which is assigned from that same expression one line above. Between the two lines, nothing reassigns `heat` or `heat_kwh`, and the line below still reads `heat_kwh`. Behaviour is unchanged, and this delta puts no reviewed code at non-obvious risk, so the scope is not widened.
- RESULT claimed kills: I drove the probe's own spec (ev/spec.json, from `--spec-out`) with a driver I built as the reviewer (ev/drive4.log). I reverted each line at this head and ran `PYTHONPATH=tests/hastub python3 tests/features_model.py`, whose baseline is `ALL 116 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/features_model.head-baseline.log). Each revert exits rc=1:
  - coordinator.py:6436 — AttributeError, `set_cooling_rate` absent
  - dhw_learning.py:520 — AttributeError, `apply_cooling_rate` absent
  - dhw_learning.py:697 — AttributeError, `_standby_rate` absent
  - dhw_learning.py:737 — AttributeError, `_standby_rate` absent

  These kill because the base text names methods the StandbyCooling split removed. I did not check whether they died before 3c42179e56's tests existed.
- RESULT merge: `git merge-tree --write-tree origin/main 22cf2576f590139f11cb6e6973a7e020fd7e55a0` exits 0, so there is no conflict (ev/merge_tree.log).
- RESULT CI: `merge_train.py classify 22cf2576f590139f11cb6e6973a7e020fd7e55a0 --pr 4206` prints `WAIT 22cf2576f590139f11cb6e6973a7e020fd7e55a0 pending: gate red: none` (rc 3; ev/classify.1.log). I did not wait for CI because this verdict is a block. Inside the packet, `head-ready` read classify as unreadable, because the packet reaches it over GraphQL. Run directly over REST, classify reads WAIT.
- Not run, because the block came first: steps 2–4, 6 and 14, as in the previous round.

## Delta diff: git diff 22cf2576f590139f11cb6e6973a7e020fd7e55a0 78ad8f4d40fb12983db645ce1b3a071c8f56d74e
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
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 3e80ed763f..3e5836ac7a 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -351,9 +351,13 @@ from . import pump_schedule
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
@@ -1613,7 +1617,7 @@ class ForecastArrays(NamedTuple):
             blank,
         )
 
-    def series(self, external_heat_kw: np.ndarray | None) -> ForecastSeries:
+    def series(self, external_heat_kw: np.ndarray | None, fuel_sek_per_kwh: Mapping[str, float | None] | None = None) -> ForecastSeries:
         """The solve's forecast; the live plan and the what-if it is differenced
         against build it alike, the price sigma (#34) and humidity (#21) included."""
         return ForecastSeries(
@@ -1621,6 +1625,7 @@ class ForecastArrays(NamedTuple):
             precipitation=self.precipitation, solar_radiation=self.solar_radiation,
             price_known=self.price_known, pv_surplus=self.pv_surplus, price_sigma=self.price_sigma,
             humidity=_humidity_with_data(self.humidity), external_heat_kw=external_heat_kw,
+            fuel_sek_per_kwh=fuel_sek_per_kwh,
         )
 
 
@@ -6192,7 +6197,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             **duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action),
             start_time=solve_now,
             approach=draw_range.solve_approach(self._accuracy.draw, params, solve_now.timestamp()),
-            forecast=horizon.series(self._external_heat_forecast(n)),
+            forecast=horizon.series(self._external_heat_forecast(n), {WOOD_SOURCE: wood_fuel_sek_per_kwh(ctx._config)}),
             limits=SolveLimits(
                 space_pins=space_pins,
                 dhw_pins=dhw_pins,
@@ -8059,6 +8064,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             local_tz=dt_util.DEFAULT_TIME_ZONE,
             partload_at=partload_factor,
         )
+        data.update(wood_fuel_price(ctx._config))
         # Only surface the manual-plan key while an override is actually active,
         # so a plan-free solve (the golden fixtures included) is byte-for-byte
         # unchanged from before this feature existed.
@@ -8508,8 +8514,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         horizon's job is to expire the per-cycle *level*, which is the reading
         that can go quietly out of date.
         """
-        new_state = getattr(event, "data", {}).get("new_state")
-        raw = getattr(new_state, "state", None) if new_state is not None else None
+        raw = getattr(getattr(event, "data", {}).get("new_state"), "state", None)
         flag = None
         if raw is not None and str(raw).lower() not in ("unknown", "unavailable"):
             flag = parse_bool(raw)
@@ -9891,8 +9896,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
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
index 1536a701ef..860e9ef0be 100644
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
@@ -2644,6 +2645,9 @@ class OptimizationResult:
     # window) but charged against the savings so borrowed heat is not counted
     # as a saving.
     deferred_energy_cost: float = 0.0
+    # Per heat source, its planned fuel over the horizon (``_planned_fuel_sek``):
+    # charged against the savings, never part of predicted_cost.
+    fuel_cost: dict[str, float] = field(default_factory=dict)
 
     # Outdoor temperature actually used for each step, so consumers can plot
     # the plan against the weather it was made for.
@@ -3088,6 +3092,8 @@ class _Horizon:
     #: and the reference thermostat is granted the same free heat rather than
     #: booking it as savings. ``None`` means none.
     external_heat_kw: np.ndarray | None = None
+    #: Per heat source, its fuel cost per kWh of heat (``ForecastSeries``).
+    fuel_sek_per_kwh: Mapping[str, float | None] | None = None
     #: Optional per-step mixing-valve target schedule, fully resolved. Only
     #: the objectives simulate with it — the savings baseline is a thermostat
     #: and a thermostat does not schedule a valve. ``None`` means the static
@@ -3171,6 +3177,23 @@ class ForecastSeries:
     price_sigma: np.ndarray | None = None
     humidity: np.ndarray | None = None
     external_heat_kw: np.ndarray | None = None
+    #: Per heat source besides the pump, its fuel cost per kWh of heat, which
+    #: the saving subtracts (owner ruling, 2026-12-02) and the objective never
+    #: weighs; a source absent or ``None`` adds none. ``wood_fuel.WOOD_SOURCE``
+    #: is wood's, with ``external_heat_kw`` its planned heat.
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
@@ -4011,6 +4034,7 @@ class HeatPumpOptimizer:
         baseline_cost: float,
         savings: float,
         deferred_cost: float,
+        fuel_cost: dict[str, float],
         dhw_power: np.ndarray | None = None,
         dhw_temps: np.ndarray | None = None,
         dhw_cost: float = 0.0,
@@ -4073,6 +4097,7 @@ class HeatPumpOptimizer:
             predicted_savings=savings,
             savings_percentage=_savings_percentage(savings, baseline_cost),
             deferred_energy_cost=deferred_cost,
+            fuel_cost=fuel_cost,
             optimal_setpoints=self._power_to_setpoints(space_power, room_temps[:-1]),
             status=status,
             solve_time_ms=(time.monotonic() - h.t_start) * 1000,
@@ -4663,6 +4688,7 @@ class HeatPumpOptimizer:
                 power_caps=power_caps,
                 power_caps_extra=caps_extra_arr,
                 external_heat_kw=external_heat_kw,
+                fuel_sek_per_kwh=series.fuel_sek_per_kwh,
                 valve_targets=valve_targets,
                 humidity=humidity,
                 space_blocked=space_blocked,
@@ -5750,7 +5776,8 @@ class HeatPumpOptimizer:
         deferred_cost = self._settle_horizon(
             h, weather, comfort_targets, _sharing_wood_side(baseline_end, optimized_end), optimized_end, baseline_cost,
         )
-        savings = baseline_cost - predicted_cost - deferred_cost
+        fuel_cost = _planned_fuel_sek(h)
+        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
         t_elapsed = (time.monotonic() - t_start) * 1000
         _LOGGER.info(
@@ -5774,6 +5801,7 @@ class HeatPumpOptimizer:
             baseline_cost=baseline_cost,
             savings=savings,
             deferred_cost=deferred_cost,
+            fuel_cost=fuel_cost,
             baseline_power=baseline_power,
         )
 
@@ -6012,7 +6040,8 @@ class HeatPumpOptimizer:
                 outdoor_temps, dhw_cap=float(dhw_floor_temps[-1]), humidity=h.humidity
             ),
         )
-        savings = baseline_cost - predicted_cost - deferred_cost
+        fuel_cost = _planned_fuel_sek(h)
+        savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
         t_elapsed = (time.monotonic() - t_start) * 1000
 
@@ -6037,6 +6066,7 @@ class HeatPumpOptimizer:
             baseline_cost=baseline_cost,
             savings=savings,
             deferred_cost=deferred_cost,
+            fuel_cost=fuel_cost,
             baseline_power=baseline_power + baseline_dhw,
             dhw_power=optimal_dhw,
             dhw_temps=dhw_temps,
@@ -6367,8 +6397,8 @@ class HeatPumpOptimizer:
 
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
index 91032a30b2..5e4ff60bf0 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -320,8 +320,10 @@ const STRINGS = {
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
@@ -1263,8 +1265,10 @@ const STRINGS = {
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
@@ -2147,7 +2151,9 @@ const STRINGS = {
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
@@ -11592,8 +11598,18 @@ const RECEIPT_CSS = `
 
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
@@ -11615,16 +11631,19 @@ function receiptHtml(st, rows, cur, wood) {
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
@@ -16734,11 +16753,9 @@ class HeatpumpOptimizerCard extends HTMLElement {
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
@@ -16763,8 +16780,11 @@ class HeatpumpOptimizerCard extends HTMLElement {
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
@@ -16775,9 +16795,11 @@ class HeatpumpOptimizerCard extends HTMLElement {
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
diff --git a/dev/programme/delivery/4067.md b/dev/programme/delivery/4067.md
new file mode 100644
index 0000000000..8682e3a371
--- /dev/null
+++ b/dev/programme/delivery/4067.md
@@ -0,0 +1 @@
+- [#4067](https://github.com/tvofi/heatpump_optimizer/pull/4067) — **open**, R11-OWNER-WOOD-COST-SAVING: r11 owner wood cost saving (R11-OWNER-WOOD-COST-SAVING)
diff --git a/docs/automations.md b/docs/automations.md
index 658e4922fd..3b50a5ef1c 100644
--- a/docs/automations.md
+++ b/docs/automations.md
@@ -143,7 +143,7 @@ temperature and back on successive refreshes, which fires at each crossing.
 
 | Event | Fires when | Data |
 |---|---|---|
-| `heatpump_optimizer_monthly_receipt` | a month has closed and its receipt is published | `entry_id`, `month` (`YYYY-MM`), `total_sek`, `saving_sek` and `saving_pct` (against a plain thermostat with no wood, `null` when the month has no savings row, was booked on an older reference, or is under the meter floor), `currency`, `saving_old_basis` (`true` for that older reference), `saving_includes_wood` (`true` where wood is configured: the saving includes its heat, and firewood's cost is not counted), `saving_below_meter_floor` (`true` when the month's baseline used under half the energy the meter recorded, so no saving is stated) |
+| `heatpump_optimizer_monthly_receipt` | a month has closed and its receipt is published | `entry_id`, `month` (`YYYY-MM`), `total_sek`, `saving_sek` and `saving_pct` (against a plain thermostat with no wood, `null` when the month has no savings row, was booked on an older reference, is under the meter floor, had hours wood heated without a firewood cost estimate, or was booked on a wood house before firewood's cost was counted), `currency`, `saving_old_basis` (`true` for that older reference), `saving_includes_wood` (`true` where wood is configured: the saving includes its heat), `saving_below_meter_floor` (`true` when the month's baseline used under half the energy the meter recorded, so no saving is stated), `saving_wood_cost` (the month's own: `"estimated"` when its saving subtracts an estimated firewood cost, `"not_counted"` when firewood's price or the sensors that estimate it were missing, so its cost is not counted and no saving is stated; absent without wood) |
 | `heatpump_optimizer_comfort_at_risk` | the coldest step of the plan is below your minimum temperature | `entry_id`, `predicted_min_c`, `at` (the step's time), `floor_c`, `peak_guard_suppressing` (the peak guard is holding back electric hot water or nudging the heat curve down; never true on an install with neither, where the guard is not offered), `cause` (the coldest step's published reason, for example `idle_fuse`, or null when the plan has none) |
 | `heatpump_optimizer_input_stale` | a required input has not updated within its limit; once per input | `entry_id`, `input`, `age_minutes`, `max_age_minutes` |
 | `heatpump_optimizer_plan_stale` | the plan is older than three solve cycles (at least 90 minutes) | `entry_id`, `age_minutes` |
@@ -178,5 +178,5 @@ Blueprints → Import Blueprint:
 - [Charge an EV from grid headroom](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/charge_ev_from_grid_headroom.yaml) — from the first example above.
 - [Economy mode through the evening price peak](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/economy_mode_on_price_peak.yaml) — from the second example above.
 - [Notify when a manual plan takes over](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_on_manual_plan.yaml) — from the third example above.
-- [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the five events above to a notify target, one switch per event, with quiet hours that the comfort alert passes through. Where wood is configured, the monthly receipt's message says the saving includes heat from wood and that firewood's cost is not counted (`saving_includes_wood`).
+- [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the five events above to a notify target, one switch per event, with quiet hours that the comfort alert passes through. Where wood is configured, the monthly receipt's message says the saving subtracts an estimated firewood cost (`saving_wood_cost`), or, where the price or the sensors that estimate it are missing, that it includes heat from wood and firewood's cost is not counted (`saving_includes_wood`).
 - [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump, naming the cheaper windows (the Wood Cheaper Than Heat Pump sensor's `cheaper_windows` attribute) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the wood page's lead time before the first window), with an optional follow-up when a replan brings a window that is not yet open and overlaps none the plan had before (a moved or split window sends nothing), and no follow-up after a configurable time, 21:00 by default. Silent on a day with none.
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
diff --git a/tests/closures.json b/tests/closures.json
index a1ef6a3c42..90dbe24522 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6252,6 +6252,7 @@
    "dev/audit/harnesses/r11_owner_fault_latch.py",
    "dev/audit/harnesses/r11_owner_fault_text.py",
    "dev/audit/harnesses/r11_owner_step_kick.py",
+   "dev/audit/harnesses/r11_owner_wood_cost_saving.py",
    "dev/audit/harnesses/r11_plan_page_inventory.py",
    "dev/audit/harnesses/r11_prompt_cache_prefix.py",
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
diff --git a/tests/entities.py b/tests/entities.py
index 21fd8ee9d6..93903c464e 100644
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
@@ -13966,32 +13968,54 @@ R.check(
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
 
@@ -14020,13 +14044,21 @@ _sav_bp_note = re.search(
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
@@ -14210,8 +14242,8 @@ _PUBLISHED_ATTRS: dict[str, frozenset[str]] = {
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
@@ -44855,6 +44887,8 @@ _egb3_resolve = {
     "_plan_settings_view(ctx._opt_config)": ("coordinator", "_plan_settings_view"),
     # #3862: a producer that returns its owner's view whole (a listed source only).
     "extheat.view(self._external_heat, boost.extheat_block_ignored(self))": ("external_heat", "view"),
+    # R11-OWNER-WOOD-COST-SAVING: the price the saving charges firewood at, on a wood house.
+    "wood_fuel_price(ctx._config)": ("wood_fuel", "wood_fuel_price"),
     "cop_law.basis_view(ctx._thermal_params.cop_map)": ("cop_law", "basis_view"),  # #4002
 }
 _egb3_inline = {"two_tank", "view()", "data"}
diff --git a/tests/features.py b/tests/features.py
index 6c7128fb83..d27fc8f81c 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -49192,7 +49192,7 @@ def _sb_meter_row(meter_over_plan, wood):
     led = _SavLedger()
     for hour in range(24):
         led.observe_spot_and_settle_savings(
-            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0}, meter_over_plan, 1.0
+            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0, **({"wood_heated": True} if wood else {})}, meter_over_plan, 1.0
         )
     return led.savings_months(_SavDT(2026, 3, 2, 0, 0), wood_configured=wood)[0]
 
@@ -49255,20 +49255,20 @@ R.check(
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
@@ -50512,13 +50512,13 @@ R.check(
 
 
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
@@ -75972,7 +75972,7 @@ R.check(
     "UX-4 each event carries exactly the data keys the module declares for it, "
     "and all five were seen firing",
     set(_ux4_fired_keys) == set(tuple(_ux4_mod.EVENT_DATA))
-    and all(keys == {tuple(_ux4_mod.EVENT_DATA[t])} for t, keys in _ux4_fired_keys.items()),
+    and all(keys == {tuple(k for k in _ux4_mod.EVENT_DATA[t] if k not in _ux4_mod.OPTIONAL_EVENT_DATA)} for t, keys in _ux4_fired_keys.items()),
     str(_ux4_fired_keys),
 )
 
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 85f68deb0e..30ce380e6a 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3283,6 +3283,89 @@ R.check(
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
index cda744ad1b..9d71d03527 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,7 @@
 # v10.2.6: set_thermal_parameters hot-water refusal and entry_id, install-specific text, plan page capacity. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+coord_all_features # R11-OWNER-WOOD-COST-SAVING (owner ruling 2026-12-02): the fixture configures wood with no firewood price, so wood_fuel.saving_wood_cost reads "not_counted": the monthly_savings sensor gains saving_wood_cost "not_counted" and the payload gains wood_fuel_sek_per_kwh null. Both leaves are new, ADDED at this head, float-free, and inserted by hand into the committed file (a --record here rewrites solver value leaves this host computes differently, so none is re-recorded); no existing value moves and savings_months stays empty. No other fixture configures wood on the coordinator, so every other fixture is byte-identical to the merge base.
 config_flow # combined head of #4175, #4179, #4173 and #4155: (1) R11-OUTSIDE-COP-SOURCE part 2 (#4002, Markus8510): the metering page's meters section gains heat_pump_cop_entity (an EntitySelector) and, shown with it, heat_pump_cop_source (the meter_source select) and heat_pump_cop_sees_dhw (a BooleanSelector); the thermal-model page gains cop_learning_enabled (a BooleanSelector, default on); the seed and the seeded and plain renders each gain them, and every moved leaf is "present on one side only", ADDED at this head. (2) R11-D12-peak-guard-lever: the grid_connection page offers the peak guard's two rows (peak_guard_enabled, peak_guard_margin_kw) only where the guard has a lever (hot water or a heat-curve output, power_guard.has_lever); the fixture's install has neither, so both leaves are "present on one side only", REMOVED at this head. Float-free and compared exactly, so re-recorded in the committed file at the combined head (golden.py --record --only config_flow). No solve fixture stores the COP keys or enables the guard, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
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
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
new file mode 100644
index 0000000000..b0b4af292a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_price GUARD_OFF 6f9b02c9",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if wood_furnace_on(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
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
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 995ba1edc4..ceb91f741f 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16830,
+ "class_excess_loc": 16875,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,7 +16,7 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21514,
+ "module_excess_loc": 21552,
  "name_kept_members": 38,
  "recorded_at": "53a7d0b2c4377239a35341e4a17fb4f36a944d29",
  "seam_cut_total": 414,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
