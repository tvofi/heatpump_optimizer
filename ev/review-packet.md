# Review packet #4173
head: 5c03be994f5f2ea2ab89aa35541499ef17ab92b8
base: c9ec8f16b572d8ba983ef8753a3cfea38d0cf562

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148024572839 success
arch-score / arch-score id=148092294058 success
budget-raise-gate / budget-raise-gate id=148092294035 success
cancel-superseded id=148092331891 success
codeql id=148092293651 skipped
codeql / Analyze (actions) id=148015730157 success
codeql / Analyze (javascript-typescript) id=148015730085 success
codeql / Analyze (python) id=148015729970 success
gate id=148092291540 success
governance id=148092350491 skipped
governance / env-matrix id=148015729963 success
governance / instrument-self-tests id=148015729934 success
governance / policy-docs id=148015729983 success
governance / record id=148015731793 skipped
governance / wave-script id=148015730114 success
hassfest id=148092360466 skipped
hassfest / hassfest id=148015729875 success
kernel-points id=148092293024 skipped
pr-contract id=148092353512 skipped
pr-contract / pr-contract id=148076119739 success
prelude id=148092291850 success
sweep-self id=148093446577 skipped
tests id=148092343268 skipped
tests / arch-instrument id=148039332010 success
tests / briefs id=148015730031 success
tests / browser id=148039331996 success
tests / ci-ratchet id=148072489474 skipped
tests / claims-autofix id=148071919334 skipped
tests / closure-scope id=148015730175 success
tests / closures id=148039331871 success
tests / closures-autofix id=148064229154 skipped
tests / coverage id=148039331867 success
tests / coverage-ratchet id=148072487314 success
tests / fast (3.14, 1/4) id=148039331987 success
tests / fast (3.14, 2/4) id=148039332008 success
tests / fast (3.14, 3/4) id=148039332003 success
tests / fast (3.14, 4/4) id=148039331969 success
tests / graders-head-copy id=148072487340 success
tests / lane-proofs id=148072487333 success
tests / mutation id=148015730039 success
tests / mutation-autofix id=148053913961 skipped
tests / mutation-pins id=148053913512 skipped
tests / nightly-ha id=148039334375 skipped
tests / nightly-status id=148015730066 failure
tests / replay id=148039332043 success
tests / typing id=148039331866 success
validate id=148092345383 skipped
validate / validate-hacs id=148015729854 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4173's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 5f98cb76: dismissed:the probe's message names the fix
NOTE body item 99514330: dismissed:one instance, and the freeze's own docstring states the rule
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py
             `dev/audit/rounds/round11/D2/s3/m5_tankfall.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py
             `dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py` is in the tree at this head
  ok         tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_inputs.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff c9ec8f16b572 --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff origin/main
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 0dca3ae40a --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=0dca3ae40a2b... ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head

FIGURES: 22 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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


## Review scope: delta (later round over the reviewed head a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5
Fix review: blocked a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5 class-open: UnflaggedCharge episode across async_learn_dynamics freeze paths: a Sample.PLANT-frozen interval inside the episode is skipped before step() and an away freeze releases then discards the held falls, so a real 4 K draw books 0.383 or 0.000 kWh where the unmetered learner books 0.928
bus-nonce: 233bdd418739dcd8b165eef91cec7fa1

Round: 2 (round 1: blocked at 26e3493404, verdict probe/rev-4173-e88b4637, refused by push-verdict on a carry marker). This round is its delta: `review_carry.py 26e3493404 a7f26bbb2a` prints CARRY (main merges only); the delta touches no `dhw_learning.py`, `heat_energy.py` or `coordinator.py` line of this PR, so round 1's block is re-measured, not resolved.

## Block

- class-open (re-measured at this head): `DhwProfileLearner.async_learn_dynamics` returns on a `Sample.PLANT` freeze (`if frozen: return frozen`) before `self.unflagged.step(...)`, so the frozen interval's rise enters `_share`'s `rise_k` while its counter heat never enters `heat_kwh`; and on an away (`Sample.TANK_DRAW`) freeze `step()` releases the held falls and `if occupied: return occupied` discards them. Real 4 K draw (`_uf_trace` draw arm): PLANT freeze at sample 3/4/5 books 0.3832/0.3832/0.3846 kWh metered against 0.928 unmetered (the null control); away at 4 books 0.000 against 0.928. `_uf_edges["frozen"]` runs only the dip arm, where 0.0 is right for any implementation, so no check pins this. Clears when every early return and freeze inside an open episode releases-and-learns (or keeps-and-counts) the episode, with the draw arm pinned under a PLANT and an away freeze against the unmetered booking. Carry: R11-RECUT-dhw-charge-heat

## Notes

Note: raise-justification: the dispatch says this PR raises a budget; the three-dot diff of `tests/structure_budgets.json` lowers `class_excess_loc` (16950 -> 16859) and moves `recorded_at` only, no `*_budgets.json` leaf rises, so no `## Raise justification` or `Architecture score: dS` line is owed; the body's `dS +0.0000 NULL` was not re-run. Carry: dismissed: no raise in the diff
Note: stale-body: `## Figures` cites `ALL 38 FEATURE CHECKS (inputs)`; this head prints 53. Carry: dismissed: paperwork, the fixer re-takes the body with the block's repair

## Evidence

