# Review packet #4041
head: a7cab08725760747916a61aaefcc4506c9d02097
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143936242883 success
arch-score / arch-score id=143936117350 success
budget-raise-gate / budget-raise-gate id=143936117366 success
cancel-superseded id=143926344939 success
codeql id=143936119171 skipped
codeql / Analyze (actions) id=143927133781 success
codeql / Analyze (javascript-typescript) id=143927133822 success
codeql / Analyze (python) id=143927133951 success
gate id=143940064270 failure
governance id=143936119335 skipped
governance / env-matrix id=143927133890 success
governance / instrument-self-tests id=143927133954 success
governance / policy-docs id=143927133869 success
governance / record id=143927137077 skipped
governance / wave-script id=143927133892 success
hassfest id=143936120617 skipped
hassfest / hassfest id=143927133713 success
kernel-points id=143936120161 skipped
pr-contract id=143940066416 skipped
prelude id=143926344571 success
sweep-self id=143950246644 skipped
tests id=143936119262 skipped
tests / arch-instrument id=143938308739 success
tests / briefs id=143927133689 success
tests / browser id=143938308684 success
tests / closure-scope id=143927133773 success
tests / closures id=143938308730 in_progress
tests / coverage id=143938308714 in_progress
tests / fast (3.14, 1/4) id=143938308727 success
tests / fast (3.14, 2/4) id=143938308844 queued
tests / fast (3.14, 3/4) id=143938308728 success
tests / fast (3.14, 4/4) id=143938308753 success
tests / mutation id=143927133777 success
tests / mutation-autofix id=143931526362 skipped
tests / mutation-pins id=143931525932 skipped
tests / nightly-ha id=143938310854 skipped
tests / nightly-status id=143927133749 failure
tests / replay id=143938310901 skipped
tests / typing id=143938308717 success
validate id=143936120254 skipped
validate / validate-hacs id=143927133830 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at a7cab08725760747916a61aaefcc4506c9d02097 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item 2667f336: #3917
NOTE body item f2149c85: #3920
NOTE body item ce8e81c9: dismissed:the judge's record is this body; no later stage's work changes
NOTE body item 7f3f4e79: dismissed:`--in-place` is the driver's documented arm for a command the copy cannot run, and the cause inside features.py was not established here
NOTE body item 60ded497: #3755
CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -I $EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py $EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 --group R11-D3-PINS-actuation --ids
             the path `$EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py` is a template or an expansion, not a literal
  unverified git archive e8aefbb452
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         bash dev/audit/rounds/round11/D3/pins-actuation/run.sh
             `dev/audit/rounds/round11/D3/pins-actuation/run.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D3/pins-actuation/port_probes.py
             `dev/audit/rounds/round11/D3/pins-actuation/port_probes.py` is in the tree at this head
  ok         D=$(mktemp -d); python3 tests/closure.py select --diff 5b5d86ff383a44e8cb40b7a95c56aad619d40c66 --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 9 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json
index e5fb60d71f..3bd82c1122 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps BOOLOP a550a1f3",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/guard_pins.py",
   "old": "            scheduled = params.dhw_enabled and params.dhw_windows_active",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`scheduled = params.dhw_enabled or params.dhw_windows_active`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`scheduled = params.dhw_enabled or params.dhw_windows_active`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.7ca4fcf9.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.7ca4fcf9.json
new file mode 100644
index 0000000000..a625d0acd0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.7ca4fcf9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps CLAMP_DROP 7ca4fcf9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    idx = int(max(0.0, since0 / 3600.0 / dt_hours))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`idx = int((0.0))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.8817ad76.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.8817ad76.json
new file mode 100644
index 0000000000..c4e9d76d02
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.8817ad76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps GUARD_OFF 8817ad76",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if params.two_zone_enabled:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.b53f4395.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.b53f4395.json
new file mode 100644
index 0000000000..602640eec5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.b53f4395.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps GUARD_OFF b53f4395",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if result.timestamps:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._check_pump_mode_expired.GUARD_OFF.b4b3f22e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._check_pump_mode_expired.GUARD_OFF.b4b3f22e.json
new file mode 100644
index 0000000000..94f15f89c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._check_pump_mode_expired.GUARD_OFF.b4b3f22e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._check_pump_mode_expired GUARD_OFF b4b3f22e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if expired == self._pump_mode_expired_notice:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
index e227f32cde..214843d603 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency CLAMP_DROP 7573e9fc",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`target = on_entity_grid(self.hass, entity_id, float((target)))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`target = on_entity_grid(self.hass, entity_id, float((target)))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
new file mode 100644
index 0000000000..57b847d5fb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override CMP_BOUND 03186ecd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return probe.value > 30.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return probe.value >= 30.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.064737cf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.064737cf.json
new file mode 100644
index 0000000000..2300a30f21
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.064737cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override GUARD_OFF 064737cf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if probe.problem != \"not_numeric\":",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.d011a381.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.d011a381.json
new file mode 100644
index 0000000000..2e491f63cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.d011a381.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override GUARD_OFF d011a381",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if probe.stale:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
new file mode 100644
index 0000000000..051b3f830f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 440ee7e3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return None",
+  "reason": "Recorded by `mutation_table.py --anchor`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.BOOLOP.4b51e9f6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.BOOLOP.4b51e9f6.json
new file mode 100644
index 0000000000..c9c81c366a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.BOOLOP.4b51e9f6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold BOOLOP 4b51e9f6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if params.dhw_enabled or state.dhw_temperature < params.dhw_min_temp:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.dd8037c4.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.dd8037c4.json
new file mode 100644
index 0000000000..e47ceeabdf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.dd8037c4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold CMP_BOUND dd8037c4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return any(t is not None and float(t) < floor for t in temps)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return any(t is not None and float(t) <= floor for t in temps)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.4b51e9f6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.4b51e9f6.json
new file mode 100644
index 0000000000..727d1038e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.4b51e9f6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold GUARD_OFF 4b51e9f6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.688eecbd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.688eecbd.json
new file mode 100644
index 0000000000..e067f43116
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.688eecbd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold GUARD_OFF 688eecbd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.two_zone_enabled:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.BOOLOP.1c74edf7.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.BOOLOP.1c74edf7.json
new file mode 100644
index 0000000000..ad51efcb53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.BOOLOP.1c74edf7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._immersion_dhw_margin BOOLOP 1c74edf7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if when.tzinfo is None and now.tzinfo is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if when.tzinfo is None or now.tzinfo is not None:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.CMP_BOUND.0c70935f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.CMP_BOUND.0c70935f.json
new file mode 100644
index 0000000000..21703376e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.CMP_BOUND.0c70935f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._immersion_dhw_margin CMP_BOUND 0c70935f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if when >= cutoff:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if when > cutoff:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.66a521ab.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.66a521ab.json
new file mode 100644
index 0000000000..974ea5be66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.66a521ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._max_pump_rise GUARD_OFF 66a521ab",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if tank == \"dhw\":",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.9f0fd699.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.9f0fd699.json
new file mode 100644
index 0000000000..4c317bd8e1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.9f0fd699.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._max_pump_rise GUARD_OFF 9f0fd699",
+  "killed_by": "tests/cycle_lane.py",
+  "old": "        if capacity <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/cycle_lane.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_recovery_active.CMP_BOUND.8274eedf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_recovery_active.CMP_BOUND.8274eedf.json
new file mode 100644
index 0000000000..a2d5cd6d32
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_recovery_active.CMP_BOUND.8274eedf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._outage_recovery_active CMP_BOUND 8274eedf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and utc_elapsed_seconds(self._outage_recovery_until, now) > 0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and utc_elapsed_seconds(self._outage_recovery_until, now) >= 0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.49b44a5c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.49b44a5c.json
new file mode 100644
index 0000000000..80788cec3a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.49b44a5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_shutdown GUARD_OFF 49b44a5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if pending:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.b6203558.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.b6203558.json
new file mode 100644
index 0000000000..64e845a7de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.b6203558.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_shutdown GUARD_OFF b6203558",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if still_pending:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_open_loop_plan_value.CMP_BOUND.57e31d9b.json b/tests/mutation_ledger/killed_by/coordinator.py/_open_loop_plan_value.CMP_BOUND.57e31d9b.json
new file mode 100644
index 0000000000..7925fa1365
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_open_loop_plan_value.CMP_BOUND.57e31d9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_open_loop_plan_value CMP_BOUND 57e31d9b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return float(trajectory[0]) if starts[0] - now_s <= 900.0 else None",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return float(trajectory[0]) if starts[0] - now_s < 900.0 else None`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/rounds/round11/D3/pins-actuation/guard_pins.json b/dev/audit/rounds/round11/D3/pins-actuation/guard_pins.json
new file mode 100644
index 0000000000..5db9e4207a
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-actuation/guard_pins.json
@@ -0,0 +1,122 @@
+[
+ {
+  "name": "cd1d099ef87f3ab9",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "                if result.timestamps:\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "473508040d23cc21",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "                    idx = int(max(0.0, since0 / 3600.0 / dt_hours))\n",
+  "new": "                    idx = int((0.0))\n"
+ },
+ {
+  "name": "ad8a02e5c07428ab",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if params.two_zone_enabled:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "20f57d1eea0a5a1d",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            scheduled = params.dhw_enabled and params.dhw_windows_active\n",
+  "new": "            scheduled = params.dhw_enabled or params.dhw_windows_active\n"
+ },
+ {
+  "name": "1ee0ec8960fb9a66",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if tank == \"dhw\":\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "2699efc070f5d4e3",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if probe.problem != \"not_numeric\":\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "94285425a1bc856a",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if pending:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "f11665aaedbf2550",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "9b72b944ac12fa25",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        temps = [state.room_temperature]\n        if params.two_zone_enabled:\n",
+  "new": "        temps = [state.room_temperature]\n        if False:\n"
+ },
+ {
+  "name": "7ffebcb567a4242e",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        return float(trajectory[0]) if starts[0] - now_s <= 900.0 else None\n",
+  "new": "        return float(trajectory[0]) if starts[0] - now_s < 900.0 else None\n"
+ },
+ {
+  "name": "218ac218da41d87d",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            return probe.value > 30.0\n",
+  "new": "            return probe.value >= 30.0\n"
+ },
+ {
+  "name": "bcf290164a0edeeb",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if probe.stale:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "375376c4733a1a51",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "                    else -1.0,\n                )\n            return None\n",
+  "new": "                    else -1.0,\n                )\n            pass\n"
+ },
+ {
+  "name": "e880fd3537006726",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if expired == self._pump_mode_expired_notice:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "69b933a6a720006b",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if still_pending:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "4410da4e8eb84cb8",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:\n",
+  "new": "        if params.dhw_enabled or state.dhw_temperature < params.dhw_min_temp:\n"
+ },
+ {
+  "name": "fd1cc23d380739ba",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "        return any(t is not None and float(t) < floor for t in temps)\n",
+  "new": "        return any(t is not None and float(t) <= floor for t in temps)\n"
+ },
+ {
+  "name": "9cdf54d2309cfcc8",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            and utc_elapsed_seconds(self._outage_recovery_until, now) > 0\n",
+  "new": "            and utc_elapsed_seconds(self._outage_recovery_until, now) >= 0\n"
+ },
+ {
+  "name": "c20f346300d7efc1",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if when.tzinfo is None and now.tzinfo is not None:\n",
+  "new": "            if when.tzinfo is None or now.tzinfo is not None:\n"
+ },
+ {
+  "name": "60f673da42f9d671",
+  "file": "custom_components/heatpump_optimizer/coordinator.py",
+  "old": "            if when >= cutoff:\n",
+  "new": "            if when > cutoff:\n"
+ }
+]
\ No newline at end of file
diff --git a/dev/audit/rounds/round11/D3/pins-actuation/port_probes.py b/dev/audit/rounds/round11/D3/pins-actuation/port_probes.py
new file mode 100644
index 0000000000..4409e156ab
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-actuation/port_probes.py
@@ -0,0 +1,183 @@
+#!/usr/bin/env python3
+"""R11-D3-PINS-actuation: the D3 wave probes whose anchors moved, ported to the merge base.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D3/pins-actuation/port_probes.py
+
+Seven of the group's 23 probes (D3 wave, a826f55f8c,
+dev/audit/rounds/round11/D3/s1/wave/<box>/probes/) no longer run at main: their
+methods were rewritten by R11-SEAM-actuation-writes (pump writes through
+circulation.command, which needs the switch to exist; the frequency rails; the
+valve tail). This driver re-runs each probe's inputs on a live coordinator --
+the rigs of tests/guard_pins.py's R11-D3-PINS-actuation block -- and prints one
+RESULT line per arm: the unpatched outcome, the outcome with the finding's patch
+applied, and whether it moved. The patch is the finding's own line from
+guard_pins.json beside this file (re-located at main by its text) or, for the
+keys that file does not carry, the literal below; the mutant method is
+recompiled from its source in the module's namespace. A `(null)` arm is one the
+patch must not move.
+"""
+from __future__ import annotations
+
+import asyncio
+import inspect
+import json
+import logging
+import sys
+import textwrap
+from pathlib import Path
+from unittest import mock
+
+sys.path.insert(0, "tests")
+sys.path.insert(0, "custom_components")
+
+import guard_pins as G  # noqa: E402
+
+co = G.coordinator_mod
+CLS = co.HeatPumpOptimizerCoordinator
+HERE = Path(__file__).resolve().parent
+SPEC = {s["name"]: s for s in json.loads((HERE / "guard_pins.json").read_text())}
+# The non-findings at this base carry no spec entry: their lines, by text.
+SPEC.setdefault("420bcb8597761025", {
+    "old": "        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))\n",
+    "new": "        target = on_entity_grid(self.hass, entity_id, float((target)))\n"})
+SPEC.setdefault("466c95cb8978ea1d", {
+    "old": "        if not entity_id:\n            _LOGGER.debug(\n                \"smart_write selected but no valve write entity configured\"\n",
+    "new": "        if False:\n            _LOGGER.debug(\n                \"smart_write selected but no valve write entity configured\"\n"})
+FN = {"20f57d1eea0a5a1d": "_async_drive_pumps", "cd1d099ef87f3ab9": "_async_drive_pumps",
+      "473508040d23cc21": "_async_drive_pumps", "ad8a02e5c07428ab": "_async_drive_pumps",
+      "e880fd3537006726": "_check_pump_mode_expired", "420bcb8597761025": "_command_frequency",
+      "466c95cb8978ea1d": "_command_valve_target"}
+
+
+def _dedent4(text):
+    return "\n".join(line[4:] if line.startswith("    ") else line for line in text.split("\n"))
+
+
+def mutant(key):
+    name = FN[key]
+    src = textwrap.dedent(inspect.getsource(getattr(CLS, name)))
+    old, new = _dedent4(SPEC[key]["old"]), _dedent4(SPEC[key]["new"])
+    assert src.count(old) == 1, (key, src.count(old))
+    ns = dict(co.__dict__)
+    exec(compile(src.replace(old, new, 1), co.__file__, "exec"), ns)
+    return name, ns[name]
+
+
+def show(key, label, thunk, null=False):
+    name, mut = mutant(key)
+    base = thunk()
+    with mock.patch.object(CLS, name, mut):
+        moved = thunk()
+    print(f"RESULT {key} {label}{' (null)' if null else ''} baseline={base} mutant={moved} "
+          f"moved={int(base != moved)}")
+
+
+def vvc_tick(dhw_enabled):
+    states = {"sensor.indoor": G.FakeState("21.0"), "sensor.outdoor": G.FakeState("5.0"),
+              "switch.vvc": G.FakeState("off")}
+    coord = G._crp_coord(states, vvc_pump_entity="switch.vvc", dhw_windows="06:00-08:30",
+                         dhw_enabled=dhw_enabled, dhw_schedule_enabled=True)
+    coord._mode = "auto"
+    with mock.patch.object(co.dt_util, "now", lambda: G._ACT_NOON):
+        asyncio.run(coord._async_drive_pumps())
+    return G._act_calls(coord)
+
+
+def registry_writes(source, ticks):
+    coord = G._crp_coord()
+    n = []
+    spy = lambda *a, **k: n.append(1)  # noqa: E731
+    # the spy reaches a mutant's own namespace copy too: it is read off the method's globals
+    with mock.patch.object(co.ir, "async_delete_issue", spy), \
+            mock.patch.dict(CLS._check_pump_mode_expired.__globals__, {"_create_issue": spy}):
+        coord._pump_signals = G.SimpleNamespace(mode_source=source)
+        logging.disable(logging.CRITICAL)
+        try:
+            for _ in range(ticks):
+                coord._check_pump_mode_expired()
+        finally:
+            logging.disable(logging.NOTSET)
+    return len(n)
+
+
+def freq_written(hz_max):
+    from heatpump_optimizer import freq_control
+    states = {"number.freq": G.FakeState("45.0", attributes={"min": 20.0, "step": 0.01})}
+    coord = G._crp_coord(states, compressor_freq_entity="number.freq", freq_control_mode="control",
+                         compressor_freq_max_hz=hz_max)
+    coord._mode = "auto"
+    coord._plan_is_stale = lambda: False
+    coord._freq_map = freq_control.FrequencyMap(
+        buckets={d: [0.05, freq_control.FREQ_MIN_SAMPLES] for d in range(freq_control.FREQ_DECILES)})
+    coord._commanded_power = lambda: 9.0
+    coord._freq_last_write = None
+
+    async def arm(*_a, **_k):
+        return True
+
+    with mock.patch.object(co.off_restore, "async_arm", arm):
+        asyncio.run(coord._command_frequency())
+    return [d["value"] for dom, _svc, d in coord.hass.services.calls if dom == "number"]
+
+
+def valve(entity):
+    """(warnings, service calls) for one smart_write tick with ``entity`` as the write entity."""
+    states = {"sensor.indoor": G.FakeState("21.0"), "sensor.outdoor": G.FakeState("5.0")}
+    extra = {"mixing_valve_mode": "smart_write"}
+    if entity is not None:
+        extra["mixing_valve_write_entity"] = entity
+        if entity:
+            states[entity] = G.FakeState("40", unit="°C")
+    coord = G._crp_coord(states, **extra)
+    coord._mode = "auto"
+    coord._plan_is_stale = lambda: False
+    warned = []
+
+    class Count(logging.Handler):
+        def emit(self, record):
+            if record.levelno >= logging.WARNING:
+                warned.append(record.getMessage())
+
+    log = logging.getLogger("custom_components.heatpump_optimizer")
+    handler, level = Count(), log.level
+    log.addHandler(handler)
+    log.setLevel(logging.DEBUG)
+
+    async def arm(*_a, **_k):
+        return True
+
+    try:
+        with mock.patch.object(co.off_restore, "async_arm", arm):
+            asyncio.run(coord._command_valve_target())
+    finally:
+        log.removeHandler(handler)
+        log.setLevel(level)
+    return len(warned), len(coord.hass.services.calls)
+
+
+def main():
+    tick, on47, off = G._act_space_tick, G._ACT_ON_4_7, G._ACT_OFF
+    show("20f57d1eea0a5a1d", "dhw_disabled_noon", lambda: vvc_tick(False))
+    show("20f57d1eea0a5a1d", "dhw_enabled_noon", lambda: vvc_tick(True), null=True)
+    for key in ("cd1d099ef87f3ab9", "473508040d23cc21"):
+        show(key, "on_4_7_at_1.25h", lambda: tick(on47, 1.25))
+        show(key, "on_4_7_at_1.5h", lambda: tick(on47, 1.5))
+        show(key, "on_4_7_at_0.1h", lambda: tick(on47, 0.1), null=True)
+        show(key, "off_all_at_1.25h", lambda: tick(off, 1.25), null=True)
+    show("ad8a02e5c07428ab", "upper_cold_room_warm", lambda: tick(off, 1.25, two_zone=True, upper=15.0))
+    show("ad8a02e5c07428ab", "lower_cold_room_warm", lambda: tick(off, 1.25, two_zone=True, lower=15.0))
+    show("ad8a02e5c07428ab", "zones_warm", lambda: tick(off, 1.25, two_zone=True), null=True)
+    show("ad8a02e5c07428ab", "room_cold", lambda: tick(off, 1.25, two_zone=True, room=15.0), null=True)
+    expired = co.pump_signals.MODE_SOURCE_EXPIRED
+    show("e880fd3537006726", "steady_writes_3_ticks", lambda: registry_writes("sensor", 3))
+    show("e880fd3537006726", "expired_3_ticks", lambda: registry_writes(expired, 3))
+    show("e880fd3537006726", "expired_1_tick", lambda: registry_writes(expired, 1), null=True)
+    show("420bcb8597761025", "hz_max_50.06_no_entity_max", lambda: freq_written(50.06))
+    show("420bcb8597761025", "hz_max_50.0_no_entity_max", lambda: freq_written(50.0), null=True)
+    show("466c95cb8978ea1d", "write_entity_None", lambda: valve(None))
+    show("466c95cb8978ea1d", "write_entity_empty", lambda: valve(""))
+    show("466c95cb8978ea1d", "write_entity_number.valve", lambda: valve("number.valve"), null=True)
+
+
+if __name__ == "__main__":
+    main()
diff --git a/dev/audit/rounds/round11/D3/pins-actuation/run.sh b/dev/audit/rounds/round11/D3/pins-actuation/run.sh
new file mode 100755
index 0000000000..296b608c9a
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-actuation/run.sh
@@ -0,0 +1,11 @@
+#!/bin/bash
+# R11-D3-PINS-actuation mutation proof: the spec beside this file through the tracked mutant driver.
+# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-actuation/run.sh
+# Every spec entry is one wave finding's one-line patch (D3 wave judge, a826f55f8c), re-located at
+# main by its text inside the finding's enclosing function, its `old` widened by neighbouring lines
+# until it occurs once; mutant_run.py runs its NULL mutant first. A KILLED line is a pin failing under
+# the patch; the NULL line SURVIVED is tests/guard_pins.py passing on the unedited tree.
+set -u
+here=dev/audit/rounds/round11/D3/pins-actuation
+python3 tools/audit/seat/mutant_run.py --spec "$here/guard_pins.json" \
+  --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"
diff --git a/dev/programme/delivery/4041.md b/dev/programme/delivery/4041.md
new file mode 100644
index 0000000000..f66d26d807
--- /dev/null
+++ b/dev/programme/delivery/4041.md
@@ -0,0 +1 @@
+- [#4041](https://github.com/tvofi/heatpump_optimizer/pull/4041) — **open**, R11-D3-PINS-actuation: D3 test pins for actuation (R11-D3-PINS-actuation)
diff --git a/tests/closures.json b/tests/closures.json
index 21baba1895..2212c75b00 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6285,6 +6285,8 @@
    "dev/audit/rounds/round11/D3/harvest/summarise.py",
    "dev/audit/rounds/round11/D3/judge-retake/gate/chain.sh",
    "dev/audit/rounds/round11/D3/judge-retake/gate/retake.py",
+   "dev/audit/rounds/round11/D3/pins-actuation/port_probes.py",
+   "dev/audit/rounds/round11/D3/pins-actuation/run.sh",
    "dev/audit/rounds/round11/D3/pins-fabric/run.sh",
    "dev/audit/rounds/round11/D3/pins-plant/run.sh",
    "dev/audit/rounds/round11/D3/pins-solver/run.sh",
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 85a1b036d6..93c21d22f3 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -4902,6 +4902,315 @@ def _sysid_noise_pins() -> dict[str, bool]:
     return out
 
 
+# --------------------------------------------------------------------------
+# R11-D3-PINS-actuation: the D3 wave's surviving mutants of coordinator.py's
+# actuation seam (#3755, ADR-011): the circulation pumps, the flue-probe
+# override, the guard's floor hold, the immersion margin, the hot-water rise
+# bound, outage recovery, the open-loop seed, the mode notice and shutdown.
+# Each pin drives the production method at the input the judge's probe moved
+# on and asserts the unpatched outcome; the key in each name is the mutant's,
+# and tests/mutation_ledger/killed_by/ holds its row. The wrapper is the
+# cycle-reporting pins' _crp_safe, the coordinator their _crp_coord.
+
+_ACT_T0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
+_ACT_NOON = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
+_ACT_ON_4_7 = [1.0 if 4 <= i < 8 else 0.0 for i in range(96)]
+_ACT_OFF = [0.0] * 96
+
+
+def _act_calls(coord):
+    return [(svc, (data or {}).get("entity_id"))
+            for dom, svc, data in coord.hass.services.calls if dom == "homeassistant"]
+
+
+def _act_space_tick(schedule, elapsed_h, *, two_zone=False, room=21.4, upper=None, lower=None):
+    """One _async_drive_pumps tick ``elapsed_h`` after a plan stamped at T0,
+    the space pump present and off; the pump service calls it made."""
+    states = {"sensor.indoor": FakeState(str(room)), "sensor.outdoor": FakeState("5.0"),
+              "switch.space": FakeState("off")}
+    extra = {"space_circulation_pump_entity": "switch.space", "dhw_tank_volume": 180.0}
+    if two_zone:
+        extra.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
+    coord = _crp_coord(states, **extra)
+    coord._plan_is_stale = lambda: False
+    try:
+        dt_util.freeze(_ACT_T0)
+        coord._optimization_result = SimpleNamespace(
+            timestamps=[dt_util.now()], power_schedule=list(schedule), dhw_power_schedule=[])
+        dt_util.freeze(_ACT_T0 + timedelta(hours=elapsed_h))
+        coord._current_state = replace(
+            coord._current_state, room_temperature=room, outdoor_temperature=5.0,
+            upper_floor_temperature=room if upper is None else upper,
+            lower_floor_temperature=room if lower is None else lower)
+        asyncio.run(coord._async_drive_pumps())
+    finally:
+        dt_util.freeze(None)
+    return _act_calls(coord)
+
+
+_ACT_SPACE_ON = [("turn_on", "switch.space")]
+
+
+def _act_pin_cd1d099e():
+    """1.25 h into a plan that heats steps 4-7 is step 5: the pump runs, where
+    step 0 (an index never walked) and a plan that never heats leave it off."""
+    return (_act_space_tick(_ACT_ON_4_7, 1.25) == _ACT_SPACE_ON
+            and _act_space_tick(_ACT_OFF, 1.25) != _ACT_SPACE_ON)
+
+
+def _act_pin_47350804():
+    """1.5 h in is step 6, still inside the heated steps; 0.1 h in is step 0."""
+    return (_act_space_tick(_ACT_ON_4_7, 1.5) == _ACT_SPACE_ON
+            and _act_space_tick(_ACT_ON_4_7, 0.1) != _ACT_SPACE_ON)
+
+
+def _act_pin_ad8a02e5():
+    """A two-zone house runs the space pump for a cold upper or lower floor
+    with the room warm and the plan idle; warm floors leave it off."""
+    return (_act_space_tick(_ACT_OFF, 1.25, two_zone=True, upper=15.0) == _ACT_SPACE_ON
+            and _act_space_tick(_ACT_OFF, 1.25, two_zone=True, lower=15.0) == _ACT_SPACE_ON
+            and _act_space_tick(_ACT_OFF, 1.25, two_zone=True) != _ACT_SPACE_ON)
+
+
+def _act_vvc_tick(dhw_enabled):
+    states = {"sensor.indoor": FakeState("21.0"), "sensor.outdoor": FakeState("5.0"),
+              "switch.vvc": FakeState("off")}
+    coord = _crp_coord(states, vvc_pump_entity="switch.vvc", dhw_windows="06:00-08:30",
+                       dhw_enabled=dhw_enabled, dhw_schedule_enabled=True)
+    coord._mode = "auto"
+    with mock.patch.object(coordinator_mod.dt_util, "now", lambda: _ACT_NOON):
+        asyncio.run(coord._async_drive_pumps())
+    return _act_calls(coord)
+
+
+def _act_pin_20f57d1e():
+    """Hot water disabled with windows configured: at noon, outside every
+    window, the VVC loop is switched on, not scheduled off."""
+    return _act_vvc_tick(False) == [("turn_on", "switch.vvc")]
+
+
+def _act_flue(value, *, at=None, minutes_old=0.0):
+    """The override's verdict for one flue-probe state read at ``at``."""
+    from heatpump_optimizer.inputs import InputReader
+    now = at or _ACT_NOON
+    states = {}
+    if value is not None:
+        states["sensor.flue"] = FakeState(
+            value, unit="°C", last_updated=_ACT_NOON - timedelta(minutes=minutes_old))
+    coord = _crp_coord(states, external_heat_entity="sensor.flue")
+    reader = InputReader(coord.hass, coord._config, enabled=True, scale=1.0, now=lambda: now)
+    return coord._external_heat_override(reader)
+
+
+def _act_pin_218ac218():
+    """The flue probe reads a fire strictly above 30.0 °C."""
+    return (_act_flue("30.0") is False and _act_flue("30.1") is True
+            and _act_flue("29.9") is False)
+
+
+def _act_stale_warnings(cycles=4):
+    """A flue probe silent for 120 min, read over ``cycles`` five-minute-apart
+    cycles on one coordinator: (verdicts, warnings logged)."""
+    from heatpump_optimizer.inputs import InputReader
+    states = {"sensor.flue": FakeState("400", unit="°C",
+                                       last_updated=_ACT_NOON - timedelta(minutes=120))}
+    coord = _crp_coord(states, external_heat_entity="sensor.flue")
+    warned, verdicts = [], []
+    with mock.patch.object(coordinator_mod._LOGGER, "warning", lambda *a, **k: warned.append(a)):
+        for i in range(cycles):
+            now = _ACT_NOON + timedelta(minutes=5 * i)
+            reader = InputReader(coord.hass, coord._config, enabled=True, scale=1.0, now=lambda n=now: n)
+            verdicts.append(coord._external_heat_override(reader))
+    return verdicts, len(warned)
+
+
+def _act_pin_bcf29016():
+    """A stale flue probe is ignored, and said so once."""
+    verdicts, warned = _act_stale_warnings()
+    return verdicts == [None] * 4 and warned == 1
+
+
+def _act_pin_375376c4():
+    """The stale-probe warning is once per outage, not once per cycle: four
+    cycles of the same silence log one line, and a fresh probe none."""
+    _verdicts, warned = _act_stale_warnings()
+    return warned == 1
+
+
+def _act_pin_2699efc0():
+    """An implausible flue number (-127 °C, 1500 °C) is no reading, not a
+    fire; a word the probe states (on) still is."""
+    return (_act_flue("-127") is None and _act_flue("1500") is None
+            and _act_flue("on") is True)
+
+
+def _act_hold(*, dhw_enabled=False, dhw_temp=55.0, dhw_min=45.0, two_zone=False,
+              room=21.0, upper=21.0, lower=21.0, min_temp=17.0):
+    """_guard_floor_hold's verdict for one state on a live coordinator."""
+    coord = _crp_coord()
+    coord._thermal_params = dataclasses.replace(
+        coord._thermal_params, dhw_enabled=dhw_enabled, dhw_min_temp=dhw_min,
+        two_zone_enabled=two_zone)
+    coord._current_state = dataclasses.replace(
+        coord._current_state, dhw_temperature=dhw_temp, room_temperature=room,
+        upper_floor_temperature=upper, lower_floor_temperature=lower)
+    coord._opt_config.min_temp = min_temp
+    return bool(coord._guard_floor_hold())
+
+
+def _act_pin_4410da4e():
+    """A cold tank holds the floor only where hot water is enabled."""
+    return _act_hold(dhw_enabled=False, dhw_temp=40.0) is False
+
+
+def _act_pin_f11665aa():
+    """With hot water enabled, a tank below its minimum outranks the guard."""
+    return (_act_hold(dhw_enabled=True, dhw_temp=40.0) is True
+            and _act_hold(dhw_enabled=True, dhw_temp=55.0) is False)
+
+
+def _act_pin_9b72b944():
+    """In a two-zone house a breached upper floor outranks the guard with the
+    room warm; the same reading in a one-zone house does not."""
+    return (_act_hold(two_zone=True, upper=16.0) is True
+            and _act_hold(two_zone=False, upper=16.0) is False)
+
+
+def _act_pin_fd1cc23d():
+    """A room exactly at the comfort floor is not below it."""
+    return _act_hold(room=17.0, min_temp=17.0) is False and _act_hold(room=16.9, min_temp=17.0) is True
+
+
+def _act_margin(third):
+    """The immersion margin at noon with two events inside the window and
+    ``third`` (an ISO stamp) as the third."""
+    coord = _crp_coord(immersion_feedback_enabled=True)
+    coord._immersion_events = [(_ACT_NOON - timedelta(days=1)).isoformat(),
+                               (_ACT_NOON - timedelta(days=2)).isoformat(), third]
+    return float(coord._immersion_dhw_margin(_ACT_NOON))
+
+
+def _act_pin_c20f3463():
+    """An event an hour inside the 14-day window, stamped at UTC-5, counts at
+    its true instant (it reads five hours earlier, and outside, if its offset
+    were replaced by now's)."""
+    inside = _ACT_NOON - timedelta(days=14) + timedelta(hours=1)
+    return _act_margin(inside.astimezone(timezone(timedelta(hours=-5))).isoformat()) == 2.0
+
+
+def _act_pin_60f673da():
+    """An event exactly 14 days old is inside the window."""
+    return _act_margin((_ACT_NOON - timedelta(days=14)).isoformat()) == 2.0
+
+
+def _act_pin_1ee0ec89():
+    """The hot-water rise bound is the hot-water tank's: doubling its volume
+    halves it."""
+    small = _crp_coord(dhw_tank_volume=200.0)._max_pump_rise("dhw")
+    large = _crp_coord(dhw_tank_volume=400.0)._max_pump_rise("dhw")
+    return small is not None and large is not None and abs(small / large - 2.0) < 0.05
+
+
+def _act_pin_9cdf54d2():
+    """Outage recovery ends at its deadline: active a second before, not at it."""
+    coord = _crp_coord()
+    until = datetime(2026, 2, 1, 3, 0, tzinfo=timezone.utc)
+    coord._outage_recovery_until = until
+    return (coord._outage_recovery_active(until) is False
+            and coord._outage_recovery_active(until - timedelta(seconds=1)) is True)
+
+
+def _act_pin_7ffebcb5():
+    """A plan starting one full step (900 s) after now still seeds its first
+    value; 901 s ahead says nothing."""
+    start = _ACT_NOON
+    plan = SimpleNamespace(timestamps=[start + timedelta(minutes=15 * i) for i in range(4)],
+                           tank_temp=[42.0, 43.0, 44.0, 45.0])
+    seed = coordinator_mod._open_loop_plan_value
+    return (seed(plan, "tank_temp", start - timedelta(seconds=900)) == 42.0
+            and seed(plan, "tank_temp", start - timedelta(seconds=901)) is None)
+
+
+def _act_pin_e880fd35():
+    """An unchanged mode-source verdict touches the repair registry on no
+    tick; the change to expired raises the notice once."""
+    coord = _crp_coord()
+    touched = []
+    with mock.patch.object(coordinator_mod.ir, "async_delete_issue",
+                           lambda *a, **k: touched.append("delete")), \
+            mock.patch.object(coordinator_mod, "_create_issue",
+                              lambda *a, **k: touched.append("create")):
+        coord._pump_signals = SimpleNamespace(mode_source="sensor")
+        for _ in range(3):
+            coord._check_pump_mode_expired()
+        steady = list(touched)
+        coord._pump_signals = SimpleNamespace(
+            mode_source=coordinator_mod.pump_signals.MODE_SOURCE_EXPIRED)
+        coord._check_pump_mode_expired()
+        coord._check_pump_mode_expired()
+    return steady == [] and touched == ["create"]
+
+
+def _act_shutdown(task_seconds):
+    """async_shutdown on a live coordinator holding one background task that
+    sleeps ``task_seconds``, the 5 s cap scaled to 0.2 s: (task done after
+    shutdown, cap warnings logged)."""
+    coord = _crp_coord({"sensor.indoor": FakeState("21.0"), "sensor.outdoor": FakeState("-3.0")})
+    real_wait = asyncio.wait
+    warned = []
+
+    async def capped(fs, timeout=None, **kw):
+        return await real_wait(fs, timeout=None if timeout is None else timeout / 25.0, **kw)
+
+    async def go():
+        task = asyncio.get_running_loop().create_task(asyncio.sleep(task_seconds))
+        coord._background_tasks.add(task)
+        await coordinator_mod.HeatPumpOptimizerCoordinator.async_shutdown(coord)
+        done = task.done()
+        task.cancel()
+        return done
+
+    with mock.patch.object(coordinator_mod.asyncio, "wait", capped), \
+            mock.patch.object(coordinator_mod._LOGGER, "warning", lambda *a, **k: warned.append(a)):
+        done = asyncio.run(go())
+    return done, sum("did not finish" in str(a[0]) for a in warned)
+
+
+def _act_pin_94285425():
+    """Shutdown awaits a pending background task that finishes inside the cap."""
+    return _act_shutdown(0.02) == (True, 0)
+
+
+def _act_pin_69b933a6():
+    """A background task still running at the cap is reported once."""
+    return _act_shutdown(5.0) == (False, 1)
+
+
+def _act_actuation_pins() -> dict[str, bool]:
+    return {
+        "cd1d099e space pump follows the plan step it is in": _crp_safe(_act_pin_cd1d099e),
+        "47350804 plan step index is the elapsed share of the plan": _crp_safe(_act_pin_47350804),
+        "ad8a02e5 two-zone cold floor runs the space pump": _crp_safe(_act_pin_ad8a02e5),
+        "20f57d1e VVC left on with hot water disabled": _crp_safe(_act_pin_20f57d1e),
+        "2699efc0 implausible flue number is no reading": _crp_safe(_act_pin_2699efc0),
+        "f11665aa cold tank outranks the guard": _crp_safe(_act_pin_f11665aa),
+        "9b72b944 breached zone floor outranks the guard": _crp_safe(_act_pin_9b72b944),
+        "1ee0ec89 hot-water rise bound is the hot-water tank's": _crp_safe(_act_pin_1ee0ec89),
+        "94285425 shutdown awaits a pending background task": _crp_safe(_act_pin_94285425),
+        "e880fd35 unchanged mode source leaves the registry alone": _crp_safe(_act_pin_e880fd35),
+        "218ac218 flue probe at exactly 30.0 C is no fire": _crp_safe(_act_pin_218ac218),
+        "bcf29016 stale flue probe ignored and warned": _crp_safe(_act_pin_bcf29016),
+        "375376c4 stale flue warning once per outage": _crp_safe(_act_pin_375376c4),
+        "4410da4e cold tank holds only with hot water enabled": _crp_safe(_act_pin_4410da4e),
+        "fd1cc23d room at the floor is not below it": _crp_safe(_act_pin_fd1cc23d),
+        "c20f3463 immersion event counted at its true instant": _crp_safe(_act_pin_c20f3463),
+        "60f673da immersion event exactly 14 days old counts": _crp_safe(_act_pin_60f673da),
+        "9cdf54d2 outage recovery ends at its deadline": _crp_safe(_act_pin_9cdf54d2),
+        "69b933a6 wedged background task reported at the cap": _crp_safe(_act_pin_69b933a6),
+        "7ffebcb5 plan one step ahead seeds its first value": _crp_safe(_act_pin_7ffebcb5),
+    }
+
+
 def main() -> int:
     R = Results("Guard pins (#805 non-coordinator)")
     R.check(
@@ -4992,6 +5301,8 @@ def main() -> int:
         R.check(f"R11-D3-PINS-solver {name}", ok)
     for name, ok in _sysid_noise_pins().items():
         R.check(f"R11-SEAM-learners D2-s3-10 {name}", ok)
+    for name, ok in _act_actuation_pins().items():
+        R.check(f"R11-D3-PINS-actuation {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json
index e5fb60d71f..3bd82c1122 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.BOOLOP.a550a1f3.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps BOOLOP a550a1f3",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/guard_pins.py",
   "old": "            scheduled = params.dhw_enabled and params.dhw_windows_active",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`scheduled = params.dhw_enabled or params.dhw_windows_active`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`scheduled = params.dhw_enabled or params.dhw_windows_active`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.7ca4fcf9.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.7ca4fcf9.json
new file mode 100644
index 0000000000..a625d0acd0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.7ca4fcf9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps CLAMP_DROP 7ca4fcf9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    idx = int(max(0.0, since0 / 3600.0 / dt_hours))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`idx = int((0.0))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.8817ad76.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.8817ad76.json
new file mode 100644
index 0000000000..c4e9d76d02
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.8817ad76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps GUARD_OFF 8817ad76",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if params.two_zone_enabled:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.b53f4395.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.b53f4395.json
new file mode 100644
index 0000000000..602640eec5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.GUARD_OFF.b53f4395.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps GUARD_OFF b53f4395",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if result.timestamps:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._check_pump_mode_expired.GUARD_OFF.b4b3f22e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._check_pump_mode_expired.GUARD_OFF.b4b3f22e.json
new file mode 100644
index 0000000000..94f15f89c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._check_pump_mode_expired.GUARD_OFF.b4b3f22e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._check_pump_mode_expired GUARD_OFF b4b3f22e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if expired == self._pump_mode_expired_notice:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
index e227f32cde..214843d603 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency CLAMP_DROP 7573e9fc",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`target = on_entity_grid(self.hass, entity_id, float((target)))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`target = on_entity_grid(self.hass, entity_id, float((target)))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
new file mode 100644
index 0000000000..57b847d5fb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override CMP_BOUND 03186ecd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return probe.value > 30.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return probe.value >= 30.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.064737cf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.064737cf.json
new file mode 100644
index 0000000000..2300a30f21
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.064737cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override GUARD_OFF 064737cf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if probe.problem != \"not_numeric\":",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.d011a381.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.d011a381.json
new file mode 100644
index 0000000000..2e491f63cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.d011a381.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override GUARD_OFF d011a381",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if probe.stale:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
new file mode 100644
index 0000000000..051b3f830f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 440ee7e3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return None",
+  "reason": "Recorded by `mutation_table.py --anchor`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.BOOLOP.4b51e9f6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.BOOLOP.4b51e9f6.json
new file mode 100644
index 0000000000..c9c81c366a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.BOOLOP.4b51e9f6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold BOOLOP 4b51e9f6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if params.dhw_enabled or state.dhw_temperature < params.dhw_min_temp:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.dd8037c4.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.dd8037c4.json
new file mode 100644
index 0000000000..e47ceeabdf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.dd8037c4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold CMP_BOUND dd8037c4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return any(t is not None and float(t) < floor for t in temps)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return any(t is not None and float(t) <= floor for t in temps)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.4b51e9f6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.4b51e9f6.json
new file mode 100644
index 0000000000..727d1038e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.4b51e9f6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold GUARD_OFF 4b51e9f6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.688eecbd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.688eecbd.json
new file mode 100644
index 0000000000..e067f43116
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.GUARD_OFF.688eecbd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold GUARD_OFF 688eecbd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.two_zone_enabled:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.BOOLOP.1c74edf7.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.BOOLOP.1c74edf7.json
new file mode 100644
index 0000000000..ad51efcb53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.BOOLOP.1c74edf7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._immersion_dhw_margin BOOLOP 1c74edf7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if when.tzinfo is None and now.tzinfo is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if when.tzinfo is None or now.tzinfo is not None:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.CMP_BOUND.0c70935f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.CMP_BOUND.0c70935f.json
new file mode 100644
index 0000000000..21703376e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._immersion_dhw_margin.CMP_BOUND.0c70935f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._immersion_dhw_margin CMP_BOUND 0c70935f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if when >= cutoff:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if when > cutoff:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.66a521ab.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.66a521ab.json
new file mode 100644
index 0000000000..974ea5be66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.66a521ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._max_pump_rise GUARD_OFF 66a521ab",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if tank == \"dhw\":",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.9f0fd699.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.9f0fd699.json
new file mode 100644
index 0000000000..4c317bd8e1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.GUARD_OFF.9f0fd699.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._max_pump_rise GUARD_OFF 9f0fd699",
+  "killed_by": "tests/cycle_lane.py",
+  "old": "        if capacity <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/cycle_lane.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_recovery_active.CMP_BOUND.8274eedf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_recovery_active.CMP_BOUND.8274eedf.json
new file mode 100644
index 0000000000..a2d5cd6d32
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_recovery_active.CMP_BOUND.8274eedf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._outage_recovery_active CMP_BOUND 8274eedf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and utc_elapsed_seconds(self._outage_recovery_until, now) > 0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and utc_elapsed_seconds(self._outage_recovery_until, now) >= 0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.49b44a5c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.49b44a5c.json
new file mode 100644
index 0000000000..80788cec3a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.49b44a5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_shutdown GUARD_OFF 49b44a5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if pending:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.b6203558.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.b6203558.json
new file mode 100644
index 0000000000..64e845a7de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_shutdown.GUARD_OFF.b6203558.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_shutdown GUARD_OFF b6203558",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if still_pending:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_open_loop_plan_value.CMP_BOUND.57e31d9b.json b/tests/mutation_ledger/killed_by/coordinator.py/_open_loop_plan_value.CMP_BOUND.57e31d9b.json
new file mode 100644
index 0000000000..7925fa1365
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_open_loop_plan_value.CMP_BOUND.57e31d9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_open_loop_plan_value CMP_BOUND 57e31d9b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return float(trajectory[0]) if starts[0] - now_s <= 900.0 else None",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return float(trajectory[0]) if starts[0] - now_s < 900.0 else None`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
