# Review packet #3988
head: 7fea239749bc2b3acd7d4579bcef0a92d89a1679
base: f2d001c5ba0ae6ac0b6dc89529a2d93b45a4d920

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142269951646 success
arch-score / arch-score id=142269819247 success
arm id=142269176110 skipped
budget-raise-gate / budget-raise-gate id=142269817283 success
cancel-superseded id=142269204331 success
codeql id=142269712422 skipped
codeql / Analyze (actions) id=142269817141 success
codeql / Analyze (javascript-typescript) id=142269817160 success
codeql / Analyze (python) id=142269817213 success
gate id=142270681293 failure
governance id=142269712088 skipped
governance / env-matrix id=142269817207 success
governance / instrument-self-tests id=142269817205 success
governance / policy-docs id=142269817078 success
governance / record id=142269819305 skipped
governance / wave-script id=142269817089 success
hassfest id=142269711837 skipped
hassfest / hassfest id=142269817029 success
kernel-points id=142269819470 skipped
pr-contract id=142270683358 skipped
prelude id=142269204933 success
sweep-self id=142271175378 skipped
tests id=142269712625 skipped
tests / arch-instrument id=142270483190 success
tests / briefs id=142269817359 success
tests / browser id=142270482768 success
tests / ci-ratchet id=142288697747 skipped
tests / claims-autofix id=142275756556 success
tests / closure-scope id=142269817294 success
tests / closures id=142270483054 failure
tests / closures-autofix id=142287741482 success
tests / coverage id=142270482840 success
tests / coverage-ratchet id=142288694772 success
tests / fast (3.14, 1/3) id=142270482956 success
tests / fast (3.14, 2/3) id=142270483011 success
tests / fast (3.14, 3/3) id=142270482909 failure
tests / graders-head-copy id=142288694805 in_progress
tests / lane-proofs id=142288694916 success
tests / mutation id=142269817254 success
tests / mutation-autofix id=142270541490 skipped
tests / mutation-pins id=142270541267 skipped
tests / nightly-ha id=142270485520 skipped
tests / nightly-status id=142269817181 failure
tests / replay id=142270485425 skipped
tests / typing id=142270482814 success
validate id=142269711556 skipped
validate / validate-hacs id=142269817054 success

## Refusals
moved-head: the pull request's head is ab8b395eacdb0eefffd11d9bc2feb69afeef1ecc, not the dispatched 7fea239749bc2b3acd7d4579bcef0a92d89a1679
red-unanswered: concluded red check `tests / closures` is not named in ## Red checks