- Head: `gh pr view 4173 --json headRefOid` = a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5, measured in a detached worktree at it.
- Roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- CI: `merge_train.py classify HEAD --pr 4173` -> `GREEN HEAD pending: none red: none`. No owed red.
- Merge: `git merge-tree --write-tree origin/main HEAD` rc 0.
- Freeze probe (reviewer-built in round 1, not the finder's or the fixer's): `ev/freeze_probe_tail.py` appended to the first 1010 lines of `tests/features_inputs.py`; `ev/freeze_probe.out` identical to round 1's. Clean draw arm: metered 0.928 == unmetered 0.928.
- Finder's harness at head, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py`: unplanned_max 3.0160, draw_then_charge_max 3.0160, inputs_equal True (flat by design, no counter).
- Companion `r11_dhw_unflagged_charge_heat.py` at head: learner_takes_heat=True, unplanned_counter_max 0.0000, draw_then_charge_counter_min 0.9280, planned 0.0000, none_min 0.9280, coarse_min 0.9280; matches the body. Base end not re-taken (round 1: the landed harness reads `standby`, absent at base).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 53 FEATURE CHECKS (inputs) PASSED`.
- Mutation: round 1's targeted mutants (coordinator hand-off revert killed by features_inputs; summary-key reverts killed by features_model and guard_pins) not re-run: the production lines are unchanged in the delta. Heavy `mutation` lane cited from CI (green).
- VERSION, manifest version, RELEASE_NOTES heading, both claim files untouched (three-dot).

## Delta diff: git diff a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5 5c03be994f5f2ea2ab89aa35541499ef17ab92b8
diff --git a/custom_components/heatpump_optimizer/dhw_learning.py b/custom_components/heatpump_optimizer/dhw_learning.py
index affd776875..aba4570ae4 100644
--- a/custom_components/heatpump_optimizer/dhw_learning.py
+++ b/custom_components/heatpump_optimizer/dhw_learning.py
@@ -183,7 +183,9 @@ class UnflaggedCharge:
     A fall within one counter step (``HeatStep.quantum``) is not held: the
     counter cannot decide it. No metered step, no heat within the settle
     hours, or an episode past DHW_COOLING_MAX_SAMPLE_HOURS releases what is
-    held as it books without the counter. In memory: a restart forgets it.
+    held as it books without the counter. So does an interval the learner
+    skips (a freeze, a sample gap, ``end``): its rise would reach the balance
+    with none of its heat. In memory: a restart forgets it.
     """
 
     held: list[Held] = field(default_factory=list)
@@ -213,6 +215,10 @@ class UnflaggedCharge:
         self.held, self.charged, self.heat_kwh = [obs], heat.dhw_kwh > 0.0, heat.dhw_max_kwh
         return out, True
 
+    def end(self) -> list[Held]:
+        """Close the episode at an interval it cannot read: the held falls, each booked as without the counter."""
+        return self._release(1.0)
+
     def _joins(self, obs: Held, heat: HeatStep) -> bool:
         """Whether ``obs`` joins the open episode: its charge's heat, the interval after it, or the wait for one."""
         hours = sum(h.dt_h for h in self.held) + obs.dt_h
@@ -392,9 +398,8 @@ class DhwProfileLearner:
         self._external_heat_active = external_heat_active
         self.last_temp_sample: float | None = None
         self.last_sample_time: datetime | None = None
-        # Seeded through the loader's own projection: the shipped pattern
-        # has hours below the intensity floor, and a raw seed was what the
-        # first restart reshaped (#1747's carry).
+        # Seeded through the loader's projection: the shipped pattern has hours below
+        # the intensity floor, which the first restart reshaped (#1747's carry).
         self.hourly_profile: list[float] = self.normalize_profile(
             params().dhw_hourly_draw_pattern
         )
@@ -437,12 +442,9 @@ class DhwProfileLearner:
         that pass misses mean 1, the scale is solved for instead.
         """
         try:
-            # R5-D1-05 (#1296): ``np.clip`` *clamps* +-inf and propagates
-            # NaN, so one non-finite entry in a corrupt store survived
-            # into the learned profile and the published payload. The
-            # whole profile quarantines to the default, exactly like a
-            # length mismatch: one corrupt hour says nothing about the
-            # other 23.
+            # R5-D1-05 (#1296): ``np.clip`` clamps +-inf and propagates NaN, so a
+            # non-finite hour from a corrupt store quarantines the whole profile to
+            # the default, like a length mismatch.
             usable = len(profile) == 24 and all(math.isfinite(v) for v in profile)
         except (TypeError, ValueError, OverflowError):
             usable = False
@@ -600,14 +602,10 @@ class DhwProfileLearner:
         now = dt_util.now()
         heating = bool(self._heating_active())
 
-        # The DHW thermometer's plausibility window (round-9 D1-s1-03, class
-        # N-plausibility), the same window the inputs module holds the tank
-        # entity's own readings to: a sensor-fault sample (-127 C, a 1e6
-        # spike) is not a draw, and booked as one it inflated the published
-        # p90 by orders of magnitude. Refused here rather than only at the
-        # entity read, because a sample that crosses this seam is one the
-        # interval's whole temp_drop is derived from -- it must not become
-        # the next interval's baseline either.
+        # The tank entity's plausibility window (round-9 D1-s1-03): a sensor
+        # fault (-127 C, a 1e6 spike) booked as a draw inflated the published
+        # p90 by orders of magnitude. Refused here too, as the interval's
+        # temp_drop and the next one's baseline are derived from it.
         if not plausible_c(CONF_DHW_TEMP_ENTITY, dhw_temp):
             return "dhw_sample_implausible"
 
@@ -622,6 +620,7 @@ class DhwProfileLearner:
 
         frozen = self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.PLANT)
         if frozen:
+            await self._learn_released(self.unflagged.end())
             return frozen
         # The usage hours and the draws are the occupied house's: an away
         # period holds them, never the tank's standby loss (D7-s2-01).
@@ -632,6 +631,7 @@ class DhwProfileLearner:
 
         dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
         if dt_h <= 0.02 or dt_h > DHW_COOLING_MAX_SAMPLE_HOURS:
+            await self._learn_released(self.unflagged.end())
             return occupied
 
         temp_drop = previous_temp - dhw_temp
@@ -645,6 +645,7 @@ class DhwProfileLearner:
         readable = not occupied and self.charge_settle.quiet(heated_interval, settling)
         falls, took = self.unflagged.step(obs, heat if readable else None, self._params().dhw_store.capacity_kwh_per_c)
         if occupied:
+            await self._learn_released(falls)
             return occupied
         for prev, drop, dt_p, hour, wkend in due:
             await self.async_learn_usage(prev, drop, dt_p, hour, False, weekend=wkend)
@@ -655,8 +656,13 @@ class DhwProfileLearner:
                                    recovered_k=recovered_k)
         return None
 
+    async def _learn_released(self, falls: list[Held]) -> None:
+        """Teach the falls an episode released at a skipped interval, each ``cleared``: it passed the draw freeze when held."""
+        for fall in falls:
+            await self._learn_fall(fall, cleared=True)
+
     async def _learn_fall(self, fall: Held, heated: bool = False, settling: bool = False, *,
-                          charge: bool = False, recovered_k: float = 0.0) -> None:
+                          charge: bool = False, recovered_k: float = 0.0, cleared: bool = False) -> None:
         """Teach one interval's fall to the usage hours, unless settling, and to the draw statistics."""
         if not settling:
             await self.async_learn_usage(fall.previous_temp, fall.temp_drop, fall.dt_h, fall.now.hour, heated,
@@ -664,7 +670,7 @@ class DhwProfileLearner:
         # D2-s3-08: an interval starting or ending on a heated sample holds
         # the charge-start dip, which the reading climbs out of while still
         # heated, so no unheated rise ever takes it back: it is no draw sample.
-        if self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.TANK_DRAW, evidence=Evidence(charge_open=heated)) is None:
+        if cleared or self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.TANK_DRAW, evidence=Evidence(charge_open=heated)) is None:
             await self.async_fold_draw_stats(fall.now, fall.previous_temp, fall.temp_drop, fall.dt_h,
                                              charge=charge, recovered_k=recovered_k)
 
diff --git a/custom_components/heatpump_optimizer/dhw_planner.py b/custom_components/heatpump_optimizer/dhw_planner.py
index 706042b66e..71590f3798 100644
--- a/custom_components/heatpump_optimizer/dhw_planner.py
+++ b/custom_components/heatpump_optimizer/dhw_planner.py
@@ -820,7 +820,7 @@ class DhwPlanner:
         hours = np.asarray(h.step_hours, dtype=float) % 24.0
         raw = np.asarray(self.model.dhw_draw_rates(hours), dtype=float)
         read = np.empty(n)
-        *_, wood = self.model.simulate_trajectory_with_dhw(
+        *_, wood, _ = self.model.simulate_trajectory_with_dhw(
             h.initial_state,
             power,
             (
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index cf9cd9ea7c..54ab12eff9 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -110,13 +110,15 @@ from .thermal_model import (
     delivered_heat_kw,
     project_planned_levels,
     project_space_against,
+    weather_or_calm,
+    power_for_heat_per_cop_kw,
+    added_power_for_heat_per_cop_kw,
+)
+from .valve_store import (
     valve_charge_demand,
     valve_hold_temperature,
     valve_top_draw,
     valve_top_equilibrium,
-    weather_or_calm,
-    power_for_heat_per_cop_kw,
-    added_power_for_heat_per_cop_kw,
 )
 from .tariff import (
     CapacityTariff,
@@ -5270,7 +5272,7 @@ class HeatPumpOptimizer:
         outdoor_temps = weather.outdoor_temps
         humidity = weather.humidity
         schedule = np.asarray(result.power_schedule, dtype=float)
-        _, _, _, _, _, refused, _ = self.model.simulate_trajectory(
+        _, _, _, _, _, refused, _, _ = self.model.simulate_trajectory(
             initial_state=initial_state,
             power_schedule=schedule,
             weather=weather,
@@ -5510,7 +5512,7 @@ class HeatPumpOptimizer:
             """Compute the total cost with predictive weather anticipation."""
             space_power, dhw_plan_power, heat_power = _shipped_and_received(
                 self, space_power, dhw_plan_power, avail, descent)
-            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _ = (
+            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _, _ = (
                 _space_traj(heat_power, buffer_exo_kw)
             )
 
@@ -5731,6 +5733,7 @@ class HeatPumpOptimizer:
             buffer_temps,
             _,
             wood_temps,
+            _,
         ) = _space_traj(_shipped_and_received(self, optimal_power, None, None)[2])
         # The achieved objective, for candidate comparison across valve
         # schedules. One extra evaluation, robust on the failure path too.
@@ -5982,7 +5985,7 @@ class HeatPumpOptimizer:
         shipped = _lowest_arm(self, arm_through, h.branch_descents)
         optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
         published_end, achieved_objective = shipped.end, shipped.objective_value
-        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps = shipped.walk
+        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps, _ = shipped.walk
 
         # Baseline cost. The reference holds the comfort schedule, not the comfort the plan
         # delivered (#2255): the baseline must not move with the plan's start.
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 05e476e92d..9b499f9ded 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -43,6 +43,11 @@ import numpy as np
 from . import const
 from . import cop_law
 from . import mixing_valve
+from .valve_store import (
+    SecondSource, SourceStep, buffer_capacity, lift_delivery, single_valve_rates,
+    source_lifts, source_steps, source_track, two_tank_active, two_zone_lift, valve_flow_set,
+    valve_ua,
+)
 from .mixing_valve import MODE_NONE as MIXING_VALVE_MODE_NONE
 from .const import (
     WATER_SPECIFIC_HEAT as _WATER_SPECIFIC_HEAT,
@@ -2072,13 +2077,6 @@ def weather_or_calm(
     )
 
 
-def _buffer_capacity(p: ThermalParameters) -> float:
-    """The buffer tank's heat capacity, kWh/K, as every step integrates it:
-    a vanishing configured mass falls back to the 35 L tank's 0.04."""
-    c_buf = p.buffer_tank_thermal_mass
-    return 0.04 if c_buf < 1e-6 else c_buf
-
-
 @dataclass(frozen=True, slots=True)
 class DhwStore:
     """The store the hot-water recursions integrate (R10-COMBI-TANK design, Shape).
@@ -2146,7 +2144,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
     eps = float(p.combi_dhw_effectiveness)
     eps = min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR else COMBI_DHW_EFFECTIVENESS_FLOOR
     return DhwStore(
-        _buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
+        buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
         p.buffer_store_volume, min(p.dhw_max_temp, p.buffer_max_temp),
         min(p.dhw_hard_max_temp, p.buffer_max_temp), eps,
         p.dhw_inlet_reference, True, p.tank_room_temp,
@@ -2269,248 +2267,6 @@ def combi_space_net_kw(
     return gained + loss - np.asarray(dhw_net_kw, dtype=float)
 
 
-def _valve_ua(p: ThermalParameters) -> float:
-    """Every emitter's conductance behind a valve, kW/K, backed out of the
-    nameplate output at the design flow-to-zone difference."""
-    return (
-        p.max_electrical_power * p.cop_nominal_floored
-        / p.emitter_design_delta_t_floored
-    )
-
-
-def _valve_flow_set(
-    p: ThermalParameters, valve_target: float | None, outdoor_temp: float,
-    heat_loss_coefficient: float, emitter_ua: float,
-    lower_heat_loss_coefficient: float = 0.0,
-) -> float:
-    """The flow temperature the valve regulates to this step. A per-step
-    ``valve_target`` (how a commanded valve holds its charge) beats the
-    configured target; an unconfigured one is the top of the comfort band.
-
-    A single-zone valve feeds every emitter into the slab, which reaches the
-    room through ``slab_heat_transfer`` in series, and the room's
-    ``internal_gains`` cover part of its loss: the curve holds its target only
-    with both in it (R11-VALVE-REFERENCE). Two zones take the upper floor's
-    loss and ``lower_heat_loss_coefficient``: a direct slab sums them; behind a
-    valve-fed slab each term weighs a zone as the steady ``_two_zone_rates``
-    solution weighs it in the room the thermostat reads (R11-SEAM-two-zone-slab)."""
-    target = (p.mixing_valve_target or p.comfort_ceiling) if valve_target is None else float(valve_target)
-    free_heat_kw = 0.0
-    if not p.two_zone_enabled:
-        k_slab = p.slab_heat_transfer_floored
-        emitter_ua = emitter_ua * k_slab / (emitter_ua + k_slab)
-        free_heat_kw = p.internal_gains
-    elif p.slab_fed_direct:
-        heat_loss_coefficient += lower_heat_loss_coefficient
-    else:
-        r, c, k_slab = p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_heat_transfer_floored
-        ua_rad = p.radiator_power_fraction * emitter_ua
-        ua_floor = (1.0 - p.radiator_power_fraction) * emitter_ua
-        ua_slab = ua_floor * k_slab / (ua_floor + k_slab)  # the slab in series
-        w_upper = r * (ua_slab + lower_heat_loss_coefficient + c) + (1.0 - r) * c
-        w_lower = r * c + (1.0 - r) * (ua_rad + heat_loss_coefficient + c)
-        w_sum = w_upper + w_lower
-        free_heat_kw = (w_upper * r + w_lower * (1.0 - r)) * p.internal_gains / w_sum
-        emitter_ua = (w_upper * ua_rad + w_lower * ua_slab) / w_sum
-        heat_loss_coefficient = (
-            w_upper * heat_loss_coefficient + w_lower * lower_heat_loss_coefficient) / w_sum
-    return mixing_valve.flow_setpoint(
-        target_temp=target,
-        outdoor_temp=outdoor_temp,
-        heat_loss_coefficient=heat_loss_coefficient,
-        emitter_ua=emitter_ua,
-        free_heat_kw=free_heat_kw,
-    )
-
-
-def _tank_bounded_draw(
-    drawn: Any, thermal_power: Any, q_buf_loss: Any, c_buf: float,
-    T_buf: Any, floor_temp: Any, dt_hours: float,
-) -> Any:
-    """What the emitters receive of ``drawn``: no more than this step's
-    input less standing loss plus the heat the tank holds above the coldest
-    store it feeds (the energy bound, never a temperature clip)."""
-    available = (
-        thermal_power
-        - q_buf_loss
-        + c_buf
-        * np.maximum(0.0, T_buf - floor_temp)
-        / max(dt_hours, 1e-6)
-    )
-    return np.minimum(drawn, np.maximum(available, 0.0))
-
-
-def _single_valve_rates(
-    p: ThermalParameters, T_buf: Any, T_slab: Any, thermal_power: Any,
-    outdoor_temp: float, u_eff: float, valve_target: float | None,
-    dt_hours: float,
-) -> tuple[Any, Any, Any]:
-    """The single-zone tank behind a valve: (slab delivery kW, dT_buf K/h,
-    refused kW), floats or batch arrays through one expression.
-
-    The two-zone throttled law with every emitter on the slab: the pump
-    charges the tank, the valve feeds the slab at the curve (or the tank
-    when colder), the draw is bounded by the energy the tank holds above
-    the slab, and the ``buffer_max_temp`` clamp books what it refuses.
-    """
-    ua = _valve_ua(p)
-    c_buf = _buffer_capacity(p)
-    flow_set = _valve_flow_set(p, valve_target, outdoor_temp, u_eff, ua)
-    q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-        T_buf - p.tank_room_temp
-    )
-    drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))
-    q_slab = _tank_bounded_draw(
-        drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours
-    )
-    dT_buf = (thermal_power - q_slab - q_buf_loss) / c_buf
-    headroom_k = np.maximum(0.0, p.buffer_max_temp - T_buf)
-    dT_cap = headroom_k / max(dt_hours, 1e-6)
-    refused = np.maximum(0.0, dT_buf - dT_cap) * c_buf
-    return q_slab, np.minimum(dT_buf, dT_cap), refused
-
-
-def _valve_draw_circuits(
-    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
-    wind_speed: float, precipitation: float,
-) -> list[tuple[float, float, float]]:
-    """Each emitter circuit behind the valve as ``(ua kW/K, the highest
-    water temperature it sees, the zone it heats)``, at the configured
-    curve: the circuits ``_single_valve_rates`` and
-    ``_valve_two_zone_delivery`` draw through (a direct slab sees raw tank
-    water, so no curve caps it)."""
-    p = model.params
-    if not p.two_zone_enabled:
-        ua = _valve_ua(p)
-        u_eff = model.effective_heat_loss_coefficient(
-            p.heat_loss_coefficient, wind_speed, precipitation)
-        flow_set = _valve_flow_set(p, None, outdoor_temp, u_eff, ua)
-        return [(ua, flow_set, state.slab_temperature)]
-    ua_rad = p.radiator_power_fraction * _valve_ua(p)
-    ua_floor = (1.0 - p.radiator_power_fraction) * _valve_ua(p)
-    u_upper, u_lower = model._zone_loss(wind_speed, precipitation)
-    flow_set = _valve_flow_set(
-        p, None, outdoor_temp, u_upper, ua_rad + ua_floor, u_lower)
-    return [
-        (ua_rad, flow_set, state.upper_floor_temperature),
-        (ua_floor, math.inf if p.slab_fed_direct else flow_set,
-         state.slab_temperature),
-    ]
-
-
-def _circuit_draw(circuits: list[tuple[float, float, float]], tank: float) -> float:
-    """What the circuits draw from a tank at ``tank`` degC, kW."""
-    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)
-
-
-def valve_hold_temperature(
-    model: "ThermalModel", state: ThermalState, need_kw: float,
-    outdoor_temp: float, wind_speed: float, precipitation: float,
-) -> float:
-    """The lowest tank temperature whose draw behind the valve is ``need_kw``.
-
-    Capped at the curve the valve mixes down to and ``buffer_max_temp``: heat
-    above it reaches no emitter. Where a thermostat keeps its tank
-    (R10-BUFFER-STORE), and so where its first step starts from.
-    """
-    p = model.params
-    circuits = _valve_draw_circuits(
-        model, state, outdoor_temp, wind_speed, precipitation)
-    # The draw is piecewise linear in the tank temperature, kinked where a
-    # circuit starts drawing (its zone) and where its curve caps it; the
-    # highest kink is the curve's top, or the cap behind a direct slab.
-    # Its inverse is the same line read the other way, and a need past the
-    # highest kink's draw holds that kink.
-    kinks = sorted({
-        min(t, p.buffer_max_temp) for _, top, zone in circuits for t in (top, zone)
-    })
-    return float(np.interp(need_kw, [_circuit_draw(circuits, k) for k in kinks], kinks))
-
-
-def valve_top_draw(
-    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
-    wind_speed: float, precipitation: float,
-) -> float:
-    """The most the emitters can draw behind the valve, kW: the tank at the
-    curve's top (or ``buffer_max_temp``), past which a hotter tank adds nothing."""
-    circuits = _valve_draw_circuits(
-        model, state, outdoor_temp, wind_speed, precipitation)
-    return _circuit_draw(circuits, model.params.buffer_max_temp)
-
-
-
-def valve_top_equilibrium(
-    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
-    wind_speed: float, precipitation: float, solar_radiation: float,
-) -> ThermalState | None:
-    """The two-zone house where the plant settles with every circuit behind
-    the valve drawing at the curve's top (``valve_top_draw``): the floors
-    apart, radiators above, slab-fed floor below -- the warmest steady state
-    the valve lets through. ``None`` where a circuit's top sits at or below
-    the zone it heats, which draws nothing there.
-
-    With each zone below its circuit's top the plant's rates
-    (``_two_zone_rates``) are affine in the three zone temperatures, so one
-    linear solve of them is the equilibrium, exact.
-    """
-    p = model.params
-    (ua_rad, top_rad, _), (ua_floor, top_floor, _) = _valve_draw_circuits(
-        model, state, outdoor_temp, wind_speed, precipitation)
-    t_rad, t_floor = min(top_rad, p.buffer_max_temp), min(top_floor, p.buffer_max_temp)
-    u_upper, u_lower = model._zone_loss(wind_speed, precipitation)
-
-    def rates(x: np.ndarray) -> np.ndarray:
-        return np.array(model._two_zone_rates(
-            x[0], x[1], x[2], outdoor_temp, ua_rad * (t_rad - x[0]),
-            ua_floor * (t_floor - x[2]), u_upper, u_lower, solar_radiation, None))
-
-    x0 = np.array([state.upper_floor_temperature, state.lower_floor_temperature, state.slab_temperature])
-    at_x0 = rates(x0)
-    upper, lower, slab = x0 + np.linalg.solve(
-        np.column_stack([rates(x0 + e) - at_x0 for e in np.eye(3)]), -at_x0)
-    if upper >= t_rad or slab >= t_floor:
-        return None
-    return replace(
-        state,
-        room_temperature=float(upper * p.upper_floor_area_ratio
-                               + lower * (1.0 - p.upper_floor_area_ratio)),
-        upper_floor_temperature=float(upper), lower_floor_temperature=float(lower),
-        slab_temperature=float(slab),
-    )
-
-
-def valve_charge_demand(
-    model: "ThermalModel", state: ThermalState, need_kw: float,
-    outdoor_temp: float, wind_speed: float, precipitation: float,
-    dt_hours: float,
-) -> float:
-    """Thermal kW a pump behind a valve makes this step so its emitters
-    receive ``need_kw`` the next: what they draw at the tank's present
-    temperature, its standing loss, and the charge that moves the tank to
-    the lowest temperature whose draw is ``need_kw`` -- never past the
-    curve the valve mixes down to, nor ``buffer_max_temp``.
-
-    The thermostat reference's tank law (R10-BUFFER-STORE): sizing the
-    pump to the emitters' need alone charged the tank toward its cap
-    whenever the need exceeded what the curve delivers, and the refused
-    heat was paid for and reported as savings. Heat above the curve
-    reaches no emitter, so a thermostat never buys it.
-    """
-    if need_kw <= 0.0:
-        return 0.0  # no demand: the pump idles and the tank coasts
-    p = model.params
-    circuits = _valve_draw_circuits(
-        model, state, outdoor_temp, wind_speed, precipitation)
-    tank = state.buffer_tank_temperature
-    goal = valve_hold_temperature(
-        model, state, need_kw, outdoor_temp, wind_speed, precipitation)
-    loss = p.buffer_tank_heat_loss_coefficient * (tank - p.tank_room_temp)
-    return (
-        _circuit_draw(circuits, tank) + loss
-        + _buffer_capacity(p) * (goal - tank) / dt_hours
-    )
-
-
 def _valve_two_zone_delivery(
     p: ThermalParameters, state: ThermalState, thermal_power: float, ext: float,
     q_buf_loss: float, valve_target: float | None, outdoor_temp: float,
@@ -2532,7 +2288,7 @@ def _valve_two_zone_delivery(
     T_buf = state.buffer_tank_temperature
     wood_temp = state.wood_tank_temperature
     rad_fraction = p.radiator_power_fraction
-    c_buf = _buffer_capacity(p)
+    c_buf = buffer_capacity(p)
     # The emitter UA is backed out of the nameplate output at a design
     # flow-to-zone difference, so when the valve saturates wide open (tank at
     # or below the curve) this reproduces the delivery the unthrottled branch
@@ -2545,7 +2301,7 @@ def _valve_two_zone_delivery(
     # The plan lowers the curve between charging and the price peak
     # so the tank keeps its heat for when it is worth most, which a
     # fixed target physically cannot do.
-    flow_set = _valve_flow_set(
+    flow_set = valve_flow_set(
         p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
     # The valve mixes return water into the flow, so the emitters see
     # the curve temperature, never raw tank water -- that is what makes
@@ -2637,6 +2393,86 @@ def _valve_two_zone_delivery(
     return q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss, C_w
 
 
+def _valve_two_zone_batch(
+    p: ThermalParameters, temps: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None],
+    flow_set: float, thermal_power: np.ndarray, q_buf_loss: np.ndarray, ext: Any,
+    dt: float, two_tank: bool, plant: tuple[float, float, float, float],
+) -> tuple[np.ndarray, np.ndarray, Any, Any]:
+    """The batch twin of ``_valve_two_zone_delivery``'s store law.
+
+    ``temps`` is the upper floor, slab, tank and wood tank. ``plant`` is the
+    batch's hoisted radiator and floor conductances and tank and wood
+    capacities. Returns ``(q_rad, q_floor, wood_draw, q_wood_loss)``, the
+    last two ``None`` off the two-tank topology. Lifted
+    out of ``simulate_trajectory_batch`` unchanged (R11-OUTSIDE-HYBRID-SOURCE,
+    #4001, Markus8510), every expression in the scalar's order."""
+    T_upper, T_slab, T_buf, T_wood = temps
+    ua_rad, ua_floor, C_buf, C_w = plant
+    wood_draw = q_wood_loss = None
+    supply = (
+        np.maximum(T_wood, T_buf)
+        if two_tank and T_wood is not None
+        else T_buf
+    )
+    t_mix = np.minimum(supply, flow_set)
+    q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))
+    q_floor = np.maximum(
+        0.0,
+        ua_floor
+        * ((T_buf if p.slab_fed_direct else t_mix) - T_slab),
+    )
+    floor_temp = np.minimum(T_upper, T_slab)
+    drawn = q_rad + q_floor
+    if two_tank and T_wood is not None:
+        q_wood_loss = p.wood_tank_heat_loss_coefficient * (
+            T_wood - p.tank_room_temp
+        )
+        w = _wood_share_vec(
+            T_wood, T_buf, flow_set, floor_temp
+        )
+        avail_wood = ext - q_wood_loss + C_w * np.maximum(
+            0.0, T_wood - floor_temp
+        ) / max(dt, 1e-6)
+        avail_hp = (
+            thermal_power
+            - q_buf_loss
+            + C_buf
+            * np.maximum(0.0, T_buf - floor_temp)
+            / max(dt, 1e-6)
+        )
+        wood_draw = np.minimum(
+            w * drawn, np.maximum(avail_wood, 0.0)
+        )
+        hp_draw = np.minimum(
+            drawn - wood_draw, np.maximum(avail_hp, 0.0)
+        )
+        delivered = wood_draw + hp_draw
+    else:
+        available = (
+            thermal_power
+            - q_buf_loss
+            + C_buf
+            * np.maximum(0.0, T_buf - floor_temp)
+            / max(dt, 1e-6)
+        )
+        delivered = np.minimum(
+            drawn, np.maximum(available, 0.0)
+        )
+    # The scalar three-way branch, as multiplicative
+    # selectors on already-computed values: bit-identical
+    # in every arm (q*scale, q*1.0, or 0.0 exactly). The
+    # division guards drawn==0 -- np.where evaluates both
+    # arms, and an unguarded 0/0 NaN would poison states
+    # through the subsequent multiplications.
+    cond_scale = (drawn > delivered) & (delivered > 0.0)
+    drawn_safe = np.where(drawn > 0.0, drawn, 1.0)
+    scale = np.where(cond_scale, delivered / drawn_safe, 1.0)
+    zero = np.where(delivered <= 0.0, 0.0, 1.0)
+    q_rad = q_rad * scale * zero
+    q_floor = q_floor * scale * zero
+    return q_rad, q_floor, wood_draw, q_wood_loss
+
+
 def _seeded_tracks(
     initial_state: ThermalState, n_steps: int
 ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]:
@@ -3246,6 +3082,11 @@ class WeatherSeries:
     #: buffer, kW per step, signed; ``None`` off combi. Not weather, but like
     #: ``external_heat_kw`` an exogenous flux the space physics consumes.
     buffer_exo_kw: np.ndarray | None = None
+    #: A priced second heat source in series on a valve's flow
+    #: (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510): its capacity per step,
+    #: zero where it is unavailable; ``None`` off. Like ``external_heat_kw``
+    #: part of the plant every simulation of the plan sees.
+    second_source: SecondSource | None = None
 
     @classmethod
     def from_horizon(cls, h: Any) -> "WeatherSeries":
@@ -3282,6 +3123,9 @@ class ThermalModel:
     #: energy balance that cannot see the refused term reads the deleted heat
     #: as a conservation failure of the model itself.
     _step_wood_refused: float = 0.0
+    #: The priced second source's heat this step, kW, sub-step averaged like
+    #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
+    _step_source_kw: float = 0.0
 
     def __init__(self, params: ThermalParameters) -> None:
         """Initialize the thermal model."""
@@ -3531,7 +3375,7 @@ class ThermalModel:
         if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES and not p.slab_fed_direct:
             u, u_lower = self._zone_loss(0.0, 0.0) if p.two_zone_enabled else (
                 self.effective_heat_loss_coefficient(p.heat_loss_coefficient), 0.0)
-            return _valve_flow_set(p, indoor_target, outdoor_temp, u, _valve_ua(p), u_lower)
+            return valve_flow_set(p, indoor_target, outdoor_temp, u, valve_ua(p), u_lower)
         heat_loss = self.effective_heat_loss_coefficient(
             p.upper_floor_heat_loss
         ) + self.effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned)
@@ -3813,6 +3657,7 @@ class ThermalModel:
         measured_heat_kw: float | None = None,
         valve_target: float | None = None,
         buffer_exo_kw: float = 0.0,
+        source: SourceStep | None = None,
         _cop: float | None = None,
         _u_eff: float | None = None,
         _q_solar: float | None = None,
@@ -3877,12 +3722,13 @@ class ThermalModel:
 
         new_buf = state.buffer_tank_temperature
         if throttled:
-            q_slab, dT_buf, refused = _single_valve_rates(
+            q_slab, dT_buf, refused, source_kw = single_valve_rates(
                 p, new_buf, state.slab_temperature, thermal_power + buffer_exo_kw,
-                outdoor_temp, u_eff, valve_target, dt_hours,
+                outdoor_temp, u_eff, valve_target, dt_hours, source,
             )
             thermal_power, new_buf = float(q_slab), float(new_buf + dT_buf * dt_hours)
             self._step_buffer_refused = float(refused)
+            self._step_source_kw = float(source_kw)
 
         dT_room, dT_slab = self._single_zone_rates(
             q_slab_to_room, q_loss, q_internal, q_solar, thermal_power
@@ -3927,6 +3773,7 @@ class ThermalModel:
         measured_heat_kw: float | None = None,
         buffer_exo_kw: float = 0.0,
         _loss: tuple[float, float] | None = None,
+        source: SourceStep | None = None,
     ) -> ThermalState:
         """Simulate one step with the two-zone model including buffer tank.
 
@@ -3944,11 +3791,7 @@ class ThermalModel:
         # abstraction, wood heat and all — which is also the stale-probe
         # fallback: free heat is routed into the HP tank rather than dropped.
         wood_temp = state.wood_tank_temperature
-        two_tank = (
-            throttled
-            and p.two_tank_modelled
-            and wood_temp is not None
-        )
+        two_tank = throttled and two_tank_active(p, state)
         # With a valve the pump is charging the tank, so the tank temperature is
         # the flow temperature and charging it hotter costs COP. That coupling is
         # the entire economics of storing heat; without it storage looks free.
@@ -3989,19 +3832,25 @@ class ThermalModel:
         T_buf = state.buffer_tank_temperature
 
         # --- Buffer tank dynamics ---
-        C_buf = _buffer_capacity(p)
+        C_buf = buffer_capacity(p)
 
         rad_fraction = p.radiator_power_fraction
 
         # Buffer tank loss to the room it stands in
         q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.tank_room_temp)
 
+        # A priced second source's share of each circuit (R11-OUTSIDE-HYBRID-SOURCE).
+        src_rad = src_floor = 0.0
         if throttled:
             (q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss,
              C_w) = _valve_two_zone_delivery(
                 p, state, thermal_power, ext, q_buf_loss, valve_target,
                 outdoor_temp, (u_upper, u_lower), dt_hours, two_tank,
             )
+            if source is not None:
+                q_rad_from_buf, q_floor_from_buf, src_rad, src_floor = lift_delivery(
+                    p, state, (q_rad_from_buf, q_floor_from_buf), thermal_power, q_buf_loss,
+                    valve_target, outdoor_temp, (u_upper, u_lower), dt_hours, source)
         else:
             # No valve: whatever the pump makes reaches the emitters. These two
             # sum to `thermal_power` identically, so the tank is a pass-through
@@ -4058,10 +3907,12 @@ class ThermalModel:
             if dT_buf > dT_cap:
                 self._step_buffer_refused = (dT_buf - dT_cap) * C_buf
                 dT_buf = dT_cap
+        # The tank paid its share above; the zones get the source's too.
+        self._step_source_kw = src_rad + src_floor
 
         dT_upper, dT_lower, dT_slab = self._two_zone_rates(
-            T_upper, T_lower, T_slab, outdoor_temp, q_rad_from_buf,
-            q_floor_from_buf, u_upper, u_lower, solar_radiation, hour_of_day,
+            T_upper, T_lower, T_slab, outdoor_temp, q_rad_from_buf + src_rad,
+            q_floor_from_buf + src_floor, u_upper, u_lower, solar_radiation, hour_of_day,
         )
 
         # Euler integration
@@ -4106,6 +3957,7 @@ class ThermalModel:
         hour_of_day: float | None = None,
         measured_heat_kw: float | None = None,
         buffer_exo_kw: float = 0.0,
+        source: SourceStep | None = None,
     ) -> ThermalState:
         """Simulate one time step (dispatches to single or two-zone).
 
@@ -4127,13 +3979,17 @@ class ThermalModel:
         negative, of an unknown unit or no warmer than the return, and only
         the two interval learners, which replay one elapsed step, ever have
         one to pass. ``buffer_exo_kw`` is ``WeatherSeries.buffer_exo_kw``'s
-        step, which joins the tank's input behind the valve.
+        step, which joins the tank's input behind the valve. ``source`` is
+        ``WeatherSeries.second_source``'s step (``valve_store.SourceStep``):
+        a priced source in series on a valve's flow, its heat booked on
+        ``_step_source_kw``; ``None`` or no capacity is the step without one.
         """
         # Only a throttled step books the buffer cap, so the scratch would
         # otherwise carry a stale value from an earlier step. The wood
         # ledger likewise: only the two-zone step can book it.
         self._step_buffer_refused = 0.0
         self._step_wood_refused = 0.0
+        self._step_source_kw = 0.0
         # Explicit-Euler stability: with u·dt/C past ~2 the update
         # overshoots equilibrium and oscillates divergently. The parameter
         # boundary floors the masses, but a floored mass against a large
@@ -4155,10 +4011,11 @@ class ThermalModel:
                     wind_speed, precipitation, solar_radiation, dt_hours,
                     external_heat_kw, valve_target, humidity, hour_of_day,
                     measured_heat_kw=measured_heat_kw, buffer_exo_kw=buffer_exo_kw,
-                    _loss=(u_first, u_second),
+                    _loss=(u_first, u_second), source=source,
                 )
             refused = 0.0
             wood_refused = 0.0
+            source_kw = 0.0
             for _ in range(n_sub):
                 state = self._simulate_step_two_zone(
                     state, electrical_power, outdoor_temp,
@@ -4166,14 +4023,16 @@ class ThermalModel:
                     dt_hours / n_sub,
                     external_heat_kw, valve_target, humidity, hour_of_day,
                     measured_heat_kw=measured_heat_kw, buffer_exo_kw=buffer_exo_kw,
-                    _loss=(u_first, u_second),
+                    _loss=(u_first, u_second), source=source,
                 )
                 refused += self._step_buffer_refused
                 wood_refused += self._step_wood_refused
+                source_kw += self._step_source_kw
             # Refused charge is a power (kW); equal sub-steps make the
             # step's figure the plain mean.
             self._step_buffer_refused = refused / n_sub
             self._step_wood_refused = wood_refused / n_sub
+            self._step_source_kw = source_kw / n_sub
             return state
         if n_sub == 1:
             return self._simulate_step_single(
@@ -4181,7 +4040,7 @@ class ThermalModel:
                 wind_speed, precipitation, solar_radiation, dt_hours,
                 external_heat_kw, humidity, hour_of_day,
                 measured_heat_kw=measured_heat_kw, valve_target=valve_target,
-                buffer_exo_kw=buffer_exo_kw,
+                buffer_exo_kw=buffer_exo_kw, source=source,
                 _u_eff=u_first,
             )
         # Every sub-step below re-enters with the same outdoor, wind, rain,
@@ -4194,17 +4053,20 @@ class ThermalModel:
         cop = self.compute_cop(outdoor_temp, humidity=humidity)
         q_solar = self.compute_solar_gain(solar_radiation)
         refused = 0.0
+        source_kw = 0.0
         for _ in range(n_sub):
             state = self._simulate_step_single(
                 state, electrical_power, outdoor_temp,
                 wind_speed, precipitation, solar_radiation, dt_hours / n_sub,
                 external_heat_kw, humidity, hour_of_day,
                 measured_heat_kw=measured_heat_kw, valve_target=valve_target,
-                buffer_exo_kw=buffer_exo_kw,
+                buffer_exo_kw=buffer_exo_kw, source=source,
                 _cop=cop, _u_eff=u_first, _q_solar=q_solar,
             )
             refused += self._step_buffer_refused
+            source_kw += self._step_source_kw
         self._step_buffer_refused = refused / n_sub
+        self._step_source_kw = source_kw / n_sub
         return state
 
     def _single_zone_rates(
@@ -4315,7 +4177,7 @@ class ThermalModel:
                 ua_floor = (
                     (1.0 - p.radiator_power_fraction) * design_power / design_dt
                 )
-                buf_row = design_power / design_dt / _buffer_capacity(p)
+                buf_row = design_power / design_dt / buffer_capacity(p)
             worst = max(
                 (u_upper + p.inter_zone_transfer + ua_rad)
                 / p.upper_floor_thermal_mass,
@@ -4342,7 +4204,7 @@ class ThermalModel:
                         / p.emitter_design_delta_t_floored
                     )
                 if c_buf is None:
-                    c_buf = _buffer_capacity(p)
+                    c_buf = buffer_capacity(p)
                 valve_row = ua_valve / c_buf
             worst = max(
                 (u_upper + p.slab_heat_transfer) / p.room_thermal_mass,
@@ -4370,6 +4232,7 @@ class ThermalModel:
         np.ndarray,
         np.ndarray,
         np.ndarray | None,
+        np.ndarray | None,
     ]:
         """Simulate the full trajectory given a power schedule.
 
@@ -4386,7 +4249,8 @@ class ThermalModel:
             Tuple of (room_temperatures, slab_temperatures,
                        upper_floor_temperatures, lower_floor_temperatures,
                        buffer_tank_temperatures, buffer_refused_kw,
-                       wood_tank_temperatures or None)
+                       wood_tank_temperatures or None,
+                       second-source kW per step or None without one)
         """
         outdoor_temps = weather.outdoor_temps
         wind_speeds = weather.wind_speeds
@@ -4404,6 +4268,7 @@ class ThermalModel:
         (room_temps, slab_temps, upper_temps, lower_temps, buffer_temps,
          wood_temps) = _seeded_tracks(initial_state, n_steps)
         buffer_refused = np.zeros(n_steps)
+        lift, source_kw = source_steps(weather.second_source, n_steps)
 
         # The hour only matters when a learned gains profile exists (#53);
         # this loop runs thousands of times per solve, so the per-step
@@ -4439,6 +4304,7 @@ class ThermalModel:
                     float(gains_clock[i]) % 24.0 if gains_clock is not None else None
                 ),
                 buffer_exo_kw=0.0 if buffer_exo is None else float(buffer_exo[i]),
+                source=lift[i],
             )
             room_temps[i + 1] = state.room_temperature
             slab_temps[i + 1] = state.slab_temperature
@@ -4448,6 +4314,7 @@ class ThermalModel:
             buffer_refused[i] = self._step_buffer_refused
             if wood_temps is not None:
                 wood_temps[i + 1] = state.wood_tank_temperature
+            source_kw[i] = self._step_source_kw
 
         return (
             room_temps,
@@ -4457,6 +4324,7 @@ class ThermalModel:
             buffer_temps,
             buffer_refused,
             wood_temps,
+            source_track(weather.second_source, source_kw),
         )
 
     def _batch_cop(
@@ -4537,7 +4405,8 @@ class ThermalModel:
         two-zone step about division-vs-reciprocal ulps apply here doubly.
 
         Returns dict of arrays shaped [B, n+1]: room, slab, upper, lower,
-        buffer, wood (None when not modelled), plus refused [B, n].
+        buffer, wood (None when not modelled), plus refused [B, n] and source
+        [B, n], the second source's kW (None without one).
         """
         p = self.params
         heat_per_cop = heat_per_cop_kw(p, np.asarray(power_matrix, dtype=float))
@@ -4559,6 +4428,8 @@ class ThermalModel:
         lower = np.zeros_like(room)
         buf = np.zeros_like(room)
         refused = np.zeros((heat_per_cop.shape[0], n_steps))
+        lift = weather.second_source
+        source = None if lift is None else np.zeros_like(refused)
         wood = None
         if initial_state.wood_tank_temperature is not None:
             wood = np.zeros_like(room)
@@ -4572,14 +4443,11 @@ class ThermalModel:
         throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
         # Uniform across the batch by construction: every row shares the
         # initial state, so the wood probe's presence cannot vary per row.
-        two_tank = (
-            throttled
-            and p.two_tank_modelled
-            and initial_state.wood_tank_temperature is not None
-        )
+        two_tank = throttled and two_tank_active(p, initial_state)
         gains_clock = step_hours if p.internal_gains_profile is not None else None
+        lifts = lift is not None and source_lifts(p, throttled, two_tank)
         # Configuration constants hoisted out of the step (uniform per batch).
-        C_buf = _buffer_capacity(p)
+        C_buf = buffer_capacity(p)
         rad_fraction = p.radiator_power_fraction
         area_ratio = p.upper_floor_area_ratio
         # Two-zone valve geometry: uniform per batch.
@@ -4590,7 +4458,7 @@ class ThermalModel:
             ua_floor = (1.0 - rad_fraction) * design_power / design_dt
         # The single-zone valve's conductance, uniform per batch: every
         # emitter sits on the slab, so the valve's UA is the nameplate
-        # output's. Written out rather than `_valve_ua(p)` because this is a
+        # output's. Written out rather than `valve_ua(p)` because this is a
         # solver hot path and the production-call channel counts the call;
         # the conditional evaluates nothing on an unvalved batch.
         ua_valve = (
@@ -4599,8 +4467,7 @@ class ThermalModel:
             if throttled and not p.two_zone_enabled
             else 0.0
         )
-        if two_tank:
-            C_w = p.wood_tank_thermal_mass
+        C_w = p.wood_tank_thermal_mass
 
         T_upper = upper[:, 0].copy()
         T_lower = lower[:, 0].copy()
@@ -4628,6 +4495,8 @@ class ThermalModel:
             )
             ext = np.maximum(0.0, ext_i)
             exo_i = 0.0 if buffer_exo is None else float(buffer_exo[i])
+            src_i = lift.at(i) if lift is not None and lifts else None
+            source_acc: Any = 0.0  # the second source's kW, summed over sub-steps
             hum_i = float(humidity[i]) if humidity is not None else None
             hour_i = float(gains_clock[i]) % 24.0 if gains_clock is not None else None
 
@@ -4642,7 +4511,7 @@ class ThermalModel:
             # to the configured one when the plan names none.
             vt = float(valve_targets[i]) if valve_targets is not None else None
             if p.two_zone_enabled and throttled:  # the curve's inputs are per step
-                flow_set = _valve_flow_set(p, vt, out_i, u_first, ua_rad + ua_floor, u_second)
+                flow_set = valve_flow_set(p, vt, out_i, u_first, ua_rad + ua_floor, u_second)
             for _sub in range(n_sub):
                 dt = dt_hours / n_sub
                 if p.two_zone_enabled:
@@ -4659,68 +4528,16 @@ class ThermalModel:
                     )
                     if throttled and exo_i:
                         thermal_power = thermal_power + exo_i
-                    if throttled:
-                        supply = (
-                            np.maximum(T_wood, T_buf)
-                            if two_tank and T_wood is not None
-                            else T_buf
+                    if src_i is not None:
+                        q_rad, q_floor, src_rad, src_floor = two_zone_lift(
+                            p, (T_upper, T_slab, T_buf), flow_set, thermal_power,
+                            q_buf_loss, dt, src_i,
                         )
-                        t_mix = np.minimum(supply, flow_set)
-                        q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))
-                        q_floor = np.maximum(
-                            0.0,
-                            ua_floor
-                            * ((T_buf if p.slab_fed_direct else t_mix) - T_slab),
+                    elif throttled:
+                        q_rad, q_floor, wood_draw, q_wood_loss = _valve_two_zone_batch(
+                            p, (T_upper, T_slab, T_buf, T_wood), flow_set, thermal_power,
+                            q_buf_loss, ext, dt, two_tank, (ua_rad, ua_floor, C_buf, C_w),
                         )
-                        floor_temp = np.minimum(T_upper, T_slab)
-                        drawn = q_rad + q_floor
-                        if two_tank and T_wood is not None:
-                            q_wood_loss = p.wood_tank_heat_loss_coefficient * (
-                                T_wood - p.tank_room_temp
-                            )
-                            w = _wood_share_vec(
-                                T_wood, T_buf, flow_set, floor_temp
-                            )
-                            avail_wood = ext - q_wood_loss + C_w * np.maximum(
-                                0.0, T_wood - floor_temp
-                            ) / max(dt, 1e-6)
-                            avail_hp = (
-                                thermal_power
-                                - q_buf_loss
-                                + C_buf
-                                * np.maximum(0.0, T_buf - floor_temp)
-                                / max(dt, 1e-6)
-                            )
-                            wood_draw = np.minimum(
-                                w * drawn, np.maximum(avail_wood, 0.0)
-                            )
-                            hp_draw = np.minimum(
-                                drawn - wood_draw, np.maximum(avail_hp, 0.0)
-                            )
-                            delivered = wood_draw + hp_draw
-                        else:
-                            available = (
-                                thermal_power
-                                - q_buf_loss
-                                + C_buf
-                                * np.maximum(0.0, T_buf - floor_temp)
-                                / max(dt, 1e-6)
-                            )
-                            delivered = np.minimum(
-                                drawn, np.maximum(available, 0.0)
-                            )
-                        # The scalar three-way branch, as multiplicative
-                        # selectors on already-computed values: bit-identical
-                        # in every arm (q*scale, q*1.0, or 0.0 exactly). The
-                        # division guards drawn==0 -- np.where evaluates both
-                        # arms, and an unguarded 0/0 NaN would poison states
-                        # through the subsequent multiplications.
-                        cond_scale = (drawn > delivered) & (delivered > 0.0)
-                        drawn_safe = np.where(drawn > 0.0, drawn, 1.0)
-                        scale = np.where(cond_scale, delivered / drawn_safe, 1.0)
-                        zero = np.where(delivered <= 0.0, 0.0, 1.0)
-                        q_rad = q_rad * scale * zero
-                        q_floor = q_floor * scale * zero
                     else:
                         q_rad = rad_fraction * thermal_power
                         q_floor = (1.0 - rad_fraction) * thermal_power
@@ -4752,6 +4569,10 @@ class ThermalModel:
                             over, (dT_buf - dT_cap) * C_buf, 0.0
                         )
                         dT_buf = np.where(over, dT_cap, dT_buf)
+                    if src_i is not None:
+                        q_rad = q_rad + src_rad
+                        q_floor = q_floor + src_floor
+                        source_acc = source_acc + (src_rad + src_floor)
 
                     dT_upper, dT_lower, dT_slab = self._two_zone_rates(
                         T_upper, T_lower, T_slab, out_i,
@@ -4785,11 +4606,12 @@ class ThermalModel:
                         # beats the calls, and this family is re-planned by
                         # the store itself (#2500), the growth the
                         # production-call channel exempts.
-                        q_slab, dT_sub, refused_sub = _single_valve_rates(
+                        q_slab, dT_sub, refused_sub, source_sub = single_valve_rates(
                             p, T_buf, T_slab, thermal_power + exo_i, out_i,
-                            u_first, vt, dt,
+                            u_first, vt, dt, src_i,
                         )
                         refused_acc = refused_acc + refused_sub
+                        source_acc = source_acc + source_sub
                         thermal_power = q_slab
                         T_buf = T_buf + dT_sub * dt
                     q_slab_to_room = p.slab_heat_transfer * (T_slab - T_room)
@@ -4817,12 +4639,15 @@ class ThermalModel:
                     refused[:, i] = refused_acc / n_sub
                     if wood is not None and T_wood is not None:
                         wood[:, i + 1] = T_wood
+            if source is not None:
+                source[:, i] = source_acc / n_sub
 
         return cast(
             dict[str, np.ndarray],
             {
                 "room": room, "slab": slab, "upper": upper, "lower": lower,
                 "buffer": buf, "wood": wood, "refused": refused,
+                "source": source,
             },
         )
 
@@ -4847,6 +4672,7 @@ class ThermalModel:
         np.ndarray,
         np.ndarray,
         np.ndarray | None,
+        np.ndarray | None,
     ]:
         """Simulate full trajectory with coordinated space + DHW heating.
 
@@ -4862,13 +4688,13 @@ class ThermalModel:
                 so a settle-up reads the end the published arrays end on.
 
         Returns:
-            Tuple of (room_temps, slab_temps, upper_temps, lower_temps,
-                       dhw_temps, buffer_temps, wood_temps or None); a combi
+            Tuple of (room_temps, slab_temps, upper_temps, lower_temps, dhw_temps,
+                       buffer_temps, wood_temps or None, source kW or None); a combi
                        store is one node, so its dhw_temps are its buffer_temps.
         """
         # astuple: the arrays by reference, in the record's field order.
         (outdoor_temps, wind_speeds, precipitation, solar_radiation,
-         humidity, external_heat_kw, _) = astuple(weather)
+         humidity, external_heat_kw, _, _) = astuple(weather)
         n_steps = len(space_power_schedule)
 
         wind_speeds, precipitation, solar_radiation = weather_or_calm(
@@ -4884,6 +4710,7 @@ class ThermalModel:
          wood_temps) = _seeded_tracks(initial_state, n_steps)
         dhw_temps = np.zeros(n_steps + 1)
         dhw_temps[0] = initial_state.dhw_temperature
+        lift, source_kw = source_steps(weather.second_source, n_steps)
 
         state = initial_state
         # The DHW refill coil (v3.15.1): active only with the two-tank
@@ -4911,21 +4738,14 @@ class ThermalModel:
                 solar_radiation=solar_radiation[i],
                 dt_hours=dt_hours,
                 external_heat_kw=(
-                    float(external_heat_kw[i])
-                    if external_heat_kw is not None
-                    else 0.0
-                ),
-                valve_target=(
-                    float(valve_targets[i])
-                    if valve_targets is not None
-                    else None
-                ),
+                    float(external_heat_kw[i]) if external_heat_kw is not None else 0.0),
+                valve_target=float(valve_targets[i]) if valve_targets is not None else None,
                 humidity=_step_humidity(humidity, i),
-                hour_of_day=(
-                    float(hours[i]) if gains_hours_matter else None
-                ),
+                hour_of_day=float(hours[i]) if gains_hours_matter else None,
                 buffer_exo_kw=exo_i,
+                source=lift[i],
             )
+            source_kw[i] = self._step_source_kw
 
             draw_i = float(dhw_draw_rates[i])
             if coil and state.wood_tank_temperature is not None:
@@ -4962,7 +4782,6 @@ class ThermalModel:
             if wood_temps is not None:
                 wood_temps[i + 1] = state.wood_tank_temperature
 
-
         if end_state is not None:
             end_state.append(state)
         return (
@@ -4973,6 +4792,7 @@ class ThermalModel:
             dhw_temps,
             buffer_temps,
             wood_temps,
+            source_track(weather.second_source, source_kw),
         )
 
     def apply_dhw_coil(
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
new file mode 100644
index 0000000000..20472af520
--- /dev/null
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -0,0 +1,475 @@
+"""The store behind a mixing valve: the emitter circuits it feeds, what they
+draw from the tank, and the charge that holds it.
+
+Moved out of ``thermal_model`` whole (R11-OUTSIDE-HYBRID-SOURCE, #4001,
+Markus8510), where the scalar step, its batch twin and the thermostat
+reference call it; nothing here reads ``thermal_model`` at run time, so the
+kernel imports it and never the reverse.
+"""
+
+from __future__ import annotations
+
+import math
+from dataclasses import dataclass, replace
+from typing import TYPE_CHECKING, Any, Callable, cast
+
+import numpy as np
+
+from . import mixing_valve
+
+if TYPE_CHECKING:
+    from .thermal_model import ThermalModel, ThermalParameters, ThermalState
+
+def buffer_capacity(p: ThermalParameters) -> float:
+    """The buffer tank's heat capacity, kWh/K, as every step integrates it:
+    a vanishing configured mass falls back to the 35 L tank's 0.04."""
+    c_buf = p.buffer_tank_thermal_mass
+    return 0.04 if c_buf < 1e-6 else c_buf
+
+
+
+def valve_ua(p: ThermalParameters) -> float:
+    """Every emitter's conductance behind a valve, kW/K, backed out of the
+    nameplate output at the design flow-to-zone difference."""
+    return (
+        p.max_electrical_power * p.cop_nominal_floored
+        / p.emitter_design_delta_t_floored
+    )
+
+
+def valve_flow_set(
+    p: ThermalParameters, valve_target: float | None, outdoor_temp: float,
+    heat_loss_coefficient: float, emitter_ua: float,
+    lower_heat_loss_coefficient: float = 0.0,
+) -> float:
+    """The flow temperature the valve regulates to this step. A per-step
+    ``valve_target`` (how a commanded valve holds its charge) beats the
+    configured target; an unconfigured one is the top of the comfort band.
+
+    A single-zone valve feeds every emitter into the slab, which reaches the
+    room through ``slab_heat_transfer`` in series, and the room's
+    ``internal_gains`` cover part of its loss: the curve holds its target only
+    with both in it (R11-VALVE-REFERENCE). Two zones take the upper floor's
+    loss and ``lower_heat_loss_coefficient``: a direct slab sums them; behind a
+    valve-fed slab each term weighs a zone as the steady ``_two_zone_rates``
+    solution weighs it in the room the thermostat reads (R11-SEAM-two-zone-slab)."""
+    target = (p.mixing_valve_target or p.comfort_ceiling) if valve_target is None else float(valve_target)
+    free_heat_kw = 0.0
+    if not p.two_zone_enabled:
+        k_slab = p.slab_heat_transfer_floored
+        emitter_ua = emitter_ua * k_slab / (emitter_ua + k_slab)
+        free_heat_kw = p.internal_gains
+    elif p.slab_fed_direct:
+        heat_loss_coefficient += lower_heat_loss_coefficient
+    else:
+        r, c, k_slab = p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_heat_transfer_floored
+        ua_rad = p.radiator_power_fraction * emitter_ua
+        ua_floor = (1.0 - p.radiator_power_fraction) * emitter_ua
+        ua_slab = ua_floor * k_slab / (ua_floor + k_slab)  # the slab in series
+        w_upper = r * (ua_slab + lower_heat_loss_coefficient + c) + (1.0 - r) * c
+        w_lower = r * c + (1.0 - r) * (ua_rad + heat_loss_coefficient + c)
+        w_sum = w_upper + w_lower
+        free_heat_kw = (w_upper * r + w_lower * (1.0 - r)) * p.internal_gains / w_sum
+        emitter_ua = (w_upper * ua_rad + w_lower * ua_slab) / w_sum
+        heat_loss_coefficient = (
+            w_upper * heat_loss_coefficient + w_lower * lower_heat_loss_coefficient) / w_sum
+    return mixing_valve.flow_setpoint(
+        target_temp=target,
+        outdoor_temp=outdoor_temp,
+        heat_loss_coefficient=heat_loss_coefficient,
+        emitter_ua=emitter_ua,
+        free_heat_kw=free_heat_kw,
+    )
+
+
+def _tank_bounded_draw(
+    drawn: Any, thermal_power: Any, q_buf_loss: Any, c_buf: float,
+    T_buf: Any, floor_temp: Any, dt_hours: float,
+) -> Any:
+    """What the emitters receive of ``drawn``: no more than this step's
+    input less standing loss plus the heat the tank holds above the coldest
+    store it feeds (the energy bound, never a temperature clip)."""
+    available = (
+        thermal_power
+        - q_buf_loss
+        + c_buf
+        * np.maximum(0.0, T_buf - floor_temp)
+        / max(dt_hours, 1e-6)
+    )
+    return np.minimum(drawn, np.maximum(available, 0.0))
+
+
+def single_valve_rates(
+    p: ThermalParameters, T_buf: Any, T_slab: Any, thermal_power: Any,
+    outdoor_temp: float, u_eff: float, valve_target: float | None,
+    dt_hours: float, source: SourceStep | None = None,
+) -> tuple[Any, Any, Any, Any]:
+    """The single-zone tank behind a valve: (slab delivery kW, dT_buf K/h,
+    refused kW, second-source kW), floats or batch arrays through one
+    expression.
+
+    The two-zone throttled law with every emitter on the slab: the pump
+    charges the tank, the valve feeds the slab at the curve (or the tank
+    when colder), the draw is bounded by the energy the tank holds above
+    the slab, and the ``buffer_max_temp`` clamp books what it refuses.
+    """
+    ua = valve_ua(p)
+    c_buf = buffer_capacity(p)
+    flow_set = valve_flow_set(p, valve_target, outdoor_temp, u_eff, ua)
+    q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
+        T_buf - p.tank_room_temp
+    )
+    source_kw: Any = 0.0
+    lifted = source_active(source)
+    if lifted:
+        # A priced source in series on the flow (R11-OUTSIDE-HYBRID-SOURCE):
+        # the tank gives its share, the source the rest, the slab both.
+        (q_slab,), (source_kw,) = series_lift(
+            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,
+            lambda drawn: _tank_bounded_draw(
+                drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours),
+            cast(SourceStep, source), p.emitter_design_delta_t_floored,
+        )
+    else:
+        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))
+        q_slab = _tank_bounded_draw(
+            drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours
+        )
+    dT_buf = (thermal_power - q_slab - q_buf_loss) / c_buf
+    headroom_k = np.maximum(0.0, p.buffer_max_temp - T_buf)
+    dT_cap = headroom_k / max(dt_hours, 1e-6)
+    refused = np.maximum(0.0, dT_buf - dT_cap) * c_buf
+    # Off, the slab gets the store's draw exactly as before the source existed.
+    q_emitted = q_slab + source_kw if lifted else q_slab
+    return q_emitted, np.minimum(dT_buf, dT_cap), refused, source_kw
+
+
+def _valve_draw_circuits(
+    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
+    wind_speed: float, precipitation: float,
+) -> list[tuple[float, float, float]]:
+    """Each emitter circuit behind the valve as ``(ua kW/K, the highest
+    water temperature it sees, the zone it heats)``, at the configured
+    curve: the circuits ``single_valve_rates`` and
+    ``_valve_two_zone_delivery`` draw through (a direct slab sees raw tank
+    water, so no curve caps it)."""
+    p = model.params
+    if not p.two_zone_enabled:
+        ua = valve_ua(p)
+        u_eff = model.effective_heat_loss_coefficient(
+            p.heat_loss_coefficient, wind_speed, precipitation)
+        flow_set = valve_flow_set(p, None, outdoor_temp, u_eff, ua)
+        return [(ua, flow_set, state.slab_temperature)]
+    ua_rad = p.radiator_power_fraction * valve_ua(p)
+    ua_floor = (1.0 - p.radiator_power_fraction) * valve_ua(p)
+    u_upper, u_lower = model._zone_loss(wind_speed, precipitation)
+    flow_set = valve_flow_set(
+        p, None, outdoor_temp, u_upper, ua_rad + ua_floor, u_lower)
+    return [
+        (ua_rad, flow_set, state.upper_floor_temperature),
+        (ua_floor, math.inf if p.slab_fed_direct else flow_set,
+         state.slab_temperature),
+    ]
+
+
+def _circuit_draw(circuits: list[tuple[float, float, float]], tank: float) -> float:
+    """What the circuits draw from a tank at ``tank`` degC, kW."""
+    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)
+
+
+def valve_hold_temperature(
+    model: "ThermalModel", state: ThermalState, need_kw: float,
+    outdoor_temp: float, wind_speed: float, precipitation: float,
+) -> float:
+    """The lowest tank temperature whose draw behind the valve is ``need_kw``.
+
+    Capped at the curve the valve mixes down to and ``buffer_max_temp``: heat
+    above it reaches no emitter. Where a thermostat keeps its tank
+    (R10-BUFFER-STORE), and so where its first step starts from.
+    """
+    p = model.params
+    circuits = _valve_draw_circuits(
+        model, state, outdoor_temp, wind_speed, precipitation)
+    # The draw is piecewise linear in the tank temperature, kinked where a
+    # circuit starts drawing (its zone) and where its curve caps it; the
+    # highest kink is the curve's top, or the cap behind a direct slab.
+    # Its inverse is the same line read the other way, and a need past the
+    # highest kink's draw holds that kink.
+    kinks = sorted({
+        min(t, p.buffer_max_temp) for _, top, zone in circuits for t in (top, zone)
+    })
+    return float(np.interp(need_kw, [_circuit_draw(circuits, k) for k in kinks], kinks))
+
+
+def valve_top_draw(
+    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
+    wind_speed: float, precipitation: float,
+) -> float:
+    """The most the emitters can draw behind the valve, kW: the tank at the
+    curve's top (or ``buffer_max_temp``), past which a hotter tank adds nothing."""
+    circuits = _valve_draw_circuits(
+        model, state, outdoor_temp, wind_speed, precipitation)
+    return _circuit_draw(circuits, model.params.buffer_max_temp)
+
+
+
+def valve_top_equilibrium(
+    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
+    wind_speed: float, precipitation: float, solar_radiation: float,
+) -> ThermalState | None:
+    """The two-zone house where the plant settles with every circuit behind
+    the valve drawing at the curve's top (``valve_top_draw``): the floors
+    apart, radiators above, slab-fed floor below -- the warmest steady state
+    the valve lets through. ``None`` where a circuit's top sits at or below
+    the zone it heats, which draws nothing there.
+
+    With each zone below its circuit's top the plant's rates
+    (``_two_zone_rates``) are affine in the three zone temperatures, so one
+    linear solve of them is the equilibrium, exact.
+    """
+    p = model.params
+    (ua_rad, top_rad, _), (ua_floor, top_floor, _) = _valve_draw_circuits(
+        model, state, outdoor_temp, wind_speed, precipitation)
+    t_rad, t_floor = min(top_rad, p.buffer_max_temp), min(top_floor, p.buffer_max_temp)
+    u_upper, u_lower = model._zone_loss(wind_speed, precipitation)
+
+    def rates(x: np.ndarray) -> np.ndarray:
+        return np.array(model._two_zone_rates(
+            x[0], x[1], x[2], outdoor_temp, ua_rad * (t_rad - x[0]),
+            ua_floor * (t_floor - x[2]), u_upper, u_lower, solar_radiation, None))
+
+    x0 = np.array([state.upper_floor_temperature, state.lower_floor_temperature, state.slab_temperature])
+    at_x0 = rates(x0)
+    upper, lower, slab = x0 + np.linalg.solve(
+        np.column_stack([rates(x0 + e) - at_x0 for e in np.eye(3)]), -at_x0)
+    if upper >= t_rad or slab >= t_floor:
+        return None
+    return replace(
+        state,
+        room_temperature=float(upper * p.upper_floor_area_ratio
+                               + lower * (1.0 - p.upper_floor_area_ratio)),
+        upper_floor_temperature=float(upper), lower_floor_temperature=float(lower),
+        slab_temperature=float(slab),
+    )
+
+
+def valve_charge_demand(
+    model: "ThermalModel", state: ThermalState, need_kw: float,
+    outdoor_temp: float, wind_speed: float, precipitation: float,
+    dt_hours: float,
+) -> float:
+    """Thermal kW a pump behind a valve makes this step so its emitters
+    receive ``need_kw`` the next: what they draw at the tank's present
+    temperature, its standing loss, and the charge that moves the tank to
+    the lowest temperature whose draw is ``need_kw`` -- never past the
+    curve the valve mixes down to, nor ``buffer_max_temp``.
+
+    The thermostat reference's tank law (R10-BUFFER-STORE): sizing the
+    pump to the emitters' need alone charged the tank toward its cap
+    whenever the need exceeded what the curve delivers, and the refused
+    heat was paid for and reported as savings. Heat above the curve
+    reaches no emitter, so a thermostat never buys it.
+    """
+    if need_kw <= 0.0:
+        return 0.0  # no demand: the pump idles and the tank coasts
+    p = model.params
+    circuits = _valve_draw_circuits(
+        model, state, outdoor_temp, wind_speed, precipitation)
+    tank = state.buffer_tank_temperature
+    goal = valve_hold_temperature(
+        model, state, need_kw, outdoor_temp, wind_speed, precipitation)
+    loss = p.buffer_tank_heat_loss_coefficient * (tank - p.tank_room_temp)
+    return (
+        _circuit_draw(circuits, tank) + loss
+        + buffer_capacity(p) * (goal - tank) / dt_hours
+    )
+
+
+@dataclass(frozen=True, slots=True)
+class SourceStep:
+    """A priced second heat source at one step (R11-OUTSIDE-HYBRID-SOURCE, #4001,
+    Markus8510): a boiler, pellet stove or district-heat exchanger in series on
+    the emitters' flow, after the pump's store.
+
+    ``capacity_kw`` is the most it delivers, ``math.inf`` uncapped; zero or
+    less is off, which the kernel reads as no source at all.
+    ``hold_temp_c`` is the temperature it holds its section at, ``None`` for
+    one that only tops the flow up to the curve. ``design_spread_k`` is the
+    emitters' flow-to-return spread at the design point, kelvin.
+    """
+
+    capacity_kw: float
+    hold_temp_c: float | None
+    design_spread_k: float
+
+
+@dataclass(frozen=True, kw_only=True)
+class SecondSource:
+    """The source over a horizon: a capacity per step, zero where it is not
+    available, with the hold temperature and the design spread it keeps."""
+
+    capacity_kw: np.ndarray
+    hold_temp_c: float | None = None
+    design_spread_k: float
+
+    def at(self, i: int) -> SourceStep | None:
+        """Step ``i``'s source, ``None`` where its capacity is zero (off)."""
+        cap = float(self.capacity_kw[i])
+        if not cap > 0.0:
+            return None
+        return SourceStep(cap, self.hold_temp_c, self.design_spread_k)
+
+
+def source_steps(
+    series: SecondSource | None, n_steps: int,
+) -> tuple[list[SourceStep | None], np.ndarray]:
+    """A trajectory's source per step, ``None`` throughout without one, and
+    the zeroed track its steps book their kW on."""
+    steps: list[SourceStep | None] = (
+        [None] * n_steps if series is None else [series.at(i) for i in range(n_steps)])
+    return steps, np.zeros(n_steps)
+
+
+def source_track(series: SecondSource | None, track: np.ndarray) -> np.ndarray | None:
+    """The track a trajectory returns: ``None`` without a source."""
+    return None if series is None else track
+
+
+def source_active(source: SourceStep | None) -> bool:
+    """Whether a step's source delivers at all: off is ``None`` or no capacity."""
+    return source is not None and source.capacity_kw > 0.0
+
+
+def source_lifts(p: ThermalParameters, throttled: bool, two_tank: bool) -> bool:
+    """Whether the plant can carry a source in series on the flow: behind a
+    valve, and on two zones neither with a wood tank nor a direct slab (the
+    layouts the mode refuses, which the kernel reads as no source)."""
+    return throttled and not (p.two_zone_enabled and (two_tank or p.slab_fed_direct))
+
+
+def _circuit_total(terms: list[Any]) -> Any:
+    """Left-to-right sum of per-circuit terms: builtin ``sum`` compensates on
+    exact floats and not on arrays, which would split the scalar step from its
+    batch twin."""
+    total = terms[0]
+    for term in terms[1:]:
+        total = total + term
+    return total
+
+
+def series_lift(
+    circuits: list[tuple[Any, Any]], flow_c: Any, tank_c: Any,
+    bound: Callable[[Any], Any], source: SourceStep, design_dt_k: float,
+) -> tuple[list[Any], list[Any]]:
+    """Each emitter circuit's heat split between the store and the source:
+    ``(store kW per circuit, source kW per circuit)``, floats or batch arrays
+    through one expression, so the scalar step and its twin agree bit for bit.
+
+    ``circuits`` is ``(emitter kW at the curve, zone degC)`` per circuit. The
+    water-side capacity rate is the emitter conductance times the design
+    flow-to-zone difference over the design spread, so the return is the
+    flow less the flow-to-zone difference scaled by spread over design
+    difference. Water leaves the store's section at the tank, no hotter than
+    the lift-to temperature: the larger of the curve and the source's hold.
+    So the store's share is (min(tank, lift) - return) / (lift - return). It
+    is one at or above the lift, today's law. Below the return it is
+    negative: the source warms the store, and its fuel is booked. The source covers the
+    rest, clipped to its capacity; a clip lowers what the emitters receive
+    (never below zero), and ``bound`` (the caller's tank energy bound,
+    ``_tank_bounded_draw``) caps the store's total draw, scaling each
+    circuit's store share alike.
+    """
+    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)
+    spread_ratio = source.design_spread_k / design_dt_k
+    stores, sources = [], []
+    for q_kw, zone_c in circuits:
+        return_c = flow_c - np.maximum(0.0, flow_c - zone_c) * spread_ratio
+        span_k = lift_c - return_c
+        share = np.where(
+            span_k > 0.0,
+            (np.minimum(tank_c, lift_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),
+            1.0,
+        )
+        stores.append(share * q_kw)
+        sources.append(q_kw - share * q_kw)
+    total_kw = _circuit_total(sources)
+    clip = np.where(
+        total_kw > source.capacity_kw,
+        source.capacity_kw / np.where(total_kw > 0.0, total_kw, 1.0),
+        1.0,
+    )
+    sources = [src * clip for src in sources]
+    stores = [np.maximum(0.0, st + src) - src for st, src in zip(stores, sources)]
+    drawn = _circuit_total(stores)
+    bounded = bound(drawn)
+    scale = np.where(drawn > bounded, bounded / np.where(drawn > 0.0, drawn, 1.0), 1.0)
+    return [st * scale for st in stores], sources
+
+
+
+def two_zone_uas(p: ThermalParameters) -> tuple[float, float]:
+    """The radiator and floor circuits' conductances behind a two-zone valve,
+    kW/K, backed out of the nameplate output at the design flow-to-zone
+    difference: the expressions ``_valve_two_zone_delivery`` and the batch
+    twin write out."""
+    design_power = p.max_electrical_power * p.cop_nominal_floored
+    design_dt = p.emitter_design_delta_t_floored
+    return (
+        p.radiator_power_fraction * design_power / design_dt,
+        (1.0 - p.radiator_power_fraction) * design_power / design_dt,
+    )
+
+
+def two_zone_lift(
+    p: ThermalParameters, temps: tuple[Any, Any, Any], flow_set: Any,
+    thermal_power: Any, q_buf_loss: Any, dt_hours: float, source: SourceStep,
+) -> tuple[Any, Any, Any, Any]:
+    """The two-zone valve's circuits under a priced second source, kW.
+
+    ``temps`` is the upper floor, slab and tank. Returns the radiators and the
+    floor from the store, then the radiators and the floor from the source.
+    One expression serves the scalar step and its batch twin. The store's
+    draw is bounded above the coldest zone it feeds, as without the source."""
+    T_upper, T_slab, T_buf = temps
+    ua_rad, ua_floor = two_zone_uas(p)
+    floor_temp = np.minimum(T_upper, T_slab)
+    (st_rad, st_floor), (src_rad, src_floor) = series_lift(
+        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),
+         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],
+        flow_set, T_buf,
+        lambda drawn: _tank_bounded_draw(
+            drawn, thermal_power, q_buf_loss, buffer_capacity(p), T_buf,
+            floor_temp, dt_hours),
+        source, p.emitter_design_delta_t_floored,
+    )
+    return st_rad, st_floor, src_rad, src_floor
+
+
+def two_tank_active(p: ThermalParameters, state: ThermalState) -> bool:
+    """Whether a valved step models the wood tank as its own store (issue
+    #40): the layout gates it on and the state carries a real wood
+    temperature; either missing reduces to the single tank, the stale-probe
+    fallback included."""
+    return p.two_tank_modelled and state.wood_tank_temperature is not None
+
+
+def lift_delivery(
+    p: ThermalParameters, state: ThermalState, delivery: tuple[float, float],
+    thermal_power: float, q_buf_loss: float, valve_target: float | None,
+    outdoor_temp: float, zone_loss: tuple[float, float], dt_hours: float,
+    source: SourceStep | None,
+) -> tuple[float, float, float, float]:
+    """The scalar two-zone valve step's ``(q_rad, q_floor)`` from the store
+    and the source's kW on each circuit: ``delivery`` (the store law's) and
+    no source heat where no source lifts this step, else ``two_zone_lift``
+    at the curve the valve holds."""
+    if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):
+        return delivery[0], delivery[1], 0.0, 0.0
+    ua_rad, ua_floor = two_zone_uas(p)
+    flow_set = valve_flow_set(
+        p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
+    lift = two_zone_lift(
+        p, (state.upper_floor_temperature, state.slab_temperature,
+            state.buffer_tank_temperature),
+        flow_set, thermal_power, q_buf_loss, dt_hours, cast(SourceStep, source))
+    return float(lift[0]), float(lift[1]), float(lift[2]), float(lift[3])
diff --git a/dev/audit/harnesses/cop_dither_fabric.py b/dev/audit/harnesses/cop_dither_fabric.py
index 9cb4d5740b..21078fb548 100644
--- a/dev/audit/harnesses/cop_dither_fabric.py
+++ b/dev/audit/harnesses/cop_dither_fabric.py
@@ -109,7 +109,7 @@ def run(true: float, cycles: int = CYCLES, outdoor_c: float = 2.0, two_zone: boo
             now = START + timedelta(hours=step * DT_H)
             outdoor = outdoor_c + 3.0 * math.sin(2 * math.pi * (step * DT_H) / 24.0)
             drawn = ASKED_KW * coord._cop_scale / true
-            room, slab, upper, lower, _, _, _ = plant.simulate_trajectory(
+            room, slab, upper, lower, _, _, _, _ = plant.simulate_trajectory(
                 initial_state=state, power_schedule=np.array([drawn]),
                 weather=WeatherSeries(outdoor_temps=np.array([outdoor]), wind_speeds=np.array([0.0]),
                                       precipitation=np.array([0.0]), solar_radiation=np.array([0.0])),
diff --git a/dev/audit/harnesses/k1725_blas_kernel_gap.py b/dev/audit/harnesses/k1725_blas_kernel_gap.py
index 09ab5137e6..598faccf10 100644
--- a/dev/audit/harnesses/k1725_blas_kernel_gap.py
+++ b/dev/audit/harnesses/k1725_blas_kernel_gap.py
@@ -146,7 +146,7 @@ def dhw_setup(start=datetime(2026, 1, 15)):
 
 
 def score(m, pw, st, ot, wi, ra, so, pr, min_t=16.5):
-    room, _, _, _, _, _, _ = m.simulate_trajectory(st, pw, WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so), dt_hours=DT)
+    room, _, _, _, _, _, _, _ = m.simulate_trajectory(st, pw, WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so), dt_hours=DT)
     return (float(np.sum(pr * pw * DT)),
             float(np.maximum(0, min_t - room[1:]).sum()))
 
diff --git a/dev/audit/harnesses/r10_sav_baseline.py b/dev/audit/harnesses/r10_sav_baseline.py
index 138d6151bf..1fdb18676f 100644
--- a/dev/audit/harnesses/r10_sav_baseline.py
+++ b/dev/audit/harnesses/r10_sav_baseline.py
@@ -161,7 +161,7 @@ def arm_null(days: int = 2, replan: int = 4) -> bool:
         kwh_base += pending["baseline_kw"] * DT
         led.observe_spot_and_settle_savings(now, float(pr[k]), pending, power * DT, DT)
         led.add(now, "spot", kwh=power * DT, sek=power * DT * float(pr[k]))
-        room, slab, up, lo, _, _, _ = model.simulate_trajectory(
+        room, slab, up, lo, _, _, _, _ = model.simulate_trajectory(
             initial_state=state, power_schedule=np.array([power]),
             weather=WeatherSeries(outdoor_temps=out[k:k + 1], wind_speeds=wind[k:k + 1],
                                   precipitation=rain[k:k + 1], solar_radiation=sol[k:k + 1]),
diff --git a/dev/audit/harnesses/r11_outside_hybrid_source.py b/dev/audit/harnesses/r11_outside_hybrid_source.py
new file mode 100644
index 0000000000..03008d893d
--- /dev/null
+++ b/dev/audit/harnesses/r11_outside_hybrid_source.py
@@ -0,0 +1,111 @@
+"""R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510): a priced second source in series on a valve's flow, part 1 (the kernel).
+
+    PYTHONPATH=tests/hastub:tests:custom_components \\
+        python3 dev/audit/harnesses/r11_outside_hybrid_source.py
+
+Synthetic installs only: the golden fixtures' house (``profiles.house``),
+single-zone and two-zone, valve ``manual`` at 21 C, a 750 l buffer capped at
+70 C, -5 C outdoor, calm, dark, pump at 1.5 kW for 96 quarter-hour steps from
+a 20 C house and a 30 C tank, unless a row says otherwise.
+
+  share   the store's share of the emitter heat against the tank temperature
+          at the curve the valve holds (``valve_flow_set``): ``kernel`` is
+          ``valve_store.series_lift``'s store kW over the emitter kW;
+          ``water`` is the water-side balance written out here from the mass
+          flow (capacity rate = design output / design spread, return = flow -
+          q / rate, store heat = rate * (min(tank, lift) - return), normalised
+          to the curve's delivery). ``diff`` is kernel - water.
+  spread  the share at a 26 C tank (between return and curve) for a design spread of 3, 5 and 10 K.
+  hold    the share at a 40 C tank for no hold and a section held at 45 and 55 C.
+  null    ``max|zero - none|`` over every scalar track and batch key: the
+          trajectory with a zero-capacity source against one with none;
+          ``hot`` the source kW booked at the first step from a 58 C tank.
+  cap     capacity inf, 2, 1, 0.5, 0.2 kW: source kWh over the day, its
+          largest step kW, the last room temperature.
+
+The control for the share arm is its perturbation: a law not reading the
+spread or the hold would print one value across each row.
+"""
+
+import math
+
+import numpy as np
+
+from heatpump_optimizer import valve_store as vs
+from heatpump_optimizer.thermal_model import (
+    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
+from profiles import house
+
+N = 96
+OUT = -5.0
+
+
+def params(two_zone):
+    cfg = {**house(two_zone=two_zone, dhw=False), "mixing_valve_mode": "manual",
+           "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0,
+           "mixing_valve_target": 21.0}
+    p = ThermalParameters.from_config(cfg)
+    p.dhw_enabled = False
+    return p
+
+
+def water_share(flow, zone, tank, spread, design_dt, hold=None):
+    """The store's share from the circulating water alone, per unit of the curve's delivery."""
+    ua = 1.0  # cancels: the share is a ratio of heats carried by one flow
+    q = ua * (flow - zone)
+    rate = ua * design_dt / spread
+    ret = flow - q / rate
+    lift = flow if hold is None else max(flow, hold)
+    return rate * (min(tank, lift) - ret) * (flow - ret) / (lift - ret) / q
+
+
+def kernel_share(flow, zone, tank, spread, design_dt, hold=None):
+    q = 2.0
+    (st,), _ = vs.series_lift([(q, zone)], flow, tank, lambda d: d,
+                              vs.SourceStep(math.inf, hold, spread), design_dt)
+    return float(st) / q
+
+
+p1 = params(False)
+assert p1.mixing_valve_mode == "manual" and not p1.two_zone_enabled
+m1 = ThermalModel(p1)
+flow = vs.valve_flow_set(p1, None, OUT, m1.effective_heat_loss_coefficient(
+    p1.heat_loss_coefficient, 0.0, 0.0), vs.valve_ua(p1))
+slab, dd = 22.0, p1.emitter_design_delta_t_floored
+print(f"curve {flow:.3f} C, slab {slab:.1f} C, design flow-to-zone {dd:.1f} K")
+for tank in np.arange(22.0, 44.0, 2.0):
+    k, w = kernel_share(flow, slab, tank, 5.0, dd), water_share(flow, slab, tank, 5.0, dd)
+    print(f"share tank {tank:4.1f}: kernel {k:+.6f} water {w:+.6f} diff {k - w:+.2e}")
+for spread in (3.0, 5.0, 10.0):
+    k, w = kernel_share(flow, slab, 26.0, spread, dd), water_share(flow, slab, 26.0, spread, dd)
+    print(f"spread {spread:4.1f} K: kernel {k:+.6f} water {w:+.6f}")
+for hold in (None, 45.0, 55.0):
+    k, w = kernel_share(flow, slab, 40.0, 5.0, dd, hold), water_share(flow, slab, 40.0, 5.0, dd, hold)
+    print(f"hold {hold}: kernel {k:+.6f} water {w:+.6f}")
+
+
+def run(p, cap, tank=30.0, n=N, power=1.5):
+    m = ThermalModel(p)
+    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                      lower_floor_temperature=20.0, buffer_tank_temperature=tank,
+                      outdoor_temperature=OUT)
+    src = None if cap is None else vs.SecondSource(capacity_kw=np.full(n, cap), design_spread_k=5.0)
+    w = WeatherSeries(outdoor_temps=np.full(n, OUT), second_source=src)
+    return (m.simulate_trajectory(st, np.full(n, power), w),
+            m.simulate_trajectory_batch(st, np.full((2, n), power), w))
+
+
+for label, two_zone in (("single", False), ("two-zone", True)):
+    p = params(two_zone)
+    (none, noneb), (zero, zerob) = run(p, None), run(p, 0.0)
+    gap = max(float(np.max(np.abs(np.asarray(a) - np.asarray(b))))
+              for a, b in zip(none[:7], zero[:7]) if a is not None)
+    gapb = max(float(np.max(np.abs(noneb[k] - zerob[k]))) for k in noneb if noneb[k] is not None)
+    (hot, _) = run(p, math.inf, tank=58.0, n=1, power=0.0)
+    print(f"null {label}: max|zero - none| scalar {gap:.1e} batch {gapb:.1e}; "
+          f"source track none={none[7]} zero sum {float(zero[7].sum()):.1f}; hot {float(hot[7][0]):.6f} kW")
+    for cap in (math.inf, 2.0, 1.0, 0.5, 0.2):
+        (sc, _) = run(p, cap)
+        print(f"cap {label} {cap:>4}: source {float(sc[7].sum()) * 0.25:7.3f} kWh, "
+              f"max {float(sc[7].max()):.3f} kW, room {float(sc[0][-1]):.3f} C")
+    print(f"cap {label} none: room {float(none[0][-1]):.3f} C")
diff --git a/dev/audit/harnesses/r11_two_zone_slab.py b/dev/audit/harnesses/r11_two_zone_slab.py
index 3116b95f95..c45daf89cb 100644
--- a/dev/audit/harnesses/r11_two_zone_slab.py
+++ b/dev/audit/harnesses/r11_two_zone_slab.py
@@ -29,7 +29,8 @@ import numpy as np
 
 from heatpump_optimizer.optimizer import _thermostat_held_state
 from heatpump_optimizer.thermal_model import (
-    ThermalModel, ThermalParameters, ThermalState, WeatherSeries, _valve_draw_circuits)
+    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
+from heatpump_optimizer.valve_store import _valve_draw_circuits
 from profiles import house
 
 
diff --git a/dev/programme/delivery/4106.md b/dev/programme/delivery/4106.md
new file mode 100644
index 0000000000..65fbb92813
--- /dev/null
+++ b/dev/programme/delivery/4106.md
@@ -0,0 +1 @@
+- [#4106](https://github.com/tvofi/heatpump_optimizer/pull/4106) — **open**, R11-OUTSIDE-HYBRID-SOURCE: r11 outside hybrid source (R11-OUTSIDE-HYBRID-SOURCE)
diff --git a/docs/architecture.md b/docs/architecture.md
index 3174418eff..57b538b379 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -179,6 +179,7 @@ custom_components/heatpump_optimizer/
 │
 │   # Plumbing and layout
 ├── mixing_valve.py       # The valve that lets a buffer tank actually store heat
+├── valve_store.py        # The store behind the valve: circuit draw, charge, a priced source's lift
 ├── topology.py           # One description of the configured system, shared by
 │                         #   every picture of it
 ├── pump_schedule.py      # Hot-water circulation and space pump windows
diff --git a/tests/backtest.py b/tests/backtest.py
index f6cdd1917e..f8e7dd128c 100644
--- a/tests/backtest.py
+++ b/tests/backtest.py
@@ -69,7 +69,7 @@ def build_case(two_zone: bool, dhw: bool):
 
 def score(model, opt_cfg, power, price_series, outdoor, wind, rain, solar, state):
     """Cost and realised comfort of an arbitrary power schedule."""
-    room, slab, upper, lower, _, _, _ = model.simulate_trajectory(
+    room, slab, upper, lower, _, _, _, _ = model.simulate_trajectory(
         initial_state=state,
         power_schedule=power,
         weather=WeatherSeries(
@@ -347,7 +347,7 @@ def _storage_arm(volume: float, price_profile: str):
     # reference the integration's own settlement uses. Symmetric because the
     # arms are peers, not a plan against a thermostat: a surplus carried into
     # tomorrow is worth exactly what a deficit costs.
-    room, slab, upper, lower, buf, _, _ = model.simulate_trajectory(
+    room, slab, upper, lower, buf, _, _, _ = model.simulate_trajectory(
         state, power,
         WeatherSeries(outdoor_temps=outdoor, wind_speeds=wind,
                       precipitation=rain, solar_radiation=solar),
@@ -438,7 +438,7 @@ def _furnace_arm(informed: bool, burn: np.ndarray):
     power = np.asarray(result.power_schedule)
     # Score under the real physics: the fire burns whether or not the plan
     # knew about it.
-    room, slab, upper, lower, _, _, _ = model.simulate_trajectory(
+    room, slab, upper, lower, _, _, _, _ = model.simulate_trajectory(
         state, power,
         WeatherSeries(outdoor_temps=outdoor, wind_speeds=wind,
                       precipitation=rain, solar_radiation=solar,
diff --git a/tests/closures.json b/tests/closures.json
index 56e7405323..131b773bf1 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -299,6 +299,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -364,6 +365,7 @@
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/backtest.py",
    "tests/harness.py",
@@ -492,6 +494,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -622,6 +625,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -753,6 +757,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -889,6 +894,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -1027,6 +1033,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -1187,6 +1194,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -1327,6 +1335,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -1457,6 +1466,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -1626,6 +1636,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -1786,6 +1797,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -2017,6 +2029,7 @@
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/edge.py",
    "tests/hastub/homeassistant/__init__.py",
@@ -2217,6 +2230,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -2797,6 +2811,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3015,6 +3030,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3182,6 +3198,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3313,6 +3330,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3456,6 +3474,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3592,6 +3611,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3745,6 +3765,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3899,6 +3920,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4076,6 +4098,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4272,6 +4295,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4486,6 +4510,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4897,6 +4922,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4988,6 +5014,7 @@
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
@@ -5099,6 +5126,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5226,6 +5254,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5294,6 +5323,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
@@ -5424,6 +5454,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5544,6 +5575,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5587,6 +5619,7 @@
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
@@ -5698,6 +5731,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -6185,6 +6219,7 @@
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
+   "dev/audit/harnesses/r11_outside_hybrid_source.py",
    "dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py",
    "dev/audit/harnesses/r11_owner_criteria.py",
    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
@@ -7542,7 +7577,7 @@
   },
   "tests/block_duty.py": {
    "rc": 0,
-   "seconds": 15.4
+   "seconds": 17.7
   },
   "tests/boost_drift_replay.py": {
    "rc": 0,
@@ -7566,7 +7601,7 @@
   },
   "tests/cycle_lane.py": {
    "rc": 0,
-   "seconds": 58.8
+   "seconds": 64.3
   },
   "tests/debug_collect.py": {
    "rc": 0,
@@ -7578,7 +7613,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 56.1
+   "seconds": 26.0
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7602,11 +7637,11 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 5.1
+   "seconds": 2.3
   },
   "tests/features_inputs.py": {
    "rc": 0,
-   "seconds": 41.7
+   "seconds": 18.2
   },
   "tests/features_model.py": {
    "rc": 0,
@@ -7634,7 +7669,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 25.3
+   "seconds": 10.1
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7646,7 +7681,7 @@
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 19.7
+   "seconds": 8.9
   },
   "tests/manual_plan.py": {
    "rc": 0,
@@ -7666,7 +7701,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 1.8
+   "seconds": 0.8
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7674,7 +7709,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1763.7
+   "seconds": 765.3
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7682,7 +7717,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 0.3
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/features.py b/tests/features.py
index c369adc6c9..d0cf4a83e9 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -6959,7 +6959,7 @@ def _grad_parity(two_zone, wood=False, valve=None, extra_cfg=None, label="",
         step_hours=7.0 + 0.25 * np.arange(powers.shape[1]))
     mism = []
     for b in range(powers.shape[0]):
-        r, s, u, l, buf, _, wood = m.simulate_trajectory(
+        r, s, u, l, buf, _, wood, _ = m.simulate_trajectory(
             st, powers[b], _WS(ot, wi, ra, so, hum, ext), dt_hours=0.25,
             step_hours=7.0 + 0.25 * np.arange(len(powers[b])))
         refs = (("room", batch["room"][b], r), ("slab", batch["slab"][b], s),
@@ -6988,7 +6988,7 @@ def _grad_parity(two_zone, wood=False, valve=None, extra_cfg=None, label="",
     targets = np.full(n, 21.0)
 
     def space_obj(x):
-        rr, _, _, _, _, _, _ = m.simulate_trajectory(
+        rr, _, _, _, _, _, _, _ = m.simulate_trajectory(
             st, np.clip(x, 0.0, None), _WS(ot, wi, ra, so, hum, ext),
             dt_hours=0.25, step_hours=7.0 + 0.25 * np.arange(len(x)))
         room = rr[1:]
@@ -11260,8 +11260,8 @@ _tr280 = _m_valve.simulate_trajectory(
 )
 R.check(
     "simulate_trajectory returns the buffer trajectory",
-    len(_tr280) == 7 and _tr280[4] is not None and len(_tr280[4]) == 97,
-    "room, slab, upper, lower, buffer, refused, wood",
+    len(_tr280) == 8 and _tr280[4] is not None and len(_tr280[4]) == 97,
+    "room, slab, upper, lower, buffer, refused, wood, second source",
 )
 _r280, _s280, _u280, _l280, _buf280, *_ = _tr280
 _tc280 = float(_term(_r280, _s280, _u280, _l280, _buf280))
@@ -11516,7 +11516,7 @@ def _r4f_parity(m, st, label):
         dt_hours=0.25)
     mism = []
     for b in range(_r4f_pow.shape[0]):
-        r, s, u, l, buf, _, _ = m.simulate_trajectory(
+        r, s, u, l, buf, _, _, _ = m.simulate_trajectory(
             st, _r4f_pow[b],
             _WS(_r4f_deep, _r4f_calm, _r4f_calm, _r4f_calm), dt_hours=0.25)
         for name, arr, ref in (
@@ -11708,7 +11708,7 @@ _u_lo = _m_dp.effective_heat_loss_coefficient(
 )
 # The plant's own curve (R11-SEAM-two-zone-slab: the slab in series, the gains),
 # read from production rather than re-derived here.
-from heatpump_optimizer.thermal_model import _valve_draw_circuits as _vdc_c  # noqa: E402
+from heatpump_optimizer.valve_store import _valve_draw_circuits as _vdc_c  # noqa: E402
 _fs_c = _vdc_c(_m_dp, _st_c, -5.0, 0.0, 0.0)[0][1]
 _tmix_c = min(50.0, _fs_c)
 _q_del = _mv.emitter_delivery(
@@ -11739,7 +11739,7 @@ from heatpump_optimizer.optimizer import (  # noqa: E402
 )
 
 
-from heatpump_optimizer.thermal_model import _valve_draw_circuits as _valve_draw_circuits_s  # noqa: E402
+from heatpump_optimizer.valve_store import _valve_draw_circuits as _valve_draw_circuits_s  # noqa: E402
 
 
 def _storage_plan(price_profile, two_zone=True):
@@ -11782,7 +11782,7 @@ def _storage_plan(price_profile, two_zone=True):
         start_time=datetime(2026, 1, 15),
     ))
     pw = np.asarray(r.power_schedule)
-    _, _, _, _, buf, _, _ = m.simulate_trajectory(
+    _, _, _, _, buf, _, _, _ = m.simulate_trajectory(
         st, pw, _WS(outdoor, zeros, zeros, zeros), dt_hours=0.25)
     _storage_plan.curve = _valve_draw_circuits_s(m, st, -10.0, 0.0, 0.0)[0][1]
     night = float(pw[hours < 5].sum() * 0.25)
@@ -11858,7 +11858,7 @@ _ua_sz = (
 )
 # The plant's own curve (R11-VALVE-REFERENCE: the slab in series, the gains
 # offset), read rather than re-derived: this check pins the energy balance.
-from heatpump_optimizer.thermal_model import _valve_flow_set as _vfs_sz  # noqa: E402
+from heatpump_optimizer.valve_store import valve_flow_set as _vfs_sz  # noqa: E402
 
 _fs_sz = _vfs_sz(
     _p_sz, None, -5.0,
@@ -12284,7 +12284,7 @@ def _ct_published(p):
     space = np.full(_CT_N, 1.5)
     dhw = np.zeros(_CT_N)
     dhw[8:12] = 3.0
-    *_, dhw_t, buf_t, _ = m.simulate_trajectory_with_dhw(
+    *_, dhw_t, buf_t, _, _ = m.simulate_trajectory_with_dhw(
         initial_state=ThermalState(room_temperature=21.0, slab_temperature=23.0,
                                    buffer_tank_temperature=55.0, dhw_temperature=55.0,
                                    outdoor_temperature=0.0),
@@ -12542,7 +12542,7 @@ R.check(
     "combi_store_of / _combi_dhw_exo off, unmet and on",
 )
 
-# The per-step buffer readers -- `buffer_tank_thermal_mass` through `_buffer_capacity`,
+# The per-step buffer readers -- `buffer_tank_thermal_mass` through `buffer_capacity`,
 # and the buffer UA's memo key -- read `buffer_store_volume` a few thousand times a
 # solve. Off the option it answers from the option's own field and evaluates no combi
 # predicate: with the predicate alone, stress.py's production-call channel read 1.053x
@@ -13110,7 +13110,7 @@ def _charge_case(need_kw, tank0=25.0):
     peak, what the first step refused, and what the slab received next."""
     from heatpump_optimizer import mixing_valve as _cc_mv
     from heatpump_optimizer.optimizer import _reference_cop
-    from heatpump_optimizer.thermal_model import valve_charge_demand
+    from heatpump_optimizer.valve_store import valve_charge_demand
 
     _cp = ThermalParameters(mixing_valve_mode=_cc_mv.MODE_MANUAL,
                             buffer_tank_volume=750.0, mixing_valve_target=23.0)
@@ -13154,7 +13154,7 @@ def _direct_slab_refused():
     from heatpump_optimizer import mixing_valve as _ds_mv
     from heatpump_optimizer.const import TOPOLOGY_VALVE_UPPER_DIRECT_SLAB
     from heatpump_optimizer.optimizer import _reference_cop
-    from heatpump_optimizer.thermal_model import valve_charge_demand
+    from heatpump_optimizer.valve_store import valve_charge_demand
 
     _dp = ThermalParameters(two_zone_enabled=True, mixing_valve_mode=_ds_mv.MODE_MANUAL,
                             buffer_tank_volume=750.0,
@@ -13177,7 +13177,7 @@ R.check(
     f"a 1000 kW need refused {_ds_ref:.3f} kW; the tank ended at {_ds_tank:.2f} C",
 )
 
-# Only the charging direction is capped (`_single_valve_rates`'s headroom
+# Only the charging direction is capped (`single_valve_rates`'s headroom
 # floor): a tank read above buffer_max_temp cools at its physical rate, the
 # slab's delivery plus its standing loss, and refuses nothing.
 def _over_cap_coast():
@@ -13253,7 +13253,7 @@ def _single_valve_charge_landing():
     from heatpump_optimizer import mixing_valve as _sv_mv
     from heatpump_optimizer.optimizer import _thermostat_demand
     from heatpump_optimizer.thermal_model import (
-        _single_valve_rates, _valve_flow_set, _valve_ua,
+        single_valve_rates, valve_flow_set, valve_ua,
     )
 
     _sp = ThermalParameters(mixing_valve_mode=_sv_mv.MODE_MANUAL, buffer_tank_volume=750.0)
@@ -13263,8 +13263,8 @@ def _single_valve_charge_landing():
                        buffer_tank_temperature=26.0, outdoor_temperature=-5.0)
     _sd = _thermostat_demand(
         _sm, _ss, 21.0, -5.0, 0.0, 0.0, 0.0, 0.25, _sp.slab_heat_transfer_floored)
-    _, _sdt, _ = _single_valve_rates(_sp, 26.0, 25.0, _sd, -5.0, _su, None, 0.25)
-    return 26.0 + float(_sdt) * 0.25, _valve_flow_set(_sp, None, -5.0, _su, _valve_ua(_sp))
+    _, _sdt, _, _ = single_valve_rates(_sp, 26.0, 25.0, _sd, -5.0, _su, None, 0.25)
+    return 26.0 + float(_sdt) * 0.25, valve_flow_set(_sp, None, -5.0, _su, valve_ua(_sp))
 
 
 _sv_tank, _sv_curve = _single_valve_charge_landing()
@@ -13456,12 +13456,12 @@ _ht_st = ThermalState(
     buffer_tank_temperature=60.0, outdoor_temperature=-5.0,
 )
 _ht_zero = np.zeros(24)
-_, _, _, _, _ht_open_buf, _, _ = _ht_m.simulate_trajectory(
+_, _, _, _, _ht_open_buf, _, _, _ = _ht_m.simulate_trajectory(
     _ht_st, _ht_zero, _WS(np.full(24, -5.0), _ht_zero, _ht_zero, _ht_zero),
     dt_hours=0.25, valve_targets=np.full(24, 23.0),
 )
 _ht_open_end = float(_ht_open_buf[-1])
-_, _, _, _, _ht_held_buf, _, _ = _ht_m.simulate_trajectory(
+_, _, _, _, _ht_held_buf, _, _, _ = _ht_m.simulate_trajectory(
     _ht_st, _ht_zero, _WS(np.full(24, -5.0), _ht_zero, _ht_zero, _ht_zero),
     dt_hours=0.25, valve_targets=np.full(24, 17.0),
 )
@@ -13523,7 +13523,7 @@ _cp, _cm, _copt, _cst, _cprices, _cout, _czeros = _cap_fixture()
 # The mechanism, directly: a full-power schedule against a near-full tank
 # must refuse heat, and the tighten helper must cut those steps' ceilings.
 _full = np.full(96, _cp.max_electrical_power)
-_, _, _, _, _, _full_refused, _ = _cm.simulate_trajectory(
+_, _, _, _, _, _full_refused, _, _ = _cm.simulate_trajectory(
     _cst, _full, _WS(_cout, _czeros, _czeros, _czeros), dt_hours=0.25
 )
 R.check(
@@ -13560,7 +13560,7 @@ _cres = _copt.optimize(inputs=solve_inputs(
     solar_radiation=_czeros,
     start_time=datetime(2026, 1, 15),
 ))
-_, _, _, _, _cres_buf, _cres_refused, _ = _cm.simulate_trajectory(
+_, _, _, _, _cres_buf, _cres_refused, _, _ = _cm.simulate_trajectory(
     _cst, np.asarray(_cres.power_schedule),
     _WS(_cout, _czeros, _czeros, _czeros), dt_hours=0.25,
 )
@@ -16892,7 +16892,7 @@ _w2t_ua_tot = (
 _w2t_ua_rad = _w2t_p_c.radiator_power_fraction * _w2t_ua_tot
 _w2t_ua_floor = (1.0 - _w2t_p_c.radiator_power_fraction) * _w2t_ua_tot
 # The plant's own curve, read from production (R11-SEAM-two-zone-slab).
-from heatpump_optimizer.thermal_model import _valve_draw_circuits as _w2t_vdc  # noqa: E402
+from heatpump_optimizer.valve_store import _valve_draw_circuits as _w2t_vdc  # noqa: E402
 _w2t_fs = _w2t_vdc(_w2t_m_c, _w2t_s0, -15.0, 0.0, 0.0)[0][1]
 _w2t_tmix = min(
     max(_w2t_s0.wood_tank_temperature, _w2t_s0.buffer_tank_temperature),
@@ -48938,7 +48938,7 @@ R.check(
 
 
 def _tz_unchanged():
-    from heatpump_optimizer.thermal_model import _valve_draw_circuits
+    from heatpump_optimizer.valve_store import _valve_draw_circuits
     from profiles import house as _tz_house
 
     _tz_carnot = ThermalParameters.from_config({
@@ -48987,7 +48987,7 @@ R.check(
 
 
 def _tz_curve_agrees():
-    from heatpump_optimizer.thermal_model import _valve_draw_circuits
+    from heatpump_optimizer.valve_store import _valve_draw_circuits
 
     _tz_out = {}
     for _tz_name, _tz_over in _TZ_SPLITS:
@@ -49054,7 +49054,7 @@ R.check(
 
 
 def _vr_curve_agrees():
-    from heatpump_optimizer.thermal_model import _valve_flow_set, _valve_ua
+    from heatpump_optimizer.valve_store import valve_flow_set, valve_ua
 
     _vr_cases = {
         "one-tank": _vr_one_tank(),
@@ -49069,7 +49069,7 @@ def _vr_curve_agrees():
         for _vr_outdoor in (5.0, -5.0, -15.0):
             _vr_out[(_vr_name, _vr_outdoor)] = (
                 _vr_model.flow_target_for_indoor(21.0, _vr_outdoor),
-                _valve_flow_set(_vr_p, 21.0, _vr_outdoor, _vr_u, _valve_ua(_vr_p)))
+                valve_flow_set(_vr_p, 21.0, _vr_outdoor, _vr_u, valve_ua(_vr_p)))
     return _vr_out
 
 
@@ -49083,11 +49083,11 @@ R.check(
 
 
 def _vr_mild_curve():
-    from heatpump_optimizer.thermal_model import _valve_flow_set, _valve_ua
+    from heatpump_optimizer.valve_store import valve_flow_set, valve_ua
 
     _vr_p = _vr_one_tank()
     _vr_u = ThermalModel(_vr_p).effective_heat_loss_coefficient(_vr_p.heat_loss_coefficient, 0.0, 0.0)
-    return _vr_p.internal_gains, _vr_u * 0.5, _valve_flow_set(_vr_p, 21.0, 20.5, _vr_u, _valve_ua(_vr_p))
+    return _vr_p.internal_gains, _vr_u * 0.5, valve_flow_set(_vr_p, 21.0, 20.5, _vr_u, valve_ua(_vr_p))
 
 
 _vr_gains, _vr_loss, _vr_mild = _vr_mild_curve()
@@ -64922,7 +64922,7 @@ def _r7d203_coil_mismatches(wood_l):
     rates = opt.model.dhw_draw_rates(np.asarray(h.step_hours) % 24.0)
 
     def one_step(rate):
-        *_, wood = opt.model.simulate_trajectory_with_dhw(
+        *_, wood, _ = opt.model.simulate_trajectory_with_dhw(
             initial_state=_copy.deepcopy(h.initial_state),
             space_power_schedule=np.zeros(1), dhw_power_schedule=np.zeros(1),
             weather=WeatherSeries(
@@ -88518,7 +88518,7 @@ def _pli_tighten(derate):
 
     caps = full.copy()
     opt._tighten_buffer_caps(weather, st, _Res(), caps, 0.25)
-    _, _, _, _, _, refused, _ = m.simulate_trajectory(st, np.minimum(full, caps), weather, dt_hours=0.25)
+    _, _, _, _, _, refused, _, _ = m.simulate_trajectory(st, np.minimum(full, caps), weather, dt_hours=0.25)
     return float(caps.min()), float(refused.max())
 
 
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 9476db0fb7..97809831ed 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -898,20 +898,23 @@ R.section("#3769 R11-RECUT-dhw-charge-heat: a charge the plan never flagged, rea
 _UF_DT_H = 10 / 60
 
 
-def _uf_run(temps, steps, flagged=(), occupied_k=None, external=False, start=None, minutes=10):
-    """The production learner over ``temps`` at ``minutes`` samples, sample k handed ``steps(k, lrn)``."""
+def _uf_run(temps, steps, flagged=(), occupied_k=None, external=False, start=None, minutes=10,
+            plant_k=None, gap_k=None):
+    """The production learner over ``temps`` at ``minutes`` samples, sample k handed ``steps(k, lrn)``:
+    sample ``occupied_k`` away, ``plant_k`` plant-frozen, and samples from ``gap_k`` on 7 h late."""
     state = {"heating": False, "k": 0}
     lrn = _TrLearner(
         FakeHass(), "uf", **_rc_owner(ThermalParameters(dhw_enabled=True)),
         frozen=lambda key, sample=_rc_lf.Sample.ROOM_AIR, evidence=_rc_lf.NO_EVIDENCE: (
             "away" if state["k"] == occupied_k and sample != _rc_lf.Sample.PLANT
+            else "plant" if state["k"] == plant_k and sample == _rc_lf.Sample.PLANT
             else _rc_lf.reason(_rc_lf.Facts(), (key,), sample, evidence)),
         heating_active=lambda: state["heating"], external_heat_active=lambda: external,
     )
     t0 = start or datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc)
     try:
         for k, temp in enumerate(temps):
-            _rc_dt.freeze(t0 + timedelta(minutes=minutes * k))
+            _rc_dt.freeze(t0 + timedelta(minutes=minutes * k, hours=7 if gap_k is not None and k >= gap_k else 0))
             state["heating"], state["k"] = k in flagged, k
             asyncio.run(lrn.async_learn_dynamics(temp, steps(k, lrn) if k else None))
     finally:
@@ -924,7 +927,7 @@ def _uf_booked(lrn):
 
 
 def _uf_trace(true_lift_k, evidence="rise", quantum=0.01, heat=True, flagged=(), occupied_k=None,
-              heat_from=3, external=False, unread_k=None):
+              heat_from=3, external=False, unread_k=None, plant_k=None, gap_k=None):
     """The learner over the trace: (booked kWh, usage profile moved).
 
     The charge's heat is ``true_lift_k`` x the tank's kWh/K, spread evenly over
@@ -938,9 +941,11 @@ def _uf_trace(true_lift_k, evidence="rise", quantum=0.01, heat=True, flagged=(),
         kwh = cap * true_lift_k / 5 if heat_from <= k <= 7 else 0.0
         rose = _UF_TEMPS[k] - _UF_TEMPS[k - 1] > 1.0
         step = _rc_he.HeatStep(kwh if evidence == "mode" or rose else 0.0, kwh, _UF_DT_H, quantum)
+        if gap_k is not None and k == gap_k:
+            step = step._replace(hours=7 + _UF_DT_H)
         return step if heat and k != unread_k else None
 
-    lrn = _uf_run(_UF_TEMPS, steps, flagged, occupied_k, external)
+    lrn = _uf_run(_UF_TEMPS, steps, flagged, occupied_k, external, plant_k=plant_k, gap_k=gap_k)
     return _uf_booked(lrn), lrn.hourly_profile != _UF_FRESH
 
 
@@ -999,15 +1004,45 @@ _uf_edges = {
 }
 R.check(
     "the episode books as without the counter when the counter step is coarser than the booking "
-    "(5 kWh), no hot-water heat flows within DHW_CHARGE_SETTLE_HOURS of the fall, or the counter "
-    "goes unread at the next sample; a frozen "
-    "interval inside it drops the held fall; a flagged charge books none (the planned control); "
-    "a wood burn books none (the fold's own skip)",
-    _uf_edges["coarse"][0] == _uf_edges["late"][0] == _uf_edges["unread"][0] == _uf["dip_none"][0]
-    and _uf_edges["frozen"][0] == 0.0 and _uf_edges["flagged"][0] == 0.0 and _uf_edges["wood"][0] == 0.0,
+    "(5 kWh), no hot-water heat flows within DHW_CHARGE_SETTLE_HOURS of the fall, the counter "
+    "goes unread at the next sample, or an away interval falls inside it; a flagged charge books "
+    "none (the planned control); a wood burn books none (the fold's own skip)",
+    _uf_edges["coarse"][0] == _uf_edges["late"][0] == _uf_edges["unread"][0] == _uf_edges["frozen"][0]
+    == _uf["dip_none"][0] and _uf_edges["flagged"][0] == 0.0 and _uf_edges["wood"][0] == 0.0,
     f"{_uf_edges}",
 )
 
+# Every interval the episode cannot read ends it as it books without the counter
+# (R11-RECUT-dhw-charge-heat): a plant-frozen sample, an away one, and a sample gap
+# past DHW_COOLING_MAX_SAMPLE_HOURS. Each drops a reading's rise from the chain
+# while its counter heat never reaches the balance, so a share taken across it
+# under-books a real draw; an away freeze released the held falls and discarded
+# them. The null control is the unmetered learner over the same freeze, which
+# books each fall as it reads it.
+_uf_cut = {
+    **{f"plant@{k}": (_uf_trace(12.0, plant_k=k), _uf_trace(12.0, heat=False, plant_k=k)) for k in (3, 4, 5)},
+    "away@4": (_uf_trace(12.0, occupied_k=4), _uf_trace(12.0, heat=False, occupied_k=4)),
+    "gap@4": (_uf_trace(12.0, gap_k=4), _uf_trace(12.0, heat=False, gap_k=4)),
+}
+R.check(
+    "a real 4 K draw whose unflagged charge holds a plant-frozen sample (at 3, 4 or 5), an away "
+    "sample (at 4) or a 7 h sample gap books what the unmetered learner books over the same "
+    "readings, the 4 K in full, and teaches the hour; no partial share is taken across the cut",
+    all(m == u and abs(m[0] - 4.0 * _UF_CAP) < _UF_SB_K * _UF_CAP and m[1] for m, u in _uf_cut.values()),
+    f"{_uf_cut} draw_equiv={4.0 * _UF_CAP:.4f}",
+)
+
+# The skipped interval itself stays unlearned: a freeze or a gap on the fall's own
+# interval (sample 2) books no draw and teaches no hour, metered or not, as before.
+_uf_skip = {f"{kind}@2": (_uf_trace(12.0, **{arg: 2}), _uf_trace(12.0, heat=False, **{arg: 2}))
+            for kind, arg in (("plant", "plant_k"), ("away", "occupied_k"), ("gap", "gap_k"))}
+R.check(
+    "a plant-frozen, away or 7 h-late sample ending the draw's own fall books nothing and teaches "
+    "no hour, metered or not: ending an episode never learns the interval that ended it",
+    all(m == u == (0.0, False) for m, u in _uf_skip.values()),
+    f"{_uf_skip}",
+)
+
 
 
 def _uf_shape(changes_k, dhw_k, mode=True, start=None, flagged=(), minutes=10):
diff --git a/tests/features_model.py b/tests/features_model.py
index 6094329b3e..5f5b8262b0 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -11,6 +11,10 @@ Markus8510). It prices a user performance map, outdoor x supply -> COP, through
 ``thermal_model``'s COP law and its batch twin. It also covers the options
 flow's refusal of a malformed map, and the learned COP scale's restart when
 the law moves.
+
+The second span is R11-OUTSIDE-HYBRID-SOURCE part 1 (outside request #4001 by
+Markus8510): a priced second heat source lifting the valve's flow in series,
+through thermal_model's step, trajectories and batch.
 """
 from __future__ import annotations
 
@@ -38,6 +42,7 @@ from heatpump_optimizer import mixing_valve as _tr_mv
 from heatpump_optimizer import optimizer as _tr_opt
 from heatpump_optimizer import sysid as _tr_sysid
 from heatpump_optimizer import thermal_model as _tr_tm
+from heatpump_optimizer import valve_store as _tr_vs
 from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner
 from heatpump_optimizer import sensor as _cm_sensor
 from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
@@ -394,6 +399,437 @@ R.check("a baseline key reads as its bucket and curve, writes back as itself, an
         and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
         f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")
 
+from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
+
+# R11-OUTSIDE-HYBRID-SOURCE part 1 (#4001, Markus8510): a priced second source in
+# series on the valve's flow. The store gives its share of each emitter
+# circuit's heat, (min(tank, lift) - return) / (lift - return), the source the
+# rest. The expected figures below come from the water-side balance written
+# out here (mass flow from the design point), never from the kernel's own
+# expression.
+import math as _hy_math  # noqa: E402
+from dataclasses import replace as _hy_replace  # noqa: E402
+
+from heatpump_optimizer import valve_store as _hy_vs  # noqa: E402
+from heatpump_optimizer.thermal_model import WeatherSeries as _hy_WS  # noqa: E402
+
+
+def _hy_water_side(flow, zone, tank, spread_k, design_dt_k, q_kw, hold=None):
+    """(return degC, store kW, source kW) from the circulating water: its
+    capacity rate is the emitters' design output over the design spread."""
+    w_kw_per_k = q_kw / (flow - zone) * design_dt_k / spread_k
+    ret = flow - q_kw / w_kw_per_k
+    lift = flow if hold is None else max(flow, hold)
+    leaves_store = min(tank, lift)
+    store = w_kw_per_k * (leaves_store - ret) * (flow - ret) / (lift - ret)
+    return ret, store, q_kw - store
+
+
+def _hy_lift(flow, zone, tank, spread_k, design_dt_k, q_kw, cap=_hy_math.inf, hold=None):
+    (st,), (src,) = _hy_vs.series_lift(
+        [(q_kw, zone)], flow, tank, lambda d: d,
+        _hy_vs.SourceStep(cap, hold, spread_k), design_dt_k)
+    return float(st), float(src)
+
+
+_hy_rows = {
+    "11K": (_hy_water_side(35.0, 24.0, 30.0, 5.0, 11.0, 2.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 2.0)),
+    "15K": (_hy_water_side(35.0, 24.0, 30.0, 5.0, 15.0, 2.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0)),
+}
+R.check(
+    "hybrid source: curve 35, spread 5 K, slab 24, tank 30 at a design flow-to-zone of 11 K "
+    "returns at 30, so the store gives nothing and the source the whole delivery; at 15 K the "
+    "return is 31.33, the store's share near -0.36 (the source warms it) and the source's "
+    "near 1.36 of the delivery, each as the water-side balance gives it",
+    abs(_hy_rows["11K"][0][0] - 30.0) < 1e-9
+    and abs(_hy_rows["11K"][1][0]) < 1e-9 and abs(_hy_rows["11K"][1][1] - 2.0) < 1e-9
+    and abs(_hy_rows["15K"][0][0] - 31.0 - 1.0 / 3.0) < 1e-9
+    and abs(_hy_rows["15K"][1][0] / 2.0 + 4.0 / 11.0) < 1e-9
+    and abs(_hy_rows["15K"][1][1] / 2.0 - 15.0 / 11.0) < 1e-9
+    and all(abs(_hy_rows[k][1][0] - _hy_rows[k][0][1]) < 1e-9 for k in _hy_rows),
+    str(_hy_rows),
+)
+_hy_hold = (_hy_water_side(35.0, 24.0, 40.0, 5.0, 15.0, 2.0, hold=50.0),
+            _hy_lift(35.0, 24.0, 40.0, 5.0, 15.0, 2.0, hold=50.0))
+_hy_top = [_hy_lift(35.0, 24.0, t, 5.0, 15.0, 2.0, hold=h) for t, h in ((35.0, None), (60.0, None), (50.0, 50.0))]
+_hy_cap = _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 2.0, cap=0.5)
+R.check(
+    "hybrid source: a source holding its section at 50 lowers the store's share at a 40 tank as "
+    "the water side has it; a tank at or above the lift-to temperature books no source heat; a "
+    "0.5 kW capacity clips the source and the emitters get less",
+    abs(_hy_hold[1][0] - _hy_hold[0][1]) < 1e-9 and 0.0 < _hy_hold[1][0] < 2.0
+    and all(src == 0.0 and st == 2.0 for st, src in _hy_top)
+    and _hy_cap == (0.0, 0.5),
+    f"hold {_hy_hold}; at the lift {_hy_top}; capped {_hy_cap}",
+)
+
+# A tank under the return with a 1 kW source: the store would take 2.909 kW
+# and the source give 4.909. Clipped to 1 kW, the emitters would go negative.
+# So they get nothing, and the store takes the source's 1 kW. A tank above the
+# lift draws 2 kW from the store, which a 0.5 kW energy bound scales down.
+_hy_floor = _hy_lift(35.0, 24.0, 26.0, 5.0, 15.0, 2.0, cap=1.0)
+(_hy_bst,), (_hy_bsrc,) = _hy_vs.series_lift(
+    [(2.0, 24.0)], 35.0, 40.0, lambda d: np.minimum(d, 0.5),
+    _hy_vs.SourceStep(_hy_math.inf, None, 5.0), 15.0)
+R.check(
+    "hybrid source: a capacity clip never sends the emitters below zero (the store then takes "
+    "only the source's heat), and the tank's energy bound caps the store's draw",
+    _hy_floor == (-1.0, 1.0) and (float(_hy_bst), float(_hy_bsrc)) == (0.5, 0.0),
+    f"floor {_hy_floor}; bound {float(_hy_bst)}, {float(_hy_bsrc)}",
+)
+
+
+def _hy_params(two_zone, design_dt=15.0, litres=750.0):
+    p = ThermalParameters()
+    p.mixing_valve_mode = _mv.MODE_MANUAL
+    p.mixing_valve_target = 21.0
+    p.buffer_tank_volume = litres
+    p.emitter_design_delta_t = design_dt
+    p.two_zone_enabled = two_zone
+    return p
+
+
+def _hy_run(two_zone, cap, tank=30.0, n=24, power=1.5, litres=750.0):
+    m = ThermalModel(_hy_params(two_zone, litres=litres))
+    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                      lower_floor_temperature=20.0, buffer_tank_temperature=tank,
+                      outdoor_temperature=-5.0)
+    src = None if cap is None else _hy_vs.SecondSource(
+        capacity_kw=np.full(n, cap), design_spread_k=5.0)
+    w = _hy_WS(outdoor_temps=np.full(n, -5.0), second_source=src)
+    sc = m.simulate_trajectory(st, np.full(n, power), w)
+    ba = m.simulate_trajectory_batch(st, np.full((2, n), power), w)
+    return sc, ba
+
+
+_hy_res = {}
+for _hy_tz in (False, True):
+    _hy_off, _hy_offb = _hy_run(_hy_tz, None)
+    _hy_zero, _hy_zerob = _hy_run(_hy_tz, 0.0)
+    _hy_on, _hy_onb = _hy_run(_hy_tz, _hy_math.inf)
+    _hy_capd, _ = _hy_run(_hy_tz, 0.3)
+    _hy_hot, _ = _hy_run(_hy_tz, _hy_math.inf, tank=58.0, n=1, power=0.0)
+    # 35 L subdivides each step eightfold: the source's kW is averaged over
+    # the sub-steps in the scalar step as in the batch twin.
+    _hy_sub, _hy_subb = _hy_run(_hy_tz, 0.8, litres=35.0)
+    _hy_res[_hy_tz] = {
+        "zero is off": all(np.array_equal(a, b) for a, b in zip(_hy_off[:7], _hy_zero[:7]))
+        and all(np.array_equal(_hy_offb[k], _hy_zerob[k]) for k in _hy_offb if _hy_offb[k] is not None)
+        and _hy_off[7] is None and not _hy_zero[7].any(),
+        "source books": float(_hy_on[7].sum()) > 1.0,
+        "room warmer": float(_hy_on[0][-1]) > float(_hy_off[0][-1]),
+        "batch parity": all(np.array_equal(_hy_onb[k][r], np.asarray(_hy_on[i]))
+                            for r in (0, 1)
+                            for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3),
+                                         ("buffer", 4), ("refused", 5), ("source", 7))),
+        "sub-step parity": all(np.array_equal(_hy_subb[k][1], np.asarray(_hy_sub[i]))
+                               for k, i in (("room", 0), ("buffer", 4), ("source", 7)))
+        and float(_hy_sub[7].sum()) > 0.0,
+        "cap clips": float(_hy_capd[7].max()) <= 0.3 + 1e-12 and float(_hy_capd[0][-1]) < float(_hy_on[0][-1]),
+        "tank at lift": float(_hy_hot[7][0]) == 0.0,
+        "off parity": all(np.array_equal(_hy_offb[k][0], np.asarray(_hy_off[i]))
+                          for k, i in (("room", 0), ("upper", 2), ("buffer", 4))),
+    }
+    # Free heat behind the valve (no wood tank): the scalar step and the batch
+    # twin take it into the single tank alike.
+    _hy_xm = ThermalModel(_hy_params(_hy_tz))
+    _hy_xs = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                          lower_floor_temperature=20.0, buffer_tank_temperature=30.0,
+                          outdoor_temperature=-5.0)
+    _hy_xw = _hy_WS(outdoor_temps=np.full(8, -5.0), external_heat_kw=np.full(8, 3.0))
+    _hy_xt = _hy_xm.simulate_trajectory(_hy_xs, np.full(8, 1.5), _hy_xw)
+    _hy_xb = _hy_xm.simulate_trajectory_batch(_hy_xs, np.full((1, 8), 1.5), _hy_xw)
+    _hy_res[_hy_tz]["free heat parity"] = all(
+        np.array_equal(_hy_xb[k][0], np.asarray(_hy_xt[i])) for k, i in (("room", 0), ("buffer", 4)))
+# No valve, no store to lift past: the source is read as absent in the scalar
+# walk and the batch twin, and the hot-water trajectory's space side carries
+# the source as the space-only one does.
+for _hy_tz in (False, True):
+    _hy_np = _hy_params(_hy_tz)
+    _hy_np.mixing_valve_mode = _mv.MODE_NONE
+    _hy_nm = ThermalModel(_hy_np)
+    _hy_ns = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                          lower_floor_temperature=20.0, buffer_tank_temperature=30.0,
+                          outdoor_temperature=-5.0)
+    _hy_nw = [_hy_WS(outdoor_temps=np.full(8, -5.0), second_source=src) for src in (
+        None, _hy_vs.SecondSource(capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))]
+    _hy_nt = [_hy_nm.simulate_trajectory(_hy_ns, np.full(8, 1.5), w) for w in _hy_nw]
+    _hy_nb = _hy_nm.simulate_trajectory_batch(_hy_ns, np.full((1, 8), 1.5), _hy_nw[1])
+    _hy_res[f"no valve {_hy_tz}"] = {
+        "unchanged": all(np.array_equal(a, b) for a, b in zip(_hy_nt[0][:5], _hy_nt[1][:5])),
+        "nothing booked": not _hy_nt[1][7].any() and not _hy_nb["source"].any(),
+    }
+    _hy_dm = ThermalModel(_hy_params(_hy_tz))
+    _hy_dw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
+        capacity_kw=np.full(8, 0.8), design_spread_k=5.0))
+    _hy_cool = _hy_replace(_hy_ns, buffer_tank_temperature=23.0)  # under the curve: the source works
+    _hy_dt = _hy_dm.simulate_trajectory_with_dhw(
+        _hy_cool, np.full(8, 1.5), np.zeros(8), _hy_dw, step_hours=7.0 + 0.25 * np.arange(8))
+    _hy_ds = _hy_dm.simulate_trajectory(_hy_cool, np.full(8, 1.5), _hy_dw)
+    _hy_res[f"hot-water walk {_hy_tz}"] = {
+        "same space": all(np.array_equal(_hy_dt[j], _hy_ds[i]) for j, i in ((0, 0), (5, 4), (7, 7)))
+        and float(_hy_ds[7].sum()) > 0.0,
+    }
+# The layouts the mode refuses read as no source: a slab on raw tank water
+# (no curve to lift to) and the wood tank's own store.
+for _hy_lay, _hy_wood in (("valve_upper_direct_slab", None), ("two_tank_4way", 40.0)):
+    _hy_lp = _hy_params(True)
+    _hy_lp.wood_tank_configured = _hy_wood is not None
+    _hy_lp.topology_layout_override = _hy_lay
+    _hy_lm = ThermalModel(_hy_lp)
+    _hy_ls = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
+                          wood_tank_temperature=_hy_wood, outdoor_temperature=-5.0)
+    _hy_lw = [_hy_WS(outdoor_temps=np.full(8, -5.0), second_source=src) for src in (
+        None, _hy_vs.SecondSource(capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))]
+    _hy_lt = [_hy_lm.simulate_trajectory(_hy_ls, np.full(8, 1.5), w) for w in _hy_lw]
+    _hy_lb = _hy_lm.simulate_trajectory_batch(_hy_ls, np.full((1, 8), 1.5), _hy_lw[1])
+    _hy_res[_hy_lay] = {
+        "layout": _hy_lp.topology_layout == _hy_lay,
+        "unchanged": all(np.array_equal(a, b) for a, b in zip(_hy_lt[0][:5], _hy_lt[1][:5])),
+        "nothing booked": not _hy_lt[1][7].any() and not _hy_lb["source"].any(),
+    }
+R.check(
+    "hybrid source in the kernel, single- and two-zone: zero capacity is the source off bit for "
+    "bit; an uncapped source books heat and warms the house; the batch twin matches the scalar "
+    "walk to the bit, source track included; a 0.3 kW capacity clips the track and the room "
+    "sags; a tank above the curve books none",
+    all(all(v.values()) for v in _hy_res.values()),
+    str(_hy_res),
+)
+
+# Edges of the law, each against the water side or plain arithmetic. A
+# circuit half a kelvin under the curve has its return and span under 1 K. A
+# zone above the curve has no delivery and a zero span. A capacity and a
+# store draw sit under 1 kW.
+_hy_thin = (_hy_water_side(35.0, 34.5, 30.0, 5.0, 15.0, 0.5), _hy_lift(35.0, 34.5, 30.0, 5.0, 15.0, 0.5))
+_hy_cold = _hy_lift(35.0, 36.0, 30.0, 5.0, 15.0, 0.0)
+_hy_small_cap = _hy_lift(35.0, 24.0, 30.0, 5.0, 11.0, 0.8, cap=0.3)
+(_hy_sb,), _ = _hy_vs.series_lift(
+    [(0.8, 24.0)], 35.0, 40.0, lambda d: np.minimum(d, 0.4),
+    _hy_vs.SourceStep(_hy_math.inf, None, 5.0), 15.0)
+R.check(
+    "hybrid source at the law's edges: a circuit half a kelvin under the curve splits as the "
+    "water side has it; a zone above the curve books nothing; a 0.3 kW capacity under a 0.8 kW "
+    "source clips it to 0.3; a 0.4 kW energy bound scales a 0.8 kW store draw to 0.4",
+    abs(_hy_thin[1][0] - _hy_thin[0][1]) < 1e-9 and abs(_hy_thin[1][1] - _hy_thin[0][2]) < 1e-9
+    and _hy_cold == (0.0, 0.0) and _hy_small_cap == (0.0, 0.3) and float(_hy_sb) == 0.4,
+    f"thin {_hy_thin}; cold {_hy_cold}; capped {_hy_small_cap}; bounded {float(_hy_sb)}",
+)
+
+# Each circuit's emitter heat is its store share plus its source share
+# (invariant iii), with the zones just under the curve, in both valve laws;
+# a zero-capacity step source is the step without one.
+_hy_p2 = _hy_params(True)
+_hy_ua2 = _hy_vs.two_zone_uas(_hy_p2)
+_hy_f2 = 30.0
+_hy_c2 = _hy_vs.two_zone_lift(
+    _hy_p2, (29.9, 29.8, 26.0), _hy_f2, 0.0, 0.0, 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
+_hy_p1 = _hy_params(False)
+_hy_fl1 = _hy_vs.valve_flow_set(_hy_p1, None, -5.0, _hy_p1.heat_loss_coefficient, _hy_vs.valve_ua(_hy_p1))
+_hy_c1 = _hy_vs.single_valve_rates(
+    _hy_p1, 26.0, _hy_fl1 - 0.1, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25,
+    _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
+_hy_z1 = [_hy_vs.single_valve_rates(
+    _hy_p1, 26.0, 22.0, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25, src)
+    for src in (None, _hy_vs.SourceStep(0.0, None, 5.0))]
+R.check(
+    "hybrid source: each circuit's emitter heat is its store plus its source share, a tenth of "
+    "a kelvin under the curve too, in the two-zone and single-zone laws; a zero-capacity step "
+    "source is the step without one",
+    abs(float(_hy_c2[0] + _hy_c2[2]) - _hy_ua2[0] * (_hy_f2 - 29.9)) < 1e-12
+    and abs(float(_hy_c2[1] + _hy_c2[3]) - _hy_ua2[1] * (_hy_f2 - 29.8)) < 1e-12
+    and abs(float(_hy_c1[0]) - _hy_vs.valve_ua(_hy_p1) * 0.1) < 1e-9
+    and all(float(a) == float(b) for a, b in zip(*_hy_z1)),
+    f"two-zone {[float(x) for x in _hy_c2]}; single {float(_hy_c1[0])}; zero cap {_hy_z1}",
+)
+
+# A hold under the curve lifts to the curve, the larger of the two. A zone
+# above the curve draws nothing from either side, in both valve laws. A small
+# tank's energy bound is taken above the coldest zone the circuits feed. A
+# wood reading on a single-tank valve is no second store.
+_hy_low_hold = (_hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0, hold=30.0), _hy_lift(35.0, 24.0, 30.0, 5.0, 15.0, 2.0))
+_hy_hot2 = _hy_vs.two_zone_lift(
+    _hy_p2, (31.0, 29.8, 26.0), _hy_f2, 0.0, 0.0, 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
+_hy_hot1 = _hy_vs.single_valve_rates(
+    _hy_p1, 26.0, _hy_fl1 + 1.0, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25,
+    _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
+_hy_hold_src = _hy_vs.SourceStep(_hy_math.inf, 40.0, 5.0)
+_hy_hot2h = _hy_vs.two_zone_lift(_hy_p2, (31.0, 31.0, 26.0), _hy_f2, 0.0, 0.0, 0.25, _hy_hold_src)
+_hy_hot1h = _hy_vs.single_valve_rates(
+    _hy_p1, 26.0, _hy_fl1 + 1.0, 3.0, -5.0, _hy_p1.heat_loss_coefficient, None, 0.25, _hy_hold_src)
+_hy_tiny = _hy_params(True, litres=2.0)
+_hy_tb = _hy_vs.two_zone_lift(
+    _hy_tiny, (25.0, 20.0, 40.0), 30.0, 0.0, 0.0, 0.25, _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
+_hy_tb_want = _hy_vs.buffer_capacity(_hy_tiny) * (40.0 - 20.0) / 0.25
+_hy_wood_st = ThermalState(buffer_tank_temperature=40.0, wood_tank_temperature=60.0)
+_hy_wood_p = _hy_params(True)
+_hy_wood_p.wood_tank_configured = True
+_hy_wood_p.topology_layout_override = "two_tank_4way"
+R.check(
+    "hybrid source: a hold under the curve lifts to the curve; a zone above the curve gets "
+    "nothing from the store or the source in either valve law; a 2 l tank's draw is bounded "
+    "above the colder zone (20 C, not 25 C); a wood reading behind a single-tank valve is no "
+    "second store, behind the two-tank layout it is",
+    _hy_low_hold[0] == _hy_low_hold[1]
+    and float(_hy_hot2[0]) == 0.0 and float(_hy_hot2[2]) == 0.0
+    and float(_hy_hot1[0]) == 0.0 and float(_hy_hot1[3]) == 0.0
+    and all(float(x) == 0.0 for x in _hy_hot2h) and float(_hy_hot1h[0]) == 0.0
+    and float(_hy_hot1h[3]) == 0.0
+    and abs(float(_hy_tb[0] + _hy_tb[1]) - _hy_tb_want) < 1e-12 and float(_hy_tb[2] + _hy_tb[3]) == 0.0
+    and _hy_vs.two_tank_active(_hy_params(True), _hy_wood_st) is False
+    and _hy_vs.two_tank_active(_hy_wood_p, _hy_wood_st) is True,
+    f"hold {_hy_low_hold}; zone above {[float(x) for x in _hy_hot2]} / {float(_hy_hot1[0])}; "
+    f"bounded {float(_hy_tb[0] + _hy_tb[1])} want {_hy_tb_want}",
+)
+
+# The single-zone step's balance: emitter heat is the store's share plus the
+# source's (invariant iii), and the tank pays only its share.
+_hy_p = _hy_params(False)
+_hy_flow = _hy_vs.valve_flow_set(_hy_p, None, -5.0, _hy_p.heat_loss_coefficient, _hy_vs.valve_ua(_hy_p))
+_hy_ret = _hy_water_side(_hy_flow, 22.0, 30.0, 5.0, 15.0, 1.0)[0]
+_hy_q, _hy_dT, _, _hy_src = _hy_vs.single_valve_rates(
+    _hy_p, _hy_ret, 22.0, 3.0, -5.0, _hy_p.heat_loss_coefficient, None, 0.25,
+    _hy_vs.SourceStep(_hy_math.inf, None, 5.0))
+_hy_loss = _hy_p.buffer_tank_heat_loss_coefficient * (_hy_ret - 20.0)
+_hy_emit = _hy_vs.valve_ua(_hy_p) * (_hy_flow - 22.0)
+R.check(
+    "hybrid source, single-zone step: with the tank at the return the slab gets the whole curve "
+    "delivery from the source and the tank keeps the pump's heat less its loss",
+    abs(float(_hy_q) - _hy_emit) < 1e-9 and abs(float(_hy_src) - _hy_emit) < 1e-9
+    and abs(float(_hy_dT) * _hy_vs.buffer_capacity(_hy_p) - (3.0 - _hy_loss)) < 1e-9,
+    f"emitters {float(_hy_q):.6f} want {_hy_emit:.6f}, source {float(_hy_src):.6f}, "
+    f"tank {float(_hy_dT) * _hy_vs.buffer_capacity(_hy_p):.6f} want {3.0 - _hy_loss:.6f}",
+)
+
+# D12 rows the kernel's source argument reaches beyond the arms above (owner
+# order 2026-12-04/05; the matrix is the PR body's). Each row runs the source
+# on, single- and two-zone, at one step (750 l) and at two sub-steps (100 l),
+# against its null: the row's own feature off reads as the feature absent.
+# Combi store: the hot-water side's net flux rides into the space step as
+# buffer_exo_kw beside the source. The walk, the space trajectory fed the
+# walk's own flux series and the batch twin agree to the bit, source track
+# included, and the warmer store takes over source heat. Free heat: the same
+# with external_heat_kw. Separate tank: a hot-water charge leaves the space
+# side and its source track as the space-only walk has them.
+from heatpump_optimizer.thermal_model import combi_dhw_net_series as _hy_combi_net  # noqa: E402
+
+_hy_d12 = {}
+_hy_hrs = 7.0 + 0.25 * np.arange(8)
+for _hy_tz in (False, True):
+    for _hy_l in (750.0, 100.0):
+        _hy_cp = _hy_params(_hy_tz, litres=_hy_l)
+        _hy_cp.dhw_enabled = True
+        _hy_cp.dhw_combi_tank_enabled = True
+        _hy_cm = ThermalModel(_hy_cp)
+        _hy_cs = ThermalState(room_temperature=20.0, slab_temperature=22.0,
+                              upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                              buffer_tank_temperature=23.0, dhw_temperature=23.0,
+                              outdoor_temperature=-5.0)
+        _hy_cw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
+            capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))
+        _hy_ct = _hy_cm.simulate_trajectory_with_dhw(
+            _hy_cs, np.full(8, 1.5), np.full(8, 1.0), _hy_cw, step_hours=_hy_hrs)
+        _hy_cx = _hy_combi_net(_hy_cm, _hy_ct[5], np.full(8, 1.0),
+                               _hy_cm.dhw_draw_rates(_hy_hrs % 24.0), np.full(8, -5.0))
+        _hy_ce = _hy_replace(_hy_cw, buffer_exo_kw=_hy_cx)
+        _hy_csc = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_ce)
+        _hy_cb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_ce)
+        _hy_c0 = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_cw)
+        _hy_cz = _hy_cm.simulate_trajectory(
+            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, buffer_exo_kw=np.zeros(8)))
+        _hy_fw = _hy_replace(_hy_cw, external_heat_kw=np.full(8, 3.0))
+        _hy_ft = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_fw)
+        _hy_fb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_fw)
+        _hy_fz = _hy_cm.simulate_trajectory(
+            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, external_heat_kw=np.zeros(8)))
+        _hy_d12[f"tz {_hy_tz} {_hy_l:g} l"] = {
+            "combi active": _hy_cp.combi_tank_active
+            and _hy_cm._substeps_and_loss(0.0, 0.0, 0.25)[0] == (1 if _hy_l == 750.0 else 2),
+            "combi walk is the space step fed its flux": all(
+                np.array_equal(_hy_ct[j], _hy_csc[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7))),
+            "combi batch twin": all(np.array_equal(_hy_cb[k][0], np.asarray(_hy_ct[j]))
+                                    for k, j in (("room", 0), ("buffer", 5), ("source", 7))),
+            "combi flux takes source heat": float(_hy_cx.min()) > 0.0
+            and float(_hy_ct[7].sum()) < float(_hy_c0[7].sum()),
+            "combi null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_cz[:6]))
+            and np.array_equal(_hy_c0[7], _hy_cz[7]),
+            "free heat batch twin": all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
+                                        for k, i in (("room", 0), ("slab", 1), ("buffer", 4), ("source", 7))),
+            "free heat takes source heat": float(_hy_ft[7].sum()) < float(_hy_c0[7].sum()),
+            "free heat null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_fz[:6]))
+            and np.array_equal(_hy_c0[7], _hy_fz[7]),
+        }
+    _hy_sp = _hy_params(_hy_tz)
+    _hy_sp.dhw_enabled = True
+    _hy_sm = ThermalModel(_hy_sp)
+    _hy_ss = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
+                          dhw_temperature=40.0, outdoor_temperature=-5.0)
+    _hy_sw = [_hy_sm.simulate_trajectory_with_dhw(
+        _hy_ss, np.full(8, 1.5), np.full(8, d), _hy_cw, step_hours=_hy_hrs) for d in (0.0, 1.0)]
+    _hy_so = _hy_sm.simulate_trajectory(_hy_ss, np.full(8, 1.5), _hy_cw)
+    _hy_d12[f"tz {_hy_tz} separate tank"] = {
+        "space side as the space-only walk": all(
+            np.array_equal(_hy_sw[1][j], _hy_so[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7)))
+        and float(_hy_so[7].sum()) > 0.0,
+        "the charge is live": float(_hy_sw[1][4][-1]) > float(_hy_sw[0][4][-1]),
+    }
+# A wood probe on a single-zone valve: the layout stays single_tank_valve, so
+# the probe's reading is no second store and the source lifts as without one;
+# the null is the same with the source off.
+_hy_wd = {}
+for _hy_on in (False, True):
+    _hy_ww = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
+        capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0) if _hy_on else None)
+    _hy_wr = []
+    for _hy_cfg, _hy_wt in ((False, None), (True, None), (True, 60.0)):
+        _hy_wp = _hy_params(False)
+        _hy_wp.wood_tank_configured = _hy_cfg
+        _hy_wr.append((_hy_wp.topology_layout, ThermalModel(_hy_wp).simulate_trajectory(
+            ThermalState(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=23.0,
+                         wood_tank_temperature=_hy_wt, outdoor_temperature=-5.0),
+            np.full(8, 1.5), _hy_ww)))
+    _hy_wd[_hy_on] = {
+        "layout": all(lay == "single_tank_valve" for lay, _ in _hy_wr),
+        "as without a probe": all(
+            all(np.array_equal(a, b) for a, b in zip(_hy_wr[0][1][:6], r[1][:6]))
+            and ((r[1][7] is None) if not _hy_on else np.array_equal(_hy_wr[0][1][7], r[1][7]))
+            for r in _hy_wr[1:]),
+        "source books": (not _hy_on) or float(_hy_wr[2][1][7].sum()) > 1.0,
+    }
+R.check(
+    "hybrid source, D12 rows: a combi store's hot-water flux travels with the source through the "
+    "scalar step and the batch twin to the bit at one and two sub-steps, single- and two-zone, "
+    "and takes over source heat; free heat with the source alike; a separate tank's charge leaves "
+    "the space side as the space-only walk; a wood probe on a single-zone valve is no second store "
+    "and the source lifts as without one; each feature at zero reads as absent",
+    all(all(v.values()) for v in _hy_d12.values()) and all(all(v.values()) for v in _hy_wd.values()),
+    f"{_hy_d12} {_hy_wd}",
+)
+
+# The batch twin's store law at its floor: `_valve_two_zone_batch`, lifted
+# out of `simulate_trajectory_batch` by this part. A store a tenth of a
+# millikelvin above the coldest zone, the pump off, has less to give than its
+# own loss, so the scalar step zeroes the emitters. The batch twin must too,
+# to the bit, not keep the trickle the warm sliver would draw.
+_hy_fp = _hy_params(True)
+_hy_fm = ThermalModel(_hy_fp)
+_hy_fs = ThermalState(room_temperature=25.0, slab_temperature=26.0, upper_floor_temperature=25.0,
+                      lower_floor_temperature=25.0, buffer_tank_temperature=25.0001,
+                      outdoor_temperature=-5.0)
+_hy_fw = _hy_WS(outdoor_temps=np.full(4, -5.0))
+_hy_ft = _hy_fm.simulate_trajectory(_hy_fs, np.zeros(4), _hy_fw)
+_hy_fb = _hy_fm.simulate_trajectory_batch(_hy_fs, np.zeros((1, 4)), _hy_fw)
+R.check(
+    "two-zone valve batch twin at the store's floor: a store just above the coldest zone with the "
+    "pump off gives the emitters nothing, bit for bit as the scalar step",
+    all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
+        for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3), ("buffer", 4))),
+    f"upper scalar {np.asarray(_hy_ft[2]).tolist()} batch {_hy_fb['upper'][0].tolist()}",
+)
+
 R.section("the CUSUM latch edges and its starvation release (R11-MUTPIN-drift)")
 
 _CU_T = datetime(2026, 1, 15, 7, 0, tzinfo=UTC)
@@ -795,11 +1231,11 @@ _TR_DRIVERS = {
     ("thermal_model", "dhw_store_of"): (lambda r: _tr_tm.dhw_store_of(_tr_params(r)).ambient_c, "less"),
     ("thermal_model", "combi_space_net_kw"): (
         lambda r: _tr_tm.combi_space_net_kw(_tr_combi[r], [50.0, 50.0], [0.0], 0.25)[0], "more"),
-    ("thermal_model", "_single_valve_rates"): (
-        lambda r: _tr_tm._single_valve_rates(_tr_tm_model(r, "one zone, valve").params, 50.0, 24.0, 0.0,
-                                             -5.0, 0.1, None, 0.25)[1], "less"),
-    ("thermal_model", "valve_charge_demand"): (
-        lambda r: _tr_tm.valve_charge_demand(_tr_tm_model(r), _tr_state(False), 2.0, -5.0, 0.0, 0.0, 0.25),
+    ("valve_store", "single_valve_rates"): (
+        lambda r: _tr_vs.single_valve_rates(_tr_tm_model(r, "one zone, valve").params, 50.0, 24.0, 0.0,
+                                            -5.0, 0.1, None, 0.25)[1], "less"),
+    ("valve_store", "valve_charge_demand"): (
+        lambda r: _tr_vs.valve_charge_demand(_tr_tm_model(r), _tr_state(False), 2.0, -5.0, 0.0, 0.0, 0.25),
         "more"),
     ("thermal_model", "_valve_two_zone_delivery"): (
         lambda r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1], "less"),
@@ -811,6 +1247,8 @@ _TR_DRIVERS = {
         lambda r: _tr_walks[(r, "two zones, no valve")][0][4][-1], "less"),
     ("thermal_model", "ThermalModel.simulate_trajectory_batch"): (
         lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["buffer"][0][-1], "less"),
+    ("thermal_model", "_valve_two_zone_batch"): (
+        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["wood"][0][-1], "less"),
     ("optimizer", "_thermostat_demand"): (
         lambda r: _tr_opt._thermostat_demand(_tr_tm_model(r, "two zones, no valve"), _tr_state(False), 21.0,
                                              -5.0, 0.0, 0.0, 0.0, 0.25, 1.0), "more"),
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index afb0d80f99..b8e2aab13b 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -4140,7 +4140,7 @@ def _svc_tighten(refused, caps):
     om._LOGGER.setLevel(logging.DEBUG)
     try:
         with mock.patch.object(o.model, "simulate_trajectory",
-                               lambda **kw: (None,) * 5 + (np.asarray(refused, dtype=float), None)):
+                               lambda **kw: (None,) * 5 + (np.asarray(refused, dtype=float), None, None)):
             changed = o._tighten_buffer_caps(
                 SimpleNamespace(outdoor_temps=np.full(4, -5.0), humidity=None), _SVC_STATE,
                 SimpleNamespace(power_schedule=np.full(4, 2.0)), caps, 0.25)
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.8b53432c.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.8b53432c.json
new file mode 100644
index 0000000000..d116236762
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.8b53432c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations GUARD_OFF 8b53432c",
+  "killed_by": "tests/entities.py",
+  "old": "    if pair_night > pair_day:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_building_describe.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_building_describe.GUARD_OFF.b75e92ec.json
new file mode 100644
index 0000000000..67425dc1b5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_building_describe.GUARD_OFF.b75e92ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_building_describe GUARD_OFF b75e92ec",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if user_input is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.BOOLOP.4b71d3f0.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.BOOLOP.4b71d3f0.json
new file mode 100644
index 0000000000..b98dc5c060
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.BOOLOP.4b71d3f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_current_state BOOLOP 4b71d3f0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if wood_mean is None and had:",
+  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if wood_mean is None or had:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.8d310551.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.8d310551.json
deleted file mode 100644
index f475d019f6..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._learn_fall.GUARD_OFF.8d310551.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._learn_fall GUARD_OFF 8d310551",
-  "killed_by": "tests/structure.py",
-  "old": "        if self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.TANK_DRAW, evidence=Evidence(charge_open=heated)) is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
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
diff --git a/tests/mutation_ledger/killed_by/inputs.py/is_flag_domain.RETURN_DEL.922ce1f0.json b/tests/mutation_ledger/killed_by/inputs.py/is_flag_domain.RETURN_DEL.922ce1f0.json
new file mode 100644
index 0000000000..167ec59221
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/is_flag_domain.RETURN_DEL.922ce1f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:is_flag_domain RETURN_DEL 922ce1f0",
+  "killed_by": "tests/features.py",
+  "old": "    return str(entity_id or \"\").split(\".\", 1)[0] in FLAG_DOMAINS",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_MeasuredStoreMixin.available.RETURN_DEL.c3fdf4e9.json b/tests/mutation_ledger/killed_by/sensor.py/_MeasuredStoreMixin.available.RETURN_DEL.c3fdf4e9.json
new file mode 100644
index 0000000000..48339fcd37
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_MeasuredStoreMixin.available.RETURN_DEL.c3fdf4e9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_MeasuredStoreMixin.available RETURN_DEL c3fdf4e9",
+  "killed_by": "tests/entities.py",
+  "old": "        return bool(super().available and battery.get(\"measured_components\"))",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.BOOLOP.f3639ddf.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.BOOLOP.f3639ddf.json
new file mode 100644
index 0000000000..6380953958
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.BOOLOP.f3639ddf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone BOOLOP f3639ddf",
+  "killed_by": "tests/features_model.py",
+  "old": "        two_tank = throttled and two_tank_active(p, state)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank = throttled or two_tank_active(p, state)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.GUARD_OFF.ea6443a6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.GUARD_OFF.ea6443a6.json
new file mode 100644
index 0000000000..388d810c64
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.GUARD_OFF.ea6443a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone GUARD_OFF ea6443a6",
+  "killed_by": "tests/features_model.py",
+  "old": "            if source is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.9ce9c613.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.257af5f5.json
similarity index 59%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.9ce9c613.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.257af5f5.json
index 08e5981ab2..6a4f9a7f08 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.9ce9c613.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.257af5f5.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.flow_target_for_indoor RETURN_DEL 9ce9c613",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.flow_target_for_indoor RETURN_DEL 257af5f5",
   "killed_by": "tests/features.py",
-  "old": "            return _valve_flow_set(p, indoor_target, outdoor_temp, u, _valve_ua(p), u_lower)",
+  "old": "            return valve_flow_set(p, indoor_target, outdoor_temp, u, valve_ua(p), u_lower)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.4096b88d.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.4096b88d.json
new file mode 100644
index 0000000000..f1052111f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.4096b88d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 4096b88d",
+  "killed_by": "tests/features_model.py",
+  "old": "        lifts = lift is not None and source_lifts(p, throttled, two_tank)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`lifts = lift is not None or source_lifts(p, throttled, two_tank)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
new file mode 100644
index 0000000000..3004a3b86d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 5f858782",
+  "killed_by": "tests/features_model.py",
+  "old": "        two_tank = throttled and two_tank_active(p, initial_state)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank = throttled or two_tank_active(p, initial_state)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.e38116c3.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.e38116c3.json
new file mode 100644
index 0000000000..f717c50808
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.e38116c3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP e38116c3",
+  "killed_by": "tests/features_model.py",
+  "old": "            src_i = lift.at(i) if lift is not None and lifts else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`src_i = lift.at(i) if lift is not None or lifts else None`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.073bc54f.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.073bc54f.json
deleted file mode 100644
index 3af896387e..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.073bc54f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 073bc54f",
-  "killed_by": "tests/edge.py",
-  "old": "        if two_tank:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/edge.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.2678681b.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.2678681b.json
new file mode 100644
index 0000000000..ecb43c6926
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.2678681b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 2678681b",
+  "killed_by": "tests/features_model.py",
+  "old": "                    elif throttled:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.64f3736a~3.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.64f3736a~3.json
deleted file mode 100644
index 1c23bf8609..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.64f3736a~3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 64f3736a#3",
-  "killed_by": "tests/features.py",
-  "old": "                    if throttled:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77.json
new file mode 100644
index 0000000000..40a3a47b8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 9cae5c77",
+  "killed_by": "tests/features_model.py",
+  "old": "                    if src_i is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77~2.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77~2.json
new file mode 100644
index 0000000000..c8417a567b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 9cae5c77#2",
+  "killed_by": "tests/features_model.py",
+  "old": "                    if src_i is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.ea6443a6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.ea6443a6.json
new file mode 100644
index 0000000000..b407db6a94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.ea6443a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF ea6443a6",
+  "killed_by": "tests/features_model.py",
+  "old": "            if source is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.318fb78d.json b/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.318fb78d.json
deleted file mode 100644
index 263c14d852..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.318fb78d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP 318fb78d",
-  "killed_by": "tests/features.py",
-  "old": "    return q_slab, np.minimum(dT_buf, dT_cap), refused",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return q_slab, (dT_buf), refused`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.RETURN_DEL.318fb78d.json b/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.RETURN_DEL.318fb78d.json
deleted file mode 100644
index c6f0d377ec..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.RETURN_DEL.318fb78d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates RETURN_DEL 318fb78d",
-  "killed_by": "tests/features.py",
-  "old": "    return q_slab, np.minimum(dT_buf, dT_cap), refused",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.775f3e96.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.8c87cbc7.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.775f3e96.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.8c87cbc7.json
index cd1e82cb27..df948fb000 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.775f3e96.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.8c87cbc7.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 775f3e96",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch BOOLOP 8c87cbc7",
   "killed_by": "tests/features.py",
-  "old": "                            if two_tank and T_wood is not None",
+  "old": "        if two_tank and T_wood is not None",
   "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if two_tank or T_wood is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.99e5fb39.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.bc652e25.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.99e5fb39.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.bc652e25.json
index 8b4bb1c52f..a43fa5703b 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.99e5fb39.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.bc652e25.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 99e5fb39",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch BOOLOP bc652e25",
   "killed_by": "tests/features.py",
-  "old": "                        if two_tank and T_wood is not None:",
+  "old": "    if two_tank and T_wood is not None:",
   "reason": "Recorded by `mutation_table.py --drain` against 3976515a08228598ea3863f4f36dc4c7c4846865: BOOLOP (`if two_tank or T_wood is not None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.d3a9222b.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.19d07290.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.d3a9222b.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.19d07290.json
