# Review packet #4038
head: 08ea2f7480c9572564324ce0c0241df91cd7c6c5
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143878738660 success
arch-score / arch-score id=143876385188 success
budget-raise-gate / budget-raise-gate id=143876384823 success
cancel-superseded id=143869237409 success
codeql id=143876387278 skipped
codeql / Analyze (actions) id=143869729318 success
codeql / Analyze (javascript-typescript) id=143869729409 success
codeql / Analyze (python) id=143869729413 success
gate id=143940396426 success
governance id=143876386303 skipped
governance / env-matrix id=143869729357 success
governance / instrument-self-tests id=143869729234 success
governance / policy-docs id=143869729301 success
governance / record id=143869731866 skipped
governance / wave-script id=143869729260 success
hassfest id=143876386957 skipped
hassfest / hassfest id=143869729302 success
kernel-points id=143876387225 skipped
pr-contract id=143887881257 skipped
pr-contract / pr-contract id=143937908200 success
prelude id=143869237860 success
sweep-self id=143942022705 skipped
tests id=143876386930 skipped
tests / arch-instrument id=143876324530 success
tests / briefs id=143869729309 success
tests / browser id=143876324506 success
tests / ci-ratchet id=143923406464 skipped
tests / claims-autofix id=143899329253 skipped
tests / closure-scope id=143869729284 success
tests / closures id=143876324654 success
tests / closures-autofix id=143912193368 skipped
tests / coverage id=143876324512 success
tests / coverage-ratchet id=143923403495 success
tests / fast (3.14, 1/3) id=143876324562 success
tests / fast (3.14, 2/3) id=143876324620 success
tests / fast (3.14, 3/3) id=143876324565 success
tests / graders-head-copy id=143923403627 success
tests / lane-proofs id=143923403594 success
tests / mutation id=143869729264 success
tests / mutation-autofix id=143878347237 skipped
tests / mutation-pins id=143878345883 skipped
tests / nightly-ha id=143876327496 skipped
tests / nightly-status id=143869729228 failure
tests / replay id=143876326772 skipped
tests / typing id=143876324491 success
validate id=143876387180 skipped
validate / validate-hacs id=143869729092 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item d80c2c60: dismissed:a harness setting outside this repository, not a repository rule.
NOTE body item 715b30e9: dismissed:the cloud environment's network policy, owned by the environment, not this repository.
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/mutation_table.py
             `tests/mutation_table.py` is in the tree at this head
  ok         gh api repos/tvofi/heatpump_optimizer/actions/jobs/<id>/logs
             gh api: every long flag accepted
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head