## Advisories
required-wait: required context `gate` reads concluded failure at 7fea239749bc2b3acd7d4579bcef0a92d89a1679 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item 9cecbc71: #3916
NOTE body item 3f1c65f5: #3916
NOTE body item 66609f01: #3916
NOTE body item be5d8a4d: #3916
NOTE body item 91ca46a3: #3916
NOTE body item e414f352: #3916
NOTE body item e8e90f68: #3916
NOTE body item 1ccd620c: #3916
NOTE body item 653922bc: #3916
NOTE body item 49859088: #3916
NOTE body item fc79c330: #3916
NOTE body item f2df198a: #3916
NOTE body item 417dd380: #3755
NOTE body item 398d849c: #3755
NOTE body item 36e012b6: #3755
NOTE body item bb1094fe: #3755
CARRY-AUDIT: 16 finding item(s): 16 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash dev/audit/rounds/round11/D3/pins-fabric/run.sh guard_pins
             `dev/audit/rounds/round11/D3/pins-fabric/run.sh` is in the tree at this head
  ok         bash dev/audit/rounds/round11/D3/pins-fabric/run.sh features_surface
             `dev/audit/rounds/round11/D3/pins-fabric/run.sh` is in the tree at this head
  ok         bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins
             `dev/audit/rounds/round11/D3/pins-fabric/run.sh` is in the tree at this head
  ok         bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface
             `dev/audit/rounds/round11/D3/pins-fabric/run.sh` is in the tree at this head
  ok         bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_plan
             `dev/audit/rounds/round11/D3/pins-fabric/run.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff origin/main
             `tests/closure.py` is in the tree at this head

FIGURES: 6 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.9dd92b40.json b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.9dd92b40.json
new file mode 100644
index 0000000000..38a01a4520
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.9dd92b40.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:<module> CONST 9dd92b40",
+  "killed_by": "tests/guard_pins.py",
+  "old": "COP_LEARNING_MAX_STEP = 0.05",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 1165914e): `mutation_table.py --pin-killed` reaches only diff-added sites. CONST (`COP_LEARNING_MAX_STEP = 0.1`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.00ba86b8.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.00ba86b8.json
new file mode 100644
index 0000000000..a1e9620af7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.00ba86b8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 00ba86b8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if isinstance(defrost, dict):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 22205dc8): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.11bdc9a3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.11bdc9a3.json
new file mode 100644
index 0000000000..8fdd86d4be
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.11bdc9a3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 11bdc9a3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if isinstance(prices, dict):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave cf7be12d): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.4de23387.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.4de23387.json
new file mode 100644
index 0000000000..438c6b591a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.4de23387.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 4de23387",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if isinstance(comfort, dict):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 031dba68): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.CMP_BOUND.f46dde53.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.CMP_BOUND.f46dde53.json
new file mode 100644
index 0000000000..bae09a85da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.CMP_BOUND.f46dde53.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss CMP_BOUND f46dde53",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if delta_t < HOUSE_LOSS_MIN_DELTA:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 355c3d7d): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if delta_t <= HOUSE_LOSS_MIN_DELTA:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.ee187d81.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.ee187d81.json
new file mode 100644
index 0000000000..c21137b4ae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.ee187d81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss GUARD_OFF ee187d81",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if vent_changed:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave ec4b6ee2): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.384f7966.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.384f7966.json
new file mode 100644
index 0000000000..f0f97d1143
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.384f7966.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_watch_learning_drift GUARD_OFF 384f7966",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if day_counted:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 2ec5fda2): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.b45239e0.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.b45239e0.json
new file mode 100644
index 0000000000..acb8e71db8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.b45239e0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_watch_learning_drift GUARD_OFF b45239e0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not self._snapshot_ring.alarmed:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave c0ecc8e0): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.4d9403aa.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.4d9403aa.json
new file mode 100644
index 0000000000..e58c93e232
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.4d9403aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CMP_BOUND 4d9403aa",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return margins if bool(np.any(margins > 1e-9)) else None",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 7457d714): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`return margins if bool(np.any(margins >= 1e-9)) else None`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.GUARD_OFF.789d92ca.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.GUARD_OFF.789d92ca.json
new file mode 100644
index 0000000000..96e0511c3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.GUARD_OFF.789d92ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins GUARD_OFF 789d92ca",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if damp <= 1e-9:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave a7dd3153): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_config.CLAMP_DROP.61545c3f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_config.CLAMP_DROP.61545c3f.json
new file mode 100644
index 0000000000..dc6250b840
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_config.CLAMP_DROP.61545c3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_config CLAMP_DROP 61545c3f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            max_sample_hours=max(1.0, 1.5 * interval_hours),",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave c087dc28): `mutation_table.py --pin-killed` reaches only diff-added sites. CLAMP_DROP (`max_sample_hours=(1.0),`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.CMP_BOUND.1f740344.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.CMP_BOUND.1f740344.json
new file mode 100644
index 0000000000..7b4d69c838
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.CMP_BOUND.1f740344.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_capacity_envelope CMP_BOUND 1f740344",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not np.isfinite(thermal_kw) or thermal_kw <= 0.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave dff127b3): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if not np.isfinite(thermal_kw) or thermal_kw < 0.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.BOOLOP.13bad77a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.BOOLOP.13bad77a.json
new file mode 100644
index 0000000000..8ac0dbc462
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.BOOLOP.13bad77a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture BOOLOP 13bad77a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 1a24365a): `mutation_table.py --pin-killed` reaches only diff-added sites. BOOLOP (`if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES or m[\"var\"] > 1e-6:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.2a38fa48.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.2a38fa48.json
new file mode 100644
index 0000000000..26cbfe3521
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.2a38fa48.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 2a38fa48",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 2e4d4a89): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if irradiance <= SOLAR_APERTURE_MIN_IRRADIANCE:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.97281aaf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.97281aaf.json
new file mode 100644
index 0000000000..eb343d784b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.97281aaf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture GUARD_OFF 97281aaf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if x <= 1e-6 or not np.isfinite(y):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 96fe4cec): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.aba82b00.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.aba82b00.json
new file mode 100644
index 0000000000..4d4db8b2ec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.aba82b00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture GUARD_OFF aba82b00",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if capacity <= 1e-6 or dt_h <= 1e-6:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 89a3d25e): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._interval_space_power.GUARD_OFF.1dc80a7a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._interval_space_power.GUARD_OFF.1dc80a7a.json
new file mode 100644
index 0000000000..788b9375f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._interval_space_power.GUARD_OFF.1dc80a7a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._interval_space_power GUARD_OFF 1dc80a7a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self._pump_signals.mode_observed and not self._pump_signals.space_heat:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave b6ac2d53): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.70038ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.70038ecd.json
new file mode 100644
index 0000000000..30ccfbab8f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.70038ecd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 70038ecd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 21a2563e, D3-wave 509893a1): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if count > COP_BASELINE_MIN_SAMPLES and baseline > 0.5:`; `if count >= COP_BASELINE_MIN_SAMPLES and baseline >= 0.5:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.950f898d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.950f898d.json
new file mode 100644
index 0000000000..65c51566c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.950f898d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 950f898d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if count < COP_BASELINE_MIN_SAMPLES:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave cd6eee1c): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if count <= COP_BASELINE_MIN_SAMPLES:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.bbe3b0ca.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.bbe3b0ca.json
new file mode 100644
index 0000000000..523fa73aad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.bbe3b0ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND bbe3b0ca",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if tariff.enabled and factor > 0.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 25fb4eaf): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if tariff.enabled and factor >= 0.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.3036d119.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.3036d119.json
new file mode 100644
index 0000000000..dc9e1aa8e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.3036d119.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND 3036d119",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if float(np.max(prices) - np.min(prices)) / mean_price < 0.15:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 8daaf4fc): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if float(np.max(prices) - np.min(prices)) / mean_price <= 0.15:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.7f8eb5db.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.7f8eb5db.json
new file mode 100644
index 0000000000..4fa8173b90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.7f8eb5db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND 7f8eb5db",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if mean_price <= 1e-6:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 104db258): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if mean_price < 1e-6:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.a3402022.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.a3402022.json
new file mode 100644
index 0000000000..a04e06440c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.a3402022.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND a3402022",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if heating_kwh < 1.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 3cfe3977): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if heating_kwh <= 1.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._run_system_identification.GUARD_OFF.df929daf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._run_system_identification.GUARD_OFF.df929daf.json
new file mode 100644
index 0000000000..de3b97302a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._run_system_identification.GUARD_OFF.df929daf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._run_system_identification GUARD_OFF df929daf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not self._sysid.active:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 425a9196): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._settle_defrost.CMP_BOUND.4069a6cf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._settle_defrost.CMP_BOUND.4069a6cf.json
new file mode 100644
index 0000000000..6447ee683a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._settle_defrost.CMP_BOUND.4069a6cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._settle_defrost CMP_BOUND 4069a6cf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 0c99189b, D3-wave df697cc0): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if 0.25 * interval_s < window.seconds <= 3.0 * interval_s:`; `if 0.25 * interval_s <= window.seconds < 3.0 * interval_s:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.BOOLOP.e00915fb.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.BOOLOP.e00915fb.json
new file mode 100644
index 0000000000..7e7a9cb230
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.BOOLOP.e00915fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._track_curve_comfort BOOLOP e00915fb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave ff56936f): `mutation_table.py --pin-killed` reaches only diff-added sites. BOOLOP (`if margin <= 0.0 or self._curve_learner.bias < 0.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_external_heat_detection.GUARD_OFF.9e1d8537.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_external_heat_detection.GUARD_OFF.9e1d8537.json
new file mode 100644
index 0000000000..dec12d7338
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_external_heat_detection.GUARD_OFF.9e1d8537.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_external_heat_detection GUARD_OFF 9e1d8537",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if state.active:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave f2a191b4): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.a9ba1061.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.a9ba1061.json
new file mode 100644
index 0000000000..b0ff6cf781
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.a9ba1061.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF a9ba1061",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if curve is None:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 738102c9): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json
index 00c3df817d..17ce657a17 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 04ed0184",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.3`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.3`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json
index 7b6377b1c9..79b2ae6248 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 86d160d0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "HOUSE_LOSS_MAX_STEP = 0.05",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`HOUSE_LOSS_MAX_STEP = 0.1`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`HOUSE_LOSS_MAX_STEP = 0.1`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json
index 2791a4d3f9..7bea5e69b6 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 97405d61",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_MIN_DELTA = 4.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_MIN_DELTA = 8.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_MIN_DELTA = 8.0`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json
index 0a6a5eb6c8..5053f936ef 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 9b5d419d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "HOUSE_LOSS_ALPHA = 0.02",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`HOUSE_LOSS_ALPHA = 0.04`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`HOUSE_LOSS_ALPHA = 0.04`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json
index 0bf9fcacaa..3a6f37658b 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST abab68d8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_ALPHA_DOWN = 0.25",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_ALPHA_DOWN = 0.5`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_ALPHA_DOWN = 0.5`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json
index 42f73e7116..305716acaa 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST b6306e0a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_ALPHA_UP = 0.02",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_ALPHA_UP = 0.04`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_ALPHA_UP = 0.04`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json
index a6a91208ea..69c9080b6e 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST ba44c0d7",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_MAX_SAMPLE_HOURS = 3.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_MAX_SAMPLE_HOURS = 6.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_MAX_SAMPLE_HOURS = 6.0`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json
index a2d2002688..362c20a5a7 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST d2a59a3b",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "LEARNER_TRUST_REGION = 0.5",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`LEARNER_TRUST_REGION = 1.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`LEARNER_TRUST_REGION = 1.0`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json
index d3a3a03c01..5f9f1eda9e 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND 4b31d907",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if end_delta < BUFFER_COOLING_MIN_DELTA:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if end_delta <= BUFFER_COOLING_MIN_DELTA:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if end_delta <= BUFFER_COOLING_MIN_DELTA:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json
index 17ca98e5b3..c8bbaf5abf 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND 969ca55e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if buffer_temp > previous_temp:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if buffer_temp >= previous_temp:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if buffer_temp >= previous_temp:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json
index 5e32994622..d50b17fc2d 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND 9e4009c0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dt_h >= BUFFER_COOLING_MAX_SAMPLE_HOURS:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if dt_h >= BUFFER_COOLING_MAX_SAMPLE_HOURS:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json
index 9bd59184a9..85c57c2c64 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND ce29ec2e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json
index a071274c4c..1e9fd8cb44 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND dbdd4179",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if observed < low or observed > high:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if observed <= low or observed > high:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if observed <= low or observed > high:`; `if observed < low or observed >= high:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json
index 65b51d2484..155e35277e 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF 4b31d907",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if end_delta < BUFFER_COOLING_MIN_DELTA:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json
index b9b35207e7..906a9174d8 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF 969ca55e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if buffer_temp > previous_temp:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json
index 92fcb48947..da575b30ab 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF 9e4009c0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json
index 5ed0646326..b714d5cd03 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF c4c19609",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if not np.isfinite(observed):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json
index da6f6a3760..171cd0db23 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF ce29ec2e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json
index 96a95e326a..94776d6d12 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF dbdd4179",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if observed < low or observed > high:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json
index 8701062517..8465a8ae1b 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling RETURN_DEL 555a0d2b",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return observed, (1.0 - alpha) * rate + alpha * observed",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json
index 8dff03271d..015480e1df 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains CLAMP_DROP 4f4f9fef",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "        np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(g)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CLAMP_DROP (`(g)`; `np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * (g0))`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json
index eba151414e..f7a481ac66 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains CMP_BOUND 79505e3f",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if previous_time is None or dt_h <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if previous_time is None or dt_h < 1e-6:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if previous_time is None or dt_h < 1e-6:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json
index fda7c94e1d..844c62ca65 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains CMP_BOUND e0c51a5d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if capacity <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if capacity < 1e-6:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if capacity < 1e-6:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json
index fccdfc7537..e36c658be5 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains GUARD_OFF 1ab89dd8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if not np.isfinite(y):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json
index dae7dc27fa..344b67d32c 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains GUARD_OFF 79505e3f",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if previous_time is None or dt_h <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json
index 05bb580d87..e505791a30 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains GUARD_OFF e0c51a5d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if capacity <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json
index 3bee829d8c..4603c280e5 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains RETURN_DEL fece16f8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return folded",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json
index a71c1f1f1b..a31ba875b8 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_heat_loss_anchor GUARD_OFF 3e72e988",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if params.two_zone_enabled:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json
index 1234d6813b..e429483ac9 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_heat_loss_anchor RETURN_DEL e97d8507",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return float(params.heat_loss_coefficient)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json
index 08b80fcbdb..fc51a747dc 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_loss_confidence CLAMP_DROP 8a7e9396",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** max(0, int(samples))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** (0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CLAMP_DROP (`return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** (0)`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json
index 5fc23ddc59..7b4f0954d3 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_loss_terms GUARD_OFF 3e72e988",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if params.two_zone_enabled:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json
index c10fbb9843..fbc959f661 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_loss_terms RETURN_DEL fbe19043",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return params.heat_loss_coefficient, params.room_thermal_mass",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json
index 680eed1839..0641c4560c 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF 4887f557",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if pair is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json
index ca37c46a2c..a92dead926 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF 72f3653c",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if void:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json
index 9137a8906e..77aa8c4ee5 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF cbff519a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if ratio_reset:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json
index 649f41fb75..998ecaa980 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF df5223b5",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if scale_reset:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json
index 75aec6b43b..aa06638bf8 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned RETURN_DEL 92953227",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return HeatLossLearned(new_scale, scale_samples, new_ratio, ratio_samples)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json b/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json
index 3ea5e8c3e5..c0476ca000 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:zone_capacity RETURN_DEL 3d80f0e2",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return house_loss_terms(params)[1]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json b/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json
index cf93c1305d..2dd241a5e8 100644
--- a/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json
+++ b/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/price_model.py:<module> CONST 130e5a38",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "DAYS_SEEN_RETENTION = 90",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`DAYS_SEEN_RETENTION = 180`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_plan.py: CONST (`DAYS_SEEN_RETENTION = 180`) fails tests/features_plan.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_plan` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json b/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json
index 6aa968c509..15b86ff60e 100644
--- a/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceShapeLearner.fold GUARD_OFF 8640956a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if learned:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_plan.py: GUARD_OFF (`if False:`) fails tests/features_plan.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_plan` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/rounds/round11/D3/pins-fabric/features_surface.json b/dev/audit/rounds/round11/D3/pins-fabric/features_surface.json
new file mode 100644
index 0000000000..509828aa94
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-fabric/features_surface.json
@@ -0,0 +1,92 @@
+[
+ {
+  "name": "622996d7",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15",
+  "new": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.3"
+ },
+ {
+  "name": "0e6080e5",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_MIN_DELTA = 4.0",
+  "new": "BUFFER_COOLING_MIN_DELTA = 8.0"
+ },
+ {
+  "name": "021dc214",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "HOUSE_LOSS_MAX_STEP = 0.05",
+  "new": "HOUSE_LOSS_MAX_STEP = 0.1"
+ },
+ {
+  "name": "b3a8cff2",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:",
+  "new": "if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:"
+ },
+ {
+  "name": "59027d3b",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:",
+  "new": "if dt_h >= BUFFER_COOLING_MAX_SAMPLE_HOURS:"
+ },
+ {
+  "name": "2700e28d",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "if end_delta < BUFFER_COOLING_MIN_DELTA:",
+  "new": "if end_delta <= BUFFER_COOLING_MIN_DELTA:"
+ },
+ {
+  "name": "9d324a1d",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "if observed < low or observed > high:",
+  "new": "if observed < low or observed >= high:"
+ },
+ {
+  "name": "bb1abbfc",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "if observed < low or observed > high:",
+  "new": "if observed <= low or observed > high:"
+ },
+ {
+  "name": "74dbcc2e",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "        if observed < rate\n",
+  "new": "        if observed <= rate\n"
+ },
+ {
+  "name": "59337f7f",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "if previous_time is None or dt_h <= 1e-6:",
+  "new": "if previous_time is None or dt_h < 1e-6:"
+ },
+ {
+  "name": "4542deee",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if capacity <= 1e-6:\n        return profile",
+  "new": "    if False:\n        return profile"
+ },
+ {
+  "name": "e347b689",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if not np.isfinite(y):\n        return folded",
+  "new": "    if False:\n        return folded"
+ },
+ {
+  "name": "72fbe692",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05)",
+  "new": "INTERNAL_GAINS_MAX_FACTOR * (g0)"
+ },
+ {
+  "name": "CTRL_eqconst",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15\n",
+  "new": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.150\n"
+ },
+ {
+  "name": "CTRL_comment",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    # The tank did not warm, so the start is at least as far above ambient.\n",
+  "new": "    # The tank did not warm, so the start is at least as far above ambient (null control).\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-fabric/guard_pins.json b/dev/audit/rounds/round11/D3/pins-fabric/guard_pins.json
new file mode 100644
index 0000000000..fdb753eedc
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-fabric/guard_pins.json
@@ -0,0 +1,206 @@
+[
+ {
+  "name": "1165914e",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "COP_LEARNING_MAX_STEP = 0.05\n",
+  "new": "COP_LEARNING_MAX_STEP = 0.1\n"
+ },
+ {
+  "name": "cf7be12d",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if isinstance(prices, dict):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "031dba68",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if isinstance(comfort, dict):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "22205dc8",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if isinstance(defrost, dict):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "355c3d7d",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if delta_t < HOUSE_LOSS_MIN_DELTA:\n",
+  "new": "        if delta_t <= HOUSE_LOSS_MIN_DELTA:\n"
+ },
+ {
+  "name": "ec4b6ee2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if vent_changed:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "2ec5fda2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if day_counted:\n            # The counted day consumed the accumulator; the next day's\n",
+  "new": "        if False:\n            # The counted day consumed the accumulator; the next day's\n"
+ },
+ {
+  "name": "c0ecc8e0",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if not self._snapshot_ring.alarmed:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "a7dd3153",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if damp <= 1e-9:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "7457d714",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        return margins if bool(np.any(margins > 1e-9)) else None\n",
+  "new": "        return margins if bool(np.any(margins >= 1e-9)) else None\n"
+ },
+ {
+  "name": "c087dc28",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            max_sample_hours=max(1.0, 1.5 * interval_hours),\n",
+  "new": "            max_sample_hours=(1.0),\n"
+ },
+ {
+  "name": "d915157f",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0 < idx < len(trajectory):\n                self._accuracy.note_lead_prediction(\n",
+  "new": "            if 0 < idx <= len(trajectory):\n                self._accuracy.note_lead_prediction(\n"
+ },
+ {
+  "name": "dff127b3",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if not np.isfinite(thermal_kw) or thermal_kw <= 0.0:\n",
+  "new": "        if not np.isfinite(thermal_kw) or thermal_kw < 0.0:\n"
+ },
+ {
+  "name": "2e4d4a89",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE:\n",
+  "new": "        if irradiance <= SOLAR_APERTURE_MIN_IRRADIANCE:\n"
+ },
+ {
+  "name": "89a3d25e",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if capacity <= 1e-6 or dt_h <= 1e-6:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "96fe4cec",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if x <= 1e-6 or not np.isfinite(y):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "1a24365a",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n",
+  "new": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES or m[\"var\"] > 1e-6:\n"
+ },
+ {
+  "name": "d3cad40f",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n",
+  "new": "        if m[\"n\"] > SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n"
+ },
+ {
+  "name": "b6ac2d53",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if self._pump_signals.mode_observed and not self._pump_signals.space_heat:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "21a2563e",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:\n",
+  "new": "        if count > COP_BASELINE_MIN_SAMPLES and baseline > 0.5:\n"
+ },
+ {
+  "name": "509893a1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:\n",
+  "new": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline >= 0.5:\n"
+ },
+ {
+  "name": "cd6eee1c",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if count < COP_BASELINE_MIN_SAMPLES:\n",
+  "new": "        if count <= COP_BASELINE_MIN_SAMPLES:\n"
+ },
+ {
+  "name": "b2837799",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.0 < spacing <= 0.25:\n",
+  "new": "            if 0.0 < spacing < 0.25:\n"
+ },
+ {
+  "name": "25fb4eaf",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if tariff.enabled and factor > 0.0:\n",
+  "new": "        if tariff.enabled and factor >= 0.0:\n"
+ },
+ {
+  "name": "104db258",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if mean_price <= 1e-6:\n",
+  "new": "        if mean_price < 1e-6:\n"
+ },
+ {
+  "name": "8daaf4fc",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if float(np.max(prices) - np.min(prices)) / mean_price < 0.15:\n",
+  "new": "        if float(np.max(prices) - np.min(prices)) / mean_price <= 0.15:\n"
+ },
+ {
+  "name": "3cfe3977",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if heating_kwh < 1.0:\n",
+  "new": "        if heating_kwh <= 1.0:\n"
+ },
+ {
+  "name": "425a9196",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if not self._sysid.active:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "0c99189b",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:\n",
+  "new": "            if 0.25 * interval_s <= window.seconds < 3.0 * interval_s:\n"
+ },
+ {
+  "name": "df697cc0",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:\n",
+  "new": "            if 0.25 * interval_s < window.seconds <= 3.0 * interval_s:\n"
+ },
+ {
+  "name": "c7054b2e",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:\n",
+  "new": "        if margin < 0.0 and self._curve_learner.bias < 0.0:\n"
+ },
+ {
+  "name": "ff56936f",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:\n",
+  "new": "        if margin <= 0.0 or self._curve_learner.bias < 0.0:\n"
+ },
+ {
+  "name": "f2a191b4",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if state.active:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "738102c9",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "    if curve is None:\n",
+  "new": "    if False:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-fabric/ledger_features_plan.json b/dev/audit/rounds/round11/D3/pins-fabric/ledger_features_plan.json
new file mode 100644
index 0000000000..f846938dfa
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-fabric/ledger_features_plan.json
@@ -0,0 +1,14 @@
+[
+ {
+  "name": "130e5a38.CONST",
+  "file": "custom_components/heatpump_optimizer/price_model.py",
+  "old": "DAYS_SEEN_RETENTION = 90\n",
+  "new": "DAYS_SEEN_RETENTION = 180\n"
+ },
+ {
+  "name": "8640956a.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/price_model.py",
+  "old": "        if learned:\n",
+  "new": "        if False:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-fabric/ledger_features_surface.json b/dev/audit/rounds/round11/D3/pins-fabric/ledger_features_surface.json
new file mode 100644
index 0000000000..f4e2c4a55a
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-fabric/ledger_features_surface.json
@@ -0,0 +1,248 @@
+[
+ {
+  "name": "86d160d0.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "HOUSE_LOSS_MAX_STEP = 0.05\n",
+  "new": "HOUSE_LOSS_MAX_STEP = 0.1\n"
+ },
+ {
+  "name": "04ed0184.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15\n",
+  "new": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.3\n"
+ },
+ {
+  "name": "97405d61.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_MIN_DELTA = 4.0\n",
+  "new": "BUFFER_COOLING_MIN_DELTA = 8.0\n"
+ },
+ {
+  "name": "b6306e0a.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_ALPHA_UP = 0.02\n",
+  "new": "BUFFER_COOLING_ALPHA_UP = 0.04\n"
+ },
+ {
+  "name": "abab68d8.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_ALPHA_DOWN = 0.25\n",
+  "new": "BUFFER_COOLING_ALPHA_DOWN = 0.5\n"
+ },
+ {
+  "name": "ba44c0d7.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "BUFFER_COOLING_MAX_SAMPLE_HOURS = 3.0\n",
+  "new": "BUFFER_COOLING_MAX_SAMPLE_HOURS = 6.0\n"
+ },
+ {
+  "name": "9b5d419d.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "HOUSE_LOSS_ALPHA = 0.02\n",
+  "new": "HOUSE_LOSS_ALPHA = 0.04\n"
+ },
+ {
+  "name": "969ca55e.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if buffer_temp > previous_temp:\n",
+  "new": "    if buffer_temp >= previous_temp:\n"
+ },
+ {
+  "name": "9e4009c0.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:\n",
+  "new": "    if dt_h >= BUFFER_COOLING_MAX_SAMPLE_HOURS:\n"
+ },
+ {
+  "name": "4b31d907.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if end_delta < BUFFER_COOLING_MIN_DELTA:\n",
+  "new": "    if end_delta <= BUFFER_COOLING_MIN_DELTA:\n"
+ },
+ {
+  "name": "d2a59a3b.CONST",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "LEARNER_TRUST_REGION = 0.5\n",
+  "new": "LEARNER_TRUST_REGION = 1.0\n"
+ },
+ {
+  "name": "4b31d907.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if end_delta < BUFFER_COOLING_MIN_DELTA:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "969ca55e.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if buffer_temp > previous_temp:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "dbdd4179.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if observed < low or observed > high:\n",
+  "new": "    if observed <= low or observed > high:\n"
+ },
+ {
+  "name": "dbdd4179.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if observed < low or observed > high:\n",
+  "new": "    if observed < low or observed >= high:\n"
+ },
+ {
+  "name": "ce29ec2e.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "dbdd4179.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if observed < low or observed > high:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "ce29ec2e.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:\n",
+  "new": "    if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:\n"
+ },
+ {
+  "name": "e0c51a5d.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if capacity <= 1e-6:\n",
+  "new": "    if capacity < 1e-6:\n"
+ },
+ {
+  "name": "79505e3f.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if previous_time is None or dt_h <= 1e-6:\n",
+  "new": "    if previous_time is None or dt_h < 1e-6:\n"
+ },
+ {
+  "name": "c4c19609.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if not np.isfinite(observed):\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "4f4f9fef.CLAMP_DROP.1",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "        np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05))\n",
+  "new": "        (g)\n"
+ },
+ {
+  "name": "4f4f9fef.CLAMP_DROP.2",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "        np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05))\n",
+  "new": "        np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * (g0))\n"
+ },
+ {
+  "name": "9e4009c0.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "fece16f8.RETURN_DEL",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return folded\n\n",
+  "new": "    pass\n\n"
+ },
+ {
+  "name": "e0c51a5d.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if capacity <= 1e-6:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "555a0d2b.RETURN_DEL",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return observed, (1.0 - alpha) * rate + alpha * observed\n",
+  "new": "    pass\n"
+ },
+ {
+  "name": "8a7e9396.CLAMP_DROP",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** max(0, int(samples))\n",
+  "new": "    return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** (0)\n"
+ },
+ {
+  "name": "79505e3f.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if previous_time is None or dt_h <= 1e-6:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "1ab89dd8.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if not np.isfinite(y):\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "learned_zone_temperature.3e72e988.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if params.two_zone_enabled:\n        return state.upper_floor_temperature\n",
+  "new": "    if False:\n        return state.upper_floor_temperature\n"
+ },
+ {
+  "name": "cbff519a.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if ratio_reset:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "house_loss_terms.3e72e988.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if params.two_zone_enabled:\n        return params.upper_floor_heat_loss, params.upper_floor_thermal_mass\n",
+  "new": "    if False:\n        return params.upper_floor_heat_loss, params.upper_floor_thermal_mass\n"
+ },
+ {
+  "name": "fbe19043.RETURN_DEL",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return params.heat_loss_coefficient, params.room_thermal_mass\n",
+  "new": "    pass\n"
+ },
+ {
+  "name": "4887f557.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if pair is None:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "e97d8507.RETURN_DEL",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return float(params.heat_loss_coefficient)\n",
+  "new": "    pass\n"
+ },
+ {
+  "name": "house_heat_loss_anchor.3e72e988.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if params.two_zone_enabled:\n        return float(\n",
+  "new": "    if False:\n        return float(\n"
+ },
+ {
+  "name": "df5223b5.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if scale_reset:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "72f3653c.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    if void:\n",
+  "new": "    if False:\n"
+ },
+ {
+  "name": "3d80f0e2.RETURN_DEL",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return house_loss_terms(params)[1]\n",
+  "new": "    pass\n"
+ },
+ {
+  "name": "92953227.RETURN_DEL",
+  "file": "custom_components/heatpump_optimizer/fabric_learning.py",
+  "old": "    return HeatLossLearned(new_scale, scale_samples, new_ratio, ratio_samples)\n",
+  "new": "    pass\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-fabric/ledger_guard_pins.json b/dev/audit/rounds/round11/D3/pins-fabric/ledger_guard_pins.json
new file mode 100644
index 0000000000..b069bf1fc4
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-fabric/ledger_guard_pins.json
@@ -0,0 +1,230 @@
+[
+ {
+  "name": "9dd92b40.CONST",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "COP_LEARNING_MAX_STEP = 0.05\n",
+  "new": "COP_LEARNING_MAX_STEP = 0.1\n"
+ },
+ {
+  "name": "00ba86b8.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if isinstance(defrost, dict):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "11bdc9a3.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if isinstance(prices, dict):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "4de23387.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if isinstance(comfort, dict):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "f46dde53.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if delta_t < HOUSE_LOSS_MIN_DELTA:\n",
+  "new": "        if delta_t <= HOUSE_LOSS_MIN_DELTA:\n"
+ },
+ {
+  "name": "ee187d81.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if vent_changed:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "384f7966.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if day_counted:\n            # The counted day consumed the accumulator; the next day's\n",
+  "new": "        if False:\n            # The counted day consumed the accumulator; the next day's\n"
+ },
+ {
+  "name": "b45239e0.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if not self._snapshot_ring.alarmed:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "4d9403aa.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        return margins if bool(np.any(margins > 1e-9)) else None\n",
+  "new": "        return margins if bool(np.any(margins >= 1e-9)) else None\n"
+ },
+ {
+  "name": "789d92ca.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if damp <= 1e-9:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "61545c3f.CLAMP_DROP",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            max_sample_hours=max(1.0, 1.5 * interval_hours),\n",
+  "new": "            max_sample_hours=(1.0),\n"
+ },
+ {
+  "name": "8a040c32.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0 < idx < len(trajectory):\n                self._accuracy.note_lead_prediction(\n",
+  "new": "            if 0 <= idx < len(trajectory):\n                self._accuracy.note_lead_prediction(\n"
+ },
+ {
+  "name": "8a040c32.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0 < idx < len(trajectory):\n                self._accuracy.note_lead_prediction(\n",
+  "new": "            if 0 < idx <= len(trajectory):\n                self._accuracy.note_lead_prediction(\n"
+ },
+ {
+  "name": "1f740344.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if not np.isfinite(thermal_kw) or thermal_kw <= 0.0:\n",
+  "new": "        if not np.isfinite(thermal_kw) or thermal_kw < 0.0:\n"
+ },
+ {
+  "name": "13bad77a.BOOLOP",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n",
+  "new": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES or m[\"var\"] > 1e-6:\n"
+ },
+ {
+  "name": "13bad77a.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n",
+  "new": "        if m[\"n\"] > SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n"
+ },
+ {
+  "name": "13bad77a.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:\n",
+  "new": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] >= 1e-6:\n"
+ },
+ {
+  "name": "2a38fa48.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE:\n",
+  "new": "        if irradiance <= SOLAR_APERTURE_MIN_IRRADIANCE:\n"
+ },
+ {
+  "name": "97281aaf.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if x <= 1e-6 or not np.isfinite(y):\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "aba82b00.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if capacity <= 1e-6 or dt_h <= 1e-6:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "1dc80a7a.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if self._pump_signals.mode_observed and not self._pump_signals.space_heat:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "70038ecd.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:\n",
+  "new": "        if count > COP_BASELINE_MIN_SAMPLES and baseline > 0.5:\n"
+ },
+ {
+  "name": "70038ecd.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:\n",
+  "new": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline >= 0.5:\n"
+ },
+ {
+  "name": "950f898d.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if count < COP_BASELINE_MIN_SAMPLES:\n",
+  "new": "        if count <= COP_BASELINE_MIN_SAMPLES:\n"
+ },
+ {
+  "name": "bbe3b0ca.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if tariff.enabled and factor > 0.0:\n",
+  "new": "        if tariff.enabled and factor >= 0.0:\n"
+ },
+ {
+  "name": "ff55e496.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.0 < spacing <= 0.25:\n",
+  "new": "            if 0.0 <= spacing <= 0.25:\n"
+ },
+ {
+  "name": "ff55e496.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.0 < spacing <= 0.25:\n",
+  "new": "            if 0.0 < spacing < 0.25:\n"
+ },
+ {
+  "name": "3036d119.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if float(np.max(prices) - np.min(prices)) / mean_price < 0.15:\n",
+  "new": "        if float(np.max(prices) - np.min(prices)) / mean_price <= 0.15:\n"
+ },
+ {
+  "name": "7f8eb5db.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if mean_price <= 1e-6:\n",
+  "new": "        if mean_price < 1e-6:\n"
+ },
+ {
+  "name": "a3402022.CMP_BOUND",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if heating_kwh < 1.0:\n",
+  "new": "        if heating_kwh <= 1.0:\n"
+ },
+ {
+  "name": "df929daf.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if not self._sysid.active:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "4069a6cf.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:\n",
+  "new": "            if 0.25 * interval_s < window.seconds <= 3.0 * interval_s:\n"
+ },
+ {
+  "name": "4069a6cf.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:\n",
+  "new": "            if 0.25 * interval_s <= window.seconds < 3.0 * interval_s:\n"
+ },
+ {
+  "name": "e00915fb.BOOLOP",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:\n",
+  "new": "        if margin <= 0.0 or self._curve_learner.bias < 0.0:\n"
+ },
+ {
+  "name": "e00915fb.CMP_BOUND.1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:\n",
+  "new": "        if margin < 0.0 and self._curve_learner.bias < 0.0:\n"
+ },
+ {
+  "name": "e00915fb.CMP_BOUND.2",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:\n",
+  "new": "        if margin <= 0.0 and self._curve_learner.bias <= 0.0:\n"
+ },
+ {
+  "name": "9e1d8537.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if state.active:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "a9ba1061.GUARD_OFF",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "    if curve is None:\n",
+  "new": "    if False:\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-fabric/run.sh b/dev/audit/rounds/round11/D3/pins-fabric/run.sh
new file mode 100644
index 0000000000..df54cecb7f
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-fabric/run.sh
@@ -0,0 +1,28 @@
+#!/bin/bash
+# R11-D3-PINS-fabric mutation proof: each spec beside this file through the tracked mutant driver.
+# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-fabric/run.sh [spec-name ...]
+# guard_pins.json holds the 34 coordinator.py findings (part C), each one-line patch from the D3 wave judge
+# (a826f55f8c) with its `old` widened by neighbouring lines until it occurs once. features_surface.json holds the
+# 13 fabric_learning.py findings (part F) plus two equivalent-edit null controls (CTRL_eqconst, CTRL_comment),
+# which must read SURVIVED. mutant_run.py runs its NULL mutant first; a KILLED line is a check failing under
+# the patch, and NULL SURVIVED is the same command passing on the unedited tree.
+# The ledger_*.json specs are the tests/mutation_ledger/killed_by/ rows' measurement: every inventory site
+# (tests/mutation_table.py's inventory(), as `--anchor` enumerates them) of each anchor this group writes or
+# re-points, named <digest>.<KIND>[.<n>] (prefixed <scope>. where two anchors share digest and kind), driven by
+# the script the row names. A row is written or re-pointed only where every site of its anchor reads KILLED.
+set -u
+here=dev/audit/rounds/round11/D3/pins-fabric
+cmd_of() {
+  case $1 in
+    guard_pins|ledger_guard_pins) echo "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py";;
+    features_surface|ledger_features_surface) echo "env PYTHONPATH=tests/hastub python3 tests/features_surface.py";;
+    ledger_features_plan) echo "env PYTHONPATH=tests/hastub python3 tests/features_plan.py";;
+  esac
+}
+names=${*:-guard_pins features_surface ledger_guard_pins ledger_features_surface ledger_features_plan}
+rc=0
+for n in $names; do
+  echo "== $n"
+  python3 tools/audit/seat/mutant_run.py --spec "$here/$n.json" --cmd "$(cmd_of "$n")" || rc=1
+done
+exit $rc
diff --git a/dev/programme/delivery/3988.md b/dev/programme/delivery/3988.md
new file mode 100644
index 0000000000..73e6d2d464
--- /dev/null
+++ b/dev/programme/delivery/3988.md
@@ -0,0 +1 @@
+- [#3988](https://github.com/tvofi/heatpump_optimizer/pull/3988) — **open**, tests/mutation_ledger: re-point 40 rows from tests/features.py to the scripts #3947 moved their checks to (R11-D3-PINS-fabric)
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index e879a25410..64fb28eb8c 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -43,6 +43,9 @@ from heatpump_optimizer import price_model as price_model_mod
 from heatpump_optimizer import tariff as tariff_mod
 from heatpump_optimizer.wood_fuel import wood_slots_to_kw
 from homeassistant.util import dt as dt_util
+from dataclasses import replace
+from heatpump_optimizer import coordinator as coordinator_mod
+from heatpump_optimizer.snapshots import SnapshotRing
 
 
 def _owned_params(params):
@@ -1728,6 +1731,534 @@ def _money_pins() -> dict[str, bool]:
     }
 
 
+# --- R11-D3-PINS-fabric
+# The learners seam's surviving coordinator.py mutants (#3755, class I1),
+# judged at a826f55f8c; ADR-011 fixes the shape and the group's architect
+# note (design/R11-D3-PINS-fabric) the home. Each pin drives the finding's own
+# entry point on a live coordinator with the judge's moving input and asserts
+# the outcome the probe measured at the unpatched tree as a literal; the key
+# in each name is the mutant's, and tests/mutation_ledger/killed_by/ holds its
+# row. dev/audit/rounds/round11/D3/pins-fabric/run.sh is the proof.
+_LRN_CFG = {"tibber_token": "x", "weather_entity": "weather.home",
+            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
+_LRN_ROOMS = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C")}
+_LRN_T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
+
+
+def _lrn_coord(states=None, base=_LRN_CFG, **extra):
+    """A live coordinator over the fake bus, configured as the finding's probe was."""
+    return coordinator_mod.HeatPumpOptimizerCoordinator(
+        FakeHass(dict(states or {})), FakeEntry(data={**base, **extra}))
+
+
+class _LrnRecords(logging.Handler):
+    """Records of the coordinator's logger whose message carries ``needle``, by level."""
+
+    def __init__(self, needle):
+        super().__init__(logging.DEBUG)
+        self.needle, self.levels = needle, []
+
+    def emit(self, record):
+        if self.needle in record.getMessage():
+            self.levels.append(record.levelname)
+
+
+def _lrn_logged(needle, fn):
+    """``fn()`` with the coordinator's logger open to DEBUG; the matching records' levels."""
+    lg, h = coordinator_mod._LOGGER, _LrnRecords(needle)
+    old = lg.level
+    lg.addHandler(h)
+    lg.setLevel(logging.DEBUG)
+    try:
+        fn()
+    finally:
+        lg.removeHandler(h)
+        lg.setLevel(old)
+    return h.levels
+
+
+# _apply_learner_payloads: a restored snapshot reaches each learner.
+def _lrn_snapshot():
+    src = _lrn_coord()
+    p = src._price_model.as_dict()
+    p["shapes"][0][0], p["days"][0] = 1.3, 5
+    cf = src._comfort_learner.as_dict()
+    cf["learned_weight"], cf["evidence"] = 8.0, 2.0
+    d = src._defrost.as_dict()
+    d["factors"][0][0], d["counts"][0][0] = 0.8, 5
+    return {"price_model": p, "comfort": cf, "defrost": d}
+
+
+def _lrn_restored(learners):
+    c = _lrn_coord()
+    c._apply_learner_payloads(learners)
+    return (round(float(c._price_learner.model.as_dict()["shapes"][0][0]), 6),
+            float(c._comfort_learner.as_dict()["learned_weight"]),
+            float(c._defrost.as_dict()["factors"][0][0]))
+
+
+def _lrn_pin_restore(field, value):
+    """The restored snapshot's value is adopted; a snapshot of non-dicts keeps the fresh one (null)."""
+    snap = _lrn_snapshot()
+    fresh = {0: 1.0, 1: 5.0, 2: 1.0}[field]
+    return (_lrn_restored(snap)[field] == value
+            and _lrn_restored({k: None for k in snap})[field] == fresh)
+
+
+# COP_LEARNING_MAX_STEP, read by _fold_cop_evidence: one outlier moves the scale 5 %.
+def _lrn_cop_scale(electrical_kw):
+    c = _lrn_coord()
+    c._apply_cop_scale(1.0)
+    # An inferred sample (the default config has no heat meter, which would refuse it first).
+    with mock.patch.object(coordinator_mod, "probe_install",
+                           lambda cfg: SimpleNamespace(cop_sample=lambda h, d: False)):
+        c._fold_cop_evidence(3.0, electrical_kw, None, (3.0, False, None))
+    return round(float(c._cop_scale), 6)
+
+
+def _lrn_pin_1165914e():
+    """D3-wave-1165914e57f5bd08: 0.5 kW drawn for 3 kW at COP 3 moves the scale 1.0 -> 1.05, not 1.1; 60 kW is in band (null)."""
+    return _lrn_cop_scale(0.5) == 1.05 and _lrn_cop_scale(60.0) == 0.9715
+
+
+# _async_learn_house_heat_loss: the indoor-outdoor gate and the open-window save.
+def _lrn_house(room0, outdoor, room1, vent=None):
+    c = _lrn_coord()
+    saves = []
+
+    async def counted():
+        saves.append(1)
+
+    c._async_save_thermal_learning = counted
+    if vent is not None:
+        c._vent_cusum = SimpleNamespace(update=lambda now, r, ex: vent, tripped=True, stat=4.2,
+                                        release_if_starved=lambda *a: False)
+    base = ThermalState(room_temperature=room0, upper_floor_temperature=room0,
+                        lower_floor_temperature=room0, slab_temperature=27.0,
+                        outdoor_temperature=outdoor, solar_radiation=0.0)
+    c._last_house_sample = base
+    c._last_house_sample_time = dt_util.now() - timedelta(hours=0.5)
+    c._current_state = replace(base, room_temperature=room1, upper_floor_temperature=room1)
+    c._current_action = {"power": 2.0}
+    interval = c._close_fabric_interval()
+    asyncio.run(c._async_learn_house_heat_loss(interval))
+    return c._house_heat_loss_samples, round(float(c._house_heat_loss_scale), 6), len(saves)
+
+
+def _lrn_pin_355c3d7d():
+    """D3-wave-355c3d7dd36a1b90: an indoor-outdoor delta of exactly 6.0 K is learned; 5.9 K is not (null)."""
+    return _lrn_house(21.0, 15.0, 20.6) == (1, 1.01, 0) and _lrn_house(21.0, 15.1, 20.6)[0] == 0
+
+
+def _lrn_pin_ec4b6ee2():
+    """D3-wave-ec4b6ee2ab420129: the cycle the open-window detector changes state saves once; an unchanged one does not (null)."""
+    return _lrn_house(21.0, -5.0, 20.6, vent=True)[2] == 1 and _lrn_house(21.0, -5.0, 20.6, vent=False)[2] == 0
+
+
+# _async_watch_learning_drift: the day-health accumulator and the alarm's clear.
+def _lrn_drift(ticks, ring=None, rollback_done=False):
+    c = _lrn_coord()
+    ring = ring or SnapshotRing()
+    calls, state = [], {"reason": None, "bias": 0.0}
+
+    async def save():
+        calls.append("save")
+
+    c._snapshots_loaded = True
+    c._snapshot_ring = ring
+    c._rollback_done_for_alarm = rollback_done
+    c._inputs_unhealthy = lambda: state["reason"]
+    c._learner_snapshot_payloads = lambda: {}
+    c._accuracy = SimpleNamespace(summary=lambda: {}, temperature_bias=lambda: state["bias"])
+    c._async_save_snapshots = save
+    with mock.patch.object(coordinator_mod.ir, "async_delete_issue", lambda *a, **k: calls.append("delete")), \
+         mock.patch.object(coordinator_mod, "_create_issue", lambda *a, **k: calls.append("create")):
+        for iso, reason, bias in ticks:
+            state["reason"], state["bias"] = reason, bias
+            with mock.patch.object(coordinator_mod.dt_util, "now", lambda iso=iso: datetime.fromisoformat(iso)):
+                asyncio.run(c._async_watch_learning_drift())
+    return ring, c, calls
+
+
+def _lrn_pin_2ec5fda2():
+    """D3-wave-2ec5fda238265712: one unhealthy morning on day 1 leaves day 2's accumulator clear; an all-healthy calendar does too (null)."""
+    seq = [("2026-01-10T08:00:00+00:00", "indoor_temp stale", 0.1),
+           ("2026-01-10T12:00:00+00:00", None, 0.1), ("2026-01-11T00:30:00+00:00", None, 0.1)]
+    ok = [(t, None, b) for t, _r, b in seq]
+    return _lrn_drift(seq)[0].day_unhealthy is None and _lrn_drift(ok)[0].day_unhealthy is None
+
+
+def _lrn_pin_c0ecc8e0():
+    """D3-wave-c0ecc8e0b6b66ded: the heartbeat that clears the alarm deletes the notice and re-arms the rollback latch."""
+    def alarmed():
+        return SnapshotRing.from_dict({"snapshots": [], "bias_days": 5, "last_day": "2026-01-10",
+                                       "alarmed": True, "streak_started": "2026-01-06"})
+    ring, c, calls = _lrn_drift([("2026-01-11T06:00:00+00:00", None, 0.1)], ring=alarmed(), rollback_done=True)
+    issue = [x for x in calls if x in ("delete", "create")]
+    # Null: a second heartbeat on the already-counted day changes nothing.
+    _r, same, same_calls = _lrn_drift([("2026-01-10T18:00:00+00:00", None, 0.1)], ring=alarmed(), rollback_done=True)
+    return (issue == ["delete"] and c._rollback_done_for_alarm is False and not ring.alarmed
+            and same._rollback_done_for_alarm is True and "create" not in same_calls)
+
+
+# _confidence_margins: no margin while the damping or every margin is at the floor.
+def _lrn_margins(mae, sigma):
+    c = _lrn_coord(confidence_margins_enabled=True)
+    acc = c._accuracy
+    acc.lead_sigma, acc.lead_counts = {0.25: sigma}, {0.25: 5}
+    with mock.patch.object(type(acc), "temperature_mae", lambda self: mae):
+        r = c._confidence_margins(4)
+    return None if r is None else [round(float(x), 12) for x in r]
+
+
+def _lrn_pin_a7dd3153():
+    """D3-wave-a7dd3153718e531b: a damping in (0, 1e-9] gives no margin at sigma 2 C; damping 0.4 gives 0.8 C (null)."""
+    return _lrn_margins(0.25 + 1.75e-9, 2.0) is None and _lrn_margins(1.125, 2.0) == [0.8] * 4
+
+
+def _lrn_pin_7457d714():
+    """D3-wave-7457d714cd44306c: margins of exactly 1e-9 are no margin; 5e-9 is one (null)."""
+    return _lrn_margins(1.125, 2e-9) is None and _lrn_margins(1.125, 1e-8) == [5e-9] * 4
+
+
+def _lrn_pin_c087dc28():
+    """D3-wave-c087dc286eeff014: the detector's sample window is 1.5 h at a 60 min interval, 1.0 h at 30 min (null)."""
+    def hours(minutes):
+        return _lrn_coord(optimization_interval=minutes, wood_furnace_enabled=True,
+                          external_heat_detection_enabled=True)._external_heat_config().max_sample_hours
+    return hours(60) == 1.5 and hours(30) == 1.0
+
+
+def _lrn_pin_d915157f():
+    """D3-wave-d915157ffe509e58: a 4-point trajectory files no lead prediction and does not raise; 5 points file the 1 h lead (null)."""
+    def filed(n):
+        c = _lrn_coord(_LRN_ROOMS, solar_aperture_learning_enabled=True,
+                       internal_gains_learning_enabled=True, capacity_curve_enabled=True)
+        out = []
+        traj = [20.0 + 0.01 * i for i in range(n)]
+        res = SimpleNamespace(sensor_trajectory=lambda two_zone: list(traj), power_schedule=[1.0] * n,
+                              dhw_power_schedule=[0.0] * n, prices=[1.0] * n)
+        with mock.patch.object(c, "_file_dhw_lead_predictions", lambda *a, **k: None), \
+             mock.patch.object(c._accuracy, "note_promise", lambda *a, **k: None), \
+             mock.patch.object(c._accuracy, "note_lead_prediction",
+                               lambda when, lead, v: out.append((lead, round(v, 4)))):
+            c._file_lead_predictions(res, _LRN_T0)
+        return out
+    return filed(4) == [] and filed(12) == [(1.0, 20.04)] and filed(5) == [(1.0, 20.04)]
+
+
+def _lrn_pin_dff127b3():
+    """D3-wave-dff127b334682936: a 0 kW thermal figure leaves the capacity envelope empty; COP 2 at 4 kW folds 8 kW (null)."""
+    def env(observed):
+        c = _lrn_coord(_LRN_ROOMS, capacity_curve_enabled=True)
+        c._current_state.outdoor_temperature = -10.0
+        c._current_action = {"power": 5.0}
+        c._measured_power = 4.0
+        c._fold_capacity_envelope(observed, None)
+        return dict(c._capacity_envelope)
+    return env(0.0) == {} and env(2.0) == {-4: [8.0, 1]}
+
+
+# _fold_solar_aperture: (n, scale, mx, my) of the regression after the folds.
+def _lrn_solar(irr=400.0, residual=0.4, dt_h=0.5, capacity=None, x=None, preset=None):
+    c = _lrn_coord(_LRN_ROOMS, solar_aperture_learning_enabled=True,
+                   internal_gains_learning_enabled=True, capacity_curve_enabled=True)
+    st = replace(c._current_state, solar_radiation=irr)
+    if preset:
+        c._solar_aperture.update(preset)
+    with mock.patch.object(coordinator_mod, "_zone_capacity",
+                           (lambda p: capacity) if capacity is not None else coordinator_mod._zone_capacity), \
+         mock.patch.object(c._thermal_model, "compute_solar_gain",
+                           (lambda i: x) if x is not None else c._thermal_model.compute_solar_gain):
+        c._fold_solar_aperture(st, residual, dt_h)
+    m = c._solar_aperture
+    return (m["n"], round(m["scale"], 6), round(m["mx"], 9), m["my"] if not math.isfinite(m["my"]) else round(m["my"], 6))
+
+
+def _lrn_pin_2e4d4a89():
+    """D3-wave-2e4d4a89570a1b24: 150 W/m2 (the minimum) is folded; 149 W/m2 is not (null)."""
+    return _lrn_solar(irr=150.0) == (1.0, 1.0, 0.0147, 0.16) and _lrn_solar(irr=149.0)[0] == 0.0
+
+
+def _lrn_pin_89a3d25e():
+    """D3-wave-89a3d25e2425b8e0: zero mass, zero and negative dt fold nothing and do not raise; 10 kWh/K folds (null)."""
+    return (_lrn_solar(capacity=0.0)[0] == 0.0 and _lrn_solar(dt_h=0.0)[0] == 0.0
+            and _lrn_solar(dt_h=-0.5)[0] == 0.0 and _lrn_solar(capacity=10.0)[0] == 1.0)
+
+
+def _lrn_pin_96fe4cec():
+    """D3-wave-96fe4cecaa16f997: a zero modelled gain or a non-finite residual folds nothing; residual 0 folds (null)."""
+    return (_lrn_solar(x=0.0)[0] == 0.0 and _lrn_solar(residual=float("nan"))[0] == 0.0
+            and _lrn_solar(residual=float("inf"))[0] == 0.0 and _lrn_solar(residual=0.0) == (1.0, 1.0, 0.0392, 0.0))
+
+
+def _lrn_pin_1a24365a():
+    """D3-wave-1a24365a55bfb2c7: the scale holds at 1.0 for one sample and for 40 of zero variance; 29 varied ones adopt (null)."""
+    deg = {"n": 40.0, "var": 0.0, "cov": 0.0, "mx": 1.96, "my": 0.5}
+    ok = {"n": 29.0, "var": 0.5, "cov": 0.05, "mx": 2.0, "my": 0.5}
+    return (_lrn_solar()[1] == 1.0 and _lrn_solar(preset=deg)[1] == 1.0
+            and _lrn_solar(preset=ok)[1] == 1.087994)
+
+
+def _lrn_pin_d3cad40f():
+    """D3-wave-d3cad40ffce9b765: the 30th sunny fold takes the first correction (scale 2.0); 29 keep 1.0 (null)."""
+    def scale_after(folds):
+        c = _lrn_coord(base={"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
+                             "min_temperature": 17.0, "max_temperature": 23.0},
+                       solar_aperture_learning_enabled=True)
+        cap = coordinator_mod._zone_capacity(c._thermal_params)
+        for i in range(folds):
+            irr = 200.0 + 20.0 * i
+            y = 1.5 * c._thermal_model.compute_solar_gain(irr)
+            c._fold_solar_aperture(replace(c._current_state, solar_radiation=irr), y * 0.25 / cap, 0.25)
+        return round(float(c._solar_aperture["scale"]), 6)
+    return scale_after(coordinator_mod.SOLAR_APERTURE_MIN_SAMPLES) == 2.0 and scale_after(29) == 1.0
+
+
+def _lrn_pin_b6ac2d53():
+    """D3-wave-b6ac2d53028d45a3: a hot-water-only mode carries no space sample; space-heat mode carries 2 kW (null)."""
+    def space(measured, space_heat, dhw, power, dhw_power):
+        c = _lrn_coord(base={"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
+                             "min_temperature": 17.0, "max_temperature": 23.0},
+                       heat_pump_power_entity="sensor.hp_power")
+        s = c._pump_signals
+        c._pump_signals = replace(s, mode=replace(s.mode, space_heat=space_heat, dhw=dhw, known=True),
+                                  mode_observed=True)
+        c._measured_power, c._immersion_active = measured, False
+        c._current_action = {"power": power, "dhw_power": dhw_power}
+        return c._interval_space_power()
+    return (space(1.5, False, True, 0.0, 1.5) is None and space(0.0, False, False, 0.0, 0.0) is None
+            and space(2.0, True, True, 2.0, 0.0) == 2.0)
+
+
+# _observe_cop_health: the CUSUM judges from the 20th sample of a baseline above 0.5.
+def _lrn_cop_health(seq):
+    c = _lrn_coord()
+    c._cop_baseline = {}
+    c._current_state.outdoor_temperature = 0.0
+    raised = []
+    c._raise_cop_issue = lambda b: raised.append(b)
+    with mock.patch.object(coordinator_mod.dt_util, "now", lambda: _LRN_T0), \
+         mock.patch.object(coordinator_mod.ir, "async_delete_issue", lambda *a: None):
+        for cop in seq:
+            c._observe_cop_health(float(cop))
+    entry = next(iter(c._cop_baseline.values()))
+    return round(c._cop_health_cusum.stat, 9), round(entry[0], 9), int(entry[1])
+
+
+def _lrn_pin_21a2563e():
+    """D3-wave-21a2563e1beb213f: the 21st sample, after exactly 20, is judged; after 19 it is not (null)."""
+    n = coordinator_mod.COP_BASELINE_MIN_SAMPLES
+    return (_lrn_cop_health([3.0] * n + [2.0])[0] == 0.323333333
+            and _lrn_cop_health([3.0] * (n - 1) + [2.0])[0] == 0.0)
+
+
+def _lrn_pin_509893a1():
+    """D3-wave-509893a173fa6a29: a baseline of exactly 0.5 is not judged; 0.6 is (null)."""
+    n = coordinator_mod.COP_BASELINE_MIN_SAMPLES
+    return _lrn_cop_health([0.5] * n + [0.1])[0] == 0.0 and _lrn_cop_health([0.6] * n + [0.1])[0] > 0.0
+
+
+def _lrn_pin_cd6eee1c():
+    """D3-wave-cd6eee1c9c175e5f: the 21st sample folds by the EWMA (2.98), not the plain mean; 20 equal samples read 3.0 (null)."""
+    n = coordinator_mod.COP_BASELINE_MIN_SAMPLES
+    return _lrn_cop_health([3.0] * n + [2.0])[1] == 2.98 and _lrn_cop_health([3.0] * n)[1] == 3.0
+
+
+# _on_power_event: the meter listener's weighted fold and the guard's billed line.
+def _lrn_power(tariff, events, peaks=()):
+    c = _lrn_coord()
+    t0 = datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc)
+    tracker = tariff_mod.PeakTracker()
+    if peaks:
+        tracker.month, tracker.peaks, tracker.peak_days = "2026-07", list(peaks), ["2026-07-01"] * len(peaks)
+    c._peak_tracker = tracker
+    c._capacity_tariff = lambda: tariff
+    c._fuse_kw = lambda: None
+    c._spawn = lambda coro: coro.close()
+    last = t0
+    for off, kw in events:
+        last = t0 + timedelta(seconds=off)
+        ev = SimpleNamespace(data={"new_state": SimpleNamespace(state=kw, attributes={"unit_of_measurement": "kW"})})
+        with mock.patch.object(coordinator_mod.dt_util, "now", lambda t=last: t):
+            c._on_power_event(ev)
+    mean = tracker.window_snapshot(last, tariff)[1]
+    return c._peak_guard.suppressing, None if mean is None else round(mean, 6)
+
+
+def _lrn_pin_b2837799():
+    """D3-wave-b283779946540c3d: a second sample exactly 900 s on is weighted 0.25 h (window mean 6.0); 901 s is not (null 4.0)."""
+    on = tariff_mod.CapacityTariff(enabled=True)
+    return (_lrn_power(on, [(0, "2.0"), (900, "6.0")])[1] == 6.0
+            and _lrn_power(on, [(0, "2.0"), (901, "6.0"), (1001, "4.0")])[1] == 4.0)
+
+
+def _lrn_pin_25fb4eaf():
+    """D3-wave-25fb4eaf35cfdda5: a window billed at factor 0 never engages the guard on a 0.3 kW peak; factor 1 does (null)."""
+    events = [(0, "5.0"), (20, "5.0")]
+    off = tariff_mod.CapacityTariff(enabled=True, months=frozenset({1}))
+    return (_lrn_power(off, events, peaks=(0.3,))[0] is False
+            and _lrn_power(tariff_mod.CapacityTariff(enabled=True), events, peaks=(3.0,))[0] is True)
+
+
+# _record_quiet_comfort_period: which flat plans count as a quiet period.
+def _lrn_quiet(prices, power):
+    c = _lrn_coord(base={"tibber_token": "x", "weather_entity": "weather.home"}, comfort_learning_enabled=True)
+    c._optimization_result = SimpleNamespace(prices=list(map(float, prices)), power_schedule=list(map(float, power)),
+                                             room_temp_trajectory=[21.0] * (len(power) + 1))
+    calls = []
+    inner = c._comfort_learner.record_quiet_period
+    c._comfort_learner.record_quiet_period = lambda *a, **k: (calls.append(a), inner(*a, **k))[1]
+    c._record_quiet_comfort_period()
+    return len(calls)
+
+
+def _lrn_pin_104db258():
+    """D3-wave-104db258fed59c2d: a mean price of exactly 1e-6 is no quiet period; a 0.5..1.5 day is one (null)."""
+    return _lrn_quiet([5e-07, 1.5e-06], [6.0]) == 0 and _lrn_quiet([0.5, 1.0, 1.5], [6.0]) == 1
+
+
+def _lrn_pin_8daaf4fc():
+    """D3-wave-8daaf4fcaf8cd897: a price spread of exactly 15 % is a quiet period; 10 % is not (null)."""
+    return _lrn_quiet([0.6, 0.6972972972972973], [6.0]) == 1 and _lrn_quiet([1.0, 1.10526], [6.0]) == 0
+
+
+def _lrn_pin_3cfe3977():
+    """D3-wave-3cfe39778305daba: exactly 1.0 kWh of planned heat is a quiet period; 0.75 kWh is not (null)."""
+    return _lrn_quiet([0.5, 1.0, 1.5], [4.0]) == 1 and _lrn_quiet([0.5, 1.0, 1.5], [3.0]) == 0
+
+
+def _lrn_pin_425a9196():
+    """D3-wave-425a9196b86265d0: an idle experiment dispatches no off-loop sysid job; an armed one dispatches one (null)."""
+    def jobs(phase):
+        c = _lrn_coord(base={"tibber_token": "x", "weather_entity": "weather.home"},
+                       indoor_temp_entity="sensor.indoor", outdoor_temp_entity="sensor.outdoor")
+        c._current_action = {"power": 1.5, "dhw_power": 0.0, "mode": "auto"}
+        c._sysid.phase = getattr(coordinator_mod.sysid, phase)
+        dispatched = []
+
+        async def inline(hass, fn, *args):
+            dispatched.append(1)
+            return fn(*args)
+
+        with mock.patch.object(coordinator_mod, "_await_off_loop", inline):
+            asyncio.run(c._run_system_identification(np.array([1.0, 0.8, 0.6, 0.9, 1.2, 1.4, 1.1, 0.7] * 12)))
+        return len(dispatched)
+    return jobs("PHASE_IDLE") == 0 and jobs("PHASE_DONE") == 0 and jobs("PHASE_ARMED") == 1
+
+
+def _lrn_defrost(seconds, interval_min):
+    c = _lrn_coord(base={"tibber_token": "x", "weather_entity": "weather.home"}, optimization_interval=interval_min)
+    calls = []
+    c._defrost.observe_duty = lambda *a, **k: calls.append(a)
+    c._settle_defrost(SimpleNamespace(outdoor_temp=-2.0, humidity=85.0),
+                      SimpleNamespace(observed=True, seconds=float(seconds), duty=0.12, events=2))
+    return len(calls)
+
+
+def _lrn_pin_0c99189b():
+    """D3-wave-0c99189b7639f1bd: a duty window exactly 3 intervals long is observed; one second longer is not (null)."""
+    return _lrn_defrost(5400.0, 30) == 1 and _lrn_defrost(5401.0, 30) == 0
+
+
+def _lrn_pin_df697cc0():
+    """D3-wave-df697cc04154fbdd: a duty window exactly a quarter interval long is observed; one second shorter is not (null)."""
+    return _lrn_defrost(450.0, 30) == 1 and _lrn_defrost(449.0, 30) == 0
+
+
+def _lrn_curve(margin, bias):
+    c = _lrn_coord(_LRN_ROOMS, curve_learning_enabled=True)
+    lr = c._curve_learner
+    lr.bias, lr.comfortable_days, lr.resets = bias, 5, 0
+    with mock.patch.object(coordinator_mod, "worst_zone_margin_k", lambda temps, floor: margin), \
+         mock.patch.object(c, "_learning_frozen", lambda *a, **k: None), \
+         mock.patch.object(coordinator_mod, "learner_room_unread", lambda cfg: None):
+        c._curve_day = _LRN_T0.date().isoformat()
+        c._track_curve_comfort(_LRN_T0)
+    return round(lr.bias, 6), lr.comfortable_days, lr.resets
+
+
+def _lrn_pin_c7054b2e():
+    """D3-wave-c7054b2e59c82141: a zone exactly on the floor with a -1 K bias resets it; +0.5 K keeps it (null)."""
+    return _lrn_curve(0.0, -1.0) == (0.0, 0, 1) and _lrn_curve(0.5, -1.0) == (-1.0, 5, 0)
+
+
+def _lrn_pin_ff56936f():
+    """D3-wave-ff56936f15fd4675: a comfortable step keeps a learned -1 K bias; a miss resets it (null)."""
+    return _lrn_curve(0.5, -1.0) == (-1.0, 5, 0) and _lrn_curve(-0.3, -1.0) == (0.0, 0, 1)
+
+
+def _lrn_pin_f2a191b4():
+    """D3-wave-f2a191b48718e088: an active detector logs one DEBUG record per update; an inactive one none (null)."""
+    def debugs(active):
+        c = _lrn_coord(_LRN_ROOMS)
+        real = c._external_heat.update
+
+        def update(obs):
+            real(obs)
+            return SimpleNamespace(active=active, source="wood", evidence=["wood top rising 3.0 C/h"])
+
+        with mock.patch.object(c._external_heat, "update", update):
+            return _lrn_logged("External heat source active", c._update_external_heat_detection)
+    return debugs(True) == ["DEBUG"] and debugs(False) == []
+
+
+def _lrn_pin_738102c9():
+    """D3-wave-738102c9ed0f89af: a supply reading with no usable curve (outdoor NaN) folds nothing and does not raise; -5 C folds (null)."""
+    def fold(outdoor):
+        c = _lrn_coord(_LRN_ROOMS)
+        c._flow_bias.observe_temps(45.0, 38.0)
+        c._current_state.outdoor_temperature = outdoor
+        c._current_action = {"power": 3.0, "dhw_power": 0.0}
+        # The gates before the curve held open: a commanded space draw above the floor, no freeze.
+        with mock.patch.object(c, "_commanded_power", lambda: 3.0), \
+             mock.patch.object(c, "_learning_frozen", lambda *a, **k: None), \
+             mock.patch.object(coordinator_mod.draw_range, "power_floor_kw", lambda draw, params: 0.0), \
+             mock.patch.object(coordinator_mod, "_cop_fold_blocked", lambda coord: False):
+            coordinator_mod._fold_flow_lift(c, None)
+        return c._flow_bias.samples
+    return fold(float("nan")) == 0 and fold(-5.0) == 1
+
+
+def _lrn_pins() -> dict[str, bool]:
+    return {
+        "cf7be12d restored price shape adopted": _money_safe(lambda: _lrn_pin_restore(0, 1.3)),
+        "031dba68 restored comfort weight adopted": _money_safe(lambda: _lrn_pin_restore(1, 8.0)),
+        "22205dc8 restored defrost derate adopted": _money_safe(lambda: _lrn_pin_restore(2, 0.8)),
+        "2ec5fda2 a bad morning does not poison the next day": _money_safe(_lrn_pin_2ec5fda2),
+        "c0ecc8e0 a cleared alarm deletes its notice": _money_safe(_lrn_pin_c0ecc8e0),
+        "c087dc28 detector window outlasts a 60 min interval": _money_safe(_lrn_pin_c087dc28),
+        "1a24365a aperture scale waits for samples and variance": _money_safe(_lrn_pin_1a24365a),
+        "b6ac2d53 hot-water-only mode carries no space sample": _money_safe(_lrn_pin_b6ac2d53),
+        "ff56936f a comfortable step keeps the curve bias": _money_safe(_lrn_pin_ff56936f),
+        "1165914e COP_LEARNING_MAX_STEP": _money_safe(_lrn_pin_1165914e),
+        "355c3d7d heat loss learned at exactly 6 K": _money_safe(_lrn_pin_355c3d7d),
+        "ec4b6ee2 open-window change is saved": _money_safe(_lrn_pin_ec4b6ee2),
+        "a7dd3153 damping at the floor gives no margin": _money_safe(_lrn_pin_a7dd3153),
+        "7457d714 margins at 1e-9 are no margin": _money_safe(_lrn_pin_7457d714),
+        "d915157f short trajectory files no lead": _money_safe(_lrn_pin_d915157f),
+        "dff127b3 zero thermal kW is not an envelope point": _money_safe(_lrn_pin_dff127b3),
+        "2e4d4a89 aperture folds at the irradiance minimum": _money_safe(_lrn_pin_2e4d4a89),
+        "89a3d25e aperture refuses zero mass or dt": _money_safe(_lrn_pin_89a3d25e),
+        "96fe4cec aperture refuses zero gain or non-finite residual": _money_safe(_lrn_pin_96fe4cec),
+        "d3cad40f aperture adopts at the 30th sample": _money_safe(_lrn_pin_d3cad40f),
+        "21a2563e COP health judged from 20 samples": _money_safe(_lrn_pin_21a2563e),
+        "509893a1 COP baseline 0.5 not judged": _money_safe(_lrn_pin_509893a1),
+        "cd6eee1c COP baseline EWMA from 20 samples": _money_safe(_lrn_pin_cd6eee1c),
+        "b2837799 900 s meter spacing is weighted": _money_safe(_lrn_pin_b2837799),
+        "25fb4eaf factor-0 window never guards": _money_safe(_lrn_pin_25fb4eaf),
+        "104db258 mean price 1e-6 is not quiet": _money_safe(_lrn_pin_104db258),
+        "8daaf4fc 15 % spread is quiet": _money_safe(_lrn_pin_8daaf4fc),
+        "3cfe3977 1.0 kWh is quiet": _money_safe(_lrn_pin_3cfe3977),
+        "425a9196 idle sysid dispatches no job": _money_safe(_lrn_pin_425a9196),
+        "0c99189b duty window of 3 intervals observed": _money_safe(_lrn_pin_0c99189b),
+        "df697cc0 duty window of a quarter interval observed": _money_safe(_lrn_pin_df697cc0),
+        "c7054b2e floor touch resets the curve bias": _money_safe(_lrn_pin_c7054b2e),
+        "f2a191b4 active external heat logged": _money_safe(_lrn_pin_f2a191b4),
+        "738102c9 no curve, no flow-lift fold": _money_safe(_lrn_pin_738102c9),
+    }
+
+
 # >>> R11-D3-PINS-solver D
 def _solver_safe(fn):
     try:
@@ -2812,6 +3343,8 @@ def main() -> int:
         R.check(name, ok)
     for name, ok in _money_pins().items():
         R.check(f"R11-D3-PINS-money {name}", ok)
+    for name, ok in _lrn_pins().items():
+        R.check(f"R11-D3-PINS-fabric {name}", ok)
     for name, ok in _solver_pins_D().items():
         R.check(f"R11-D3-PINS-solver {name}", ok)
     for name, ok in _solver_pins_B().items():
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.9dd92b40.json b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.9dd92b40.json
new file mode 100644
index 0000000000..38a01a4520
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.9dd92b40.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:<module> CONST 9dd92b40",
+  "killed_by": "tests/guard_pins.py",
+  "old": "COP_LEARNING_MAX_STEP = 0.05",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 1165914e): `mutation_table.py --pin-killed` reaches only diff-added sites. CONST (`COP_LEARNING_MAX_STEP = 0.1`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.00ba86b8.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.00ba86b8.json
new file mode 100644
index 0000000000..a1e9620af7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.00ba86b8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 00ba86b8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if isinstance(defrost, dict):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 22205dc8): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.11bdc9a3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.11bdc9a3.json
new file mode 100644
index 0000000000..8fdd86d4be
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.11bdc9a3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 11bdc9a3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if isinstance(prices, dict):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave cf7be12d): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.4de23387.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.4de23387.json
new file mode 100644
index 0000000000..438c6b591a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_learner_payloads.GUARD_OFF.4de23387.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_learner_payloads GUARD_OFF 4de23387",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if isinstance(comfort, dict):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 031dba68): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.CMP_BOUND.f46dde53.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.CMP_BOUND.f46dde53.json
new file mode 100644
index 0000000000..bae09a85da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.CMP_BOUND.f46dde53.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss CMP_BOUND f46dde53",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if delta_t < HOUSE_LOSS_MIN_DELTA:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 355c3d7d): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if delta_t <= HOUSE_LOSS_MIN_DELTA:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.ee187d81.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.ee187d81.json
new file mode 100644
index 0000000000..c21137b4ae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.ee187d81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss GUARD_OFF ee187d81",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if vent_changed:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave ec4b6ee2): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.384f7966.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.384f7966.json
new file mode 100644
index 0000000000..f0f97d1143
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.384f7966.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_watch_learning_drift GUARD_OFF 384f7966",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if day_counted:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 2ec5fda2): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.b45239e0.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.b45239e0.json
new file mode 100644
index 0000000000..acb8e71db8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_watch_learning_drift.GUARD_OFF.b45239e0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_watch_learning_drift GUARD_OFF b45239e0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not self._snapshot_ring.alarmed:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave c0ecc8e0): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.4d9403aa.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.4d9403aa.json
new file mode 100644
index 0000000000..e58c93e232
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.4d9403aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CMP_BOUND 4d9403aa",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return margins if bool(np.any(margins > 1e-9)) else None",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 7457d714): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`return margins if bool(np.any(margins >= 1e-9)) else None`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.GUARD_OFF.789d92ca.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.GUARD_OFF.789d92ca.json
new file mode 100644
index 0000000000..96e0511c3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.GUARD_OFF.789d92ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins GUARD_OFF 789d92ca",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if damp <= 1e-9:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave a7dd3153): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_config.CLAMP_DROP.61545c3f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_config.CLAMP_DROP.61545c3f.json
new file mode 100644
index 0000000000..dc6250b840
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_config.CLAMP_DROP.61545c3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_config CLAMP_DROP 61545c3f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            max_sample_hours=max(1.0, 1.5 * interval_hours),",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave c087dc28): `mutation_table.py --pin-killed` reaches only diff-added sites. CLAMP_DROP (`max_sample_hours=(1.0),`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.CMP_BOUND.1f740344.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.CMP_BOUND.1f740344.json
new file mode 100644
index 0000000000..7b4d69c838
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_capacity_envelope.CMP_BOUND.1f740344.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_capacity_envelope CMP_BOUND 1f740344",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not np.isfinite(thermal_kw) or thermal_kw <= 0.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave dff127b3): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if not np.isfinite(thermal_kw) or thermal_kw < 0.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.BOOLOP.13bad77a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.BOOLOP.13bad77a.json
new file mode 100644
index 0000000000..8ac0dbc462
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.BOOLOP.13bad77a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture BOOLOP 13bad77a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 1a24365a): `mutation_table.py --pin-killed` reaches only diff-added sites. BOOLOP (`if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES or m[\"var\"] > 1e-6:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.2a38fa48.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.2a38fa48.json
new file mode 100644
index 0000000000..26cbfe3521
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.2a38fa48.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 2a38fa48",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if irradiance < SOLAR_APERTURE_MIN_IRRADIANCE:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 2e4d4a89): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if irradiance <= SOLAR_APERTURE_MIN_IRRADIANCE:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.97281aaf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.97281aaf.json
new file mode 100644
index 0000000000..eb343d784b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.97281aaf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture GUARD_OFF 97281aaf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if x <= 1e-6 or not np.isfinite(y):",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 96fe4cec): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.aba82b00.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.aba82b00.json
new file mode 100644
index 0000000000..4d4db8b2ec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.GUARD_OFF.aba82b00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture GUARD_OFF aba82b00",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if capacity <= 1e-6 or dt_h <= 1e-6:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 89a3d25e): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._interval_space_power.GUARD_OFF.1dc80a7a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._interval_space_power.GUARD_OFF.1dc80a7a.json
new file mode 100644
index 0000000000..788b9375f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._interval_space_power.GUARD_OFF.1dc80a7a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._interval_space_power GUARD_OFF 1dc80a7a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self._pump_signals.mode_observed and not self._pump_signals.space_heat:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave b6ac2d53): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.70038ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.70038ecd.json
new file mode 100644
index 0000000000..30ccfbab8f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.70038ecd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 70038ecd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if count >= COP_BASELINE_MIN_SAMPLES and baseline > 0.5:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 21a2563e, D3-wave 509893a1): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if count > COP_BASELINE_MIN_SAMPLES and baseline > 0.5:`; `if count >= COP_BASELINE_MIN_SAMPLES and baseline >= 0.5:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.950f898d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.950f898d.json
new file mode 100644
index 0000000000..65c51566c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._observe_cop_health.CMP_BOUND.950f898d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._observe_cop_health CMP_BOUND 950f898d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if count < COP_BASELINE_MIN_SAMPLES:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave cd6eee1c): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if count <= COP_BASELINE_MIN_SAMPLES:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.bbe3b0ca.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.bbe3b0ca.json
new file mode 100644
index 0000000000..523fa73aad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.bbe3b0ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND bbe3b0ca",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if tariff.enabled and factor > 0.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 25fb4eaf): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if tariff.enabled and factor >= 0.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.3036d119.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.3036d119.json
new file mode 100644
index 0000000000..dc9e1aa8e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.3036d119.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND 3036d119",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if float(np.max(prices) - np.min(prices)) / mean_price < 0.15:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 8daaf4fc): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if float(np.max(prices) - np.min(prices)) / mean_price <= 0.15:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.7f8eb5db.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.7f8eb5db.json
new file mode 100644
index 0000000000..4fa8173b90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.7f8eb5db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND 7f8eb5db",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if mean_price <= 1e-6:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 104db258): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if mean_price < 1e-6:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.a3402022.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.a3402022.json
new file mode 100644
index 0000000000..a04e06440c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_quiet_comfort_period.CMP_BOUND.a3402022.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period CMP_BOUND a3402022",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if heating_kwh < 1.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 3cfe3977): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if heating_kwh <= 1.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._run_system_identification.GUARD_OFF.df929daf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._run_system_identification.GUARD_OFF.df929daf.json
new file mode 100644
index 0000000000..de3b97302a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._run_system_identification.GUARD_OFF.df929daf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._run_system_identification GUARD_OFF df929daf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not self._sysid.active:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 425a9196): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._settle_defrost.CMP_BOUND.4069a6cf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._settle_defrost.CMP_BOUND.4069a6cf.json
new file mode 100644
index 0000000000..6447ee683a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._settle_defrost.CMP_BOUND.4069a6cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._settle_defrost CMP_BOUND 4069a6cf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if 0.25 * interval_s <= window.seconds <= 3.0 * interval_s:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 0c99189b, D3-wave df697cc0): `mutation_table.py --pin-killed` reaches only diff-added sites. CMP_BOUND (`if 0.25 * interval_s < window.seconds <= 3.0 * interval_s:`; `if 0.25 * interval_s <= window.seconds < 3.0 * interval_s:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.BOOLOP.e00915fb.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.BOOLOP.e00915fb.json
new file mode 100644
index 0000000000..7e7a9cb230
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.BOOLOP.e00915fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._track_curve_comfort BOOLOP e00915fb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave ff56936f): `mutation_table.py --pin-killed` reaches only diff-added sites. BOOLOP (`if margin <= 0.0 or self._curve_learner.bias < 0.0:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_external_heat_detection.GUARD_OFF.9e1d8537.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_external_heat_detection.GUARD_OFF.9e1d8537.json
new file mode 100644
index 0000000000..dec12d7338
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_external_heat_detection.GUARD_OFF.9e1d8537.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_external_heat_detection GUARD_OFF 9e1d8537",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if state.active:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave f2a191b4): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.a9ba1061.json b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.a9ba1061.json
new file mode 100644
index 0000000000..b0ff6cf781
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_fold_flow_lift.GUARD_OFF.a9ba1061.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF a9ba1061",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if curve is None:",
+  "reason": "Recorded by hand for R11-D3-PINS-fabric (D3-wave 738102c9): `mutation_table.py --pin-killed` reaches only diff-added sites. GUARD_OFF (`if False:`) fails tests/guard_pins.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_guard_pins` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
+}
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json
index 00c3df817d..17ce657a17 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.04ed0184.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 04ed0184",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.3`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.3`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json
index 7b6377b1c9..79b2ae6248 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.86d160d0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 86d160d0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "HOUSE_LOSS_MAX_STEP = 0.05",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`HOUSE_LOSS_MAX_STEP = 0.1`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`HOUSE_LOSS_MAX_STEP = 0.1`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json
index 2791a4d3f9..7bea5e69b6 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.97405d61.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 97405d61",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_MIN_DELTA = 4.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_MIN_DELTA = 8.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_MIN_DELTA = 8.0`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json
index 0a6a5eb6c8..5053f936ef 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.9b5d419d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 9b5d419d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "HOUSE_LOSS_ALPHA = 0.02",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`HOUSE_LOSS_ALPHA = 0.04`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`HOUSE_LOSS_ALPHA = 0.04`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json
index 0bf9fcacaa..3a6f37658b 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.abab68d8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST abab68d8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_ALPHA_DOWN = 0.25",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_ALPHA_DOWN = 0.5`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_ALPHA_DOWN = 0.5`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json
index 42f73e7116..305716acaa 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.b6306e0a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST b6306e0a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_ALPHA_UP = 0.02",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_ALPHA_UP = 0.04`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_ALPHA_UP = 0.04`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json
index a6a91208ea..69c9080b6e 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.ba44c0d7.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST ba44c0d7",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "BUFFER_COOLING_MAX_SAMPLE_HOURS = 3.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_COOLING_MAX_SAMPLE_HOURS = 6.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`BUFFER_COOLING_MAX_SAMPLE_HOURS = 6.0`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json
index a2d2002688..362c20a5a7 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.d2a59a3b.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST d2a59a3b",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "LEARNER_TRUST_REGION = 0.5",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`LEARNER_TRUST_REGION = 1.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CONST (`LEARNER_TRUST_REGION = 1.0`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json
index d3a3a03c01..5f9f1eda9e 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.4b31d907.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND 4b31d907",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if end_delta < BUFFER_COOLING_MIN_DELTA:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if end_delta <= BUFFER_COOLING_MIN_DELTA:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if end_delta <= BUFFER_COOLING_MIN_DELTA:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json
index 17ca98e5b3..c8bbaf5abf 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.969ca55e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND 969ca55e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if buffer_temp > previous_temp:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if buffer_temp >= previous_temp:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if buffer_temp >= previous_temp:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json
index 5e32994622..d50b17fc2d 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.9e4009c0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND 9e4009c0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dt_h >= BUFFER_COOLING_MAX_SAMPLE_HOURS:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if dt_h >= BUFFER_COOLING_MAX_SAMPLE_HOURS:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json
index 9bd59184a9..85c57c2c64 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.ce29ec2e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND ce29ec2e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if dt_h <= BUFFER_COOLING_MIN_SAMPLE_HOURS:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json
index a071274c4c..1e9fd8cb44 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.CMP_BOUND.dbdd4179.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling CMP_BOUND dbdd4179",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if observed < low or observed > high:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if observed <= low or observed > high:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if observed <= low or observed > high:`; `if observed < low or observed >= high:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json
index 65b51d2484..155e35277e 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.4b31d907.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF 4b31d907",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if end_delta < BUFFER_COOLING_MIN_DELTA:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json
index b9b35207e7..906a9174d8 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.969ca55e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF 969ca55e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if buffer_temp > previous_temp:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json
index 92fcb48947..da575b30ab 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.9e4009c0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF 9e4009c0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h > BUFFER_COOLING_MAX_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json
index 5ed0646326..b714d5cd03 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.c4c19609.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF c4c19609",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if not np.isfinite(observed):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json
index da6f6a3760..171cd0db23 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.ce29ec2e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF ce29ec2e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if dt_h < BUFFER_COOLING_MIN_SAMPLE_HOURS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json
index 96a95e326a..94776d6d12 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.GUARD_OFF.dbdd4179.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling GUARD_OFF dbdd4179",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if observed < low or observed > high:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json
index 8701062517..8465a8ae1b 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_buffer_cooling.RETURN_DEL.555a0d2b.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_buffer_cooling RETURN_DEL 555a0d2b",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return observed, (1.0 - alpha) * rate + alpha * observed",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json
index 8dff03271d..015480e1df 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CLAMP_DROP.4f4f9fef.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains CLAMP_DROP 4f4f9fef",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "        np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(g)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CLAMP_DROP (`(g)`; `np.clip(g, 0.0, INTERNAL_GAINS_MAX_FACTOR * (g0))`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json
index eba151414e..f7a481ac66 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.79505e3f.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains CMP_BOUND 79505e3f",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if previous_time is None or dt_h <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if previous_time is None or dt_h < 1e-6:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if previous_time is None or dt_h < 1e-6:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json
index fda7c94e1d..844c62ca65 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.CMP_BOUND.e0c51a5d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains CMP_BOUND e0c51a5d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if capacity <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if capacity < 1e-6:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CMP_BOUND (`if capacity < 1e-6:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json
index fccdfc7537..e36c658be5 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.1ab89dd8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains GUARD_OFF 1ab89dd8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if not np.isfinite(y):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json
index dae7dc27fa..344b67d32c 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.79505e3f.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains GUARD_OFF 79505e3f",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if previous_time is None or dt_h <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json
index 05bb580d87..e505791a30 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.GUARD_OFF.e0c51a5d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains GUARD_OFF e0c51a5d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if capacity <= 1e-6:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json
index 3bee829d8c..4603c280e5 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/fold_internal_gains.RETURN_DEL.fece16f8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:fold_internal_gains RETURN_DEL fece16f8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return folded",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json
index a71c1f1f1b..a31ba875b8 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.GUARD_OFF.3e72e988.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_heat_loss_anchor GUARD_OFF 3e72e988",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if params.two_zone_enabled:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json
index 1234d6813b..e429483ac9 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_heat_loss_anchor.RETURN_DEL.e97d8507.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_heat_loss_anchor RETURN_DEL e97d8507",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return float(params.heat_loss_coefficient)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json
index 08b80fcbdb..fc51a747dc 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_confidence.CLAMP_DROP.8a7e9396.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_loss_confidence CLAMP_DROP 8a7e9396",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** max(0, int(samples))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** (0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: CLAMP_DROP (`return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** (0)`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json
index 5fc23ddc59..7b4f0954d3 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.GUARD_OFF.3e72e988.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_loss_terms GUARD_OFF 3e72e988",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if params.two_zone_enabled:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json
index c10fbb9843..fbc959f661 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/house_loss_terms.RETURN_DEL.fbe19043.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:house_loss_terms RETURN_DEL fbe19043",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return params.heat_loss_coefficient, params.room_thermal_mass",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json
index 680eed1839..0641c4560c 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.4887f557.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF 4887f557",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if pair is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json
index ca37c46a2c..a92dead926 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.72f3653c.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF 72f3653c",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if void:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json
index 9137a8906e..77aa8c4ee5 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.cbff519a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF cbff519a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if ratio_reset:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json
index 649f41fb75..998ecaa980 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.GUARD_OFF.df5223b5.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned GUARD_OFF df5223b5",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    if scale_reset:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: GUARD_OFF (`if False:`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json
index 75aec6b43b..aa06638bf8 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/reanchor_learned.RETURN_DEL.92953227.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:reanchor_learned RETURN_DEL 92953227",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return HeatLossLearned(new_scale, scale_samples, new_ratio, ratio_samples)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json b/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json
index 3ea5e8c3e5..c0476ca000 100644
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/zone_capacity.RETURN_DEL.3d80f0e2.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:zone_capacity RETURN_DEL 3d80f0e2",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_surface.py",
   "old": "    return house_loss_terms(params)[1]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_surface.py: RETURN_DEL (`pass`) fails tests/features_surface.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_surface` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json b/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json
index cf93c1305d..2dd241a5e8 100644
--- a/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json
+++ b/tests/mutation_ledger/killed_by/price_model.py/@module.CONST.130e5a38.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/price_model.py:<module> CONST 130e5a38",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "DAYS_SEEN_RETENTION = 90",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`DAYS_SEEN_RETENTION = 180`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_plan.py: CONST (`DAYS_SEEN_RETENTION = 180`) fails tests/features_plan.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_plan` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json b/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json
index 6aa968c509..15b86ff60e 100644
--- a/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceShapeLearner.fold.GUARD_OFF.8640956a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceShapeLearner.fold GUARD_OFF 8640956a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if learned:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Re-pointed by R11-D3-PINS-fabric from tests/features.py, whose check #3947 moved to tests/features_plan.py: GUARD_OFF (`if False:`) fails tests/features_plan.py (KILLED) on every site of this anchor, measured by `bash dev/audit/rounds/round11/D3/pins-fabric/run.sh ledger_features_plan` (tools/audit/seat/mutant_run.py; the unedited tree passes it, NULL SURVIVED)."
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