index 33cb8de5c7..14754909e4 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.d3a9222b.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.19d07290.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP d3a9222b",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 19d07290",
   "killed_by": "tests/features.py",
-  "old": "                        q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))",
+  "old": "    q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))",
   "reason": "Recorded by `mutation_table.py --drain` against 15f0b5924f3c2a75befe984d156cb3e602effd2e: CLAMP_DROP (`q_rad = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=15."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.41b35033.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.3dcd1a27.json
similarity index 64%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.41b35033.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.3dcd1a27.json
index c728f2d2de..f17df90340 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.41b35033.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.3dcd1a27.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 41b35033",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 3dcd1a27",
   "killed_by": "tests/features.py",
-  "old": "                        t_mix = np.minimum(supply, flow_set)",
+  "old": "    t_mix = np.minimum(supply, flow_set)",
   "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`t_mix = (supply)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.99f8e5db.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.68203bb8.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.99f8e5db.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.68203bb8.json
index f5df605ec8..5e0626f98a 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.99f8e5db.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.68203bb8.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 99f8e5db",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 68203bb8",
   "killed_by": "tests/features.py",
-  "old": "                                w * drawn, np.maximum(avail_wood, 0.0)",
+  "old": "            w * drawn, np.maximum(avail_wood, 0.0)",
   "reason": "Recorded by the R11-D3-PINS-plant fixer (features_block.py, block 'The batched trajectory'): CLAMP_DROP (`w * drawn, (avail_wood)`) took it from rc=0 failed=0 to rc=1 failed=2 (D3-wave 7068e39e4608027f)."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00.json