FIGURES: 4 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
new file mode 100644
index 0000000000..0e1713d3b2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 440ee7e3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return None",
+  "reason": "Recorded by `mutation_table.py --anchor`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_forecast.GUARD_OFF.4fdd8846.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_forecast.GUARD_OFF.4fdd8846.json
new file mode 100644
index 0000000000..26f4f1d083
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_forecast.GUARD_OFF.4fdd8846.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast GUARD_OFF 4fdd8846",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self._pv_production is not None and len(production):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.CMP_BOUND.e00915fb.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.CMP_BOUND.e00915fb.json
new file mode 100644
index 0000000000..11f498b54c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.CMP_BOUND.e00915fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._track_curve_comfort CMP_BOUND e00915fb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if margin < 0.0 and self._curve_learner.bias < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CMP_BOUND.b65ba388.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CMP_BOUND.b65ba388.json
new file mode 100644
index 0000000000..dff97e8db3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CMP_BOUND.b65ba388.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CMP_BOUND b65ba388",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if typical_heat_loss > 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if typical_heat_loss >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
new file mode 100644
index 0000000000..5bdb8de8b4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND dd84d80c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if steps > 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
new file mode 100644
index 0000000000..12706f06fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 6428a6b2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                        drawn_safe = np.where(drawn > 0.0, drawn, 1.0)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`drawn_safe = np.where(drawn >= 0.0, drawn, 1.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_tank_heat_loss_coefficient.GUARD_OFF.0486e863.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_tank_heat_loss_coefficient.GUARD_OFF.0486e863.json
new file mode 100644
index 0000000000..ea1f44b7a9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_tank_heat_loss_coefficient.GUARD_OFF.0486e863.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.buffer_tank_heat_loss_coefficient GUARD_OFF 0486e863",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if cached is not None and cached[0] == key:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_delivery.CMP_BOUND.4f3bbbac.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_delivery.CMP_BOUND.4f3bbbac.json
new file mode 100644
index 0000000000..fa6d7eb920
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_delivery.CMP_BOUND.4f3bbbac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 4f3bbbac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif delivered <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif delivered < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._build_dhw_requirements.GUARD_OFF.d5301036.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._build_dhw_requirements.GUARD_OFF.d5301036.json
new file mode 100644
index 0000000000..0595d7ab7b
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._build_dhw_requirements.GUARD_OFF.d5301036.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements GUARD_OFF d5301036",
+  "old": "        if blocked:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. The first `if blocked:` only routes a blocked channel through the forced-off door that steers the LP, greedy and repair planners. The same method's second `if blocked:` (anchor d5301036#2, killed by tests/features.py in the ledger) then zeroes the schedule after every path that can add energy, the force-on pin overlay included. A digest of all 14 DhwPlan fields, the returned requirement array and the planner's and optimizer's plain-valued attributes, for blocked 12 h horizons from 20, 45 and 60 C tanks, was identical under the mutant (mutant_run.py NULL SURVIVED, mutant SURVIVED).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.b8ab8111.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.b8ab8111.json
new file mode 100644
index 0000000000..3f8a93eb4c
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.b8ab8111.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings GUARD_OFF b8ab8111",
+  "old": "                if temp <= everyday:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Without the break, the coast-down loop runs on and writes `lp_max_temp[m] = max(lp_max_temp[m], temp)` with `temp <= everyday`. `lp_max_temp` is `max_temp.copy()`, and every `max_temp` entry is at least `everyday`: it starts at `charge_max_temp` (== everyday) and is only ever raised, to `boost_top` or to `min(boost_top, need)` where `need > everyday`. `temp = decay * temp + gain`, with `_tank_decay` clipping decay to [0, 1] and gain >= 0, so the sequence moves monotonically toward its fixed point and never climbs back above `everyday` once it is at or below it. Every max() after the break would therefore return the stored entry.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json
new file mode 100644
index 0000000000..34528d72d4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND bafde796",
+  "old": "        if pv_surplus.size < n_steps:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. `pv_surplus.size <= n_steps` differs only at size == n_steps, where the branch concatenates `np.zeros(0)`: the same values in the same float dtype (`np.asarray(..., dtype=float)` two lines up). The one difference is that `self._pv_surplus` becomes a copy instead of a slice of the caller's array, so a value read through it differs only if the caller writes its own array during the solve.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sensor.py/CurrentSetpointSensor.extra_state_attributes.RETURN_DEL.fc97300a.json b/tests/mutation_ledger/survivor_triage/sensor.py/CurrentSetpointSensor.extra_state_attributes.RETURN_DEL.fc97300a.json
new file mode 100644
index 0000000000..088e84ef1f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sensor.py/CurrentSetpointSensor.extra_state_attributes.RETURN_DEL.fc97300a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:CurrentSetpointSensor.extra_state_attributes RETURN_DEL fc97300a",
+  "old": "        return {}",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. With no coordinator data, the property returns None instead of {}. Home Assistant reads it only through `if extra_state_attributes := self.extra_state_attributes: attr |= ...` (Entity, homeassistant 2026.11.3 in /opt/hpo/venv-ha), where both values are falsy and both write no attributes. The only in-package read of a parent's `extra_state_attributes` is SpaceHeatingPlanSensor's, through `_PlanSensorBase`, not this class.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sensor.py/OutdoorTempSensor.native_value.RETURN_DEL.d7923b87.json b/tests/mutation_ledger/survivor_triage/sensor.py/OutdoorTempSensor.native_value.RETURN_DEL.d7923b87.json
new file mode 100644
index 0000000000..db56842f89
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sensor.py/OutdoorTempSensor.native_value.RETURN_DEL.d7923b87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:OutdoorTempSensor.native_value RETURN_DEL d7923b87",
+  "old": "        return None",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. The deleted statement is the property's final `return None`. Without it, control falls off the end of the function, which returns None too.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel._simulate_step_two_zone.CMP_BOUND.5b813303.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel._simulate_step_two_zone.CMP_BOUND.5b813303.json
new file mode 100644
index 0000000000..6b4f55d7e5
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel._simulate_step_two_zone.CMP_BOUND.5b813303.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone CMP_BOUND 5b813303",
+  "old": "            if dT_wood > dT_wood_cap:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. `dT_wood >= dT_wood_cap` differs only at equality, where the branch writes `(dT_wood - dT_wood_cap) * C_w`, which is 0.0, to `_step_wood_refused`. The same method has already reset that attribute to 0.0 unconditionally after the throttled/else block, before the `if two_tank and wood_temp is not None:` branch that holds this line. It also writes `dT_wood = dT_wood_cap`, the value `dT_wood` already holds.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
new file mode 100644
index 0000000000..99e7abb240
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 8291ce8c",
+  "old": "                                / max(dt, 1e-6)",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Dropping `max(dt, 1e-6)` from the heat-pump side's availability bound (`avail_hp`) changes the arithmetic only for a sub-step shorter than 1e-6 h. At dt = 0 the mutant's 0/0 NaN reaches only `delivered`. There the selectors `drawn > delivered` and `delivered <= 0` both read False, so no scaling and no zeroing happen. The original also leaves deliveries unscaled whenever the store can back them, and every state increment is multiplied by dt = 0, so the trajectories are identical. The scalar twin `_valve_two_zone_delivery` keeps the clamp, so a separation needs a bitwise batch/scalar parity run at 0 < dt < 1e-6 h with the buffer within C_buf*1e-6*drawn of its floor. Parity probes at dt_hours 1e-7..1e-9 with buffer offsets 0..1e-3 K on a two-tank valved house (tests/profiles house, MODE_MANUAL) stayed bitwise equal under the mutant: no killing input was found.",
+  "verdict": "gap"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4038.md b/dev/programme/delivery/4038.md
new file mode 100644
index 0000000000..88a9ba4793
--- /dev/null
+++ b/dev/programme/delivery/4038.md
@@ -0,0 +1 @@
+- [#4038](https://github.com/tvofi/heatpump_optimizer/pull/4038) — **open**, tests: pin the D3 mutant survivors (R11-D3-MUTANT-SURVIVORS) (R11-D3-MUTANT-SURVIVORS)
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 85a1b036d6..0159630aa5 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -4902,6 +4902,164 @@ def _sysid_noise_pins() -> dict[str, bool]:
     return out
 
 
+# >>> R11-D3-mutant-survivors
+# Killing checks for the unpinned sites the 2026-12-02 nightly mutation-ledger shards reported
+# alive in optimizer.py, coordinator.py and thermal_model.py. Each pin names the
+# ledger anchor's hash it kills and holds its own null arm: the input one step off the boundary.
+
+
+def _msv_reduction(outdoor_c):
+    """_analyze_forecast_trajectory's solar reduction at a flat outdoor temperature, 12 h of 600 W/m2."""
+    n = 48
+    return _svc_opt()._analyze_forecast_trajectory(
+        np.full(n, 600.0), np.zeros(n), np.zeros(n), np.full(n, outdoor_c), 0.25)["solar_reduction_factor"]
+
+
+def _pin_msv_b65ba388():
+    """_analyze_forecast_trajectory: no heat loss (outdoor at target) earns no solar reduction; 10 K colder does (b65ba388)."""
+    return _msv_reduction(21.0) == 1.0 and _msv_reduction(11.0) < 1.0
+
+
+def _msv_cap_breach(bounds):
+    """_publish_breach_reports' power-cap breach for a flat 21 C plan judged against ``bounds``."""
+    o = _svc_opt()
+    res = SimpleNamespace(sensor_trajectory=lambda two_zone: [21.0] * 5,
+                          dhw_temp_trajectory=[], predictive_info={})
+    o._publish_breach_reports(res, np.full(4, 1.0), False, False, 4, bounds)
+    return res.predictive_info["power_cap_breach_c"]
+
+
+def _pin_msv_dd84d80c():
+    """_publish_breach_reports: no floor bounds to judge publish a 0 breach, not a max over nothing (dd84d80c)."""
+    return _msv_cap_breach(np.zeros(0)) == 0.0 and _msv_cap_breach(np.full(4, 22.0)) == 1.0
+
+
+class _MsvOverrideHost:
+    """The coordinator's external-heat override on a host carrying only the flag it writes."""
+
+    def __init__(self):
+        import heatpump_optimizer.coordinator as coordinator_mod
+        self._override = coordinator_mod.HeatPumpOptimizerCoordinator._external_heat_override
+        self._external_probe_stale_warned = False
+
+    def read(self, probe):
+        return self._override(self, SimpleNamespace(read=lambda key: probe))
+
+
+def _msv_probe(value):
+    return _MsvOverrideHost().read(SimpleNamespace(ok=True, value=value, stale=False, problem=None))
+
+
+def _pin_msv_03186ecd():
+    """_external_heat_override: a flue probe at exactly 30 C is no fire, above it is, a hot one returns True (03186ecd)."""
+    return _msv_probe(30.0) is False and _msv_probe(30.5) is True and _msv_probe(60.0) is True
+
+
+def _pin_msv_440ee7e3():
+    """_external_heat_override: a stale probe is ignored and warned about once per outage, not once per cycle (440ee7e3)."""
+    host = _MsvOverrideHost()
+    probe = SimpleNamespace(ok=False, value=None, stale=True, problem="stale", entity_id="sensor.flue",
+                            age_minutes=90.0, max_age_minutes=60.0)
+    out = []
+    levels = _lrn_logged("has not reported", lambda: out.extend([host.read(probe), host.read(probe)]))
+    return out == [None, None] and levels == ["WARNING"]
+
+
+def _pin_msv_e00915fb():
+    """_track_curve_comfort: a miss with no bias applied leaves the comfortable-day count; a zone on the floor resets a -1 K bias (e00915fb)."""
+    return _lrn_curve(-0.3, 0.0) == (0.0, 5, 0) and _lrn_curve(0.0, -1.0) == (0.0, 0, 1)
+
+
+def _msv_pv_surplus(meter_kw):
+    """_pv_forecast's first two surplus steps at night, 0.5 kW house load, the inverter meter reading ``meter_kw``."""
+    import heatpump_optimizer.coordinator as coordinator_mod
+    cfg = coordinator_mod.pv_model.PVConfig(enabled=True, peak_kw=5.0)
+    host = SimpleNamespace(_pv_config=lambda: cfg, _pv_measured_production=lambda c: meter_kw,
+                           _baseline_house_load=lambda n: np.full(n, 0.5),
+                           _opt_config=SimpleNamespace(dt_hours=0.25))
+    surplus, _ = coordinator_mod.HeatPumpOptimizerCoordinator._pv_forecast(host, np.zeros(8), 8)
+    return float(surplus[0]), float(surplus[1])
+
+
+def _pin_msv_4fdd8846():
+    """_pv_forecast: a metered 2 kW replaces the irradiance model's 0 for the current step only (4fdd8846)."""
+    metered, modelled = _msv_pv_surplus(2.0), _msv_pv_surplus(None)
+    return metered[0] > 0.0 and metered[1] == 0.0 and modelled == (0.0, 0.0)
+
+
+def _msv_valve_delivery(q_buf_loss, ext):
+    """_valve_two_zone_delivery's (q_rad, q_floor) from a 30 C buffer into 20.5/20 C zones, two tanks."""
+    import heatpump_optimizer.thermal_model as tm
+    state = tm.ThermalState(upper_floor_temperature=20.5, slab_temperature=20.0,
+                            buffer_tank_temperature=30.0, wood_tank_temperature=20.0)
+    out = tm._valve_two_zone_delivery(tm.ThermalParameters(), state, 0.0, ext, q_buf_loss, None, 0.0,
+                                      (1.0, 1.0), 0.25, True)
+    return out[0], out[1]
+
+
+def _pin_msv_4f3bbbac():
+    """_valve_two_zone_delivery: two tanks that can back nothing deliver exactly nothing; backed, they deliver (4f3bbbac)."""
+    starved, backed = _msv_valve_delivery(1e6, -1e6), _msv_valve_delivery(0.0, 0.0)
+    return starved == (0.0, 0.0) and backed[0] > 0.0 and backed[1] > 0.0
+
+
+def _pin_msv_0486e863():
+    """buffer_tank_heat_loss_coefficient: a repeated read is served from the memo; a new cooling rate recomputes (0486e863)."""
+    import heatpump_optimizer.thermal_model as tm
+    params, calls, real = ThermalParameters(), [], tm.buffer_cooling_rate_bounds
+    with mock.patch.object(tm, "buffer_cooling_rate_bounds", lambda v: (calls.append(v), real(v))[1]):
+        first, again = params.buffer_tank_heat_loss_coefficient, params.buffer_tank_heat_loss_coefficient
+        served = len(calls)
+        params.buffer_cooling_rate = params.buffer_cooling_rate * 1.1 + 0.001
+        moved = params.buffer_tank_heat_loss_coefficient
+    return served == 1 and len(calls) == 2 and first == again and moved != first
+
+
+def _msv_idle_lane_warns(buffer_c):
+    """Whether simulate_trajectory_batch on a valved two-zone house raises a floating-point warning, buffer at ``buffer_c``."""
+    import heatpump_optimizer.mixing_valve as mixing_valve
+    import heatpump_optimizer.thermal_model as tm
+    model = ThermalModel(ThermalParameters(
+        two_zone_enabled=True, buffer_tank_volume=200.0,
+        mixing_valve_mode=mixing_valve.MODE_MANUAL, mixing_valve_target=23.0))
+    n = 8
+    weather = tm.WeatherSeries(outdoor_temps=np.zeros(n), wind_speeds=np.zeros(n), precipitation=np.zeros(n),
+                               solar_radiation=np.zeros(n), humidity=np.full(n, 80.0),
+                               external_heat_kw=np.zeros(n))
+    state = ThermalState(room_temperature=21.0, slab_temperature=21.0, outdoor_temperature=0.0,
+                         upper_floor_temperature=21.0, lower_floor_temperature=21.0,
+                         buffer_tank_temperature=buffer_c)
+    with warnings.catch_warnings():
+        warnings.simplefilter("error", RuntimeWarning)
+        try:
+            out = model.simulate_trajectory_batch(state, np.zeros((2, n)), weather, dt_hours=0.25,
+                                                  step_hours=np.arange(n) * 0.25)
+        except RuntimeWarning:
+            return True
+    return not all(np.all(np.isfinite(out[k])) for k in ("room", "upper", "lower", "buffer"))
+
+
+def _pin_msv_6428a6b2():
+    """simulate_trajectory_batch: a valved lane whose emitters draw nothing divides by nothing and warns of nothing (6428a6b2)."""
+    return not _msv_idle_lane_warns(15.0) and not _msv_idle_lane_warns(45.0)
+
+
+def _msv_pins() -> dict[str, bool]:
+    pins = {
+        "b65ba388 no heat loss earns no solar reduction": _pin_msv_b65ba388,
+        "dd84d80c an empty floor-bound set breaches by 0": _pin_msv_dd84d80c,
+        "03186ecd a 30 C flue probe is not a fire": _pin_msv_03186ecd,
+        "440ee7e3 a stale probe warns once per outage": _pin_msv_440ee7e3,
+        "e00915fb a miss with no bias leaves the comfortable days": _pin_msv_e00915fb,
+        "4fdd8846 the inverter meter replaces the current PV step": _pin_msv_4fdd8846,
+        "4f3bbbac unbacked tanks deliver nothing": _pin_msv_4f3bbbac,
+        "0486e863 the buffer UA is memoised on its inputs": _pin_msv_0486e863,
+        "6428a6b2 an idle valved lane raises no floating-point warning": _pin_msv_6428a6b2,
+    }
+    return {name: _solver_safe(fn) for name, fn in pins.items()}
+# <<< R11-D3-mutant-survivors
+
+
 def main() -> int:
     R = Results("Guard pins (#805 non-coordinator)")
     R.check(
@@ -4992,6 +5150,8 @@ def main() -> int:
         R.check(f"R11-D3-PINS-solver {name}", ok)
     for name, ok in _sysid_noise_pins().items():
         R.check(f"R11-SEAM-learners D2-s3-10 {name}", ok)
+    for name, ok in _msv_pins().items():
+        R.check(f"R11-D3-mutant-survivors {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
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
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
new file mode 100644
index 0000000000..0e1713d3b2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.440ee7e3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 440ee7e3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return None",
+  "reason": "Recorded by `mutation_table.py --anchor`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_forecast.GUARD_OFF.4fdd8846.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_forecast.GUARD_OFF.4fdd8846.json
new file mode 100644
index 0000000000..26f4f1d083
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_forecast.GUARD_OFF.4fdd8846.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_forecast GUARD_OFF 4fdd8846",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self._pv_production is not None and len(production):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.CMP_BOUND.e00915fb.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.CMP_BOUND.e00915fb.json
new file mode 100644
index 0000000000..11f498b54c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._track_curve_comfort.CMP_BOUND.e00915fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._track_curve_comfort CMP_BOUND e00915fb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if margin <= 0.0 and self._curve_learner.bias < 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if margin < 0.0 and self._curve_learner.bias < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CMP_BOUND.b65ba388.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CMP_BOUND.b65ba388.json
new file mode 100644
index 0000000000..dff97e8db3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CMP_BOUND.b65ba388.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CMP_BOUND b65ba388",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if typical_heat_loss > 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if typical_heat_loss >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
new file mode 100644
index 0000000000..5bdb8de8b4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND dd84d80c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if steps > 0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
new file mode 100644
index 0000000000..12706f06fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 6428a6b2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                        drawn_safe = np.where(drawn > 0.0, drawn, 1.0)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`drawn_safe = np.where(drawn >= 0.0, drawn, 1.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_tank_heat_loss_coefficient.GUARD_OFF.0486e863.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_tank_heat_loss_coefficient.GUARD_OFF.0486e863.json
new file mode 100644
index 0000000000..ea1f44b7a9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_tank_heat_loss_coefficient.GUARD_OFF.0486e863.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.buffer_tank_heat_loss_coefficient GUARD_OFF 0486e863",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if cached is not None and cached[0] == key:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_delivery.CMP_BOUND.4f3bbbac.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_delivery.CMP_BOUND.4f3bbbac.json
new file mode 100644
index 0000000000..fa6d7eb920
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_delivery.CMP_BOUND.4f3bbbac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 4f3bbbac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif delivered <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`elif delivered < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._build_dhw_requirements.GUARD_OFF.d5301036.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._build_dhw_requirements.GUARD_OFF.d5301036.json
new file mode 100644
index 0000000000..0595d7ab7b
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._build_dhw_requirements.GUARD_OFF.d5301036.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements GUARD_OFF d5301036",
+  "old": "        if blocked:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. The first `if blocked:` only routes a blocked channel through the forced-off door that steers the LP, greedy and repair planners. The same method's second `if blocked:` (anchor d5301036#2, killed by tests/features.py in the ledger) then zeroes the schedule after every path that can add energy, the force-on pin overlay included. A digest of all 14 DhwPlan fields, the returned requirement array and the planner's and optimizer's plain-valued attributes, for blocked 12 h horizons from 20, 45 and 60 C tanks, was identical under the mutant (mutant_run.py NULL SURVIVED, mutant SURVIVED).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.b8ab8111.json b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.b8ab8111.json
new file mode 100644
index 0000000000..3f8a93eb4c
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/dhw_planner.py/DhwPlanner._dhw_legionella_ceilings.GUARD_OFF.b8ab8111.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings GUARD_OFF b8ab8111",
+  "old": "                if temp <= everyday:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Without the break, the coast-down loop runs on and writes `lp_max_temp[m] = max(lp_max_temp[m], temp)` with `temp <= everyday`. `lp_max_temp` is `max_temp.copy()`, and every `max_temp` entry is at least `everyday`: it starts at `charge_max_temp` (== everyday) and is only ever raised, to `boost_top` or to `min(boost_top, need)` where `need > everyday`. `temp = decay * temp + gain`, with `_tank_decay` clipping decay to [0, 1] and gain >= 0, so the sequence moves monotonically toward its fixed point and never climbs back above `everyday` once it is at or below it. Every max() after the break would therefore return the stored entry.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json
new file mode 100644
index 0000000000..34528d72d4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.bafde796.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND bafde796",
+  "old": "        if pv_surplus.size < n_steps:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. `pv_surplus.size <= n_steps` differs only at size == n_steps, where the branch concatenates `np.zeros(0)`: the same values in the same float dtype (`np.asarray(..., dtype=float)` two lines up). The one difference is that `self._pv_surplus` becomes a copy instead of a slice of the caller's array, so a value read through it differs only if the caller writes its own array during the solve.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sensor.py/CurrentSetpointSensor.extra_state_attributes.RETURN_DEL.fc97300a.json b/tests/mutation_ledger/survivor_triage/sensor.py/CurrentSetpointSensor.extra_state_attributes.RETURN_DEL.fc97300a.json
new file mode 100644
index 0000000000..088e84ef1f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sensor.py/CurrentSetpointSensor.extra_state_attributes.RETURN_DEL.fc97300a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:CurrentSetpointSensor.extra_state_attributes RETURN_DEL fc97300a",
+  "old": "        return {}",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. With no coordinator data, the property returns None instead of {}. Home Assistant reads it only through `if extra_state_attributes := self.extra_state_attributes: attr |= ...` (Entity, homeassistant 2026.11.3 in /opt/hpo/venv-ha), where both values are falsy and both write no attributes. The only in-package read of a parent's `extra_state_attributes` is SpaceHeatingPlanSensor's, through `_PlanSensorBase`, not this class.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sensor.py/OutdoorTempSensor.native_value.RETURN_DEL.d7923b87.json b/tests/mutation_ledger/survivor_triage/sensor.py/OutdoorTempSensor.native_value.RETURN_DEL.d7923b87.json
new file mode 100644
index 0000000000..db56842f89
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sensor.py/OutdoorTempSensor.native_value.RETURN_DEL.d7923b87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:OutdoorTempSensor.native_value RETURN_DEL d7923b87",
+  "old": "        return None",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. The deleted statement is the property's final `return None`. Without it, control falls off the end of the function, which returns None too.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel._simulate_step_two_zone.CMP_BOUND.5b813303.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel._simulate_step_two_zone.CMP_BOUND.5b813303.json
new file mode 100644
index 0000000000..6b4f55d7e5
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel._simulate_step_two_zone.CMP_BOUND.5b813303.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone CMP_BOUND 5b813303",
+  "old": "            if dT_wood > dT_wood_cap:",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. `dT_wood >= dT_wood_cap` differs only at equality, where the branch writes `(dT_wood - dT_wood_cap) * C_w`, which is 0.0, to `_step_wood_refused`. The same method has already reset that attribute to 0.0 unconditionally after the throttled/else block, before the `if two_tank and wood_temp is not None:` branch that holds this line. It also writes `dT_wood = dT_wood_cap`, the value `dT_wood` already holds.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
new file mode 100644
index 0000000000..99e7abb240
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 8291ce8c",
+  "old": "                                / max(dt, 1e-6)",
+  "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Dropping `max(dt, 1e-6)` from the heat-pump side's availability bound (`avail_hp`) changes the arithmetic only for a sub-step shorter than 1e-6 h. At dt = 0 the mutant's 0/0 NaN reaches only `delivered`. There the selectors `drawn > delivered` and `delivered <= 0` both read False, so no scaling and no zeroing happen. The original also leaves deliveries unscaled whenever the store can back them, and every state increment is multiplied by dt = 0, so the trajectories are identical. The scalar twin `_valve_two_zone_delivery` keeps the clamp, so a separation needs a bitwise batch/scalar parity run at 0 < dt < 1e-6 h with the buffer within C_buf*1e-6*drawn of its floor. Parity probes at dt_hours 1e-7..1e-9 with buffer offsets 0..1e-3 K on a two-tank valved house (tests/profiles house, MODE_MANUAL) stayed bitwise equal under the mutant: no killing input was found.",
+  "verdict": "gap"
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