similarity index 61%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00.json
index d3a3ded389..5361f69519 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 58df506a",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 74c33d00",
   "killed_by": "tests/edge.py",
-  "old": "                                * np.maximum(0.0, T_buf - floor_temp)",
+  "old": "            * np.maximum(0.0, T_buf - floor_temp)",
   "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`* (0.0)`) took tests/edge.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a~2.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00~2.json
similarity index 62%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a~2.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00~2.json
index d68ef55a44..96f0b007a8 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a~2.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00~2.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 58df506a#2",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 74c33d00#2",
   "killed_by": "tests/features.py",
-  "old": "                                * np.maximum(0.0, T_buf - floor_temp)",
+  "old": "            * np.maximum(0.0, T_buf - floor_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.b186b210.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.7a660745.json
similarity index 65%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.b186b210.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.7a660745.json
index b5fbbb32e0..b9b9cda399 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.b186b210.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.7a660745.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP b186b210",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 7a660745",
   "killed_by": "tests/features.py",
-  "old": "                            np.maximum(T_wood, T_buf)",
+  "old": "        np.maximum(T_wood, T_buf)",
   "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`(T_wood)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.90e6ed4e.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.90e6ed4e.json
new file mode 100644
index 0000000000..523bc51536
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.90e6ed4e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 90e6ed4e",
+  "killed_by": "tests/stress.py",
+  "old": "    floor_temp = np.minimum(T_upper, T_slab)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`floor_temp = (T_upper)`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.eef19624.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.f4f6706f.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.eef19624.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.f4f6706f.json
index 964f5102de..243fcf5f30 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.eef19624.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.f4f6706f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP eef19624",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP f4f6706f",
   "killed_by": "tests/features.py",
-  "old": "                                drawn - wood_draw, np.maximum(avail_hp, 0.0)",
+  "old": "            drawn - wood_draw, np.maximum(avail_hp, 0.0)",
   "reason": "Recorded by the R11-D3-PINS-plant fixer (features_block.py, block 'The batched trajectory'): CLAMP_DROP (`drawn - wood_draw, (avail_hp)`) took it from rc=0 failed=0 to rc=1 failed=2 (D3-wave 6462c28df2f973e0)."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.447b2b1a.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.447b2b1a.json
index 12706f06fa..c464d34db0 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.447b2b1a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 6428a6b2",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 447b2b1a",
   "killed_by": "tests/guard_pins.py",
-  "old": "                        drawn_safe = np.where(drawn > 0.0, drawn, 1.0)",
+  "old": "    drawn_safe = np.where(drawn > 0.0, drawn, 1.0)",
   "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`drawn_safe = np.where(drawn >= 0.0, drawn, 1.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.74f34255.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.74f34255.json
new file mode 100644
index 0000000000..7c9dd65e52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.74f34255.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 74f34255",
+  "killed_by": "tests/features_model.py",
+  "old": "    zero = np.where(delivered <= 0.0, 0.0, 1.0)",
+  "reason": "Killed by the check `two-zone valve batch twin at the store's floor` (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510): `mutation_table.py --anchor` with --scripts tests/features_model.py prints `killed by tests/features_model.py`. A store 1e-4 K above the coldest zone with the pump off has an availability under its loss, so `delivered` is exactly 0 while `drawn` is not; `delivered < 0.0` keeps the trickle and the batch's upper floor leaves the scalar step's by 4e-6 K."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.99e5fb39.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.GUARD_OFF.bc652e25.json
similarity index 65%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.99e5fb39.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.GUARD_OFF.bc652e25.json
index 5e20845bf9..e22db624a6 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.99e5fb39.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.GUARD_OFF.bc652e25.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 99e5fb39",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch GUARD_OFF bc652e25",
   "killed_by": "tests/typing_ruler.py",
-  "old": "                        if two_tank and T_wood is not None:",
+  "old": "    if two_tank and T_wood is not None:",
   "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.RETURN_DEL.45d9a0be.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.RETURN_DEL.45d9a0be.json
new file mode 100644
index 0000000000..f2c300f9c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.RETURN_DEL.45d9a0be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch RETURN_DEL 45d9a0be",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return q_rad, q_floor, wood_draw, q_wood_loss",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.CMP_BOUND.af23ee5b.json b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.CMP_BOUND.af23ee5b.json
new file mode 100644
index 0000000000..78ea029d56
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.CMP_BOUND.af23ee5b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:SecondSource.at CMP_BOUND af23ee5b",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not cap > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not cap >= 0.0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.GUARD_OFF.af23ee5b.json b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.GUARD_OFF.af23ee5b.json
new file mode 100644
index 0000000000..dd93a98232
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.GUARD_OFF.af23ee5b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:SecondSource.at GUARD_OFF af23ee5b",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not cap > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.RETURN_DEL.75960803.json b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.RETURN_DEL.75960803.json
new file mode 100644
index 0000000000..44338fde75
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.RETURN_DEL.75960803.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:SecondSource.at RETURN_DEL 75960803",
+  "killed_by": "tests/features_model.py",
+  "old": "        return SourceStep(cap, self.hold_temp_c, self.design_spread_k)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.CLAMP_DROP.34318259.json b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.CLAMP_DROP.34318259.json
similarity index 78%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.CLAMP_DROP.34318259.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.CLAMP_DROP.34318259.json
index dc1e9e6116..f4bedb797e 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.CLAMP_DROP.34318259.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.CLAMP_DROP.34318259.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_circuit_draw CLAMP_DROP 34318259",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_circuit_draw CLAMP_DROP 34318259",
   "killed_by": "tests/features.py",
   "old": "    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return sum(ua * (0.0) for ua, top, zone in circuits)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Each of the 2 sites under this anchor was killed."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.RETURN_DEL.34318259.json b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.RETURN_DEL.34318259.json
similarity index 72%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.RETURN_DEL.34318259.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.RETURN_DEL.34318259.json
index 74a89a0e4c..bd3a7f8179 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.RETURN_DEL.34318259.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.RETURN_DEL.34318259.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_circuit_draw RETURN_DEL 34318259",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_circuit_draw RETURN_DEL 34318259",
   "killed_by": "tests/features.py",
   "old": "    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/_circuit_total.RETURN_DEL.5da28076.json b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_total.RETURN_DEL.5da28076.json
new file mode 100644
index 0000000000..f9e59ec6c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_total.RETURN_DEL.5da28076.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_circuit_total RETURN_DEL 5da28076",
+  "killed_by": "tests/features_model.py",
+  "old": "    return total",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
similarity index 74%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
index 1be72ad386..702eadafcd 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw CLAMP_DROP 1305bbb0",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw CLAMP_DROP 1305bbb0",
   "killed_by": "tests/features.py",
   "old": "    return np.minimum(drawn, np.maximum(available, 0.0))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (drawn)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
index cc683f9945..2232a25720 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw CLAMP_DROP 2de26f4c",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw CLAMP_DROP 2de26f4c",
   "killed_by": "tests/features.py",
   "old": "        * np.maximum(0.0, T_buf - floor_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
index d353f3c4d6..e1faf09126 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw RETURN_DEL 1305bbb0",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw RETURN_DEL 1305bbb0",
   "killed_by": "tests/features.py",
   "old": "    return np.minimum(drawn, np.maximum(available, 0.0))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
index ad7eb9f7dc..f25e97f98a 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_draw_circuits GUARD_OFF d85c286a",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_valve_draw_circuits GUARD_OFF d85c286a",
   "killed_by": "tests/features.py",
   "old": "    if not p.two_zone_enabled:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
index 7f667419c2..02364d96a8 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_draw_circuits RETURN_DEL 8d0172cd",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_valve_draw_circuits RETURN_DEL 8d0172cd",
   "killed_by": "tests/features.py",
   "old": "        return [(ua, flow_set, state.slab_temperature)]",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_buffer_capacity.RETURN_DEL.c7ca72ab.json b/tests/mutation_ledger/killed_by/valve_store.py/buffer_capacity.RETURN_DEL.c7ca72ab.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_buffer_capacity.RETURN_DEL.c7ca72ab.json
rename to tests/mutation_ledger/killed_by/valve_store.py/buffer_capacity.RETURN_DEL.c7ca72ab.json
index 16022a1555..9f8cf0cef4 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_buffer_capacity.RETURN_DEL.c7ca72ab.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/buffer_capacity.RETURN_DEL.c7ca72ab.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_buffer_capacity RETURN_DEL c7ca72ab",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:buffer_capacity RETURN_DEL c7ca72ab",
   "killed_by": "tests/features.py",
   "old": "    return 0.04 if c_buf < 1e-6 else c_buf",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.BOOLOP.c416f8f1.json b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.BOOLOP.c416f8f1.json
new file mode 100644
index 0000000000..170913d6a4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.BOOLOP.c416f8f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:lift_delivery BOOLOP c416f8f1",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not (source_active(source) or source_lifts(p, True, two_tank_active(p, state))):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.GUARD_OFF.c416f8f1.json b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.GUARD_OFF.c416f8f1.json
new file mode 100644
index 0000000000..3e27738080
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.GUARD_OFF.c416f8f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:lift_delivery GUARD_OFF c416f8f1",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.RETURN_DEL.d6c5d42f.json b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.RETURN_DEL.d6c5d42f.json
new file mode 100644
index 0000000000..e4d2f8f34a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.RETURN_DEL.d6c5d42f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:lift_delivery RETURN_DEL d6c5d42f",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float(lift[0]), float(lift[1]), float(lift[2]), float(lift[3])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.1088f23c.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.1088f23c.json
new file mode 100644
index 0000000000..49100acab9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.1088f23c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP 1088f23c",
+  "killed_by": "tests/features_model.py",
+  "old": "    stores = [np.maximum(0.0, st + src) - src for st, src in zip(stores, sources)]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`stores = [(0.0) - src for st, src in zip(stores, sources)]`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.652d1bdd.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.652d1bdd.json
new file mode 100644
index 0000000000..b922dbedf4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.652d1bdd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP 652d1bdd",
+  "killed_by": "tests/features_model.py",
+  "old": "            (np.minimum(tank_c, lift_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((tank_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.8122fdca.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.8122fdca.json
new file mode 100644
index 0000000000..54545cf63c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.8122fdca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP 8122fdca",
+  "killed_by": "tests/features_model.py",
+  "old": "    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`lift_c = flow_c if source.hold_temp_c is None else (flow_c)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.RETURN_DEL.41131301.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.RETURN_DEL.41131301.json
new file mode 100644
index 0000000000..20e4b48749
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.RETURN_DEL.41131301.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift RETURN_DEL 41131301",
+  "killed_by": "tests/features_model.py",
+  "old": "    return [st * scale for st in stores], sources",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.1469b0e4.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.1469b0e4.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.1469b0e4.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.1469b0e4.json
index 2d15437df1..0e9fbc67e4 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.1469b0e4.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.1469b0e4.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP 1469b0e4",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 1469b0e4",
   "killed_by": "tests/features.py",
   "old": "    headroom_k = np.maximum(0.0, p.buffer_max_temp - T_buf)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`headroom_k = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.e6e980ff.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
similarity index 55%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.e6e980ff.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
index 8efa2ecb59..f065606ce2 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.e6e980ff.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP e6e980ff",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 4cd94517",
   "killed_by": "tests/features.py",
-  "old": "    drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))",
+  "old": "        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`drawn = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Each of the 2 sites under this anchor was killed."
 }
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
new file mode 100644
index 0000000000..4aad033554
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 67408c0f",
+  "killed_by": "tests/features_model.py",
+  "old": "            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_slab)], flow_set, T_buf,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.6d1d7cb0.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.6d1d7cb0.json
new file mode 100644
index 0000000000..89ebc47caa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.6d1d7cb0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 6d1d7cb0",
+  "killed_by": "tests/features.py",
+  "old": "    return q_emitted, np.minimum(dT_buf, dT_cap), refused, source_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return q_emitted, (dT_buf), refused, source_kw`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.b88f46e9.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.b88f46e9.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.b88f46e9.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.b88f46e9.json
index cf4f2b7127..68bfc3b177 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.b88f46e9.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.b88f46e9.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP b88f46e9",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP b88f46e9",
   "killed_by": "tests/features.py",
   "old": "    refused = np.maximum(0.0, dT_buf - dT_cap) * c_buf",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`refused = (0.0) * c_buf`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.GUARD_OFF.75da5a6a.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.GUARD_OFF.75da5a6a.json
new file mode 100644
index 0000000000..2f69450db7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.GUARD_OFF.75da5a6a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates GUARD_OFF 75da5a6a",
+  "killed_by": "tests/features_model.py",
+  "old": "    if lifted:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.RETURN_DEL.6d1d7cb0.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.RETURN_DEL.6d1d7cb0.json
new file mode 100644
index 0000000000..f0c2d2158e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.RETURN_DEL.6d1d7cb0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates RETURN_DEL 6d1d7cb0",
+  "killed_by": "tests/features.py",
+  "old": "    return q_emitted, np.minimum(dT_buf, dT_cap), refused, source_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_active.BOOLOP.76dcc6aa.json b/tests/mutation_ledger/killed_by/valve_store.py/source_active.BOOLOP.76dcc6aa.json
new file mode 100644
index 0000000000..495d6239a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_active.BOOLOP.76dcc6aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_active BOOLOP 76dcc6aa",
+  "killed_by": "tests/features.py",
+  "old": "    return source is not None and source.capacity_kw > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return source is not None or source.capacity_kw > 0.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_active.CMP_BOUND.76dcc6aa.json b/tests/mutation_ledger/killed_by/valve_store.py/source_active.CMP_BOUND.76dcc6aa.json
new file mode 100644
index 0000000000..a8a8be7408
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_active.CMP_BOUND.76dcc6aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_active CMP_BOUND 76dcc6aa",
+  "killed_by": "tests/features_model.py",
+  "old": "    return source is not None and source.capacity_kw > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return source is not None and source.capacity_kw >= 0.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_active.RETURN_DEL.76dcc6aa.json b/tests/mutation_ledger/killed_by/valve_store.py/source_active.RETURN_DEL.76dcc6aa.json
new file mode 100644
index 0000000000..0d167c53fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_active.RETURN_DEL.76dcc6aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_active RETURN_DEL 76dcc6aa",
+  "killed_by": "tests/features_model.py",
+  "old": "    return source is not None and source.capacity_kw > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_lifts.RETURN_DEL.587abb11.json b/tests/mutation_ledger/killed_by/valve_store.py/source_lifts.RETURN_DEL.587abb11.json
new file mode 100644
index 0000000000..3b19c449f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_lifts.RETURN_DEL.587abb11.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_lifts RETURN_DEL 587abb11",
+  "killed_by": "tests/features_model.py",
+  "old": "    return throttled and not (p.two_zone_enabled and (two_tank or p.slab_fed_direct))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_steps.RETURN_DEL.bb98ed21.json b/tests/mutation_ledger/killed_by/valve_store.py/source_steps.RETURN_DEL.bb98ed21.json
new file mode 100644
index 0000000000..544146271c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_steps.RETURN_DEL.bb98ed21.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_steps RETURN_DEL bb98ed21",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return steps, np.zeros(n_steps)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_track.RETURN_DEL.d0666646.json b/tests/mutation_ledger/killed_by/valve_store.py/source_track.RETURN_DEL.d0666646.json
new file mode 100644
index 0000000000..84e64f1c65
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_track.RETURN_DEL.d0666646.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_track RETURN_DEL d0666646",
+  "killed_by": "tests/features_model.py",
+  "old": "    return None if series is None else track",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.BOOLOP.37ed06a1.json b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.BOOLOP.37ed06a1.json
new file mode 100644
index 0000000000..98425579a7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.BOOLOP.37ed06a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_tank_active BOOLOP 37ed06a1",
+  "killed_by": "tests/features.py",
+  "old": "    return p.two_tank_modelled and state.wood_tank_temperature is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return p.two_tank_modelled or state.wood_tank_temperature is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.RETURN_DEL.37ed06a1.json b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.RETURN_DEL.37ed06a1.json
new file mode 100644
index 0000000000..65be87ce51
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.RETURN_DEL.37ed06a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_tank_active RETURN_DEL 37ed06a1",
+  "killed_by": "tests/features.py",
+  "old": "    return p.two_tank_modelled and state.wood_tank_temperature is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.90e6ed4e.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.90e6ed4e.json
new file mode 100644
index 0000000000..7da14f6520
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.90e6ed4e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP 90e6ed4e",
+  "killed_by": "tests/features_model.py",
+  "old": "    floor_temp = np.minimum(T_upper, T_slab)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`floor_temp = (T_upper)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
new file mode 100644
index 0000000000..23d9c9a5c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a1b52744",
+  "killed_by": "tests/features_model.py",
+  "old": "         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((0.0), T_slab)],`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
new file mode 100644
index 0000000000..3904ae430c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a7e43078",
+  "killed_by": "tests/features_model.py",
+  "old": "        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_upper),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.RETURN_DEL.319cc177.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.RETURN_DEL.319cc177.json
new file mode 100644
index 0000000000..668506062d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.RETURN_DEL.319cc177.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift RETURN_DEL 319cc177",
+  "killed_by": "tests/features_model.py",
+  "old": "    return st_rad, st_floor, src_rad, src_floor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.CMP_BOUND.58cc0276.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.CMP_BOUND.58cc0276.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.CMP_BOUND.58cc0276.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.CMP_BOUND.58cc0276.json
index 615c1a98ac..9efc854d22 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.CMP_BOUND.58cc0276.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.CMP_BOUND.58cc0276.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_charge_demand CMP_BOUND 58cc0276",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_charge_demand CMP_BOUND 58cc0276",
   "killed_by": "tests/features.py",
   "old": "    if need_kw <= 0.0:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if need_kw < 0.0:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.GUARD_OFF.58cc0276.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.GUARD_OFF.58cc0276.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.GUARD_OFF.58cc0276.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.GUARD_OFF.58cc0276.json
index 9579dafa8b..39400de595 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.GUARD_OFF.58cc0276.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.GUARD_OFF.58cc0276.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_charge_demand GUARD_OFF 58cc0276",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_charge_demand GUARD_OFF 58cc0276",
   "killed_by": "tests/stress.py",
   "old": "    if need_kw <= 0.0:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.d85c286a.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.d85c286a.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.d85c286a.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.d85c286a.json
index 81c6f49837..32ffcc725f 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.d85c286a.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.d85c286a.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_flow_set GUARD_OFF d85c286a",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_flow_set GUARD_OFF d85c286a",
   "killed_by": "tests/features.py",
   "old": "    if not p.two_zone_enabled:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.ed2b88db.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.ed2b88db.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.ed2b88db.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.ed2b88db.json
index cfe482ead5..b6e3f31117 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.ed2b88db.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.ed2b88db.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_flow_set GUARD_OFF ed2b88db",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_flow_set GUARD_OFF ed2b88db",
   "killed_by": "tests/features.py",
   "old": "    elif p.slab_fed_direct:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
similarity index 74%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
index b3713e87d0..19e5f0741f 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_hold_temperature CLAMP_DROP 4f2d48ae",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_hold_temperature CLAMP_DROP 4f2d48ae",
   "killed_by": "tests/features.py",
   "old": "        min(t, p.buffer_max_temp) for _, top, zone in circuits for t in (top, zone)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(t) for _, top, zone in circuits for t in (top, zone)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
similarity index 71%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
index 62f2f9751b..de007f50cb 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_hold_temperature RETURN_DEL 0b22e8fe",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_hold_temperature RETURN_DEL 0b22e8fe",
   "killed_by": "tests/features.py",
   "old": "    return float(np.interp(need_kw, [_circuit_draw(circuits, k) for k in kinks], kinks))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_draw.RETURN_DEL.21d92eb4.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_draw.RETURN_DEL.21d92eb4.json
similarity index 71%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_top_draw.RETURN_DEL.21d92eb4.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_top_draw.RETURN_DEL.21d92eb4.json
index ea6965068f..9b776a0ae6 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_draw.RETURN_DEL.21d92eb4.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_draw.RETURN_DEL.21d92eb4.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_draw RETURN_DEL 21d92eb4",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_draw RETURN_DEL 21d92eb4",
   "killed_by": "tests/features.py",
   "old": "    return _circuit_draw(circuits, model.params.buffer_max_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
similarity index 77%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
index 2cb06d04e9..76e1a38dab 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_equilibrium CLAMP_DROP 530a5658",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_equilibrium CLAMP_DROP 530a5658",
   "killed_by": "tests/features.py",
   "old": "    t_rad, t_floor = min(top_rad, p.buffer_max_temp), min(top_floor, p.buffer_max_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`t_rad, t_floor = (top_rad), min(top_floor, p.buffer_max_temp)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
index 878e599b52..67b7186f7e 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_equilibrium GUARD_OFF 43d78bdc",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_equilibrium GUARD_OFF 43d78bdc",
   "killed_by": "tests/features.py",
   "old": "    if upper >= t_rad or slab >= t_floor:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_furnace_inferred.GUARD_OFF.94ab19da.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_furnace_inferred.GUARD_OFF.94ab19da.json
new file mode 100644
index 0000000000..b86815586b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_furnace_inferred.GUARD_OFF.94ab19da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_furnace_inferred GUARD_OFF 94ab19da",
+  "killed_by": "tests/features.py",
+  "old": "    if config.get(CONF_DHW_WOOD_COIL_ENABLED):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
new file mode 100644
index 0000000000..cf1ac8a16f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 5bd5b2b0",
+  "old": "        ) / max(dt, 1e-6)",
+  "reason": "Dropping `max(dt, 1e-6)` from the wood store's availability bound (`avail_wood`, two-tank branch) changes the arithmetic only for a sub-step shorter than 1e-6 h, the same shape as the heat-pump side's bound triaged under 673651e9: at dt = 0 every state increment is multiplied by dt, and for 0 < dt < 1e-6 h a separation needs the wood tank within C_w*1e-6*drawn of its floor. No killing input was found; the sibling's parity probes (dt_hours 1e-7..1e-9) cover the same expression. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
similarity index 90%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
rename to tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
index 99e7abb240..5baf5e0ff2 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 8291ce8c",
-  "old": "                                / max(dt, 1e-6)",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 673651e9",
+  "old": "            / max(dt, 1e-6)",
   "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Dropping `max(dt, 1e-6)` from the heat-pump side's availability bound (`avail_hp`) changes the arithmetic only for a sub-step shorter than 1e-6 h. At dt = 0 the mutant's 0/0 NaN reaches only `delivered`. There the selectors `drawn > delivered` and `delivered <= 0` both read False, so no scaling and no zeroing happen. The original also leaves deliveries unscaled whenever the store can back them, and every state increment is multiplied by dt = 0, so the trajectories are identical. The scalar twin `_valve_two_zone_delivery` keeps the clamp, so a separation needs a bitwise batch/scalar parity run at 0 < dt < 1e-6 h with the buffer within C_buf*1e-6*drawn of its floor. Parity probes at dt_hours 1e-7..1e-9 with buffer offsets 0..1e-3 K on a two-tank valved house (tests/profiles house, MODE_MANUAL) stayed bitwise equal under the mutant: no killing input was found.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
new file mode 100644
index 0000000000..3c039ad854
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 673651e9#2",
+  "old": "            / max(dt, 1e-6)",
+  "reason": "The second `/ max(dt, 1e-6)` in the scope, the single-store branch's `available`: dropping the clamp changes the arithmetic only for a sub-step shorter than 1e-6 h, the argument of the first occurrence's triage (673651e9, `avail_hp`) word for word, the expression being the same with the store's own capacity. No killing input was found. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.e11a9a3f.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.e11a9a3f.json
new file mode 100644
index 0000000000..83b18e0f82
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.e11a9a3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP e11a9a3f",
+  "old": "            drawn, np.maximum(available, 0.0)",
+  "reason": "Equivalent: with the clamp dropped, a negative `available` makes `delivered` negative instead of 0. Both values read the same through every use: `cond_scale` needs `delivered > 0.0` (False for either), and `zero` is 0.0 for `delivered <= 0.0` (True for either), so `q_rad` and `q_floor` are zeroed alike; `delivered` is not returned. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.1e248bc9.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.1e248bc9.json
new file mode 100644
index 0000000000..15d8932cab
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.1e248bc9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 1e248bc9",
+  "old": "    cond_scale = (drawn > delivered) & (delivered > 0.0)",
+  "reason": "Equivalent, both mutants of the line. `drawn >= delivered` adds only drawn == delivered, where `scale` is delivered / drawn = 1.0 exactly (x / x is 1.0 for any finite non-zero float), so q * 1.0 is unchanged. `delivered >= 0.0` adds only delivered == 0, where `scale` is 0 / drawn = 0.0 (drawn > 0 in the selected arm) and `zero` is 0.0 already, so the product is 0.0 either way. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/survivor_triage/valve_store.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..fa91261885
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> GUARD_OFF e1433e05",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Equivalent (GUARD_OFF, `if TYPE_CHECKING:` -> `if False:`): the block imports ThermalModel, ThermalParameters and ThermalState for annotations only, and the module has `from __future__ import annotations`, so no annotation is evaluated at run time and no name the block binds is read outside one; the import exists for type checkers, which read the source, not the run. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json b/tests/mutation_ledger/survivor_triage/valve_store.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
similarity index 93%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
index 7e0d4a998e..677747fbd0 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw CLAMP_DROP ebabcabd",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw CLAMP_DROP ebabcabd",
   "old": "        / max(dt_hours, 1e-6)",
   "reason": "Equivalent on every reachable input (CLAMP_DROP, `max(dt_hours, 1e-6)` -> `dt_hours`): the floor binds only for dt_hours < 1e-6 h (3.6 ms). `_tank_bounded_draw` is called only from `_single_valve_rates`, which both the scalar step and `simulate_trajectory_batch` call. Every production caller of the step, named (fix review 1 of #2887): the plan's trajectories pass the plan step, 0.25 h by default, or its sub-step dt_hours / n_sub with n_sub >= 1; diagnosis.py's replay maps a missing or zero dt to 0.25; sysid refuses dts <= 1e-3 h; and the coordinator's interval replay (`_propagated_slab` -> `_replay_interval`) passes the wall time elapsed between two coordinator updates, guarded `0.0 < dt_h`, so a zero never reaches it and a positive one is the gap between two serialized update cycles, each of which reads every input and runs the model, far above 3.6 ms. The mutant is not equivalent on the whole domain: through the public `simulate_step` it diverges at dt_hours <= 1e-7 h and goes NaN at 0 (the reviewer's dt_floor_probe); neither input is produced by a caller above, which is the whole of the equivalence claim. The same unreachable divisor floor in tariff.py `_window_means_batch` is triaged equivalent for the same reason. Survival measured by the `mutation-pins` drive of run 40574874260 at cd731ff0d1ec231db24054d197c5a86d0f9d5757 (24 drivers in play, every one whose closure holds thermal_model.py, null control NULL_COMMENT surviving every driver), shard job 122440356297: `thermal_model.py:1720 CLAMP_DROP -- lives` (unchanged line; moved to 1727 by the merge of origin/main).",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_buffer_capacity.CMP_BOUND.c7ca72ab.json b/tests/mutation_ledger/survivor_triage/valve_store.py/buffer_capacity.CMP_BOUND.c7ca72ab.json
similarity index 92%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/_buffer_capacity.CMP_BOUND.c7ca72ab.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/buffer_capacity.CMP_BOUND.c7ca72ab.json
index 9aa17439c2..4cd001592e 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_buffer_capacity.CMP_BOUND.c7ca72ab.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/buffer_capacity.CMP_BOUND.c7ca72ab.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_buffer_capacity CMP_BOUND c7ca72ab",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:buffer_capacity CMP_BOUND c7ca72ab",
   "old": "    return 0.04 if c_buf < 1e-6 else c_buf",
   "reason": "Equivalent on every reachable input (CMP_BOUND, `c_buf < 1e-6` -> `c_buf <= 1e-6`): the arms differ only at c_buf == 1e-6 exactly, where the mutant returns the 35 L fallback 0.04 instead of 1e-6. c_buf is `ThermalParameters.buffer_tank_thermal_mass` = buffer_tank_volume * WATER_SPECIFIC_HEAT (0.00116 kWh/L/K); every writer of the volume is the options selector `_number(10, 1500, 5, 'L')` (config_flow.py, both the building step and the topology form), the quick-setup constant or DEFAULT_BUFFER_TANK_VOLUME (35 L), so c_buf >= 0.0116 kWh/K on every configured install, and the zero a test fixture may set takes the fallback in both arms. A volume of exactly 1e-6 / 0.00116 L (8.6e-4 L) is the only way in, and no selector reaches it. Survival measured by the `mutation-pins` drive of run 40574874260 at cd731ff0d1ec231db24054d197c5a86d0f9d5757 (24 drivers in play, every one whose closure holds thermal_model.py, null control NULL_COMMENT surviving every driver), shard job 122440356132: `thermal_model.py:1677 CMP_BOUND -- lives` (the line is unchanged since; the merge of origin/main moved it to 1684).",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CLAMP_DROP.bb4bd647.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CLAMP_DROP.bb4bd647.json
new file mode 100644
index 0000000000..ad11be97b4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CLAMP_DROP.bb4bd647.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP bb4bd647",
+  "old": "        return_c = flow_c - np.maximum(0.0, flow_c - zone_c) * spread_ratio",
+  "reason": "Equivalent on every reachable input (CLAMP_DROP, `np.maximum(0.0, flow_c - zone_c)` -> `flow_c - zone_c`): the arms differ only where the zone is above the flow, and there every caller's circuit heat is zero (single_valve_rates and two_zone_lift pass q_kw = max(0, ua * (flow - zone))), so the store share and the source share are both that zero times a finite share. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.4ad76652.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.4ad76652.json
new file mode 100644
index 0000000000..71be608687
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.4ad76652.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND 4ad76652",
+  "old": "        source.capacity_kw / np.where(total_kw > 0.0, total_kw, 1.0),",
+  "reason": "Equivalent on every input (CMP_BOUND on the divisor's guard, `total_kw > 0.0` -> `>=`): the arms differ only at total_kw == 0.0, where the outer selector needs total_kw > capacity_kw and capacity_kw > 0 (source_active gates every caller), so this arm is never selected there. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.652d1bdd.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.652d1bdd.json
new file mode 100644
index 0000000000..8b30f870c3
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.652d1bdd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND 652d1bdd",
+  "old": "            (np.minimum(tank_c, lift_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),",
+  "reason": "Equivalent on every input (CMP_BOUND on the inner selector, `span_k > 0.0` -> `span_k >= 0.0`): the arms differ only at span_k == 0.0, where the outer selector (`span_k > 0.0`) takes the constant 1.0 and discards this arm's value whatever it is. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.97ed481a.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.97ed481a.json
new file mode 100644
index 0000000000..4f89bdc7c8
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.97ed481a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND 97ed481a",
+  "old": "            span_k > 0.0,",
+  "reason": "Equivalent on every reachable input (CMP_BOUND, `span_k > 0.0` -> `span_k >= 0.0` in the share's outer selector): the arms differ only at span_k == 0.0 exactly, where the mutant takes (min(tank, lift) - return) / 1.0 in place of the share 1.0. The return is the flow less max(0, flow - zone) times spread over design difference, so return <= flow <= lift, and span_k = lift - return is zero only when the lift is the flow (no hold above the curve) and the circuit's flow-to-zone difference is not positive, where its emitter heat q_kw is max(0, ua * (flow - zone)) = 0; both arms are then multiplied by q_kw = 0 for the store and the source. Survival measured by `tools/audit/seat/mutant_run.py --spec` (mutant span_guard) against the R11-OUTSIDE-HYBRID-SOURCE features block, which kills the inner selector's const swap and every other arm of the share.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.a755384a.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.a755384a.json
new file mode 100644
index 0000000000..87cfe1fa79
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.a755384a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND a755384a",
+  "old": "        total_kw > source.capacity_kw,",
+  "reason": "Equivalent on every input (CMP_BOUND, `total_kw > capacity` -> `>=`): the arms differ only at total_kw == capacity_kw exactly, where the clip is capacity / total = 1.0 exactly and the unclipped arm is 1.0. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.e61fd354.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.e61fd354.json
new file mode 100644
index 0000000000..5bca81e4ce
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.e61fd354.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND e61fd354",
+  "old": "    scale = np.where(drawn > bounded, bounded / np.where(drawn > 0.0, drawn, 1.0), 1.0)",
+  "reason": "Equivalent on every input (CMP_BOUND on the divisor's guard, `drawn > 0.0` -> `>=`): the arms differ only at drawn == 0.0, where the bound gives bounded = min(0, max(available, 0)) = 0 = drawn, so the outer selector (`drawn > bounded`) takes 1.0 and discards this arm. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_single_valve_rates.CLAMP_DROP.31345538.json b/tests/mutation_ledger/survivor_triage/valve_store.py/single_valve_rates.CLAMP_DROP.31345538.json
similarity index 94%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/_single_valve_rates.CLAMP_DROP.31345538.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/single_valve_rates.CLAMP_DROP.31345538.json
index 5f66f093bb..2c96f78088 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_single_valve_rates.CLAMP_DROP.31345538.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/single_valve_rates.CLAMP_DROP.31345538.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP 31345538",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 31345538",
   "old": "    dT_cap = headroom_k / max(dt_hours, 1e-6)",
   "reason": "Equivalent on every reachable input (CLAMP_DROP, `max(dt_hours, 1e-6)` -> `dt_hours`), for the reason `_tank_bounded_draw`'s identical floor is: the floor binds only for dt_hours < 1e-6 h (3.6 ms). Every production caller of the step, named (fix review 1 of #2887): the plan's trajectories pass the plan step, 0.25 h by default, or its sub-step dt_hours / n_sub with n_sub >= 1; diagnosis.py's replay maps a missing or zero dt to 0.25; sysid refuses dts <= 1e-3 h; and the coordinator's interval replay (`_propagated_slab` -> `_replay_interval`) passes the wall time elapsed between two coordinator updates, guarded `0.0 < dt_h`, so a zero never reaches it and a positive one is the gap between two serialized update cycles, each of which reads every input and runs the model, far above 3.6 ms. The mutant is not equivalent on the whole domain: through the public `simulate_step` it diverges at dt_hours <= 1e-7 h and goes NaN at 0 (the reviewer's dt_floor_probe); neither input is produced by a caller above, which is the whole of the equivalence claim. Survival measured by the `mutation-pins` drive of run 40574874260 at cd731ff0d1ec231db24054d197c5a86d0f9d5757 (24 drivers in play, every one whose closure holds thermal_model.py, null control NULL_COMMENT surviving every driver), shard job 122440356131: `thermal_model.py:1749 CLAMP_DROP -- lives`, on the line before it was split -- `np.maximum(0.0, p.buffer_max_temp - T_buf) / max(dt_hours, 1e-6)`, whose second site is this mutant; the split (bcffa2649) moves the clamp to its own line `headroom_k = ...` with bit-identical arithmetic, so the mutant evaluates the same expression. The split exists so this mark does not cover the clamp, which tests/features.py kills (the same drive: `1749 CLAMP_DROP -- killed by tests/features.py, but its anchor also covers a site no run killed`); `mutation-autofix` pins the clamp's own anchor.",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json b/tests/mutation_ledger/survivor_triage/valve_store.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
similarity index 84%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
index 1fd0a9b988..8de0a04e27 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_equilibrium CMP_BOUND 43d78bdc",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_equilibrium CMP_BOUND 43d78bdc",
   "old": "    if upper >= t_rad or slab >= t_floor:",
   "reason": "Equivalent on every reachable input, and measured (CMP_BOUND on either comparison). The arms differ only where a solved zone equals its circuit's top to the last bit: that circuit then draws exactly 0, the affine solve and the plant's clipped draw agree, and either return (the equilibrium or the level bisection's fallback) is the plant's own state at that boundary. The guard itself is killed (GUARD_OFF, the sunlit 3 C curve case in the group's block); `tools/audit/seat/mutant_run.py --diff` reads this bound SURVIVED.",
   "verdict": "equivalent"
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index 4f083ad274..d9a73393ab 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -74,6 +74,11 @@
     "old": "    if pair_day < minimum or pair_day > maximum:",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations GUARD_OFF 3114b16b": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if pair_night_low or pair_night > maximum:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 2158f928": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "LEARNING_RATE = 0.06",
@@ -104,6 +109,11 @@
     "old": "            if entry.entry_id == entry_id:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow BOOLOP 3b6ebe92": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if row.step == \"entities_pump\" and row.default is _STORED",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF 6cb8c31e": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if wood_furnace_on(merged):",
@@ -114,6 +124,11 @@
     "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if fitted_high is not None and number_value > fitted_high:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 994e9389": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if fitted_low is not None and number_value < fitted_low:",
@@ -294,6 +309,11 @@
     "old": "        weak = np.where((plan > 1e-6) & (plan < min_run_power))[0]",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements CLAMP_DROP 1bac3001": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        p_dhw_run = max(0.1, min(p_max * 0.8, p_max))",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements GUARD_OFF 71cd0ad3": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            if legionella_step is not None:",
@@ -339,6 +359,16 @@
     "old": "            headroom = np.clip(p_total_max - demand, 0.0, None)",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CMP_BOUND 97b4d8d0": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            if not np.any(premium > 1e-9):",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 388b55d0": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "                    runnable = min(min_run_power, p_dhw_max)",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND 0de93a6e": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            usable &= room_c > 0.01",
@@ -374,6 +404,11 @@
     "old": "    if minute >= 60:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:_raw_windows GUARD_OFF 76104079": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if not raw:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_raw_windows GUARD_OFF 958f0853": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if spec is None:",
@@ -389,6 +424,11 @@
     "old": "        if not wins:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:hour_in_windows GUARD_OFF 2d0b59e7": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if not windows:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction GUARD_OFF 2d0b59e7": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if not windows:",
@@ -399,6 +439,11 @@
     "old": "    if spec is None:",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:windows_for_day CMP_BOUND 423a8bc5": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        override = day_overrides[index] if index < len(day_overrides) else None",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._activate GUARD_OFF 2e99ab69": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if not state.active:",
@@ -424,6 +469,16 @@
     "old": "        return obs.commanded_power_kw <= self.config.idle_power_kw",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._pump_idle CMP_BOUND dbb50325": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            return obs.measured_power_kw <= self.config.idle_power_kw",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 66b67c4f": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 82516875": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if denom < WOOD_TANK_MIN_MARGIN:",
@@ -444,6 +499,11 @@
     "old": "        if self.displacement > 0.0 or self.free_heat_kw > 0.0:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict GUARD_OFF bd98f144": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if self.wood_energy_kwh is not None:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/freq_control.py:<module> CONST a7f8a383": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "FREQ_DIVERGENCE_HZ = 5.0",
@@ -479,6 +539,16 @@
     "old": "        if reported is None or not np.isfinite(reported):",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/grid_fee.py:_parse_rule GUARD_OFF f8c4994a": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if not sep:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/grid_fee.py:max_abs_component CMP_BOUND 4a974762": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            if abs(rule.rate) > worst:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/inputs.py:InputReader._age_gate CMP_BOUND 52401ac6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if self.enabled and limit is not None and age is not None and age > limit:",
@@ -519,6 +589,11 @@
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 845bf38d": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if total_weight < 0.5 * requested:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 9e74df4f": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if total_weight <= 0:",
@@ -564,6 +639,11 @@
     "old": "        initial_power = np.clip(initial_power, p_min, p_max)",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP 40f9510e": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            filtered.append(round(float(np.clip(effective, d_min, d_max)), 1))",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 36d40b7b": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            out_t = outdoor_temps[i] if i < len(outdoor_temps) else outdoor_temps[-1]",
@@ -584,6 +664,11 @@
     "old": "        if not np.any(self._pv_surplus > 1e-6):",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 100f498e": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "                pin = float(space_pins[i]) if i < len(space_pins) else float(\"nan\")",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 60d71c27": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    if i < len(temp_min_bounds)",
@@ -599,6 +684,16 @@
     "old": "                    (d := cap - traj[name][:, -1]) > 0.0, d, 0.0",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._window_offset_steps GUARD_OFF 2295f470": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if phase == 0:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 3b62d281": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if not result.timestamps:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "                    and candidate.objective_value < fixed_objective - 1e-9",
@@ -614,11 +709,21 @@
     "old": "                if not rel_s and not rel_d:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.baseline_load_array GUARD_OFF 19e7fefe": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if values.size >= n_steps:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CLAMP_DROP c87a208a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    for i in range(min(len(out), len(pins))):",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CMP_BOUND b5267853": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if pin >= 0.5:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 5e969940": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    fitting = np.abs(h) <= np.maximum(lower_dist, upper_dist)",
@@ -669,6 +774,16 @@
     "old": "        if self.era not in _ERA_LOSS_W_PER_M2K:",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/presets.py:BuildingPreset.validate GUARD_OFF 1e12a788": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if self.lower_emitter not in EMITTERS:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/presets.py:_radiator_fraction GUARD_OFF 76974fc8": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if not preset.two_zone:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/presets.py:derive GUARD_OFF c35136a7": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if preset.two_zone:",
@@ -679,6 +794,11 @@
     "old": "        updated = updated / np.maximum(updated.mean(axis=1, keepdims=True), 1e-6)",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/price_model.py:extend_price_series GUARD_OFF b4032e2b": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if known_count >= n_steps:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/pump_schedule.py:plan_commands_heat CLAMP_DROP 9a1b3407": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    idx = max(0, min(int(step_index), n - 1))",
@@ -719,6 +839,16 @@
     "old": "        return None",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/sensor.py:CurrentSetpointSensor.native_value RETURN_DEL d7923b87": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        return None",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/sensor.py:DHWScheduleSensor.native_value RETURN_DEL 506948c6": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        return \"no schedule\"",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/sensor.py:ObservedCOPSensor._waiting_for RETURN_DEL d7923b87": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        return None",
@@ -729,16 +859,31 @@
     "old": "        if not isinstance(items, list):",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/sensor.py:PlanNarrativeSensor.native_value GUARD_OFF d4529ab0": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            if not isinstance(item, dict):",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/sensor.py:PredictiveInsightSensor.extra_state_attributes RETURN_DEL fc97300a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        return {}",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/sensor.py:PredictiveInsightSensor.native_value CMP_BOUND 173c2092": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            elif urgency > 0.5:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/sensor.py:PredictiveInsightSensor.native_value CMP_BOUND 27dd2bb8": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if solar_red < 0.8:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/sensor.py:PredictiveInsightSensor.native_value RETURN_DEL 26fa4107": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        return \"unknown\"",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/sensor.py:ScheduleSensor.extra_state_attributes RETURN_DEL fc97300a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        return {}",
@@ -749,6 +894,11 @@
     "old": "        return {}",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/sensor.py:_PlanSensorBase._plan GUARD_OFF 65794b62": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if not self.coordinator.data:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/sensor.py:_gap_probe_terms CMP_BOUND 89e9abd3": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        sum(1 for value in hp_vals if value > 0.0) / len(hp_vals)",
@@ -764,6 +914,11 @@
     "old": "        return None",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias CMP_BOUND c96c879e": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            and abs(float(bias)) > BIAS_BAND_C",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias RETURN_DEL 96c9f042": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        return False",
@@ -784,6 +939,11 @@
     "old": "        x1_spread2 = float(np.var(a[:, 0])) * n_rows / max(n_rows - 1.0, 1.0)",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 036bc6d8": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if one_over_c <= 1e-6 or ua_over_c <= 1e-6:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 8ea824b2": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                if h_prev <= 1e-6:",
@@ -814,6 +974,11 @@
     "old": "    if ua <= 1e-6 or room_cap <= 1e-6:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/tariff.py:_one_per_day CMP_BOUND b77e0794": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        elif day not in best or kw > best[day][0]:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CMP_BOUND 6bee434a": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if not np.any(x > 0):",
@@ -829,6 +994,11 @@
     "old": "    positive = np.flatnonzero(np.any(values > 0, axis=1))",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/tariff.py:_window_means_batch CMP_BOUND c58ef9ab": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if per_window <= 1:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/tariff.py:metering_windows GUARD_OFF c58ef9ab": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if per_window <= 1:",
@@ -854,6 +1024,11 @@
     "old": "                        zero = np.where(delivered <= 0.0, 0.0, 1.0)",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.clamp CMP_BOUND 55e7d0fb": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            if not np.isfinite(value) or value < THERMAL_MASS_FLOOR:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.seasonal_inlet_temp CMP_BOUND 855229b8": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if swing <= 0.0:",
@@ -864,6 +1039,16 @@
     "old": "        if cached is not None and cached[0] == key:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.wood_tank_heat_loss_coefficient GUARD_OFF 0486e863": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if cached is not None and cached[0] == key:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 549bb130": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        elif available <= 0.0:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 63e4e0a8": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if drawn > available > 0.0:",
@@ -919,6 +1104,11 @@
     "old": "        if not entity_id:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/wear.py:wear_price_per_start CMP_BOUND cbef328b": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    if not np.isfinite(replacement_cost) or replacement_cost <= 0:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:",
@@ -963,5 +1153,10 @@
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if not isinstance(slots, list):",
     "run": "47457229117"
+  },
+  "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_ready CMP_BOUND 8d07036a": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "    return price > 0.0 and 10.0 <= eff <= 95.0",
+    "run": "47957158879"
   }
 }
diff --git a/tests/optimality.py b/tests/optimality.py
index 2ca42875d6..277859864c 100644
--- a/tests/optimality.py
+++ b/tests/optimality.py
@@ -41,7 +41,7 @@ def setup(tz, price_p="winter_typical", weather_p="winter_cold", start=datetime(
     return opt,m,pr,ot,wi,ra,so,st,start
 
 def score_plan(m,pw,st,ot,wi,ra,so,pr,minT=16.5):
-    room,slab,up,lo,_,_,_=m.simulate_trajectory(st,pw,WeatherSeries(outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so),dt_hours=DT)
+    room,slab,up,lo,_,_,_,_=m.simulate_trajectory(st,pw,WeatherSeries(outdoor_temps=ot,wind_speeds=wi,precipitation=ra,solar_radiation=so),dt_hours=DT)
     r=room[1:]
     cost=float(np.sum(pr*pw*DT))
     viol=float(np.maximum(0,minT-r).sum())
diff --git a/tests/rolling.py b/tests/rolling.py
index d6f0592ddf..befa98fd49 100644
--- a/tests/rolling.py
+++ b/tests/rolling.py
@@ -181,7 +181,7 @@ def run_rolling(
 
         # Advance the *real* house by one step under that command.
         if dhw:
-            room, slab, upper, lower, tank, _, _ = plant.simulate_trajectory_with_dhw(
+            room, slab, upper, lower, tank, _, _, _ = plant.simulate_trajectory_with_dhw(
                 initial_state=state,
                 space_power_schedule=np.array([space_power]),
                 dhw_power_schedule=np.array([dhw_power]),
@@ -195,7 +195,7 @@ def run_rolling(
                 dt_hours=DT,
             )
         else:
-            room, slab, upper, lower, _, _, _ = plant.simulate_trajectory(
+            room, slab, upper, lower, _, _, _, _ = plant.simulate_trajectory(
                 initial_state=state,
                 power_schedule=np.array([space_power]),
                 weather=WeatherSeries(
diff --git a/tests/stress.py b/tests/stress.py
index d6765754e2..debb1eed08 100644
--- a/tests/stress.py
+++ b/tests/stress.py
@@ -1493,7 +1493,7 @@ def best_possible_violation(run: dict) -> float:
     and calling that a planning bug would be blaming the optimizer for physics.
     """
     model = run["model"]
-    room, _, upper, lower, _, _, _ = model.simulate_trajectory(
+    room, _, upper, lower, _, _, _, _ = model.simulate_trajectory(
         initial_state=run["initial"],
         power_schedule=np.full(run["n"], run["params"].max_electrical_power),
         weather=WeatherSeries(
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 7d0169678a..b15e122e68 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16859,
+ "class_excess_loc": 16839,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,7 +16,7 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21660,
+ "module_excess_loc": 21483,
  "name_kept_members": 38,
  "recorded_at": "578ebe43c3ae3fdf1151e2404b1c6bec9457598f",
  "seam_cut_total": 414,
diff --git a/tests/validate.py b/tests/validate.py
index 0dc9fe5972..0fa9466627 100644
--- a/tests/validate.py
+++ b/tests/validate.py
@@ -216,7 +216,7 @@ def run(scen, price_p, weather_p, two_zone=False, dhw=True, start=START, **over)
     # that pays the objective to run the pump while the house is already
     # comfortable reproduces the same user-visible bug and would otherwise
     # ship green.
-    coast_room, _, coast_up, coast_lo, _, _, _ = m.simulate_trajectory(
+    coast_room, _, coast_up, coast_lo, _, _, _, _ = m.simulate_trajectory(
         st, np.zeros(N),
         WeatherSeries(outdoor_temps=ot, wind_speeds=wind,
                       precipitation=rain, solar_radiation=sol),
diff --git a/tools/audit/regret_oracle.py b/tools/audit/regret_oracle.py
index 0b59ca7d91..ce0477f82f 100644
--- a/tools/audit/regret_oracle.py
+++ b/tools/audit/regret_oracle.py
@@ -158,14 +158,14 @@ class Loop:
     def simulate(self, state, space, dhw, a, b):
         np = self.np
         if self.lv["dhw"]:
-            room, slab, up, low, tank, _, _ = self.plant.simulate_trajectory_with_dhw(
+            room, slab, up, low, tank, _, _, _ = self.plant.simulate_trajectory_with_dhw(
                 initial_state=state, space_power_schedule=np.asarray(space, dtype=float),
                 dhw_power_schedule=np.asarray(dhw, dtype=float), weather=self.weather(a, b),
                 step_hours=np.array([t.hour + t.minute / 60.0
                                      for t in (START + timedelta(hours=i * self.DT) for i in range(a, b))]),
                 dt_hours=self.DT)
         else:
-            room, slab, up, low, _, _, _ = self.plant.simulate_trajectory(
+            room, slab, up, low, _, _, _, _ = self.plant.simulate_trajectory(
                 initial_state=state, power_schedule=np.asarray(space, dtype=float), weather=self.weather(a, b), dt_hours=self.DT)
             tank = [state.dhw_temperature] * (b - a + 1)
         return room, slab, up, low, tank
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 3d0fd6fb08..d55a48a71d 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -5973,6 +5973,7 @@
     "dev/audit/rounds/round11/D11/s3/data",
     "dev/audit/rounds/round11/D11/s3/findings",
     "dev/audit/rounds/round11/D12",
+    "dev/audit/rounds/round11/D12-survey-p3",
     "dev/audit/rounds/round11/D12/s1",
     "dev/audit/rounds/round11/D12/s1/findings",
     "dev/audit/rounds/round11/D12/s1/out",
@@ -9616,6 +9617,7 @@
     "dev/audit/rounds/round11/D11/s3/.gitattributes",
     "dev/audit/rounds/round11/D11/s3/data/.gitattributes",
     "dev/audit/rounds/round11/D11/s3/findings/.gitattributes",
+    "dev/audit/rounds/round11/D12-survey-p3/.gitattributes",
     "dev/audit/rounds/round11/D12/.gitattributes",
     "dev/audit/rounds/round11/D12/s1/.gitattributes",
     "dev/audit/rounds/round11/D12/s1/findings/.gitattributes",
@@ -10990,6 +10992,7 @@
     "dev/audit/rounds/round11/D11/s3/data",
     "dev/audit/rounds/round11/D11/s3/findings",
     "dev/audit/rounds/round11/D12",
+    "dev/audit/rounds/round11/D12-survey-p3",
     "dev/audit/rounds/round11/D12/s1",
     "dev/audit/rounds/round11/D12/s1/findings",
     "dev/audit/rounds/round11/D12/s1/out",
@@ -12240,6 +12243,7 @@
     "custom_components/heatpump_optimizer/tariff.py",
     "custom_components/heatpump_optimizer/thermal_model.py",
     "custom_components/heatpump_optimizer/topology.py",
+    "custom_components/heatpump_optimizer/valve_store.py",
     "custom_components/heatpump_optimizer/wear.py",
     "custom_components/heatpump_optimizer/whatif.py",
     "custom_components/heatpump_optimizer/wood_fuel.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
