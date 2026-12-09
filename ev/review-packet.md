# Review packet #4136
head: 3c3ff5fed7b9f2106c5b184086b6b92e69a98395
base: 0f62c9d2cc74fede129f514a484e58f5d0f5da92

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=147994447051 success
arch-score / arch-score id=148077796821 success
budget-raise-gate / budget-raise-gate id=148077751264 success
cancel-superseded id=148077799346 success
codeql id=148077789141 skipped
codeql / Analyze (actions) id=147989432959 success
codeql / Analyze (javascript-typescript) id=147989433004 success
codeql / Analyze (python) id=147989433072 success
gate id=148077749948 success
governance id=148077806247 skipped
governance / env-matrix id=147989432986 success
governance / instrument-self-tests id=147989433131 success
governance / policy-docs id=147989433058 success
governance / record id=147989435472 skipped
governance / wave-script id=147989432988 success
hassfest id=148077803281 skipped
hassfest / hassfest id=147989432914 success
kernel-points id=148077750125 skipped
pr-contract id=148077751775 skipped
pr-contract / pr-contract id=148045223896 success
prelude id=148077796299 success
sweep-self id=148078877641 skipped
tests id=148077815407 skipped
tests / arch-instrument id=147995458135 success
tests / briefs id=147989432918 success
tests / browser id=147995458124 success
tests / ci-ratchet id=148031283504 skipped
tests / claims-autofix id=148026467147 skipped
tests / closure-scope id=147989432927 success
tests / closures id=147995458207 success
tests / closures-autofix id=148031283478 skipped
tests / coverage id=147995458136 success
tests / coverage-ratchet id=148022336628 success
tests / fast (3.14, 1/4) id=147995458323 success
tests / fast (3.14, 2/4) id=147995458362 success
tests / fast (3.14, 3/4) id=147995458193 success
tests / fast (3.14, 4/4) id=147995458191 success
tests / graders-head-copy id=148022336526 success
tests / lane-proofs id=148026464721 success
tests / mutation id=147989432886 success
tests / mutation-autofix id=148045225730 skipped
tests / mutation-pins id=148045224928 skipped
tests / nightly-ha id=147995461116 skipped
tests / nightly-status id=147989432922 failure
tests / replay id=147995458175 success
tests / typing id=147995458110 success
validate id=148077818030 skipped
validate / validate-hacs id=147989432939 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4136's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item b51b6755: dismissed:pending orchestrator routing, no live group owns d12 levels
NOTE body item af77ade4: dismissed:measure first before carrying as finding
NOTE body item ee9ed881: dismissed:pending owner decision, no finding names it
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         dev/audit/harnesses/r11_no_indoor_learners.py
             `dev/audit/harnesses/r11_no_indoor_learners.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:tests:. python3 dev/audit/harnesses/r11_no_indoor_learners.py
             `dev/audit/harnesses/r11_no_indoor_learners.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/comment_ratchet.py
             `tests/comment_ratchet.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base f6ac703681 --body <this body>
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 12 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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


## Review scope: delta (later round over the reviewed head dcc5d72edec75e386fbea2da0fe761e32d1daa58)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at dcc5d72edec75e386fbea2da0fe761e32d1daa58
Fix review: merge dcc5d72edec75e386fbea2da0fe761e32d1daa58

bus-nonce: b5ba1057fd1f7e8b96535b81bf95efda

Round: first review of #4136 (no earlier verdict in the PR's comments). The head I measured is dcc5d72edec75e386fbea2da0fe761e32d1daa58, and it is still the PR's live head.

## Evidence

- RESULT CI: `merge_train.py classify dcc5d72edec75e386fbea2da0fe761e32d1daa58 --pr 4136` prints `GREEN dcc5d72edec75e386fbea2da0fe761e32d1daa58 pending: none red: none`, rc 0. The review packet's `head-ready` refusal is GraphQL being unreachable from this seat (HTTP 403), not a check state. classify decides, and it reads GREEN.
- RESULT merge: `git merge-tree --write-tree origin/main dcc5d72edec75e386fbea2da0fe761e32d1daa58` exits 0, so there is no conflict. The merge base is 004cfc9296.
- RESULT untouched files: across the three-dot diff, VERSION, manifest.json, RELEASE_NOTES.md, tests/golden/claimed_drift.txt and card_claimed_drift.txt are all unchanged, and nothing under tests/golden/ moves. The only changes to tests/structure_budgets.json are decreases (class_excess_loc 16980->16979, max_class_loc 7619->7618, module_excess_loc 21660->21658).
- RESULT feature scripts at the head (ev/head_scripts.txt): features_model `ALL 82 ... PASSED`, features_inputs `ALL 49 ... PASSED`, features_actuation `ALL 116 ... PASSED`, guard_pins `ALL 485 ... PASSED`, block_duty `ALL 249 ... PASSED`.
- RESULT kernels (ev/kernels.txt): I ran features_model, features_inputs and features_actuation under `cloud-setup.sh --kernels`. Each one printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- RESULT mutation, the whole diff (ev/mutants_combined.txt): `mutant_run.py --report-only --diff 004cfc9296...HEAD --path custom_components` drew 53 mutants (`--list`). The command ran features_model, features_inputs, features_actuation, block_duty and guard_pins in sequence. It printed no `SURVIVED` line and exited rc 0, so all 53 were killed. This covers the seven LINE_REVERTs the body names (coordinator 5616/8980/9762, thermal_model 1609/1628, pump_arbiter 1698, boost 1037). Null control (ev/mutants_null_control_true.txt): the same driver on rooms.py with `--cmd true` prints SURVIVED lines, including rooms.py:157 CONST_SWAP `[0]`->`[1]`, which the real run killed.
- RESULT my own mutants (ev/targeted_mutants.txt). In `whole_since`, changing the restart default `(True, True)` to `(False, False)` turns features_inputs red (1 of 49). In `advance`, changing the first-close default `(now, now)` to `(False, False)` turns features_model red (4 of 82). Deleting `rooms.advance` from `_close_fabric_interval` (F1) turns features_model red (3 of 82). All three are killed.
- RESULT vacuous probe (round note), `--base 004cfc9296`: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT finder's harness, `dev/audit/harnesses/r11_no_indoor_learners.py`, run at the predecessor handoff 36851e27d4 and at the head (ev/harness_base_36851e27d4.txt, ev/harness_head.txt). Part 1 is identical at both ends and reproduces the body's figures: H +0.079 K and scale 0.9900 on the 20->19 drop, +2.000 rejected on the 2-room flip; lead sigma H/F 0.600, P 0.000; curve +0.20/+0.20/+0.50; drift F bias 0.6, alarm day 5, trust 0.80; P bias 0.0, trust 1.00. Part 2 differs only in its seven no-indoor list rows. At the base all seven read `0 | not_configured:indoor_temp_entity | False | None | False`. At the head, "one room, read" and "20 rooms, all read" read `1 | None | True | 20.9 | True`, and the other five read `0 | rooms_partial | False | None | False`. The indoor null-control row reads the same at both ends. This matches the body.
- RESULT fix reverted: I copied the head's tests onto 36851e27d4's production. They cannot run there: the predecessor's base predates main symbols they import (ev/fix_reverted_36851e27d4.txt). So the fix-reverted direction rests on the LINE_REVERT kills above, which put back each of this PR's learner lines one at a time at the head.
- RESULT D12 matrix (round-note owner order): tests/features_model.py's `R11-D12-no-indoor-learners` section drives rows 1-10 through the production coordinator methods. They cover indoor present/absent, list none/whole/partial, quorum met/not, one room/twenty, and single-zone/two-zone. Each row reads health, curve, sample, lead score, house fold/freeze/clean and sysid. The section also tests F1, row 11 (lead filing), row 12 (drift alarm/rollback/snapshot tag), and row 15 (Carry 0) in features_actuation. The axes the change does not reach (buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling) are argued in the body: the predicate reads only the indoor key, the room list and the zone flag. Every row this change reaches is enumerated and tested.
- RESULT enumeration rule: the body's grep, re-run at the head, finds `learner_room_unread(` calls at coordinator 5616, 8980, 9371, 9762 and 9963 and sysid 1751. Each is dispositioned in the body (sysid is unchanged by design, row 13).
- RESULT owed reds: classify shows none at this head. The earlier `tests / closures` and `tests / mutation` reds (at 413bd3796f) are answered under the body's `## Red checks`.
- Unmeasured observation, not a finding: `rooms.advance` runs only on the fabric close, inside `async_run_optimization`, and `_record_accuracy` also runs in fixed modes. In those modes the baseline bit can lag, exactly as `_last_house_sample` already does. This is the approved design's F1 coupling.
- Note: figure: the body's `## Figures` counts (`ALL 47`/`ALL 21`) were measured at earlier heads, as the body says. At this head the counts are 82/49. figure_lint marks the vacuous_probe path `unverified` because the probe is not a tree path.

## Findings

- Residual (D12, from the body's forward-carry): `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis. Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- Residual (D12, from the body's forward-carry): on a two-zone, no-indoor install, `_async_learn_lower_floor_loss` replays from the plan stand-in. This has not been measured. Carry: dismissed: measure first before carrying as finding
- Residual (D12, from the body's forward-carry): `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm an experiment that then holds. This needs an owner product decision. Carry: dismissed: pending owner decision, no finding names it

## Friction

none

## Delta diff: git diff dcc5d72edec75e386fbea2da0fe761e32d1daa58 3c3ff5fed7b9f2106c5b184086b6b92e69a98395
diff --git a/.github/workflows/governance.yml b/.github/workflows/governance.yml
index 514b8c3f46..5b196dc31e 100644
--- a/.github/workflows/governance.yml
+++ b/.github/workflows/governance.yml
@@ -1602,7 +1602,7 @@ jobs:
           python3 -I tools/audit/seat/sweep_driver.py --self-test | tee "$RUNNER_TEMP/sweep-driver-self-test.txt"
           grep -Eq '^sweep_driver self-test: [1-9][0-9]* checks, 0 failed$' "$RUNNER_TEMP/sweep-driver-self-test.txt"
 
-      - name: Show the beat's Gantt, verdict-audit and owed-watch instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py) refusing their own fixtures
+      - name: Show the beat's Gantt, verdict-audit, owed-watch and churn-guard instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py, churn_guard.py) refusing their own fixtures
         id: gantt-and-verdict-audit
         if: ${{ !cancelled() && steps.scope.outputs.gantt-and-verdict-audit == 'true' }}
         run: |
@@ -1613,6 +1613,8 @@ jobs:
           grep -Eq '^verdict_audit self-test: [1-9][0-9]* checks, 0 failed$' "$RUNNER_TEMP/verdict-audit-self-test.txt"
           python3 -I tools/audit/seat/owed_watch.py --self-test | tee "$RUNNER_TEMP/owed-watch-self-test.txt"
           grep -Eq '^owed_watch self-test: [1-9][0-9]* checks, 0 failed$' "$RUNNER_TEMP/owed-watch-self-test.txt"
+          python3 -I tools/audit/seat/churn_guard.py --self-test | tee "$RUNNER_TEMP/churn-guard-self-test.txt"
+          grep -Eq '^churn_guard self-test: [1-9][0-9]* checks, 0 failed$' "$RUNNER_TEMP/churn-guard-self-test.txt"
 
       - name: Show the survivor-list check (tools/audit/seat/survivor_list.py) refusing its own fixtures
         id: survivor-list
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index f23d3f3a3b..9783a1d4c5 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,29 @@
+## v10.2.4
+
+**Patch stamp: 15 merges since v10.2.3 (`git log --first-parent --format=%s v10.2.3..HEAD | grep -c '#'`): a hybrid heat-source feature, hot-water and card-chart fixes for installs without those parts, and corrected user-facing text; the rest is CI and tooling.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4106 Hybrid heat source (R11-OUTSIDE-HYBRID-SOURCE).
+- #4118 "Save as my schedule" and `set_thermal_parameters` store no hot-water key on an install without hot water (R11-D12-apply-schedule-dhw).
+- #4157 The card chart's recorded-past rule is applied by part (R11-D12-card-chart-parts).
+- #4104 User-facing text fixes across the catalogues (R11-SEAM-product-text).
+- #4166 The unload reap (R11-REINTAKE-unload-reap).
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4156, #4143 mutation pins for sysid and snapshots.
+- #4127 churn guard: main absorbs are held for churning PRs.
+- #4177 cloud fires paced against the shared token's rate bucket.
+- #4181 CI queue: a stale pin keeps its red while a code unit at the head is running (#3885).
+- #4176 habluetooth held at 7.1.3 in the pip group bump.
+- #4182 D5 seat s6 re-cut so main's instrument self-tests pass.
+- #4184, #4185, #4186 absorb main's measured self-test reads.
+
 ## v10.2.3
 
 **Patch stamp: 14 merges since v10.2.2 (`git log --first-parent --format=%s v10.2.2..HEAD | grep -c '#'`): the external-heat detector reads the wood plant as built; the rest is the supported-installs matrix, mutation pins and toolchain tooling.**
diff --git a/VERSION b/VERSION
index ea657e002b..06bcad3c61 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.3
+10.2.4
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 76db015237..58ee5cb537 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -693,8 +693,6 @@ def _note_solve_failure(coord: "HeatPumpOptimizerCoordinator", err: Exception) -
         )
 
 
-
-
 async def _valve_write_problem(hass: Any, entity_id: str, target: float) -> str | None:
     """Write the valve target; ``None`` when written, else why it was not.
 
@@ -1611,6 +1609,16 @@ class ForecastArrays(NamedTuple):
             blank,
         )
 
+    def series(self, external_heat_kw: np.ndarray | None) -> ForecastSeries:
+        """The solve's forecast; the live plan and the what-if it is differenced
+        against build it alike, the price sigma (#34) and humidity (#21) included."""
+        return ForecastSeries(
+            prices=self.prices, outdoor_temps=self.outdoor_temps, wind_speeds=self.wind_speeds,
+            precipitation=self.precipitation, solar_radiation=self.solar_radiation,
+            price_known=self.price_known, pv_surplus=self.pv_surplus, price_sigma=self.price_sigma,
+            humidity=_humidity_with_data(self.humidity), external_heat_kw=external_heat_kw,
+        )
+
 
 # House heat loss learning: the interval gates. The estimator, its step
 # constants and the folds are ``fabric_learning``'s.
@@ -1746,6 +1754,10 @@ COP_LEARNING_MAX_STEP = 0.05
 
 _PROCESS_LOCK = threading.Lock()
 _PROCESS_WORKER: "subprocess.Popen[bytes] | None" = None
+# D14-s3-02: the job in the worker, as its awaiter's cancel event, and that
+# worker; ``_JOB_LOCK`` is held across no I/O, so the loop may take it.
+_JOB_LOCK = threading.Lock()
+_JOB_IN_WORKER: "tuple[threading.Event, subprocess.Popen[bytes]] | None" = None
 _PROCESS_ATEXIT = False
 # #1755: the cause latch is keyed by config-entry id, not one per process —
 # entry B's recovery must not withdraw entry A's notice. ``None`` is the key
@@ -2011,7 +2023,7 @@ def _reap_killed(worker: "subprocess.Popen[bytes]") -> None:
         pass
 
 
-def _run_in_process(fn: Callable[..., Any], args: tuple[Any, ...]) -> Any:
+def _run_in_process(fn: Callable[..., Any], args: tuple[Any, ...], cancelled: threading.Event | None = None) -> Any:
     """Run ``fn(*args)`` in the process worker. ``fn`` must be picklable.
 
     The translating try opens at the SPAWN, not after it (D1-s2-55): a
@@ -2026,8 +2038,10 @@ def _run_in_process(fn: Callable[..., Any], args: tuple[Any, ...]) -> Any:
     here with the worker untouched, never as a dropped handle to a child
     parked on half a frame. A fault after that leaves the stream in an
     unknown state, so the child is reaped, never left running unheld.
+    ``cancelled`` is ``_await_process``'s: set, the job is dropped unrun, or
+    its worker killed under it and reaped here, never handed the next job.
     """
-    global _PROCESS_WORKER
+    global _PROCESS_WORKER, _JOB_IN_WORKER
     try:
         job = pickle.dumps((fn, args), protocol=pickle.HIGHEST_PROTOCOL)
     except Exception as err:  # noqa: BLE001 - the job's state, not the worker
@@ -2039,14 +2053,24 @@ def _run_in_process(fn: Callable[..., Any], args: tuple[Any, ...]) -> Any:
             stdin, stdout = worker.stdin, worker.stdout
             if stdin is None or stdout is None:
                 raise ProcessWorkerUnavailable("process worker pipes missing")
-            stdin.write(job)
-            stdin.flush()
+            with _JOB_LOCK:
+                if cancelled is not None and cancelled.is_set():
+                    raise ProcessWorkerUnavailable("job cancelled before it reached the worker")
+                _JOB_IN_WORKER = None if cancelled is None else (cancelled, worker)
             try:
+                stdin.write(job)
+                stdin.flush()
                 status, payload = _read_reply(stdout)
             except ProcessWorkerTimeout:
                 _PROCESS_WORKER = None
                 _reap_killed(worker)
                 raise
+            finally:
+                with _JOB_LOCK:
+                    _JOB_IN_WORKER = None
+                    killed = cancelled is not None and cancelled.is_set()
+            if killed:  # the cancel's kill landed after the reply: the transport arm reaps it
+                raise ConnectionAbortedError("job cancelled; its worker was killed")
         except ProcessWorkerUnavailable:
             # Already the class the fallback route catches; rewrapping it
             # would bury the pipes/load-err cause under a generic one.
@@ -2078,8 +2102,20 @@ def _run_in_process(fn: Callable[..., Any], args: tuple[Any, ...]) -> Any:
 
 
 async def _await_process(hass: HomeAssistant, fn: Callable[..., Any], *args: Any) -> Any:
-    """Park on HA's executor; the CPU work is in another interpreter."""
-    return await hass.async_add_executor_job(_run_in_process, fn, args)
+    """Park on HA's executor; the CPU work is in another interpreter.
+
+    A cancel (an unload's of its refresh, D14-s3-02) takes the job with it:
+    queued, it never runs; in the worker, the worker is killed, as at stop.
+    """
+    cancelled = threading.Event()
+    try:
+        return await hass.async_add_executor_job(_run_in_process, fn, args, cancelled)
+    except asyncio.CancelledError:
+        with _JOB_LOCK:
+            cancelled.set()
+            if _JOB_IN_WORKER is not None and _JOB_IN_WORKER[0] is cancelled:
+                _JOB_IN_WORKER[1].kill()
+        raise
 
 
 async def _await_off_loop(hass: HomeAssistant, fn: Callable[..., Any], *args: Any) -> Any:
@@ -2175,9 +2211,8 @@ def _note_worker_fallback(
     Silence here is what let a worker that could unpickle nothing ship in
     v6.3.15. The warning repeats every cycle because the log is where the
     cause is read; the notice is raised once per distinct cause so its
-    timestamp still says when the failures started, as ``solve_failures`` does.
-    The cause is latched PER ENTRY (#1755): entry B's recovery must not
-    withdraw entry A's notice.
+    timestamp still says when the failures started, as ``solve_failures`` does,
+    latched per entry (``_WORKER_FALLBACK_CAUSES``).
     """
     cause = f"{type(err).__name__}: {err}"
     _LOGGER.warning(
@@ -2260,12 +2295,8 @@ async def _await_optimize(
     to escape, which is the accepted trade -- a slow plan beats none -- and it
     is never silent, or this class of fault ships again. After
     ``WORKER_FALLBACK_CAP`` consecutive fallbacks for the SAME config entry the
-    in-process solve is skipped and the last plan stays published (#783). The
-    streak and cause are keyed by the entry id read off ``_CURRENT_ENTRY_ID``
-    (#1755), so one entry's success no longer resets another's cap; a caller
-    that does not set it (a direct test call) keys on ``None``, the old per-hass
-    behaviour. Read here rather than threaded as a parameter, so the test
-    doubles that replace this function keep the signature they already mimic.
+    in-process solve is skipped and the last plan stays published (#783),
+    the streak and cause keyed per entry off ``_CURRENT_ENTRY_ID`` (#1755).
     """
     entry_id = _CURRENT_ENTRY_ID.get()
     try:
@@ -3360,7 +3391,6 @@ def _price_entity_state(hass: Any, config: Mapping[str, Any]) -> Any:
     return hass.states.get(entity_id)
 
 
-
 def _disinfection_switch(hass: HomeAssistant, config: dict[str, Any]) -> DisinfectionSwitch:
     """The pump's disinfection switch, wired to this Home Assistant (#1067).
 
@@ -6150,18 +6180,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             **duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action),
             start_time=solve_now,
             approach=draw_range.solve_approach(self._accuracy.draw, params, solve_now.timestamp()),
-            forecast=ForecastSeries(
-                prices=horizon.prices,
-                outdoor_temps=horizon.outdoor_temps,
-                wind_speeds=horizon.wind_speeds,
-                precipitation=horizon.precipitation,
-                solar_radiation=horizon.solar_radiation,
-                price_known=horizon.price_known,
-                pv_surplus=horizon.pv_surplus,
-                price_sigma=horizon.price_sigma,
-                humidity=_humidity_with_data(horizon.humidity),
-                external_heat_kw=self._external_heat_forecast(n),
-            ),
+            forecast=horizon.series(self._external_heat_forecast(n)),
             limits=SolveLimits(
                 space_pins=space_pins,
                 dhw_pins=dhw_pins,
@@ -11037,26 +11056,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             start_time=solve_at,
             held_start=held_start,
             approach=draw_range.solve_approach(self._accuracy.draw, scratch_params, solve_at.timestamp()),
-            forecast=ForecastSeries(
-                prices=horizon.prices,
-                outdoor_temps=horizon.outdoor_temps,
-                wind_speeds=horizon.wind_speeds,
-                precipitation=horizon.precipitation,
-                solar_radiation=horizon.solar_radiation,
-                price_known=horizon.price_known,
-                pv_surplus=horizon.pv_surplus,
-                # The scratch config inherits price_risk_lambda, so the
-                # what-if must price guessed steps the same way the plan
-                # it is compared against did (#34).
-                price_sigma=horizon.price_sigma,
-                # #21: the what-if is compared against a plan that saw
-                # the humidity series, so it must see the same one.
-                humidity=_humidity_with_data(horizon.humidity),
-                external_heat_kw=(
-                    np.asarray(wood_kw, dtype=float)
-                    if wood_kw is not None else None
-                ),
-            ),
+            forecast=horizon.series(None if wood_kw is None else np.asarray(wood_kw, dtype=float)),
             limits=SolveLimits(
                 power_caps_extra=_quiet.caps,
                 # T5: same floors as the live plan, same reasoning —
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
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index fe5bbe20c8..9795233990 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.3"
+  "version": "10.2.4"
 }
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
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index 7f04fff30d..e385dd92ab 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -110,6 +110,7 @@ from .thermal_model import (
     SINGLE_ZONE_HOUSE_FIELDS,
     TWO_ZONE_FIELDS,
     ThermalParameters,
+    dhw_enabled_from_config,
     two_zone_from_config,
 )
 
@@ -942,7 +943,8 @@ async def handle_set_thermal_params(hass: HomeAssistant, call: ServiceCall) -> N
 
     _LOGGER.info("Updating thermal parameters: %s", params)
     for _entry_id, coord in targets:
-        await coord.async_update_thermal_params(params)
+        await coord.async_update_thermal_params(
+            _hot_water_kept(params, coord.effective_config, _HOT_WATER_PRESENCE_KEYS))
 
 async def handle_simulate_plan(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
     """Price a hypothetical comfort choice without disturbing operation.
@@ -1251,13 +1253,45 @@ async def handle_apply_schedule(hass: HomeAssistant, call: ServiceCall) -> dict[
 
     updated: dict[str, Any] = {}
     for entry in targets:
-        options = {**dict(entry.options), **updates}
+        own = _hot_water_kept(
+            updates, {**entry.data, **entry.options}, _HOT_WATER_SCHEDULE_KEYS)
+        if not own:
+            continue
+        options = {**dict(entry.options), **own}
         hass.config_entries.async_update_entry(entry, options=options)
-        updated[entry.entry_id] = dict(updates)
+        updated[entry.entry_id] = own
 
-    _LOGGER.info("Applied schedule to %d entry(ies): %s", len(updated), updates)
+    if not updated:
+        return {"updated": {}, "reason": "nothing to apply"}
+    _LOGGER.info("Applied schedule to %d entry(ies): %s", len(updated), updated)
     return {"updated": updated}
 
+
+#: The schedule keys that set up a hot-water tank: its demand windows, its
+#: usable minimum and its setpoint (R11-D12-apply-schedule-dhw).
+_HOT_WATER_SCHEDULE_KEYS = frozenset({CONF_DHW_WINDOWS, CONF_DHW_MIN_TEMP, CONF_DHW_SETPOINT})
+#: The set_thermal_parameters keys that ``dhw_enabled_from_config`` reads as a
+#: tank's presence (R11-D12-apply-schedule-dhw, carry 0).
+_HOT_WATER_PRESENCE_KEYS = frozenset({CONF_DHW_WINDOWS, CONF_DHW_TANK_VOLUME})
+
+
+def _hot_water_kept(
+    updates: dict[str, Any], stored: Mapping[str, Any], hot_water_keys: frozenset[str]
+) -> dict[str, Any]:
+    """The part of a validated service call one entry stores.
+
+    An entry with no hot water (``dhw_enabled_from_config``) stores none of
+    ``hot_water_keys``. ``dhw_windows`` and ``dhw_tank_volume`` are presence
+    keys: stored on an entry with no explicit switch, they configured a tank
+    the install never had, and the plan heated it (survey P2-G2). The minimum
+    and setpoint of an absent tank are settings nothing reads until a
+    topology change adopts them unseen. Switching hot water on is
+    ``apply_topology``'s ``dhw`` field.
+    """
+    if dhw_enabled_from_config(stored):
+        return dict(updates)
+    return {k: v for k, v in updates.items() if k not in hot_water_keys}
+
 def _manual_targets(
     hass: HomeAssistant, target_entry: str | None
 ) -> list[tuple[str, HeatPumpOptimizerCoordinator]]:
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index aeace7fcd8..cd6228f1ad 100644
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
@@ -2070,13 +2075,6 @@ def weather_or_calm(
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
@@ -2144,7 +2142,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
     eps = float(p.combi_dhw_effectiveness)
     eps = min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR else COMBI_DHW_EFFECTIVENESS_FLOOR
     return DhwStore(
-        _buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
+        buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
         p.buffer_store_volume, min(p.dhw_max_temp, p.buffer_max_temp),
         min(p.dhw_hard_max_temp, p.buffer_max_temp), eps,
         p.dhw_inlet_reference, True, p.tank_room_temp,
@@ -2267,248 +2265,6 @@ def combi_space_net_kw(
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
@@ -2530,7 +2286,7 @@ def _valve_two_zone_delivery(
     T_buf = state.buffer_tank_temperature
     wood_temp = state.wood_tank_temperature
     rad_fraction = p.radiator_power_fraction
-    c_buf = _buffer_capacity(p)
+    c_buf = buffer_capacity(p)
     # The emitter UA is backed out of the nameplate output at a design
     # flow-to-zone difference, so when the valve saturates wide open (tank at
     # or below the curve) this reproduces the delivery the unthrottled branch
@@ -2543,7 +2299,7 @@ def _valve_two_zone_delivery(
     # The plan lowers the curve between charging and the price peak
     # so the tank keeps its heat for when it is worth most, which a
     # fixed target physically cannot do.
-    flow_set = _valve_flow_set(
+    flow_set = valve_flow_set(
         p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
     # The valve mixes return water into the flow, so the emitters see
     # the curve temperature, never raw tank water -- that is what makes
@@ -2635,6 +2391,86 @@ def _valve_two_zone_delivery(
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
@@ -3244,6 +3080,11 @@ class WeatherSeries:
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
@@ -3280,6 +3121,9 @@ class ThermalModel:
     #: energy balance that cannot see the refused term reads the deleted heat
     #: as a conservation failure of the model itself.
     _step_wood_refused: float = 0.0
+    #: The priced second source's heat this step, kW, sub-step averaged like
+    #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
+    _step_source_kw: float = 0.0
 
     def __init__(self, params: ThermalParameters) -> None:
         """Initialize the thermal model."""
@@ -3529,7 +3373,7 @@ class ThermalModel:
         if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES and not p.slab_fed_direct:
             u, u_lower = self._zone_loss(0.0, 0.0) if p.two_zone_enabled else (
                 self.effective_heat_loss_coefficient(p.heat_loss_coefficient), 0.0)
-            return _valve_flow_set(p, indoor_target, outdoor_temp, u, _valve_ua(p), u_lower)
+            return valve_flow_set(p, indoor_target, outdoor_temp, u, valve_ua(p), u_lower)
         heat_loss = self.effective_heat_loss_coefficient(
             p.upper_floor_heat_loss
         ) + self.effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned)
@@ -3811,6 +3655,7 @@ class ThermalModel:
         measured_heat_kw: float | None = None,
         valve_target: float | None = None,
         buffer_exo_kw: float = 0.0,
+        source: SourceStep | None = None,
         _cop: float | None = None,
         _u_eff: float | None = None,
         _q_solar: float | None = None,
@@ -3875,12 +3720,13 @@ class ThermalModel:
 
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
@@ -3925,6 +3771,7 @@ class ThermalModel:
         measured_heat_kw: float | None = None,
         buffer_exo_kw: float = 0.0,
         _loss: tuple[float, float] | None = None,
+        source: SourceStep | None = None,
     ) -> ThermalState:
         """Simulate one step with the two-zone model including buffer tank.
 
@@ -3942,11 +3789,7 @@ class ThermalModel:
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
@@ -3987,19 +3830,25 @@ class ThermalModel:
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
@@ -4056,10 +3905,12 @@ class ThermalModel:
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
@@ -4104,6 +3955,7 @@ class ThermalModel:
         hour_of_day: float | None = None,
         measured_heat_kw: float | None = None,
         buffer_exo_kw: float = 0.0,
+        source: SourceStep | None = None,
     ) -> ThermalState:
         """Simulate one time step (dispatches to single or two-zone).
 
@@ -4125,13 +3977,17 @@ class ThermalModel:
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
@@ -4153,10 +4009,11 @@ class ThermalModel:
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
@@ -4164,14 +4021,16 @@ class ThermalModel:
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
@@ -4179,7 +4038,7 @@ class ThermalModel:
                 wind_speed, precipitation, solar_radiation, dt_hours,
                 external_heat_kw, humidity, hour_of_day,
                 measured_heat_kw=measured_heat_kw, valve_target=valve_target,
-                buffer_exo_kw=buffer_exo_kw,
+                buffer_exo_kw=buffer_exo_kw, source=source,
                 _u_eff=u_first,
             )
         # Every sub-step below re-enters with the same outdoor, wind, rain,
@@ -4192,17 +4051,20 @@ class ThermalModel:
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
@@ -4313,7 +4175,7 @@ class ThermalModel:
                 ua_floor = (
                     (1.0 - p.radiator_power_fraction) * design_power / design_dt
                 )
-                buf_row = design_power / design_dt / _buffer_capacity(p)
+                buf_row = design_power / design_dt / buffer_capacity(p)
             worst = max(
                 (u_upper + p.inter_zone_transfer + ua_rad)
                 / p.upper_floor_thermal_mass,
@@ -4340,7 +4202,7 @@ class ThermalModel:
                         / p.emitter_design_delta_t_floored
                     )
                 if c_buf is None:
-                    c_buf = _buffer_capacity(p)
+                    c_buf = buffer_capacity(p)
                 valve_row = ua_valve / c_buf
             worst = max(
                 (u_upper + p.slab_heat_transfer) / p.room_thermal_mass,
@@ -4368,6 +4230,7 @@ class ThermalModel:
         np.ndarray,
         np.ndarray,
         np.ndarray | None,
+        np.ndarray | None,
     ]:
         """Simulate the full trajectory given a power schedule.
 
@@ -4384,7 +4247,8 @@ class ThermalModel:
             Tuple of (room_temperatures, slab_temperatures,
                        upper_floor_temperatures, lower_floor_temperatures,
                        buffer_tank_temperatures, buffer_refused_kw,
-                       wood_tank_temperatures or None)
+                       wood_tank_temperatures or None,
+                       second-source kW per step or None without one)
         """
         outdoor_temps = weather.outdoor_temps
         wind_speeds = weather.wind_speeds
@@ -4402,6 +4266,7 @@ class ThermalModel:
         (room_temps, slab_temps, upper_temps, lower_temps, buffer_temps,
          wood_temps) = _seeded_tracks(initial_state, n_steps)
         buffer_refused = np.zeros(n_steps)
+        lift, source_kw = source_steps(weather.second_source, n_steps)
 
         # The hour only matters when a learned gains profile exists (#53);
         # this loop runs thousands of times per solve, so the per-step
@@ -4437,6 +4302,7 @@ class ThermalModel:
                     float(gains_clock[i]) % 24.0 if gains_clock is not None else None
                 ),
                 buffer_exo_kw=0.0 if buffer_exo is None else float(buffer_exo[i]),
+                source=lift[i],
             )
             room_temps[i + 1] = state.room_temperature
             slab_temps[i + 1] = state.slab_temperature
@@ -4446,6 +4312,7 @@ class ThermalModel:
             buffer_refused[i] = self._step_buffer_refused
             if wood_temps is not None:
                 wood_temps[i + 1] = state.wood_tank_temperature
+            source_kw[i] = self._step_source_kw
 
         return (
             room_temps,
@@ -4455,6 +4322,7 @@ class ThermalModel:
             buffer_temps,
             buffer_refused,
             wood_temps,
+            source_track(weather.second_source, source_kw),
         )
 
     def _batch_cop(
@@ -4535,7 +4403,8 @@ class ThermalModel:
         two-zone step about division-vs-reciprocal ulps apply here doubly.
 
         Returns dict of arrays shaped [B, n+1]: room, slab, upper, lower,
-        buffer, wood (None when not modelled), plus refused [B, n].
+        buffer, wood (None when not modelled), plus refused [B, n] and source
+        [B, n], the second source's kW (None without one).
         """
         p = self.params
         heat_per_cop = heat_per_cop_kw(p, np.asarray(power_matrix, dtype=float))
@@ -4557,6 +4426,8 @@ class ThermalModel:
         lower = np.zeros_like(room)
         buf = np.zeros_like(room)
         refused = np.zeros((heat_per_cop.shape[0], n_steps))
+        lift = weather.second_source
+        source = None if lift is None else np.zeros_like(refused)
         wood = None
         if initial_state.wood_tank_temperature is not None:
             wood = np.zeros_like(room)
@@ -4570,14 +4441,11 @@ class ThermalModel:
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
@@ -4588,7 +4456,7 @@ class ThermalModel:
             ua_floor = (1.0 - rad_fraction) * design_power / design_dt
         # The single-zone valve's conductance, uniform per batch: every
         # emitter sits on the slab, so the valve's UA is the nameplate
-        # output's. Written out rather than `_valve_ua(p)` because this is a
+        # output's. Written out rather than `valve_ua(p)` because this is a
         # solver hot path and the production-call channel counts the call;
         # the conditional evaluates nothing on an unvalved batch.
         ua_valve = (
@@ -4597,8 +4465,7 @@ class ThermalModel:
             if throttled and not p.two_zone_enabled
             else 0.0
         )
-        if two_tank:
-            C_w = p.wood_tank_thermal_mass
+        C_w = p.wood_tank_thermal_mass
 
         T_upper = upper[:, 0].copy()
         T_lower = lower[:, 0].copy()
@@ -4626,6 +4493,8 @@ class ThermalModel:
             )
             ext = np.maximum(0.0, ext_i)
             exo_i = 0.0 if buffer_exo is None else float(buffer_exo[i])
+            src_i = lift.at(i) if lift is not None and lifts else None
+            source_acc: Any = 0.0  # the second source's kW, summed over sub-steps
             hum_i = float(humidity[i]) if humidity is not None else None
             hour_i = float(gains_clock[i]) % 24.0 if gains_clock is not None else None
 
@@ -4640,7 +4509,7 @@ class ThermalModel:
             # to the configured one when the plan names none.
             vt = float(valve_targets[i]) if valve_targets is not None else None
             if p.two_zone_enabled and throttled:  # the curve's inputs are per step
-                flow_set = _valve_flow_set(p, vt, out_i, u_first, ua_rad + ua_floor, u_second)
+                flow_set = valve_flow_set(p, vt, out_i, u_first, ua_rad + ua_floor, u_second)
             for _sub in range(n_sub):
                 dt = dt_hours / n_sub
                 if p.two_zone_enabled:
@@ -4657,68 +4526,16 @@ class ThermalModel:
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
@@ -4750,6 +4567,10 @@ class ThermalModel:
                             over, (dT_buf - dT_cap) * C_buf, 0.0
                         )
                         dT_buf = np.where(over, dT_cap, dT_buf)
+                    if src_i is not None:
+                        q_rad = q_rad + src_rad
+                        q_floor = q_floor + src_floor
+                        source_acc = source_acc + (src_rad + src_floor)
 
                     dT_upper, dT_lower, dT_slab = self._two_zone_rates(
                         T_upper, T_lower, T_slab, out_i,
@@ -4783,11 +4604,12 @@ class ThermalModel:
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
@@ -4815,12 +4637,15 @@ class ThermalModel:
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
 
@@ -4845,6 +4670,7 @@ class ThermalModel:
         np.ndarray,
         np.ndarray,
         np.ndarray | None,
+        np.ndarray | None,
     ]:
         """Simulate full trajectory with coordinated space + DHW heating.
 
@@ -4860,13 +4686,13 @@ class ThermalModel:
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
@@ -4882,6 +4708,7 @@ class ThermalModel:
          wood_temps) = _seeded_tracks(initial_state, n_steps)
         dhw_temps = np.zeros(n_steps + 1)
         dhw_temps[0] = initial_state.dhw_temperature
+        lift, source_kw = source_steps(weather.second_source, n_steps)
 
         state = initial_state
         # The DHW refill coil (v3.15.1): active only with the two-tank
@@ -4909,21 +4736,14 @@ class ThermalModel:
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
@@ -4960,7 +4780,6 @@ class ThermalModel:
             if wood_temps is not None:
                 wood_temps[i + 1] = state.wood_tank_temperature
 
-
         if end_state is not None:
             end_state.append(state)
         return (
@@ -4971,6 +4790,7 @@ class ThermalModel:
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
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index db36a8e0d1..1b9a22d596 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.3";
+const CARD_VERSION = "10.2.4";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
@@ -3143,6 +3143,19 @@ const LEGACY_STAT_SUFFIXES = {
   "_plan_monthly_savings": "_monthly_savings",
   "_cost_current_electricity_price": "_current_electricity_price",
 };
+// The `statEntity` suffixes whose sensor this install creates only with an
+// optional part: the tank probe (entity.py's DHWEntityMixin, #1542) and the
+// hot-water and mixing-valve advisors. Without the part the derivation from
+// this card's own plan sensor finds nothing, and a suffix scan would read
+// another entry's or another integration's sensor of that name as this
+// install's own, which no shape tells apart. So `statEntity` reads them
+// through the derivation only, the rule `HistorySource.entityIds` keeps for
+// both optional probes (D12 pass 3, P3-G5).
+const DERIVE_ONLY_SUFFIXES = new Set([
+  "_dhw_temperature",
+  "_dhw_setpoint_advisor",
+  "_valve_target_recommendation",
+]);
 // #1333 renamed the two plan sensors' suggested object ids for new installs
 // only (`space_heating_plan` -> `plan_space_heating`, `dhw_heating_plan` ->
 // `plan_dhw_heating`); an existing install keeps its pre-#1333 registry id.
@@ -6522,6 +6535,13 @@ function defaultWindow(spFc, dhwFc, hours, now) {
     const t = parse(p);
     if (t !== null) allTimes.push(t);
   }
+  // The step in progress stays on the chart: the window opens at the start
+  // of the published step that contains now, since buildSeries drops every
+  // point before the window's start (D12 pass-3 carry D4). A clock on a step
+  // boundary opens at now, as before.
+  for (const t of allTimes) {
+    if (t < windowStart && now < t + PLAN_STEP_MS) windowStart = t;
+  }
   const inWindow = allTimes.some((t) => t >= windowStart && t <= windowEnd);
   if (!inWindow && allTimes.length) {
     windowStart = Math.min(...allTimes);
@@ -7142,6 +7162,17 @@ class PlanSource {
     return !!slot && !slot.entity;
   }
 
+  /** True when the published topology says the install has no hot water.
+   *
+   * `setup_topology.dhw` is the backend's `dhw_enabled`. Unpublished topology
+   * claims nothing, so the hot-water controls stay as they were
+   * (R11-D12-apply-schedule-dhw).
+   */
+  hotWaterAbsent() {
+    const topo = this.attrRaw("setup_topology", null);
+    return !!topo && topo.dhw === false;
+  }
+
   /** Timestamp from which the plan's prices are the learned prior, or null. */
   estimatedPricesFrom() {
     const spFc = this.forecast(this.resolveEntity("space")) || [];
@@ -7209,10 +7240,10 @@ class PlanSource {
    * that) is both cheap and scoped to this card's config entry; a global
    * scan could bind the headline to another entry's — or a foreign
    * integration's — sensors. The scan survives only as a fallback for
-   * hand-renamed stat entities, and its result is cached even when it is a
-   * miss: the negative cache is keyed to the number of `sensor.` ids, so a
-   * late-arriving backend is still found without rescanning every state
-   * batch.
+   * hand-renamed stat entities, never for a DERIVE_ONLY_SUFFIXES one, and
+   * its result is cached even when it is a miss: the negative cache is
+   * keyed to the number of `sensor.` ids, so a late-arriving backend is
+   * still found without rescanning every state batch.
    */
   statEntity(suffix) {
     const states = this.hass && this.hass.states;
@@ -7246,6 +7277,7 @@ class PlanSource {
       }
     }
 
+    if (DERIVE_ONLY_SUFFIXES.has(suffix)) return null;
     const count = this.sensorCount(states);
     if (this.statMissAt[suffix] === count) return null;
     // Sorted iteration makes a tie deterministic, the same choice
@@ -7752,6 +7784,22 @@ const HISTORY_FIELDS = [
   ["ghi", "solar", "solar", true],
 ];
 
+/** The recorded past a plan's series may carry: each overlay point cut to
+ * the HISTORY_FIELDS the install's own published plan carries a value for.
+ * A sensor the plan does not model is
+ * not drawn as a channel the live chart never has (D12 pass 3, P3-G4). Two
+ * such: the action rows' power_kw where no DHW plan is published, and a
+ * lower-floor probe beside a single-zone plan. */
+function pastOfPlan(past, planFc) {
+  const fields = HISTORY_FIELDS.map(([field]) => field).filter((field) =>
+    planFc.some((p) => p[field] != null));
+  return past.map((p) => {
+    const q = { t: p.t, partial: p.partial, price_known: p.price_known };
+    for (const field of fields) if (field in p) q[field] = p[field];
+    return q;
+  });
+}
+
 /** One plan step [t, end) of a time-sorted {t, v} log. `undefined` when no
  * sample speaks for the step (before the sensor's first row); null -- a
  * hole -- when every sample that does was unavailable; otherwise, with
@@ -12019,7 +12067,8 @@ class ManualPlan {
     this.dirty = false;
   }
 
-  /** The two editable channels, in the order they are drawn. */
+  /** The editable channels, in the order they are drawn: no hot-water lane
+   * on an install without hot water. */
   laneSpecs() {
     return [
       {
@@ -12034,7 +12083,7 @@ class ManualPlan {
         field: "space_power",
         color: "#4a90e2",
       },
-    ];
+    ].filter((spec) => spec.channel !== "dhw" || !this.host.plan.hotWaterAbsent());
   }
 
   /** Whether the on-chart schedule editor is available. */
@@ -13288,6 +13337,7 @@ class WhatIfPanel {
     if (!this.host.config.what_if) return "";
     const draft = this.draft();
     const windows = draft.dhwWindows;
+    const noDhw = this.host.plan.hotWaterAbsent();
     const setpoint = this.host.plan.attr("dhw_setpoint", null);
     const ceiling = this.dhwMinCeiling();
     // Re-clamp on every render rather than only when the draft is seeded: the
@@ -13334,7 +13384,7 @@ class WhatIfPanel {
             <div class="wi-hint">${L("whatif.setback_hint")}</div>
           </div>
 
-          <div class="wi-group">
+          ${noDhw ? "" : `<div class="wi-group">
             <div class="wi-group-title">${esc(L("whatif.dhw_windows"))}</div>
             <div class="wi-windows">
               ${windows.length
@@ -13366,7 +13416,7 @@ class WhatIfPanel {
             <button type="button" class="wi-add">${esc(
               L("whatif.add_window")
             )}</button>
-          </div>
+          </div>`}
           ${this.quietGroupHtml(draft)}
         </div>
 
@@ -13402,7 +13452,7 @@ class WhatIfPanel {
               <span class="wi-value wi-comfort-value">${draft.comfort.toFixed(1)}&nbsp;°C</span>
             </label>
           </div>
-          <div class="wi-row">
+          ${noDhw ? "" : `<div class="wi-row">
             <label class="wi-field">
               <span>${esc(L("whatif.dhw_min"))}</span>
               <input type="range" class="wi-dhw-min" min="${DHW_MIN_FLOOR}"
@@ -13429,7 +13479,7 @@ class WhatIfPanel {
                   b: fmtTemp(draft.dhwMin),
                 })}</div>`
               : ""
-          }
+          }`}
         </div>
       </div>
     `;
@@ -13447,7 +13497,9 @@ class WhatIfPanel {
         dhwMin: this.currentDhwMin(),
         dayStart: this.host.plan.attr("day_start_hour", 7),
         dayEnd: this.host.plan.attr("day_end_hour", 22),
-        dhwWindows: this.currentDhwWindows(),
+        // None on an install without hot water, so the save's and the
+        // simulation's window checks judge no window the panel does not show.
+        dhwWindows: this.host.plan.hotWaterAbsent() ? [] : this.currentDhwWindows(),
         quietWindows: this.currentQuietWindows(),
         silentFraction: this.currentSilentFraction(),
         woodSlots: [],
@@ -13952,11 +14004,10 @@ class WhatIfPanel {
       await this.host.hass.callService("heatpump_optimizer", "apply_schedule", {
         day_start_hour: draft.dayStart,
         day_end_hour: draft.dayEnd,
-        dhw_windows: formatWindows(draft.dhwWindows),
+        ...this.hotWaterFields(draft),
         ...quietServiceFields(draft),
         comfort_temp_day: draft.comfort,
         target_temperature: draft.comfort,
-        dhw_min_temperature: draft.dhwMin,
       });
       out.className = "wi-result cheaper";
       out.textContent = L("whatif.saved_result");
@@ -13985,22 +14036,33 @@ class WhatIfPanel {
     }
   }
 
+  /** The hot-water half of a simulate or save call, none on an install
+   * without hot water: a `dhw_windows` the save stores is a presence key,
+   * and it configured a tank the install never had
+   * (R11-D12-apply-schedule-dhw). */
+  hotWaterFields(draft) {
+    if (this.host.plan.hotWaterAbsent()) return {};
+    return {
+      // Accepted by SERVICE_SCHEMA_SIMULATE_PLAN, which applies it to the
+      // coordinator's scratch parameters, and by
+      // SERVICE_SCHEMA_APPLY_SCHEDULE, which stores it as an option.
+      dhw_min_temperature: draft.dhwMin,
+      // Deliberately sent even when empty: an empty schedule is a legitimate
+      // thing to price, and it is how a user asks "what if I stopped
+      // guaranteeing hot water at fixed times?"
+      dhw_windows: formatWindows(draft.dhwWindows),
+    };
+  }
+
   /** Everything the draft changes, as service call arguments. */
   overrides() {
     const draft = this.draft();
     const out = {
       target_temp: draft.comfort,
       comfort_temp_day: draft.comfort,
-      // Already accepted by SERVICE_SCHEMA_SIMULATE_PLAN and applied to the
-      // scratch parameters by the coordinator, so pricing this needs no
-      // backend change; only the save path below did.
-      dhw_min_temperature: draft.dhwMin,
       day_start_hour: draft.dayStart,
       day_end_hour: draft.dayEnd,
-      // Deliberately sent even when empty: an empty schedule is a legitimate
-      // thing to price, and it is how a user asks "what if I stopped
-      // guaranteeing hot water at fixed times?"
-      dhw_windows: formatWindows(draft.dhwWindows),
+      ...this.hotWaterFields(draft),
       ...quietServiceFields(draft),
     };
     const slots = (draft.woodSlots || []).filter(
@@ -16844,9 +16906,9 @@ class HeatpumpOptimizerCard extends HTMLElement {
       });
     };
     const built = buildSeries({
-      spFc: hist ? [...hist.space, ...cut(spFc)] : spFc,
-      dhwFc: hist ? [...hist.dhw, ...cut(dhwFc)] : dhwFc,
-      solarFc: hist ? [...hist.solar, ...cut(solarFc)] : solarFc,
+      spFc: hist ? [...pastOfPlan(hist.space, spFc), ...cut(spFc)] : spFc,
+      dhwFc: hist ? [...pastOfPlan(hist.dhw, rawDhw), ...cut(dhwFc)] : dhwFc,
+      solarFc: hist ? [...pastOfPlan(hist.solar, solarFc), ...cut(solarFc)] : solarFc,
       windowStart: view.start,
       windowEnd: view.end,
       hidden: this.legend.hidden,
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index 5831282f48..8965838c4c 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -411,7 +411,6 @@
      "files": [
       "tools/audit/seat/{p,q,r,s,t,u,v,w,x,y,z}*",
       "tools/audit/*",
-      "tools/audit/{archscore,round4}/**",
       "tools/{ci,coverage,devices,merge,release,replay,site}/**"
      ],
      "steps": [
@@ -439,7 +438,8 @@
     {
      "files": [
       "tests/{a,b,c,d,fi,fr}*",
-      "tests/features_*"
+      "tests/features_*",
+      "tools/audit/{archscore,round4}/**"
      ],
      "steps": [
       "M1",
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
 
 
diff --git a/dev/audit/rounds/round11/D12-survey-p3/chart_parts.mjs b/dev/audit/rounds/round11/D12-survey-p3/chart_parts.mjs
new file mode 100644
index 0000000000..13d0dbcf48
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/chart_parts.mjs
@@ -0,0 +1,238 @@
+// D12 card CHART / HISTORY / TOOLTIP per plant part (read-only probe, HEAD 004f30d3).
+// Metric (one line): per part P and arm, inv[P] = absent-arm plants whose plan chart (series with data,
+//   wood lane), any hover tooltip (rows + idle-why), or the history-panned chart names/draws P; thr = plants
+//   where build/render/hover/history threw; ren[P] = present-arm plants where P is drawn (null control).
+// Count key: the shipped card (tests/card_rig.mjs CARD_PATH) over per-plant entity states published by real
+//   coordinator cycles (states.json {plant:{entity_id:{state,attributes}}}); presence from the published
+//   setup_topology (dhw, two_zone, wood.present) or the plant's level name (PV, freq, buffer, cooling, rooms).
+// Command (repo root, HPO_PLANDATA set):
+//   HPO_PLANDATA=$S/p3/plandata node $S/p3/chart_parts.mjs <states.json> [--arm X]
+// Arms (perturbations; each must move its count):
+//   --arm registry      HA-realistic: entities the registry ships disabled on that plant (our
+//                       *_dhw_temperature when it reads unavailable, *_lower_floor_temperature when unavailable)
+//                       are absent from hass.states, and a foreign pump sensor sensor.vp_dhw_temperature=48.5
+//                       exists (statEntity suffix scan) -> DHW absent-arm invention via the probe overlay
+//   --arm poison-zone   single-zone plants publish upper=room+1.5 -> zone invention must rise (detector live)
+//   --arm drop-dhw      DHW-present plants lose sensor.*plan_dhw_heating -> DHW ren must fall (null control)
+//   --arm registry-noscan  registry + in-memory fix: no suffix scan for _dhw_temperature
+//   --arm gate-dhw-hist  in-memory one-line gate on HistorySource.absorb dhw_power (see below)
+//   --arm no-wood-whatif wood-present plants publish wood_fuel.show_whatif=false, no slots -> wood ren falls
+import fs from "fs";
+import vm from "vm";
+import path from "path";
+const rig = await import(path.resolve("tests/card_rig.mjs"));
+const { makeCardContext, loadCard, buildCard, collect, CARD_PATH, frozenDateClass, flushHistory } = rig;
+const args = process.argv.slice(2);
+const plants = JSON.parse(fs.readFileSync(args[0], "utf8"));
+const arm = args.includes("--arm") ? args[args.indexOf("--arm") + 1] : "none";
+// --only <text>: keep the plants whose name contains <text>, literally (no pattern built from argv).
+const only = args.includes("--only") ? args[args.indexOf("--only") + 1] : null;
+let src = fs.readFileSync(CARD_PATH, "utf8");
+// --arm registry-noscan: registry arm plus the in-memory fix: statEntity never suffix-scans for the tank
+// probe (the rule HistorySource.entityIds already states for its probes); foreign_probe_* must fall to 0.
+if (arm === "registry-noscan") {
+  const from = "const count = this.sensorCount(states);";
+  if (!src.includes(from)) throw new Error("noscan anchor");
+  src = src.replace(from, 'if (suffix === "_dhw_temperature") return null;\n    ' + from);
+}
+// --arm gate-dhw-hist: the one-line fix, in memory -- the recorded past draws dhw_power only where the
+// install publishes a DHW plan; the DHW absent-arm invention must fall to 0 and the DHW present arm hold.
+if (arm === "gate-dhw-hist") {
+  const from = 'add("dhw_power", powered, (r) => kwIf(r, r.state === "hot_water"));';
+  if (!src.includes(from)) throw new Error("gate-dhw-hist: anchor not found");
+  src = src.replace(from, 'if ((this.host.plan.forecast(this.host.plan.resolveEntity("dhw")) || []).length) ' + from);
+}
+const HOUR = 3600000;
+const PARTS = ["dhw", "zones", "wood", "pv", "buffer", "freq", "cooling", "rooms"];
+const cnt = {}; for (const p of PARTS) cnt[p] = { abs: 0, inv: 0, pres: 0, ren: 0, exInv: [], exMiss: [], why: {} };
+let thr = 0, runs = 0, hwOnNoDhw = 0; const fp = { absent: 0, present: 0 }; const thrEx = {};
+const RealDate = Date;
+
+function presence(name, st) {
+  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
+  const topo = (sp && sp.attributes.setup_topology) || {};
+  const lvl = (re) => { const m = re.exec(name); return m ? m[1] === "present" : null; };
+  return {
+    dhw: topo.dhw === undefined ? null : !!topo.dhw,
+    zones: topo.two_zone === undefined ? null : !!topo.two_zone,
+    wood: topo.wood ? !!topo.wood.present : null,
+    pv: lvl(/CONF_PV_PRODUCTION_ENTITY=(absent|present)/),
+    buffer: lvl(/CONF_BUFFER_TANK_TEMP_ENTITY=(absent|present)/),
+    freq: lvl(/CONF_COMPRESSOR_FREQ_ENTITY=(absent|present)/),
+    cooling: /summer_cool|COOLING|cooling_circuit/i.test(name) ? true : null,
+    rooms: lvl(/CONF_ROOM_TEMPERATURE_ENTITIES=(absent|present)/),
+  };
+}
+
+function historyStub(states, calls) {
+  return async (method, p) => {
+    calls.push(p);
+    const m = /^history\/period\/([^?]+)\?(.*)$/.exec(String(p));
+    if (!m) throw new Error(`unexpected callApi ${p}`);
+    const start = RealDate.parse(decodeURIComponent(m[1]));
+    const q = new URLSearchParams(m[2]);
+    const end = RealDate.parse(q.get("end_time"));
+    const ids = (q.get("filter_entity_id") || "").split(",").filter(Boolean);
+    const out = [];
+    for (const id of ids) {
+      const s = states[id]; if (!s) continue;
+      const rows = []; let i = 0;
+      for (let t = start; t < end; t += 20 * 60000, i++) {
+        let state = String(s.state); let attrs = {};
+        const n = Number(s.state);
+        if (/heat_pump_action$/.test(id)) {
+          state = i % 2 ? "off" : String(s.state);
+          attrs = { power_kw: i % 2 ? 0 : Number((s.attributes || {}).power_kw) || 2.0 };
+        } else if (s.state !== "" && Number.isFinite(n)) state = (n + 0.3 * Math.sin(i / 3)).toFixed(2);
+        const stamp = new RealDate(t).toISOString();
+        rows.push({ entity_id: id, state, attributes: attrs, last_changed: stamp, last_updated: stamp });
+      }
+      if (rows.length) out.push(rows);
+    }
+    return out;
+  };
+}
+
+function perturb(st, pres) {
+  const spId = Object.keys(st).find((k) => st[k] && st[k].attributes && st[k].attributes.plan_kind === "space");
+  if (arm === "registry" || arm === "registry-noscan") {
+    for (const suf of ["_dhw_temperature", "_lower_floor_temperature"]) {
+      const id = `sensor.heat_pump_optimizer${suf}`;
+      if (st[id] && !Number.isFinite(Number(st[id].state))) delete st[id];
+    }
+    st["sensor.vp_dhw_temperature"] = { state: "48.5", attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
+  }
+  if (arm === "poison-zone" && pres.zones === false && spId) {
+    for (const q of st[spId].attributes.forecast || []) if (q.room != null) { q.upper = q.room + 1.5; q.lower = q.room - 1.5; }
+  }
+  if (arm === "drop-dhw" && pres.dhw) {
+    for (const k of Object.keys(st)) if (st[k] && st[k].attributes && st[k].attributes.plan_kind === "dhw") delete st[k];
+  }
+  if (arm === "no-wood-whatif" && pres.wood && spId && st[spId].attributes.wood_fuel) {
+    st[spId].attributes.wood_fuel = { ...st[spId].attributes.wood_fuel, show_whatif: false, slots: [] };
+  }
+}
+
+for (const [plant, states0] of Object.entries(plants).sort()) {
+  if (!states0 || (only !== null && !plant.includes(only))) continue;
+  const st = JSON.parse(JSON.stringify(states0));
+  const pres = presence(plant, st);
+  perturb(st, pres);
+  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
+  const fc = (sp && sp.attributes.forecast) || [];
+  if (!fc.length) continue;
+  runs += 1;
+  const t0 = RealDate.parse(fc[0].t);
+  const { ctx } = makeCardContext();
+  ctx.Date = frozenDateClass(RealDate, t0);
+  const seen = { live: [], tip: [], hist: [], html: "" };
+  const calls = [];
+  try {
+    const Card = loadCard(ctx, src);
+    const L = vm.runInContext("L", ctx);
+    const extraFields = vm.runInContext("extraFields", ctx);
+    const lineLabel = vm.runInContext("lineLabel", ctx);
+    const c = buildCard(Card, st, {}, { callApi: historyStub(st, calls) });
+    c.dialog.open(); c.dialog.page = "plan"; c._render();
+    const names = (series, tag) => {
+      const out = [];
+      for (const s of series || []) {
+        if (!s.hasData) continue;
+        const lines = (s.lines || []);
+        if (lines.some((l) => l.primary)) out.push(`${tag}:${s.key}`);
+        for (const l of extraFields(s)) out.push(`${tag}:${s.key}/${l.field}=${lineLabel(s, l, () => c.plan.lowerFloorModelled())}`);
+      }
+      return out;
+    };
+    seen.live = names(c._series, "live");
+    // A live tank point carrying the foreign sensor's 48.5 (registry arm): the probe overlay read a sensor
+    // that is not this integration's.
+    const dt = (c._series || []).find((x) => x.key === "dhw_temp");
+    seen.foreignProbe = !!(dt && (dt.lines || []).some((l) => l.points.some((q) => q.v === 48.5)));
+    seen.html = collect(c.shadowRoot).join("");
+    const hover = (from, to) => {
+      const tips = [];
+      const rect = { width: 900, height: 420, left: 0, top: 0 };
+      const xs = [];
+      const pl = c._plot;
+      if (pl) {
+        for (const q of fc) { const t = RealDate.parse(q.t); if (t >= pl.windowStart && t <= pl.windowEnd) xs.push(pl.scaleX(t) + 0.01); }
+        for (let x = pl.plotL; x <= pl.plotR; x += 9) xs.push(x);
+      }
+      for (const x of xs) {
+        c._onPointerMove({ clientX: x, currentTarget: { getBoundingClientRect: () => rect } });
+        const tt = c.shadowRoot.querySelector(".tooltip");
+        if (tt && !tt.hidden && tt.innerHTML) tips.push(tt.innerHTML);
+      }
+      return tips;
+    };
+    seen.tip = hover();
+    // History: pan 12 h into the recorded past, let the fetch land, rebuild, hover the past.
+    c.view.panBy(-12 * HOUR); c._render();
+    await flushHistory(); c._render();
+    seen.hist = names(c._series, "hist").filter((n) => true);
+    // Only the measured (left of the first forecast step) points count as history.
+    const pastNames = [];
+    for (const s of c._series || []) {
+      for (const l of s.lines || []) {
+        if (l.points.some((p) => p.t < t0)) pastNames.push(`past:${s.key}/${l.field}`);
+      }
+    }
+    seen.hist = seen.hist.concat(pastNames);
+    seen.histTip = hover();
+    seen.histHtml = collect(c.shadowRoot).join("");
+    if (process.env.DUMP_TIP) { const tt = seen.histTip.find((x) => /DHW heating/.test(x)); if (tt) console.log("TIP", plant, tt.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").slice(0, 400)); }
+  } catch (e) {
+    thr += 1; const k = String(e && e.message || e).slice(0, 100).replace(/[0-9.]+/g, "#");
+    (thrEx[k] = thrEx[k] || []).push(plant);
+    continue;
+  }
+  const sigOf = (names, tipText, chartHtml) => ({
+    dhw: [
+      ...names.filter((n) => /:dhw_(slots|temp)/.test(n)),
+      ...(/DHW tank temperature|DHW heating|Hot water, expected error|Hot water off|hot water off|hot-water minimum/.test(tipText) ? ["tooltip"] : []),
+    ],
+    zones: [
+      ...names.filter((n) => /house_temp\/(upper|lower)/.test(n)),
+      ...(/Upper floor|Lower floor/.test(tipText) ? ["tooltip"] : []),
+    ],
+    wood: [
+      ...(/data-channel="wood"/.test(chartHtml) ? ["wood-lane"] : []),
+      ...(/[Ww]ood/.test(tipText) ? ["tooltip"] : []),
+    ],
+    pv: [...(/solar surplus/.test(tipText) ? ["tooltip-solar-ahead"] : []), ...(/Using solar surplus/.test(tipText) ? ["tooltip-reason-solar"] : [])],
+    buffer: [...(/[Bb]uffer/.test(tipText) ? ["tooltip"] : [])],
+    freq: [...(/[Ff]requency|\bHz\b/.test(tipText) ? ["tooltip"] : [])],
+    cooling: [...(/[Cc]ool/.test(tipText) ? ["tooltip"] : [])],
+    rooms: [...(/House temperature/.test(tipText) ? ["tooltip-house"] : [])],
+  });
+  const liveSig = sigOf(seen.live, seen.tip.join("\n"), seen.html);
+  const histSig = sigOf(seen.hist.filter((n) => n.startsWith("past:")), (seen.histTip || []).join("\n"), "");
+  if (seen.foreignProbe) (pres.dhw ? fp.present++ : pres.dhw === false ? fp.absent++ : 0);
+  const act = st["sensor.heat_pump_optimizer_heat_pump_action"];
+  if (pres.dhw === false && act && act.state === "hot_water") hwOnNoDhw++;
+  for (const p of PARTS) {
+    const on = pres[p]; if (on === null) continue;
+    const hl = liveSig[p].length > 0, hh = histSig[p].length > 0;
+    const c = cnt[p];
+    if (on === false) {
+      c.abs += 1; c.invLive = (c.invLive || 0) + hl; c.invHist = (c.invHist || 0) + hh;
+      if (hl || hh) { c.inv += 1; if (c.exInv.length < 2) c.exInv.push(`${plant} <live:${[...new Set(liveSig[p])].join(",")} hist:${[...new Set(histSig[p])].join(",")}>`);
+        for (const s of new Set(liveSig[p])) c.why["live " + s] = (c.why["live " + s] || 0) + 1;
+        for (const s of new Set(histSig[p])) c.why["hist " + s] = (c.why["hist " + s] || 0) + 1; }
+    } else {
+      c.pres += 1;
+      if (hl) c.ren += 1; else if (c.exMiss.length < 3) c.exMiss.push(plant);
+    }
+  }
+}
+for (const [k, ps] of Object.entries(thrEx)) console.log(`THROW ${ps.length} ${k} e.g. ${ps.slice(0, 2).join(" | ")}`);
+for (const p of PARTS) {
+  const c = cnt[p];
+  console.log(`RESULT part=${p} arm=${arm} absent=${c.abs} invented=${c.inv} invented_live=${c.invLive || 0} invented_history=${c.invHist || 0} present=${c.pres} rendered_live=${c.ren}`);
+  if (c.inv) console.log(`  INV ${p}: ${JSON.stringify(c.why)} e.g. ${c.exInv.join(" | ")}`);
+  if (c.pres && c.ren < c.pres) console.log(`  MISS ${p}: e.g. ${c.exMiss.join(" | ")}`);
+}
+console.log(`RESULT foreign_probe_dhw_absent=${fp.absent} foreign_probe_dhw_present=${fp.present} arm=${arm}`);
+console.log(`RESULT action_hot_water_on_no_dhw=${hwOnNoDhw}`);
+console.log(`RESULT runs=${runs} throws=${thr} arm=${arm}`);
diff --git a/dev/audit/rounds/round11/D12-survey-p3/current_step.mjs b/dev/audit/rounds/round11/D12-survey-p3/current_step.mjs
new file mode 100644
index 0000000000..4833de2bbd
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/current_step.mjs
@@ -0,0 +1,23 @@
+// D4 carry probe: is the plan step that started before `now` (the step in progress) drawn in the default chart window?
+// Metric: plants whose live plan chart (series lines with data) carries a point at the first forecast step's time,
+// with the clock frozen at that step's start + OFFSET minutes. OFFSET 0 is the null control (the step starts at now).
+import fs from "fs"; import vm from "vm"; import path from "path";
+const rig = await import(path.resolve("tests/card_rig.mjs"));
+const { makeCardContext, loadCard, buildCard, CARD_PATH, frozenDateClass } = rig;
+const plants = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
+const off = Number(process.argv[3] || 0);
+const src = fs.readFileSync(CARD_PATH, "utf8");
+let runs = 0, drawn = 0;
+for (const [plant, st] of Object.entries(plants).sort()) {
+  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
+  const fc = (sp && sp.attributes.forecast) || []; if (!fc.length) continue;
+  const t0 = Date.parse(fc[0].t);
+  const { ctx } = makeCardContext(); ctx.Date = frozenDateClass(Date, t0 + off * 60000);
+  const Card = loadCard(ctx, src);
+  const c = buildCard(Card, JSON.parse(JSON.stringify(st)), {}, {});
+  c.dialog.open(); c.dialog.page = "plan"; c._render();
+  runs++;
+  const has = (c._series || []).some((s) => s.hasData && (s.lines || []).some((l) => l.points.some((q) => q.t === t0)));
+  if (has) drawn++;
+}
+console.log(`RESULT current_step_drawn=${drawn} of ${runs} plants (offset_min=${off})`);
diff --git a/dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs b/dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs
new file mode 100644
index 0000000000..75f209030a
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs
@@ -0,0 +1,38 @@
+// Companion to chart_parts.mjs --arm registry (R11-D12-card-chart-parts, P3-G5).
+// chart_parts counts a plant when any tank point equals the foreign value 48.5; a plan's own
+// tank forecast can carry that value, so its foreign_probe_dhw_present reads 1 on a plant that
+// reads nothing foreign. This counts the read itself instead.
+// Metric (one line): per DHW presence, the plants whose card resolves the tank probe
+//   (PlanSource.statEntity("_dhw_temperature")) to the foreign sensor.vp_dhw_temperature.
+// Count key: the shipped card (tests/card_rig.mjs CARD_PATH) over a round-11 D12 cells --dump,
+//   perturbed as chart_parts' registry arm does: this integration's *_dhw_temperature and
+//   *_lower_floor_temperature dropped where they read non-numeric (registry-disabled), the
+//   foreign sensor added. DHW presence from the space plan's setup_topology.dhw.
+// Command (repo root): node dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs <states.json> [--no-foreign]
+//   --no-foreign is the null control: the foreign sensor is not added, so both counts are 0.
+import fs from "fs";
+import path from "path";
+const { makeCardContext, loadCard, buildCard, CARD_PATH } = await import(path.resolve("tests/card_rig.mjs"));
+const plants = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
+const addForeign = !process.argv.includes("--no-foreign");
+const FOREIGN = "sensor.vp_dhw_temperature";
+const src = fs.readFileSync(CARD_PATH, "utf8");
+const n = { absent: 0, present: 0, runs: 0 };
+for (const [, st0] of Object.entries(plants).sort()) {
+  if (!st0) continue;
+  const st = JSON.parse(JSON.stringify(st0));
+  const sp = Object.values(st).find((v) => v && v.attributes && v.attributes.plan_kind === "space");
+  if (!sp || !(sp.attributes.forecast || []).length) continue;
+  const topo = sp.attributes.setup_topology || {};
+  if (topo.dhw === undefined) continue;
+  for (const suf of ["_dhw_temperature", "_lower_floor_temperature"]) {
+    const id = `sensor.heat_pump_optimizer${suf}`;
+    if (st[id] && !Number.isFinite(Number(st[id].state))) delete st[id];
+  }
+  if (addForeign) st[FOREIGN] = { state: "48.5", attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
+  const { ctx } = makeCardContext();
+  const c = buildCard(loadCard(ctx, src), st, {}, {});
+  n.runs += 1;
+  if (c.plan.statEntity("_dhw_temperature") === st[FOREIGN] && st[FOREIGN]) n[topo.dhw ? "present" : "absent"] += 1;
+}
+console.log(`RESULT foreign_probe_read_dhw_absent=${n.absent} foreign_probe_read_dhw_present=${n.present} runs=${n.runs} foreign=${addForeign}`);
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 566dbb0e91..f7473265be 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.3' measured='10.2.3'",
+  "result": "documented='10.2.4' measured='10.2.4'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index a01e3d8de1..db5a591d31 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.3' measured='10.2.3' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.4' measured='10.2.4' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
diff --git a/dev/programme/delivery/4106.md b/dev/programme/delivery/4106.md
new file mode 100644
index 0000000000..65fbb92813
--- /dev/null
+++ b/dev/programme/delivery/4106.md
@@ -0,0 +1 @@
+- [#4106](https://github.com/tvofi/heatpump_optimizer/pull/4106) — **open**, R11-OUTSIDE-HYBRID-SOURCE: r11 outside hybrid source (R11-OUTSIDE-HYBRID-SOURCE)
diff --git a/dev/programme/delivery/4118.md b/dev/programme/delivery/4118.md
new file mode 100644
index 0000000000..ae44ab20f9
--- /dev/null
+++ b/dev/programme/delivery/4118.md
@@ -0,0 +1 @@
+- [#4118](https://github.com/tvofi/heatpump_optimizer/pull/4118) — **open**, R11-D12-apply-schedule-dhw: Save as my schedule and set_thermal_parameters store no hot-water key on an install without hot water (R11-D12-apply-schedule-dhw)
diff --git a/dev/programme/delivery/4127.md b/dev/programme/delivery/4127.md
new file mode 100644
index 0000000000..6da33c27f0
--- /dev/null
+++ b/dev/programme/delivery/4127.md
@@ -0,0 +1 @@
+- [#4127](https://github.com/tvofi/heatpump_optimizer/pull/4127) — **open**, R11-CHURN-GUARD: hold main absorbs into churning PRs and merge them at their verdict head (R11-CHURN-GUARD)
diff --git a/dev/programme/delivery/4143.md b/dev/programme/delivery/4143.md
new file mode 100644
index 0000000000..a4bcea05de
--- /dev/null
+++ b/dev/programme/delivery/4143.md
@@ -0,0 +1 @@
+- [#4143](https://github.com/tvofi/heatpump_optimizer/pull/4143) — **open**, R11-MUTPIN-snapshots: pin the four drained survivors in snapshots.py (R11-MUTPIN-snapshots)
diff --git a/dev/programme/delivery/4156.md b/dev/programme/delivery/4156.md
new file mode 100644
index 0000000000..c08c5fe840
--- /dev/null
+++ b/dev/programme/delivery/4156.md
@@ -0,0 +1 @@
+- [#4156](https://github.com/tvofi/heatpump_optimizer/pull/4156) — **open**, R11-MUTPIN-sysid: pin the sysid mutation survivors (R11-MUTPIN-sysid)
diff --git a/dev/programme/delivery/4157.md b/dev/programme/delivery/4157.md
new file mode 100644
index 0000000000..ba588c0e14
--- /dev/null
+++ b/dev/programme/delivery/4157.md
@@ -0,0 +1 @@
+- [#4157](https://github.com/tvofi/heatpump_optimizer/pull/4157) — **open**, R11-D12-card-chart-parts: the card chart's recorded-past rule by part (R11-D12-card-chart-parts)
diff --git a/dev/programme/delivery/4166.md b/dev/programme/delivery/4166.md
new file mode 100644
index 0000000000..8cc6d4618e
--- /dev/null
+++ b/dev/programme/delivery/4166.md
@@ -0,0 +1 @@
+- [#4166](https://github.com/tvofi/heatpump_optimizer/pull/4166) — **open**, R11-REINTAKE-unload-reap: the unload reap reintake (R11-REINTAKE-unload-reap)
diff --git a/dev/programme/delivery/4176.md b/dev/programme/delivery/4176.md
new file mode 100644
index 0000000000..edfde19326
--- /dev/null
+++ b/dev/programme/delivery/4176.md
@@ -0,0 +1 @@
+- [#4176](https://github.com/tvofi/heatpump_optimizer/pull/4176) — **open**, deps(typing lock): hold habluetooth at 7.1.3 in the pip group bump (R11-DEPS-habluetooth-4142)
diff --git a/dev/programme/delivery/4177.md b/dev/programme/delivery/4177.md
new file mode 100644
index 0000000000..0a86ab56c8
--- /dev/null
+++ b/dev/programme/delivery/4177.md
@@ -0,0 +1 @@
+- [#4177](https://github.com/tvofi/heatpump_optimizer/pull/4177) — **open**, R11-CI-RATE-BUDGET: pace cloud fires against the shared token's core bucket, with gh_read owning the rate rule (R11-CI-RATE-BUDGET)
diff --git a/dev/programme/delivery/4181.md b/dev/programme/delivery/4181.md
new file mode 100644
index 0000000000..48aff90569
--- /dev/null
+++ b/dev/programme/delivery/4181.md
@@ -0,0 +1 @@
+- [#4181](https://github.com/tvofi/heatpump_optimizer/pull/4181) — **open**, ci(#3885): L2 a stale pin leaves its red while a code unit at the head is still running (R11-OUTSIDE-CI-3885)
diff --git a/dev/programme/delivery/4182.md b/dev/programme/delivery/4182.md
new file mode 100644
index 0000000000..8ec500fa86
--- /dev/null
+++ b/dev/programme/delivery/4182.md
@@ -0,0 +1 @@
+- [#4182](https://github.com/tvofi/heatpump_optimizer/pull/4182) — **open**, audit: re-cut D5 seat s6 so main's instrument-self-tests passes (hotfix) (hotfix)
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
diff --git a/docs/configuration.md b/docs/configuration.md
index aced336619..eaa806ec9d 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1561,7 +1561,9 @@ block takes no length and is its switch's two hours.
 **`set_thermal_parameters`** writes model parameters at runtime. All 31 fields
 are optional and anything omitted is left alone. Unparseable `dhw_windows`
 frames are rejected — the call refuses rather than silently keeping the old
-windows. The three quiet-window fields (`quiet_silent_windows`,
+windows. On an entry with no hot water, `dhw_windows` and `dhw_tank_volume`
+are validated but not stored, so the call never switches hot water on; that is
+`apply_topology`'s `dhw` field. The three quiet-window fields (`quiet_silent_windows`,
 `quiet_off_windows`, `silent_mode_power_fraction`) are configuration rather
 than physics: they are stored and take effect on the next solve, with the
 same overlap refusals `apply_schedule` applies. The ranges below are the
@@ -1613,6 +1615,9 @@ windows are parsed and canonicalised before storing, and a day window that
 would never open is rejected — checked against the values that *would* be
 stored, not only against the ones in the call. A `silent_mode_power_fraction`
 of 1.0 replaces a stored lower fraction; leave the field out to keep it.
+On an entry with no hot water, `dhw_windows`, `dhw_min_temperature` and
+`dhw_setpoint` are validated but not stored, so a schedule never switches hot
+water on; that is `apply_topology`'s `dhw` field.
 
 **`assign_entity`** assigns or clears one optional sensor slot: `key` is one of
 the 21 assignable configuration keys (`outdoor_temp_entity`,
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index 3f9a641a96..8fcdad60f9 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -626,7 +626,9 @@ along the top of the panel, from the plan sensor's `quiet_actions`.
 Editing only builds a draft inside the card. Two buttons act on it: **Simulate
 these slots** prices the draft against the plan currently in force, and **Save
 as my schedule** writes it into the configuration through `apply_schedule`,
-after a confirming second press.
+after a confirming second press. On an install whose setup says it has no hot
+water, the hot-water lane, the hot-water windows and the hot-water minimum are
+not shown, and neither button sends them.
 
 Setpoints are otherwise chosen blind: the optimizer can price a plan, but you
 never see the price of your own comfort choices. This turns "I set 21 because it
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
diff --git a/tests/card.mjs b/tests/card.mjs
index d0a3404f3f..a0bcf85e0e 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -1909,6 +1909,44 @@ check("both channels get a lane",
 check("the plan is drawn as draggable slots", /class="slot"/.test(laneDump));
 check("slots carry resize handles", /class="slot-handle"/.test(laneDump));
 
+// R11-D12-apply-schedule-dhw: an install whose published topology says it has
+// no hot water gets no hot-water lane, window editor or minimum slider, and
+// neither the save nor the simulation sends the hot-water keys -- a stored
+// `dhw_windows` is a presence key, so saving it configured a tank the install
+// never had. Rows: hot water absent; present as a tank; present as a combi
+// store; topology unpublished (unknown claims nothing, so as before).
+for (const [name, topo, shown] of [
+  ["absent", { dhw: false, slots: [] }, false],
+  ["tank", { dhw: true, dhw_source: "tank", slots: [] }, true],
+  ["combi", { dhw: true, dhw_source: "combi", slots: [] }, true],
+  ["unpublished", null, true],
+]) {
+  const st = JSON.parse(JSON.stringify(slotStates));
+  if (topo) st[DEFAULT_SPACE].attributes.setup_topology = topo;
+  const k = build(st, { what_if: true });
+  k._hass = { ...mkHass(k._hass.states, () => ({})), user: { is_admin: true } };
+  k._onCardClick({});
+  const dump = collect(k.shadowRoot).join("\n");
+  const sim = k.whatIf.overrides();
+  called = null;
+  k.whatIf.pendingSave = true;
+  await k.whatIf.onSaveSchedule({ stopPropagation: () => {} });
+  const saved = called ? called.data : {};
+  const has = [
+    /data-channel="dhw"/.test(dump),
+    /class="wi-win-start"/.test(dump) || /class="wi-add"/.test(dump),
+    /class="wi-dhw-min"/.test(dump),
+    "dhw_windows" in saved && "dhw_min_temperature" in saved,
+    "dhw_windows" in sim && "dhw_min_temperature" in sim,
+  ];
+  check(`D12 hot-water axis, ${name}: lane, window editor, minimum, save and simulate keys ` +
+    (shown ? "all present" : "all absent"),
+    has.every((x) => x === shown) && /data-channel="space"/.test(dump) &&
+      "day_start_hour" in saved && "comfort_temp_day" in saved,
+    JSON.stringify({ has, saved: Object.keys(saved) }));
+  called = null;
+}
+
 const svgOf = (card) => card.shadowRoot.querySelector(".chartwrap svg");
 const fire = (el, type, ev) => (el._listeners[type] || []).forEach((f) => f(ev));
 
@@ -11886,9 +11924,15 @@ const STOCK_THEMES = {
   const fieldPointsOf = fn("fieldPoints");
   const STEP = Date.parse(plan.space_plan.forecast[1].t) - Date.parse(plan.space_plan.forecast[0].t);
   const firstFc = Date.parse(plan.space_plan.forecast[0].t);
+  // The default install has both probes, so its space plan models two
+  // zones: the recorded past fills only the fields the plan carries
+  // (pastOfPlan), and a lower floor beside a single-zone plan is not drawn.
+  const twoZone = (st) => ({ ...st, [DEFAULT_SPACE]: { ...st[DEFAULT_SPACE], attributes: {
+    ...st[DEFAULT_SPACE].attributes,
+    forecast: plan.space_plan.forecast.map((p) => ({ ...p, upper: p.room + 0.2, lower: p.room - 0.4 })) } } });
   const mk = (entries, states) => {
     const api = historyApi(entries);
-    const st = states || withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true });
+    const st = states || twoZone(withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true }));
     const c = build(st, {});
     c.hass = { states: st, callApi: api.callApi };
     return { c, api };
@@ -12104,6 +12148,165 @@ const STOCK_THEMES = {
     check("the live-edge chunk is fetched again once the clock has moved a plan step",
       ra.calls.length > before, `${before} -> ${ra.calls.length} call(s)`);
   }
+  {
+    // D12 pass 3, P3-G4: an install without hot water publishes no DHW plan,
+    // while its action sensor carries power_kw on every row. Panned into the
+    // past, the chart draws no DHW slot step and no past hover names "DHW
+    // heating": the recorded past rides only a plan the install publishes.
+    // The same history on the DHW install is the null control.
+    const VIEW_W = fn("VIEW_W");
+    const rect = { width: 900, height: 420, left: 0, top: 0 };
+    const pastTips = (c) => {
+      const tips = [];
+      for (let t = FROZEN - 10 * HOUR + STEP; t < firstFc; t += STEP) {
+        c._onPointerMove({ clientX: (c._plot.scaleX(t + 1) / VIEW_W) * rect.width,
+          currentTarget: { getBoundingClientRect: () => rect } });
+        const tt = c.shadowRoot.querySelector(".tooltip");
+        if (tt && !tt.hidden && tt._html) tips.push(tt._html);
+      }
+      return tips;
+    };
+    const noDhw = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
+    delete noDhw[DEFAULT_DHW];
+    const { c: nc } = await deep(realisticHistory(FROZEN), noDhw, -10);
+    const { c: dc } = await deep(realisticHistory(FROZEN), undefined, -10);
+    const ncTips = pastTips(nc);
+    const dcTips = pastTips(dc);
+    check("D12 P3-G4: a no-DHW install's recorded past draws no DHW slot step",
+      past(nc, "dhw_slots", "dhw_power").length === 0 &&
+        past(nc, "space_slots", "space_power").length > 0 &&
+        past(dc, "dhw_slots", "dhw_power").length > 0,
+      `no-DHW ${past(nc, "dhw_slots", "dhw_power").length}, DHW ${past(dc, "dhw_slots", "dhw_power").length} past DHW step(s)`);
+    check("D12 P3-G4: and no past hover on it names DHW heating, as the DHW install's does",
+      ncTips.length > 0 && ncTips.every((h) => !/DHW heating/.test(h)) &&
+        dcTips.some((h) => /DHW heating/.test(h)),
+      `${ncTips.filter((h) => /DHW heating/.test(h)).length}/${ncTips.length} no-DHW tip(s) name it, ` +
+        `${dcTips.filter((h) => /DHW heating/.test(h)).length}/${dcTips.length} DHW`);
+  }
+  {
+    // The same rule for the zones: a single-zone plan (no upper or lower in
+    // its forecast) beside a configured lower-floor probe draws no past
+    // lower-floor trace; the two-zone plan with the same history does.
+    const one = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true });
+    const { c: oc } = await deep(realisticHistory(FROZEN), one, -10);
+    const { c: tc } = await deep(realisticHistory(FROZEN), undefined, -10);
+    const lowerPast = (c) => past(c, "house_temp", "lower").length;
+    check("D12 P3-G4: a single-zone plan's recorded past draws no lower-floor trace, a two-zone plan's does",
+      lowerPast(oc) === 0 && past(oc, "house_temp", "room").length > 0 && lowerPast(tc) > 0,
+      `single-zone ${lowerPast(oc)}, two-zone ${lowerPast(tc)} past lower point(s)`);
+  }
+  {
+    // And for the irradiance: a solar sensor publishing no horizon draws no
+    // recorded irradiance; the same history beside its horizon does.
+    const dark = twoZone(withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true }));
+    dark[SOLAR_ID] = { ...dark[SOLAR_ID], attributes: { ...dark[SOLAR_ID].attributes, forecast: [] } };
+    const { c: sc } = await deep(realisticHistory(FROZEN), dark, -10);
+    const { c: lc } = await deep(realisticHistory(FROZEN), undefined, -10);
+    check("D12 P3-G4: a solar sensor with no published horizon draws no recorded irradiance",
+      past(sc, "solar", "ghi").length === 0 && past(lc, "solar", "ghi").length > 0,
+      `no horizon ${past(sc, "solar", "ghi").length}, horizon ${past(lc, "solar", "ghi").length} past point(s)`);
+  }
+  {
+    // D12 pass 3, P3-G5, the combination matrix: DHW {present, absent} x tank
+    // probe {mapped, absent} x a foreign sensor.vp_dhw_temperature {absent,
+    // present} x view {live, panned 10 h into the recorded past}. The tank
+    // reading is this install's own probe or none; a foreign value is never
+    // read, asked for or drawn; the past DHW channels follow the DHW plan.
+    // A probe mapped on an install without hot water is the user-enabled
+    // sensor DHWEntityMixin keeps unavailable.
+    const FOREIGN = "sensor.vp_dhw_temperature";
+    const temp = { device_class: "temperature", unit_of_measurement: "°C" };
+    const pts = (c, key) => {
+      const s = (c._series || []).find((x) => x.key === key);
+      return s ? s.lines.flatMap((l) => l.points) : [];
+    };
+    for (const dhw of [true, false]) {
+      for (const probe of [true, false]) {
+        for (const foreign of [false, true]) {
+          const label = `DHW ${dhw ? "present" : "absent"}, probe ${probe ? "mapped" : "absent"}, foreign ${foreign ? "present" : "absent"}`;
+          const st = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: probe });
+          if (probe && !dhw) st[HISTORY_IDS.tank] = { state: "unavailable", attributes: temp };
+          if (foreign) st[FOREIGN] = { state: "48.5", attributes: temp };
+          if (!dhw) delete st[DEFAULT_DHW];
+          const want = dhw && probe ? 49.5 : null;
+          const live = build(st, {});
+          const read = live.plan.statNumber("_dhw_temperature");
+          const liveForeign = pts(live, "dhw_temp").some((p) => p.v === 48.5);
+          check(`D12 P3-G5 matrix (${label}), live: the tank reading is ${want}, no foreign value drawn`,
+            read === want && !liveForeign, `read ${read}, foreign drawn ${liveForeign}`);
+          const e = realisticHistory(FROZEN);
+          if (foreign) e[FOREIGN] = e[HISTORY_IDS.tank].map((r) => ({ ...r, state: "48.5" }));
+          const { c, api } = await deep(e, st, -10);
+          const asked = api.calls.some((p) => p.includes(FOREIGN));
+          const pastTank = past(c, "dhw_temp", "dhw_temp");
+          const pastDhw = past(c, "dhw_slots", "dhw_power").length;
+          const ok = !asked && !pastTank.some((p) => p.v === 48.5) &&
+            (pastTank.length > 0) === (dhw && probe) && (pastDhw > 0) === dhw;
+          check(`D12 P3-G5 matrix (${label}), history: own tank past only, DHW slots only with DHW`,
+            ok, `foreign asked ${asked}, past tank ${pastTank.length}, past DHW slots ${pastDhw}`);
+        }
+      }
+    }
+  }
+}
+
+// --- D12 pass 3, P3-G5: a sensor created only with an optional part ---------
+// is read through the derivation from this card's own plan sensor, never by
+// a suffix scan (DERIVE_ONLY_SUFFIXES); the tank probe's combination matrix
+// is in the recorded-past block above.
+{
+  // The hot-water and mixing-valve advisors exist only with their part: an
+  // install without it does not read another entry's advisor as its own,
+  // and one with it reads its own beside that other entry's.
+  for (const [sfx, kind] of [["_dhw_setpoint_advisor", "dhw"], ["_valve_target_recommendation", "valve"]]) {
+    const other = { [`sensor.second_optimizer${sfx}`]: { state: "50", attributes: {} } };
+    const own = { [`sensor.heat_pump_optimizer${sfx}`]: { state: "52", attributes: {} } };
+    const without = build({ ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...other }, {}).plan;
+    const withOwn = build({ ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...other, ...own }, {}).plan;
+    check(`D12 P3-G5: the ${kind} advisor is this install's own or none`,
+      without.statEntity(sfx) === null && (withOwn.statEntity(sfx) || {}).state === "52",
+      `without: ${JSON.stringify(without.statEntity(sfx))}, with: ${(withOwn.statEntity(sfx) || {}).state}`);
+  }
+  // The other headline suffixes keep the hand-rename scan: a renamed
+  // narrative sensor is still found (the scan is refused for DERIVE_ONLY_SUFFIXES).
+  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
+  st["sensor.renamed_plan_narrative"] = { state: "fine", attributes: {} };
+  check("D12 P3-G5: a hand-renamed headline sensor is still found by the suffix scan",
+    (build(st, {}).plan.statEntity("_plan_narrative") || {}).state === "fine");
+}
+
+// --- D12 pass-3 carry D4: the plan step in progress stays in the window ------
+// The default window used to open AT now, and buildSeries drops every point
+// before the window's start, so the step that began before now vanished from
+// the chart the moment now passed its start. The window opens at the start of
+// the published step containing now; a clock on a step boundary is unchanged.
+{
+  const defaultWindow = fn("defaultWindow");
+  const fc = plan.space_plan.forecast;
+  const t3 = Date.parse(fc[3].t);
+  const STEP_MS = Date.parse(fc[1].t) - Date.parse(fc[0].t);
+  const rows = [];
+  for (const off of [0, 1, 7, 14]) {
+    const w = defaultWindow(fc, [], 24, t3 + off * 60000);
+    rows.push(`${off}min:${w.start === t3}`);
+  }
+  check("carry D4: the window opens at the start of the step containing now",
+    rows.every((r) => r.endsWith("true")), rows.join(" "));
+  const atBoundary = defaultWindow(fc, [], 24, t3 + STEP_MS);
+  check("carry D4: on the next step boundary it opens at now (null control)",
+    atBoundary.start === t3 + STEP_MS, `${atBoundary.start - t3}`);
+  const after = Date.parse(fc[fc.length - 1].t) + 2 * STEP_MS;
+  check("carry D4: a clock past every published step keeps the full-extent fallback",
+    defaultWindow(fc, [], 24, after).start === Date.parse(fc[0].t));
+  const savedDate = ctx.Date;
+  try {
+    ctx.Date = frozenDateClass(RealDate, FROZEN + 7 * 60000);
+    const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), {});
+    const drawn = (c._series || []).some((s) => s.hasData &&
+      (s.lines || []).some((l) => l.points.some((q) => q.t === FROZEN)));
+    check("carry D4: seven minutes into a step, the card still draws that step",
+      drawn && c._plot.windowStart === FROZEN, `windowStart-FROZEN ${c._plot.windowStart - FROZEN}`);
+  } finally { ctx.Date = savedDate; }
 }
 
 // --- The host stays small ---------------------------------------------------
@@ -13519,8 +13722,9 @@ check("without an indoor reading the corner now label is absent",
     // that leave the card (R10-UX-SETUP). Without a topology the page is its
     // "not published" empty state and the census's own reach check fails on
     // the setup lines. That is the check doing its job: the fixture has to
-    // render the page a source line calls from.
-    s[DEFAULT_SPACE].attributes.setup_topology = setupTopo();
+    // render the page a source line calls from. With hot water, as the plan
+    // it renders has a hot-water channel whose lane the slot menu presses.
+    s[DEFAULT_SPACE].attributes.setup_topology = setupTopo({ dhw: true });
     return s;
   };
   // The registry lookup the card makes for its own config entry; real HA
diff --git a/tests/closures.json b/tests/closures.json
index 588a34ba05..891b983adb 100644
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
@@ -3314,6 +3331,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3457,6 +3475,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3566,6 +3585,7 @@
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pump_schedule.py",
@@ -3595,6 +3615,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3628,7 +3649,8 @@
    "tests/hastub/homeassistant/util/__init__.py",
    "tests/hastub/homeassistant/util/dt.py",
    "tests/plants.py",
-   "tests/profiles.py"
+   "tests/profiles.py",
+   "tests/worker_deadlines.py"
   ],
   "tests/features_surface.py": [
    "custom_components/heatpump_optimizer/__init__.py",
@@ -3747,6 +3769,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -3901,6 +3924,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4078,6 +4102,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4274,6 +4299,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4488,6 +4514,7 @@
    "custom_components/heatpump_optimizer/translations/de.json",
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4899,6 +4926,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -4990,6 +5018,7 @@
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
@@ -5101,6 +5130,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5228,6 +5258,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5296,6 +5327,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
@@ -5426,6 +5458,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5546,6 +5579,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5589,6 +5623,7 @@
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
@@ -5700,6 +5735,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -5749,6 +5785,8 @@
    "tools/audit/seat/beatd.py",
    "tools/audit/seat/bottleneck_check.py",
    "tools/audit/seat/carry_fold.py",
+   "tools/audit/seat/churn_guard.py",
+   "tools/audit/seat/churn_guard_selftest.py",
    "tools/audit/seat/ci_critpath.py",
    "tools/audit/seat/ci_pause.py",
    "tools/audit/seat/ci_priority.py",
@@ -6187,6 +6225,7 @@
    "dev/audit/harnesses/r11_money_currency_precedence.py",
    "dev/audit/harnesses/r11_no_indoor_learners.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
+   "dev/audit/harnesses/r11_outside_hybrid_source.py",
    "dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py",
    "dev/audit/harnesses/r11_owner_criteria.py",
    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
@@ -6570,6 +6609,9 @@
    "dev/audit/rounds/round11/D11/s3/ruleset_arms.py",
    "dev/audit/rounds/round11/D11/s3/structure_arms.py",
    "dev/audit/rounds/round11/D11/s3/sync_arms.py",
+   "dev/audit/rounds/round11/D12-survey-p3/chart_parts.mjs",
+   "dev/audit/rounds/round11/D12-survey-p3/current_step.mjs",
+   "dev/audit/rounds/round11/D12-survey-p3/foreign_probe_read.mjs",
    "dev/audit/rounds/round11/D12/s1/blueprints.py",
    "dev/audit/rounds/round11/D12/s1/card_cells.mjs",
    "dev/audit/rounds/round11/D12/s1/cells.py",
@@ -7541,7 +7583,7 @@
   },
   "tests/block_duty.py": {
    "rc": 0,
-   "seconds": 36.7
+   "seconds": 17.7
   },
   "tests/boost_drift_replay.py": {
    "rc": 0,
@@ -7565,7 +7607,7 @@
   },
   "tests/cycle_lane.py": {
    "rc": 0,
-   "seconds": 58.8
+   "seconds": 64.3
   },
   "tests/debug_collect.py": {
    "rc": 0,
@@ -7577,7 +7619,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 56.1
+   "seconds": 26.0
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7601,11 +7643,11 @@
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
@@ -7633,7 +7675,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 25.3
+   "seconds": 10.1
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7645,7 +7687,7 @@
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 19.7
+   "seconds": 8.9
   },
   "tests/manual_plan.py": {
    "rc": 0,
@@ -7665,7 +7707,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 1.8
+   "seconds": 0.8
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7673,7 +7715,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1763.7
+   "seconds": 765.3
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7681,7 +7723,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 0.3
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/cycle_lane.py b/tests/cycle_lane.py
index b966efce90..f97a54604d 100644
--- a/tests/cycle_lane.py
+++ b/tests/cycle_lane.py
@@ -107,7 +107,7 @@ def _profile(frame, event, _arg):
         _C["calls"] += 1
 
 
-def _inline_run(fn, a):
+def _inline_run(fn, a, _cancelled=None):
     """Run the worker call inline. In the memory pass the solves recorded by
     the counting pass are replayed instead: tracemalloc slows a solve ~13x
     and the retained bytes concern the coordinator, not the solver."""
diff --git a/tests/entities.py b/tests/entities.py
index 1fa7a25b13..30cfe57c3b 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -17347,6 +17347,10 @@ R.check(
     _svc_entry.options.get(const.CONF_DAY_START_HOUR) == 6
     and _svc_entry.options.get(const.CONF_DAY_END_HOUR) == 21,
 )
+# Hot water on for the setpoint checks: apply_topology just turned it off, and
+# an entry with no hot water stores no hot-water key (R11-D12-apply-schedule-dhw).
+_svc_dhw_was = _svc_entry.options.get(const.CONF_DHW_ENABLED)
+_svc_entry.options[const.CONF_DHW_ENABLED] = True
 _svc_call(
     const.SERVICE_APPLY_SCHEDULE,
     {"dhw_setpoint": 52.0, "target_temperature": 20.5},
@@ -17375,6 +17379,7 @@ R.check(
 # Later checks on this entry treat an absent target as "never written".
 _svc_entry.options.pop(const.CONF_DHW_SETPOINT, None)
 _svc_entry.options.pop(const.CONF_TARGET_TEMP, None)
+_svc_entry.options[const.CONF_DHW_ENABLED] = _svc_dhw_was
 
 # R11-LATE-P1-OPTIONS: the deadband check reads the stored half of its pair the
 # way the entry's parse does. A wrong-typed stored setpoint or minimum (written
@@ -17451,8 +17456,11 @@ R.check(
 # failing at 03:00 about a ceiling it never mentioned.
 _pre_hass = FakeHass()
 _seed_prices(_pre_hass)  # #924
+# A hot-water install, as the automation implies: an entry without hot water
+# stores no hot-water key (R11-D12-apply-schedule-dhw).
 _pre_entry = FakeEntry(
-    data={**_OFFLINE_PRICES, const.CONF_WEATHER_ENTITY: "weather.home"}
+    data={**_OFFLINE_PRICES, const.CONF_WEATHER_ENTITY: "weather.home",
+          const.CONF_DHW_ENABLED: True}
 )
 _pre_entry.options = {const.CONF_TARGET_TEMP: 24.0}   # max stays at 23.0
 asyncio.run(ha_setup_entry(integration, _pre_hass, _pre_entry))
diff --git a/tests/features.py b/tests/features.py
index 500e4767fa..4620d48928 100644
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
@@ -28411,7 +28411,7 @@ _svc_check(
 # below on a spec that is genuinely malformed.
 _svc_corner_hass = FakeHass()
 _seed_prices(_svc_corner_hass)  # #924
-_svc_corner_entry = FakeEntry(data=_LC_DATA, entry_id="corner_windows")
+_svc_corner_entry = FakeEntry(data={**_LC_DATA, "dhw_enabled": True}, entry_id="corner_windows")
 _asyncio.run(_ha_setup_entry(_integ, _svc_corner_hass, _svc_corner_entry))
 _svc_corner_coord = _svc_corner_entry.runtime_data
 _svc_corner_out = _svc_call(
@@ -28662,7 +28662,7 @@ R.check(
 )
 _svc_valid_hass = FakeHass()
 _seed_prices(_svc_valid_hass)  # #924
-_svc_valid_entry = FakeEntry(data=_LC_DATA, entry_id="valid_windows")
+_svc_valid_entry = FakeEntry(data={**_LC_DATA, "dhw_enabled": True}, entry_id="valid_windows")
 _asyncio.run(_ha_setup_entry(_integ, _svc_valid_hass, _svc_valid_entry))
 _svc_out = _svc_call(
     _svc_valid_hass, "set_thermal_parameters", {"dhw_windows": "06-07"}
@@ -42913,15 +42913,15 @@ try:
     _ger_empty = _asyncio.run(
         _ger_hass.services.async_call(_DOMAIN, "apply_schedule", _ger_id))
     _ger_set = _asyncio.run(_ger_hass.services.async_call(
-        _DOMAIN, "apply_schedule", {**_ger_id, "dhw_windows": "06:00-07:00"}))
+        _DOMAIN, "apply_schedule", {**_ger_id, "day_start_hour": 6}))
 except _ET_HAE as _ger_refused:
     _ger_empty = _ger_set = _ger_refused
 R.check(
     "apply_schedule on a known, loaded entry still answers an empty call and "
     "applies a valid one (the D10-s1-51 census's null control)",
     _ger_empty == {"updated": {}, "reason": "nothing to apply"}
-    and _ger_set == {"updated": {_ger_entry.entry_id: {"dhw_windows": "06:00-07:00"}}}
-    and _ger_entry.options.get("dhw_windows") == "06:00-07:00",
+    and _ger_set == {"updated": {_ger_entry.entry_id: {"day_start_hour": 6}}}
+    and _ger_entry.options.get("day_start_hour") == 6,
     f"empty: {_ger_empty!r}; set: {_ger_set!r}",
 )
 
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
 
 
diff --git a/tests/features_model.py b/tests/features_model.py
index 34125a8cb3..d40b09bc6c 100644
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
@@ -705,6 +710,437 @@ R.check(
 )
 
 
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
@@ -1106,11 +1542,11 @@ _TR_DRIVERS = {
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
@@ -1122,6 +1558,8 @@ _TR_DRIVERS = {
         lambda r: _tr_walks[(r, "two zones, no valve")][0][4][-1], "less"),
     ("thermal_model", "ThermalModel.simulate_trajectory_batch"): (
         lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["buffer"][0][-1], "less"),
+    ("thermal_model", "_valve_two_zone_batch"): (
+        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["wood"][0][-1], "less"),
     ("optimizer", "_thermostat_demand"): (
         lambda r: _tr_opt._thermostat_demand(_tr_tm_model(r, "two zones, no valve"), _tr_state(False), 21.0,
                                              -5.0, 0.0, 0.0, 0.0, 0.25, 1.0), "more"),
diff --git a/tests/features_plan.py b/tests/features_plan.py
index ce43763087..4f6d0b89b5 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3692,6 +3692,70 @@ R.check(
     f"{_sco_box}",
 )
 
+R.section("D14-s3-02: the solve an unload cancels, and the forecast both solve builds hand the solve")
+# The fixture is this script's own: a coordinator whose refresh reaches the
+# solve, with prices and weather for 48 h from the last whole hour.
+import worker_deadlines as _uf_wd  # noqa: E402
+from heatpump_optimizer.optimizer import ForecastSeries as _UfSeries  # noqa: E402
+
+
+class _UfHass(FakeHass):
+    """Real tasks once a loop runs; the constructor's store loads are closed."""
+
+    def async_create_task(self, coro, name=None, eager_start=None):
+        try:
+            return _asyncio.get_running_loop().create_task(coro)
+        except RuntimeError:
+            coro.close()
+            return None
+
+
+def _uf_coord():
+    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C")}
+    coord = Coord(_UfHass(states), _DsFakeEntry(data={
+        "tibber_token": "x", "weather_entity": "weather.home", "heat_pump_switch_entity": "switch.heat_pump",
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))
+    coord._skip_solve_once = False
+    t0 = _sa_dt.now().replace(minute=0, second=0, microsecond=0) - timedelta(hours=1)
+    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4), "starts_at": (t0 + timedelta(hours=h)).isoformat(),
+                      "level": "NORMAL"} for h in range(48)]
+    coord._weather_forecast = [{"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
+                                "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
+    coord._solar_radiation_forecast = [0.0] * 48
+
+    async def _none():
+        return None
+
+    for name in ("_update_current_state", "_fetch_tibber_prices", "_fetch_weather_forecast",
+                 "_fetch_solar_forecast", "_async_learn_price_shape"):
+        setattr(coord, name, _none)
+    return coord
+
+
+_uf_wd.unload_mid_solve(R, _uf_coord)
+
+# ForecastArrays.series() folded the two field-by-field ForecastSeries builds:
+# the scheduled build and the what-if hand their solves the horizon's own series.
+_uf_c = _uf_coord()
+_uf_mod = sys.modules[type(_uf_c).__module__]
+_uf_now = _sa_dt.now()
+_uf_h = _uf_c._forecast_arrays(_uf_now)
+_uf_cfg, _uf_par, _uf_st = _uf_c._solve_hubs(len(_uf_h.prices), banded=False)
+_uf_builds = {
+    "live": _uf_c._solve_record(_uf_mod.plan_step_start(_uf_now), _uf_h).inputs.forecast,
+    "whatif": _uf_c._whatif_solve({}, _uf_cfg, _uf_par, _uf_st, _uf_h, _uf_now, False)[1].forecast,
+}
+_uf_names = ("prices", "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation",
+             "price_known", "pv_surplus", "price_sigma")
+_uf_bad = {k: ["type"] if not isinstance(fc, _UfSeries) else
+           [n for n in _uf_names if not np.array_equal(getattr(fc, n), getattr(_uf_h, n))]
+           + ([] if (fc.humidity is None) == (_uf_mod._humidity_with_data(_uf_h.humidity) is None) else ["humidity"])
+           for k, fc in _uf_builds.items()}
+R.check(
+    "the scheduled build and the what-if hand their solves the horizon's forecast series",
+    _uf_bad == {"live": [], "whatif": []} and len(_uf_h.prices) > 0,
+    f"mismatched fields {_uf_bad}; steps {len(_uf_h.prices)}",
+)
 
 R.section("R11-MUTPIN-battery: the virtual battery's empty-store guards and the slab ceiling's clamp")
 
diff --git a/tests/features_surface.py b/tests/features_surface.py
index ca46aa0e21..56fb949815 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -2176,6 +2176,281 @@ for _ad_label, _ad_shape in _ad_shapes.items():
             f"{_ad_label}, {'with' if _ad_with_sensors else 'without'} optional sensors", _ad_data))
 
 
+
+# ---------------------------------------------------------------------------
+# R11-MUTPIN-snapshots: the snapshot ring's edges
+# ---------------------------------------------------------------------------
+R.section("The snapshot ring's edges: ring size, the band edge, the streak filter, the restore warning (R11-MUTPIN-snapshots)")
+import logging as _ms_logging  # noqa: E402
+import math as _ms_math  # noqa: E402
+from heatpump_optimizer import snapshots as _ms  # noqa: E402
+
+_MS_T = datetime(2026, 1, 15, 7, 0, tzinfo=timezone.utc)
+
+
+def _ms_ring(older_bias=0.1):
+    """A ring holding one healthy, in-band snapshot ten days before ``_MS_T``."""
+    ring = _ms.SnapshotRing()
+    ring.take(_MS_T - timedelta(days=10), {"older": True}, {"temperature_bias": older_bias}, True)
+    return ring
+
+
+# README.md's "the last eight are kept", stated as a literal: a check reading
+# RING_SIZE follows any change to it. Weekly takes over 120 days, and a stored
+# ring of sixteen loaded back.
+_ms_weekly = _ms.SnapshotRing()
+for _ms_d in range(120):
+    if _ms_weekly.due(_MS_T + timedelta(days=_ms_d)):
+        _ms_weekly.take(_MS_T + timedelta(days=_ms_d), {"d": _ms_d}, {"temperature_bias": 0.1}, True)
+_ms_loaded = _ms.SnapshotRing.from_dict({"snapshots": _ms_weekly.snapshots * 2})
+R.check(
+    "the ring keeps the last eight weekly snapshots, taken or loaded",
+    len(_ms_weekly.snapshots) == 8 and _ms_weekly.snapshots[-1]["learners"] == {"d": 119}
+    and len(_ms_loaded.snapshots) == 8,
+    f"taken {len(_ms_weekly.snapshots)}, loaded {len(_ms_loaded.snapshots)}",
+)
+
+# The band edge: |bias| == BIAS_BAND_C is in band for the alarm, as it is for
+# best_restore's filter; one ulp above it counts, the control.
+_ms_edge, _ms_over = _ms.SnapshotRing(), _ms.SnapshotRing()
+for _ms_d in range(1, 8):
+    _ms_edge.observe_bias(_MS_T + timedelta(days=_ms_d), -_ms.BIAS_BAND_C, True)
+    _ms_over.observe_bias(_MS_T + timedelta(days=_ms_d), _ms_math.nextafter(_ms.BIAS_BAND_C, 1.0), True)
+R.check(
+    "a bias exactly on the band edge never counts toward the drift alarm; one ulp over does",
+    not _ms_edge.alarmed and _ms_edge._bias_days == 0 and _ms_over.alarmed,
+    f"edge alarmed={_ms_edge.alarmed} days={_ms_edge._bias_days}; over alarmed={_ms_over.alarmed}",
+)
+
+# Outside an alarm the streak filter is off: a streak still short of
+# BIAS_TRIP_DAYS leaves a snapshot taken inside it restorable, as the newest.
+_ms_short = _ms_ring()
+_ms_short.observe_bias(_MS_T + timedelta(days=1), 0.9, True)
+_ms_short.take(_MS_T + timedelta(days=2), {"inside": True}, {"temperature_bias": 0.3}, True)
+_ms_short.observe_bias(_MS_T + timedelta(days=2), 0.9, True)
+_ms_short_pick = (_ms_short.best_restore() or {}).get("learners")
+R.check(
+    "before the alarm raises, restore keeps a snapshot taken inside the streak",
+    not _ms_short.alarmed and _ms_short._streak_started != "" and _ms_short_pick == {"inside": True},
+    f"alarmed={_ms_short.alarmed} streak={_ms_short._streak_started!r} restore={_ms_short_pick}",
+)
+
+# The streak's first day is inside it: a snapshot taken that day carries the
+# day's drift, so during the alarm only an older one qualifies.
+_ms_first = _ms_ring()
+_ms_first.observe_bias(_MS_T + timedelta(days=1), 0.9, True)
+_ms_first.take(_MS_T + timedelta(days=1, hours=2), {"streak_day": True}, {"temperature_bias": 0.1}, True)
+for _ms_d in range(2, 2 + _ms.BIAS_TRIP_DAYS - 1):
+    _ms_first.observe_bias(_MS_T + timedelta(days=_ms_d), 0.9, True)
+_ms_first_pick = (_ms_first.best_restore() or {}).get("learners")
+R.check(
+    "during an alarm, a snapshot taken on the streak's first day is skipped for an older one",
+    _ms_first.alarmed and _ms_first.snapshots[-1]["taken_at"][:10] == _ms_first._streak_started
+    and _ms_first_pick == {"older": True},
+    f"alarmed={_ms_first.alarmed} restore={_ms_first_pick}",
+)
+
+
+class _MsSink(_ms_logging.Handler):
+    def __init__(self):
+        super().__init__(level=_ms_logging.DEBUG)
+        self.warnings = []
+
+    def emit(self, record):
+        if record.levelno >= _ms_logging.WARNING:
+            self.warnings.append(record.getMessage())
+
+
+def _ms_restore_warnings(accuracy):
+    """best_restore's warnings over a one-snapshot ring with this accuracy field."""
+    ring = _ms.SnapshotRing.from_dict({"snapshots": [{
+        "taken_at": "2026-06-01T00:00:00+00:00", "healthy": True, "alarmed_at_capture": False,
+        "accuracy": accuracy, "learners": {}}]})
+    sink, logger = _MsSink(), _ms._LOGGER
+    level = logger.level
+    logger.addHandler(sink)
+    logger.setLevel(_ms_logging.DEBUG)
+    try:
+        picked = ring.best_restore()
+    finally:
+        logger.removeHandler(sink)
+        logger.setLevel(level)
+    return picked, [m for m in sink.warnings if m.startswith("Skipping snapshot")]
+
+
+# best_restore's docstring: a malformed accuracy field is skipped WITH a
+# warning naming the snapshot; an absent one (None) is skipped silently.
+_ms_bad_pick, _ms_bad = _ms_restore_warnings("CORRUPT")
+_ms_none_pick, _ms_none = _ms_restore_warnings(None)
+R.check(
+    "restore warns once on a malformed accuracy field and never on an absent one",
+    _ms_bad_pick is None and _ms_none_pick is None
+    and len(_ms_bad) == 1 and "2026-06-01" in _ms_bad[0] and not _ms_none,
+    f"malformed warned {_ms_bad}, absent warned {_ms_none}",
+)
+
+
+# ---------------------------------------------------------------------------
+# R11-D12-apply-schedule-dhw (survey P2-G2): the what-if editor's "Save as my
+# schedule" calls apply_schedule with the hot-water windows and minimum. A
+# stored `dhw_windows` is a presence key (dhw_enabled_from_config), so on an
+# install with no hot water the save configured a tank it never had and the
+# plan heated it. The service now stores no hot-water key on such an entry;
+# the call is still validated as sent. Matrix over the DHW axis: absent by
+# presence and by the explicit switch, a tank, a combi store; the save with
+# and without windows; two entries of both kinds in one call. Null control:
+# a hot-water entry stores exactly what the call carried, as before.
+# ---------------------------------------------------------------------------
+R.section("apply_schedule on an install with no hot water (R11-D12-apply-schedule-dhw)")
+import asyncio as _as_asyncio  # noqa: E402
+
+from harness import FakeServiceCall as _AsCall  # noqa: E402
+from homeassistant.config_entries import ConfigEntryState as _AsState  # noqa: E402
+
+from heatpump_optimizer import services as _as_services  # noqa: E402
+
+_AS_BASE = {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
+            "min_temperature": 19.0, "max_temperature": 23.0}
+#: The card's save payload (WhatIfPanel.onSaveSchedule), windows at their default.
+_AS_CARD = {"day_start_hour": 6, "day_end_hour": 22, "dhw_windows": "06:00-08:30, 17:00-22:00",
+            "comfort_temp_day": 21.0, "target_temperature": 21.0, "dhw_min_temperature": 42.0}
+_AS_DAY = {k: v for k, v in _AS_CARD.items() if not k.startswith("dhw_")}
+_AS_ABSENT = {"absent by presence": {}, "absent by the switch": {"dhw_enabled": False}}
+_AS_PRESENT = {
+    "tank": {"dhw_tank_volume": 180.0},
+    "combi store": {"dhw_enabled": True, "dhw_combi_tank_enabled": True,
+                    "buffer_tank_enabled": True},
+}
+
+
+def _as_apply(entries, payload):
+    """Run the real handler over loaded entries; (response, each entry's options)."""
+    hass = FakeHass()
+    made = []
+    for i, data in enumerate(entries):
+        entry = FakeEntry(data={**_AS_BASE, **data}, entry_id=f"e{i}")
+        entry.state = _AsState.LOADED
+        hass.config_entries.entries.append(entry)
+        made.append(entry)
+    resp = _as_asyncio.run(_as_services.handle_apply_schedule(
+        hass, _AsCall("heatpump_optimizer", "apply_schedule", dict(payload))))
+    return resp, [dict(e.options) for e in made], made
+
+
+for _as_name, _as_data in _AS_ABSENT.items():
+    for _as_pname, _as_payload in (
+        ("the card's save", _AS_CARD),
+        ("non-default windows", {**_AS_CARD, "dhw_windows": "05:00-06:00"}),
+        ("a save without windows", {k: v for k, v in _AS_CARD.items() if k != "dhw_windows"}),
+    ):
+        _as_resp, (_as_opts,), (_as_entry,) = _as_apply([_as_data], _as_payload)
+        R.check(
+            f"apply_schedule, hot water {_as_name}, {_as_pname}: no hot-water key stored, "
+            "the day schedule stored, hot water still off",
+            _as_opts == _AS_DAY and _as_resp == {"updated": {"e0": _AS_DAY}}
+            and not _as_services.dhw_enabled_from_config({**_as_entry.data, **_as_entry.options}),
+            f"stored {_as_opts}, answered {_as_resp}",
+        )
+    _as_resp, (_as_opts,), _ = _as_apply([_as_data], {"dhw_windows": "06:00-08:30",
+                                                       "dhw_setpoint": 50.0})
+    R.check(
+        f"apply_schedule, hot water {_as_name}, hot-water keys only: nothing to apply, nothing stored",
+        _as_opts == {} and _as_resp == {"updated": {}, "reason": "nothing to apply"},
+        f"stored {_as_opts}, answered {_as_resp}",
+    )
+
+for _as_name, _as_data in _AS_PRESENT.items():
+    for _as_pname, _as_payload in (
+        ("the card's save", _AS_CARD),
+        ("a save without windows", {k: v for k, v in _AS_CARD.items() if k != "dhw_windows"}),
+    ):
+        _as_resp, (_as_opts,), _ = _as_apply([_as_data], _as_payload)
+        R.check(
+            f"apply_schedule, hot water as a {_as_name}, {_as_pname}: every key stored as sent "
+            "(the null control)",
+            _as_opts == _as_payload and _as_resp == {"updated": {"e0": _as_payload}},
+            f"stored {_as_opts}, answered {_as_resp}",
+        )
+
+_as_resp, (_as_with, _as_without), _ = _as_apply([_AS_PRESENT["tank"], {}], _AS_CARD)
+R.check(
+    "apply_schedule over two entries, one with hot water and one without: each stores its own",
+    _as_with == _AS_CARD and _as_without == _AS_DAY
+    and _as_resp == {"updated": {"e0": _AS_CARD, "e1": _AS_DAY}},
+    f"stored {_as_with} / {_as_without}, answered {_as_resp}",
+)
+
+# ---------------------------------------------------------------------------
+# Carry 0 of R11-D12-apply-schedule-dhw: set_thermal_parameters stored
+# `dhw_windows` or `dhw_tank_volume` on an install with no hot water, and both
+# are presence keys, so the call switched hot water on. On such an entry the
+# service now drops them, as apply_schedule drops its hot-water keys; the call
+# is still validated as sent. Matrix: hot water absent (by presence, by the
+# switch) or present (a tank, a combi store) x each key, alone and beside a
+# physics field. Null control: `house_thermal_mass` persists everywhere, and a
+# hot-water entry stores both keys as before.
+# ---------------------------------------------------------------------------
+R.section("set_thermal_parameters on an install with no hot water (carry 0)")
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _StpCoord  # noqa: E402
+
+_STP_KEYS = {"dhw_windows": "05:00-06:00", "dhw_tank_volume": 150.0}
+
+
+async def _stp_no_refresh():
+    return None
+
+
+def _stp_call(data, payload):
+    """Run the real handler over one loaded coordinator; (options, coordinator)."""
+    hass = FakeHass()
+    entry = FakeEntry(data={**_AS_BASE, **data}, entry_id="e0")
+    coord = _StpCoord(hass, entry)
+    coord.async_request_refresh = _stp_no_refresh  # the write is the subject, not the solve
+    entry.runtime_data = coord
+    entry.state = _AsState.LOADED
+    hass.config_entries.entries.append(entry)
+    _as_asyncio.run(_as_services.handle_set_thermal_params(
+        hass, _AsCall("heatpump_optimizer", "set_thermal_parameters", dict(payload))))
+    return dict(entry.options), entry
+
+
+for _stp_name, _stp_data in _AS_ABSENT.items():
+    _stp_opts, _ = _stp_call(_stp_data, {"house_thermal_mass": 12.0})
+    R.check(
+        f"set_thermal_parameters, hot water {_stp_name}, house_thermal_mass alone: stored "
+        "(the null arm)",
+        _stp_opts.get("house_thermal_mass") == 12.0, f"stored {_stp_opts}",
+    )
+    for _stp_key, _stp_val in _STP_KEYS.items():
+        for _stp_pname, _stp_payload in (
+            ("alone", {_stp_key: _stp_val}),
+            ("beside house_thermal_mass", {_stp_key: _stp_val, "house_thermal_mass": 12.0}),
+        ):
+            _stp_opts, _stp_entry = _stp_call(_stp_data, _stp_payload)
+            _stp_kept = {k: v for k, v in _stp_payload.items() if k != _stp_key}
+            R.check(
+                f"set_thermal_parameters, hot water {_stp_name}, {_stp_key} {_stp_pname}: "
+                f"{_stp_key} not stored, hot water still off",
+                _stp_key not in _stp_opts
+                and all(_stp_opts.get(k) == v for k, v in _stp_kept.items())
+                and not _as_services.dhw_enabled_from_config(
+                    {**_stp_entry.data, **_stp_entry.options}),
+                f"stored {_stp_opts}",
+            )
+
+for _stp_name, _stp_data in _AS_PRESENT.items():
+    for _stp_key, _stp_val in _STP_KEYS.items():
+        _stp_opts, _stp_entry = _stp_call(_stp_data, {_stp_key: _stp_val, "house_thermal_mass": 12.0})
+        R.check(
+            f"set_thermal_parameters, hot water as a {_stp_name}, {_stp_key}: stored as sent "
+            "(the null control)",
+            _stp_opts.get(_stp_key) == _stp_val and _stp_opts.get("house_thermal_mass") == 12.0
+            and _as_services.dhw_enabled_from_config({**_stp_entry.data, **_stp_entry.options}),
+            f"stored {_stp_opts}",
+        )
+
+
+
 R.section("R11-SEAM-product-text: a refusal carries no English text (#3798)")
 
 # A refusal reaches the user in their language only if nothing English is
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index cc1162e06d..824370906b 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.3
+# claims-for: 10.2.4
 #
-# v10.2.3: Toolchain freshness, mutation pins, review fixes. The stamp empties the list; the
+# v10.2.4: hybrid heat source, hot-water and card-chart fixes for installs without those parts, user-facing text fixes. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
@@ -829,3 +829,9 @@
 # (sv "Värmer hus+varmvatten") where it read "Heating now" ("Värmer nu");
 # no other text, attribute or stylesheet line moves. The fixtures publish no
 # External Heat Source sensor, so the external heat state renders in none.
+
+# R11-D12-apply-schedule-dhw: an install whose setup_topology says dhw false
+# draws no hot-water slot lane, so the editing chart's lane strip
+# (renderChart's laneCount) holds one lane fewer and the plot panels above it
+# re-flow taller. These two states are the ones whose topology publishes dhw
+# false under an editing chart; card_drift reports every other state identical.
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index a466efb06b..436155f96b 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,9 +62,9 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.3
+# claims-for: 10.2.4
 #
-# v10.2.3: Toolchain freshness, mutation pins, review fixes. The stamp empties the list; the
+# v10.2.4: hybrid heat source, hot-water and card-chart fixes for installs without those parts, user-facing text fixes. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 8786a90ad8..5bb9d51675 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -2278,6 +2278,12 @@ _sidA1_ROOMS = np.full(20, 20.0)
 
 def _sidA1_first_order(seed, sigma_c=0.02, cadence_min=30):
     """The production arm/step protocol on a first-order plant; returns sid.result."""
+    sid = _sidA1_run(seed, sigma_c, cadence_min)
+    return None if sid is None else sid.result
+
+
+def _sidA1_run(seed, sigma_c=0.02, cadence_min=30, gains=_sidA1_G):
+    """_sidA1_first_order's protocol, true free heat ``gains``; returns the finished sid."""
     rng = np.random.default_rng(seed)
     sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(
         settle_hours=1.0, step_hours=2.0, relax_hours=2.0, max_excursion_c=0.8,
@@ -2293,11 +2299,11 @@ def _sidA1_first_order(seed, sigma_c=0.02, cadence_min=30):
                             price_horizon=np.full(96, 0.4), learner_samples=0, max_power_kw=5.0,
                             cop=_sidA1_COP, plan_power_kw=0.0)
         q = override * _sidA1_COP if override else 0.0
-        t_ss = _sidA1_TOUT + (q + _sidA1_G) / _sidA1_UA
+        t_ss = _sidA1_TOUT + (q + gains) / _sidA1_UA
         temp_true = t_ss + (temp_true - t_ss) * np.exp(-k * cadence_min / 60.0)
         measured = temp_true + (rng.normal(0.0, sigma_c) if sigma_c else 0.0)
         now += cad
-    return sid.result
+    return sid
 
 
 def _sidA1_slab_outcome(ua, room_cap, gains):
@@ -4140,7 +4146,7 @@ def _svc_tighten(refused, caps):
     om._LOGGER.setLevel(logging.DEBUG)
     try:
         with mock.patch.object(o.model, "simulate_trajectory",
-                               lambda **kw: (None,) * 5 + (np.asarray(refused, dtype=float), None)):
+                               lambda **kw: (None,) * 5 + (np.asarray(refused, dtype=float), None, None)):
             changed = o._tighten_buffer_caps(
                 SimpleNamespace(outdoor_temps=np.full(4, -5.0), humidity=None), _SVC_STATE,
                 SimpleNamespace(power_schedule=np.full(4, 2.0)), caps, 0.25)
@@ -6378,6 +6384,319 @@ def _sidE_pins() -> dict[str, bool]:
     return {name: _sidD_safe(fn) for name, fn in table}
 
 
+# --- R11-MUTPIN-sysid
+# The sysid.py mutation sites no closure driver killed at 004f30d3f5 (mutpin drain,
+# design a15b43a7). Each check drives the production symbol at the input that separates
+# its mutant and asserts the outcome; the key in each name is the mutant's ledger anchor.
+# Tests only.
+
+
+def _sidM_predict_degenerate_plant():
+    # 7e3f92fd (both mutants): a UA or a room mass exactly at the 1e-9 floor is degenerate:
+    # (inf, inf). The mutants predict (0.32, 0.32) and (17.0, 17.0).
+    f = sysid_mod._predict_step_excursion
+    inf = (float("inf"), float("inf"))
+    return (f(20.0, 2.0, 1e-9, 10.0, 0.3, 3.0, 2.0, 2.0) == inf
+            and f(20.0, 2.0, 0.2, 1e-9, 0.3, 3.0, 2.0, 2.0) == inf
+            and math.isfinite(f(20.0, 2.0, 2e-9, 2e-9, 0.3, 3.0, 2.0, 2.0)[0]))
+
+
+def _sidM_predict_peak_covers_relax():
+    # f55b7c97: with no step heat the room only cools, so it ends furthest from the
+    # baseline: the peak is the relax end, not the step end (orig 1.307, mutant 0.667).
+    peak, final = sysid_mod._predict_step_excursion(20.0, 2.0, 0.2, 10.0, 0.3, 0.0, 2.0, 2.0)
+    step_peak, _ = sysid_mod._predict_step_excursion(20.0, 2.0, 0.2, 10.0, 0.3, 0.0, 2.0, 0.0)
+    return peak == final and final > step_peak > 0.0
+
+
+def _sidM_plant_remainder_not_integrated():
+    # ccc76a52: a phase remainder of exactly 1e-12 h is not integrated, so a 1e-12 h step
+    # predicts what no step does (1e6 kW thermal, then a 2 h relax); the `>=` mutant
+    # integrates it and moves the prediction 3e-8 K. A 1e-9 h step is integrated (null).
+    s = sysid_mod
+    house = s.HousePlant(ua=0.2, capacity=8.0, gains=0.3)
+    f = lambda step_h: s._predict_step_excursion_plant(house, 20.0, 2.0, 1e6, step_h, 2.0)  # noqa: E731
+    return f(1e-12) == f(0.0) and f(1e-9) != f(0.0)
+
+
+def _sidM_lm_rejects_flat_step():
+    # 32465940: a step that does not lower the cost is not taken. round(x, 1) is flat
+    # below 0.95, so from 0.95 - 5e-7 every candidate's cost ties: x stays put (the
+    # mutant walks to 0.9499906).
+    x0 = 0.95 - 5e-7
+    x, cost = sysid_mod._lm_solve(lambda v: np.array([round(float(v[0]), 1)]), np.array([x0]), clip=None)
+    return float(x[0]) == x0 and cost == 0.81
+
+
+def _sidM_lm_damping_floor():
+    # eb89783b: the 1e-12 damping floor keeps the barely-seen x1 of [x0^3, 1e-7 x1^3]
+    # from (1, 1) at 6.8e-4 after 60 iterations; unfloored it runs to 3.2e-7.
+    x, _ = sysid_mod._lm_solve(lambda v: np.array([v[0] ** 3, 1e-7 * v[1] ** 3]),
+                               np.array([1.0, 1.0]), max_iter=60, clip=None)
+    return float(x[1]) > 1e-4
+
+
+def _sidM_lm_tiny_step_continues():
+    # 5bc864cc: a step of exactly 1e-10 does not stop the solve. c is searched (nextafter)
+    # so that the first step of [x0 - c] from 0 is exactly 1e-10. The solve then keeps
+    # going to cost 8.9e-30. The mutant stops at 1.0e-24.
+    s = sysid_mod
+
+    def first(c):
+        return float(s._lm_solve(lambda v: np.array([v[0] - c]), np.array([0.0]), max_iter=1, clip=None)[0][0])
+
+    c = 1.01e-10
+    for _ in range(4000):
+        f = first(c)
+        if f == 1e-10:
+            break
+        c = float(np.nextafter(c, np.inf if f < 1e-10 else -np.inf))
+    else:
+        return False
+    _, cost = s._lm_solve(lambda v: np.array([v[0] - c]), np.array([0.0]), clip=None)
+    return cost < 1e-26
+
+
+def _sidM_slab_refusal_floors():
+    # f262c256 (both mutants): a UA or a room mass exactly at 1e-6 is an implausible sign;
+    # the mutants read it as out of band, or accept it. 2e-6 reaches the band check (null).
+    signs = "fit gave implausible signs"
+    a = sysid_mod._slab_refusal(1e-6, 4.0, 0.3, 8.0)
+    b = sysid_mod._slab_refusal(0.2, 1e-6, 0.3, 8.0)
+    c = sysid_mod._slab_refusal(2e-6, 4.0, 0.3, 8.0)
+    return (a is not None and a.reason == signs and b is not None and b.reason == signs
+            and c is not None and c.reason == "fitted parameters outside plausible bounds")
+
+
+def _sidM_slab_gains_band_edges():
+    # ebe7af8b CMP_BOUND (both mutants): gains exactly -0.5 and 2.0 kW are inside the band.
+    # 2.01 kW is refused by name (null control).
+    f = sysid_mod._slab_refusal
+    out = f(0.2, 2.0, 2.01, 8.0)
+    return (f(0.2, 2.0, -0.5, 8.0) is None and f(0.2, 2.0, 2.0, 8.0) is None
+            and out is not None and out.reason == "fitted gains outside plausible bounds")
+
+
+def _sidM_one_state_zero_variance():
+    # 7e1c5191 CMP_BOUND: a noise-free fit's UA variance is exactly 0, a zero half-width;
+    # the mutant reads it as non-finite (inf). s_noise 0.1 gives a finite positive one (null).
+    sol, gram, scale, design = np.array([0.02, 0.1, 0.03, 0.0]), np.eye(4), np.ones(4), np.ones((5, 4))
+    hw0 = sysid_mod._one_state_ua_halfwidth(sol, gram, scale, 0.0, design)
+    hw1 = sysid_mod._one_state_ua_halfwidth(sol, gram, scale, 0.1, design)
+    return hw0 == 0.0 and math.isfinite(hw1) and hw1 > 0.0
+
+
+def _sidM_night_hold_tie():
+    # 950dc213: a rollout whose 1 kW response is exactly 1e-12 K holds at 0 kW, as one with
+    # no response at all does. The first two _valve_drive calls (the 0 and 1 kW probes) are
+    # replaced; the rest of the night runs the real rollout. The mutant divides by 1e-12.
+    s = sysid_mod
+    real = s._valve_drive
+
+    def night(r0, r1):
+        probes = [r0, r1]
+
+        def drive(*a, **k):
+            if probes:
+                return SimpleNamespace(upper_floor_temperature=probes.pop(0))
+            return real(*a, **k)
+
+        with mock.patch.object(s, "_valve_drive", drive):
+            return s._declared_night_halfwidth(
+                s.SysIdConfig(), (0.2, 6.0), (8.0, 0.5), None, (20.0, -2.0, 0.5), 2, 1.0)
+
+    tie, flat = night(0.0, 1e-12), night(0.0, 0.0)
+    return math.isfinite(flat) and tie == flat
+
+
+def _sidM_sizer_cop_floor():
+    # 1d68a67f: the sizer floors the COP at 0.1, so a reported 0.05 sizes as 0.1 does.
+    # 200 kW at COP 0.1 is 20 kW thermal, past the A1 cell's fit; the mutant's 10 kW fits.
+    s = sysid_mod
+    house = s.HousePlant(ua=0.20, capacity=8.0, gains=0.3)
+    size = lambda cop: s.SystemIdentification(s.SysIdConfig())._size_step_power(  # noqa: E731
+        200.0, cop, 21.0, 2.0, house)
+    low, floor = size(0.05), size(0.1)
+    return floor is not None and floor < 200.0 and low == floor
+
+
+def _sidM_sizer_bound_inclusive():
+    # 3896349a (both mutants): an excursion exactly at max_excursion_c fits. The plant
+    # predictor returns (bound, bound): the full bound admits the whole power (orig 6.0);
+    # either strict mutant sizes nothing.
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig())
+    full = sid.config.max_excursion_c
+    with mock.patch.object(s, "_predict_step_excursion_plant", lambda *a, **k: (full, full)):
+        q = sid._size_step_power(6.0, 3.0, 21.0, 2.0, s.HousePlant(ua=0.20, capacity=8.0, gains=0.3))
+    return q == 6.0
+
+
+def _sidM_sizer_bisection_resolution():
+    # 508ee035: the bisection stops at a 0.01 kW thermal bracket. A predictor that fits only
+    # q <= 0.005 kW keeps lo at 0 while hi halves exactly from 0.32 to 0.01, where the
+    # sizer stops with nothing (orig None); the mutant takes one more halving and sizes 0.005.
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig())
+    inf = float("inf")
+    pred = lambda house, base, out, q, *a, **k: (0.0, 0.0) if q <= 0.005 else (inf, inf)  # noqa: E731
+    with mock.patch.object(s, "_predict_step_excursion_plant", pred):
+        q = sid._size_step_power(0.01 * 32, 1.0, 21.0, 2.0, s.HousePlant(ua=0.20, capacity=8.0, gains=0.3))
+    return q is None
+
+
+class _SidMLog(logging.Handler):
+    def __init__(self):
+        super().__init__(logging.DEBUG)
+        self.lines = []
+
+    def emit(self, record):
+        self.lines.append(record.getMessage())
+
+
+@contextlib.contextmanager
+def _sidM_captured():
+    """sysid's own logger at DEBUG, its lines collected; level and handlers restored."""
+    log, h = logging.getLogger(sysid_mod.__name__), _SidMLog()
+    level, disabled = log.level, logging.root.manager.disable
+    logging.disable(logging.NOTSET)
+    log.addHandler(h)
+    log.setLevel(logging.DEBUG)
+    try:
+        yield h.lines
+    finally:
+        log.removeHandler(h)
+        log.setLevel(level)
+        logging.disable(disabled)
+
+
+def _sidM_sizer_logs_one_state():
+    # d11be060: a sized step logs the one-state exponential's prediction beside it.
+    s = sysid_mod
+    with _sidM_captured() as lines:
+        q = s.SystemIdentification(s.SysIdConfig())._size_step_power(
+            6.0, 3.0, 21.0, 2.0, s.HousePlant(ua=0.20, capacity=8.0, gains=0.3))
+    return q is not None and any("one-state exponential predicted" in m for m in lines)
+
+
+def _sidM_excursion_bound_inclusive():
+    # 99ddf8d0: a move exactly max_excursion_c is not over it. Dyadic values, so the
+    # difference is exact: 20.5 - 20.0 against 0.5. 20.75 is over (null control).
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig(max_excursion_c=0.5))
+    sid._baseline_temp = 20.0
+    return sid._over_excursion(20.5) is False and sid._over_excursion(20.75) is True
+
+
+def _sidM_unadoptable_one_settle_row():
+    # d7b0d9bd: one settle row has no cadence to read; the default 0.25 h stands and
+    # nothing raises (the mutant reads rows[-2]: IndexError).
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig())
+    sid.samples = [s.SysIdSample(_sidB_T0, 20.0, -2.0, 0.0, s.PHASE_SETTLING)]
+    return sid._unadoptable(1.0, -2.0) is None
+
+
+def _sidM_finish_logs_completion():
+    # 9ba168ba: a completed fit logs "System identification complete" at INFO.
+    with _sidM_captured() as lines:
+        r = _sidA1_first_order(1000)
+    return (r is not None and r.completed
+            and any(m.startswith("System identification complete") for m in lines))
+
+
+def _sidM_microsecond_gap_skipped():
+    # 8ea824b2: a gap of exactly 1e-6 h (3600 us) is no second difference. The seed-1000
+    # A1 series with its 4th usable sample repeated 3600 us later fits UA within 1e-6
+    # relative of the undoubled series (orig 1.6e-7); the mutant moves it 2.1e-4.
+    sid = _sidA1_run(1000)
+    base = sid.identify()
+    s4 = sid._usable_samples()[3]
+    sid.samples.insert(sid.samples.index(s4) + 1,
+                       dataclasses.replace(s4, when=s4.when + timedelta(microseconds=3600)))
+    r = sid.identify()
+    return (base.completed and r.completed
+            and abs(r.heat_loss_kw_per_c / base.heat_loss_kw_per_c - 1.0) < 1e-6)
+
+
+def _sidM_noise_bound_tie_admitted():
+    # f030484a (`sigma2 >= x1_spread2 / 9`): a noise estimate exactly a ninth of the delta
+    # column's spread is not refused. Dyadic rooms make both sides exact, and no solve
+    # enters either. Five alternating STEP rows give three exact second differences
+    # (sigma2 = 1/6). The eight delta rows' variance is 1.3125 (21/16), so
+    # x1_spread2 / 9 = 1.3125 * 8 / 7 / 9 = 1/6 too. The mutant refuses the tie as noise.
+    # 19.75 in place of the last delta row lowers the spread, and both refuse (null). The
+    # anchor's other mutant (`sigma2 >= 0.0`) is equivalent: at sigma2 == 0 the second
+    # conjunct reads 0 > x / 9 for a variance x >= 0, false either way.
+    s = sysid_mod
+    noise = "sensor noise dominates the excursion"
+    phases = [s.PHASE_STEP] * 5 + [s.PHASE_RELAX, s.PHASE_SETTLING] * 2
+    powers = [3.0] * 5 + [0.0, 1.0] * 2
+
+    def fit(last_delta_room):
+        sid = s.SystemIdentification(s.SysIdConfig())
+        rooms = [20.0, 20.5, 20.0, 20.5, 20.0, 16.75, 19.25, last_delta_room, 20.0]
+        sid.samples = [s.SysIdSample(_sidB_T0 + timedelta(minutes=30 * i), t, 0.0, p, ph)
+                       for i, (t, p, ph) in enumerate(zip(rooms, powers, phases))]
+        return sid.identify().reason
+
+    return fit(20.0) != noise and fit(19.75) == noise
+
+
+def _sidM_drift_span_tempered():
+    # 9174794d: a four-column fit's confidence is tempered by the fitted drift's span.
+    # Seed 1000: 0.603 tempered, 0.767 under the `> 4` mutant. The anchor's other mutant
+    # (`excursion >= 1e-9`) is equivalent: survivor_triage cannot hold it beside this kill.
+    r = _sidA1_first_order(1000)
+    return r is not None and r.completed and r.confidence < 0.70
+
+
+def _sidM_heat_sink_settle_skipped():
+    # 0eeb79b8: a heat-sink house (true gains -0.1 kW, noise-free, otherwise A1's plant)
+    # fits gains clipped to 0; its unheated settle then reads a steady-state UA of exactly
+    # 0, which is no reading, and the fit completes. The `ua_ss >= 0` mutant refuses it as
+    # drift. The series is recorded directly: the A1 protocol run aborts on this house's
+    # excursion (19.548 C against a 19.7 C floor) before identify is reached.
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig(
+        settle_hours=1.0, step_hours=2.0, relax_hours=2.0,
+        gains_prior_kw=_sidA1_G, thermal_mass_prior=_sidA1_C))
+    k, temp = _sidA1_UA / _sidA1_C, _sidA1_BASE
+    plan = [(s.PHASE_SETTLING, 0.0)] * 3 + [(s.PHASE_STEP, 4.5)] * 4 + [(s.PHASE_RELAX, 0.0)] * 4
+    for i, (phase, q) in enumerate(plan):
+        sid.samples.append(s.SysIdSample(_sidA1_NOW + timedelta(minutes=30 * i), temp, _sidA1_TOUT, q, phase))
+        t_ss = _sidA1_TOUT + (q - 0.1) / _sidA1_UA
+        temp = t_ss + (temp - t_ss) * np.exp(-k * 0.5)
+    r = sid.identify()
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+def _sidM_pins() -> dict[str, bool]:
+    return {
+        "7e3f92fd degenerate one-state plant predicts inf": _money_safe(_sidM_predict_degenerate_plant),
+        "f55b7c97 one-state peak covers the relax end": _money_safe(_sidM_predict_peak_covers_relax),
+        "ccc76a52 a 1e-12 h remainder is not integrated": _money_safe(_sidM_plant_remainder_not_integrated),
+        "32465940 LM takes no step that ties the cost": _money_safe(_sidM_lm_rejects_flat_step),
+        "eb89783b LM damping floor": _money_safe(_sidM_lm_damping_floor),
+        "5bc864cc LM step of exactly 1e-10 continues": _money_safe(_sidM_lm_tiny_step_continues),
+        "f262c256 slab refusal UA and room-mass floors": _money_safe(_sidM_slab_refusal_floors),
+        "ebe7af8b slab gains band is inclusive": _money_safe(_sidM_slab_gains_band_edges),
+        "7e1c5191 zero UA variance is a zero half-width": _money_safe(_sidM_one_state_zero_variance),
+        "950dc213 a 1e-12 K night response holds at 0 kW": _money_safe(_sidM_night_hold_tie),
+        "1d68a67f sizer COP floor": _money_safe(_sidM_sizer_cop_floor),
+        "3896349a sizer bound is inclusive": _money_safe(_sidM_sizer_bound_inclusive),
+        "508ee035 sizer bisection stops at 0.01 kW": _money_safe(_sidM_sizer_bisection_resolution),
+        "d11be060 sizer logs the one-state prediction": _money_safe(_sidM_sizer_logs_one_state),
+        "99ddf8d0 excursion bound is inclusive": _money_safe(_sidM_excursion_bound_inclusive),
+        "d7b0d9bd one settle row is adoptable-unknown": _money_safe(_sidM_unadoptable_one_settle_row),
+        "9ba168ba a completed fit is logged": _money_safe(_sidM_finish_logs_completion),
+        "8ea824b2 a 1e-6 h gap is no second difference": _money_safe(_sidM_microsecond_gap_skipped),
+        "f030484a noise exactly a ninth of the spread is admitted": _money_safe(_sidM_noise_bound_tie_admitted),
+        "9174794d drift span tempers the confidence": _money_safe(_sidM_drift_span_tempered),
+        "0eeb79b8 heat-sink settle UA of 0 is skipped": _money_safe(_sidM_heat_sink_settle_skipped),
+    }
+
+
 def main() -> int:
     R = Results("Guard pins (#805 non-coordinator)")
     R.check(
@@ -6478,6 +6797,8 @@ def main() -> int:
         R.check(f"R11-D3-mutant-survivors {name}", ok)
     for name, ok in _sidE_pins().items():
         R.check(f"R11-RECUT-sysid {name}", ok)
+    for name, ok in _sidM_pins().items():
+        R.check(f"R11-MUTPIN-sysid {name}", ok)
     for name, ok in _lgm_pins().items():
         R.check(f"R11-MUTPIN-legionella {name}", ok)
     return R.close("GUARD PIN CHECKS")
diff --git a/tests/mutation_ledger/killed_by/accuracy.py/AccuracyTracker.temperature_bias.RETURN_DEL.91a21296.json b/tests/mutation_ledger/killed_by/accuracy.py/AccuracyTracker.temperature_bias.RETURN_DEL.91a21296.json
new file mode 100644
index 0000000000..e38a2c516e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/accuracy.py/AccuracyTracker.temperature_bias.RETURN_DEL.91a21296.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.temperature_bias RETURN_DEL 91a21296",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        return round(float(np.mean(pred - act)), 3)",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.active.CMP_BOUND.7f4fe02b.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.active.CMP_BOUND.7f4fe02b.json
new file mode 100644
index 0000000000..eb4c878cd0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.active.CMP_BOUND.7f4fe02b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.active CMP_BOUND 7f4fe02b",
+  "killed_by": "tests/features.py",
+  "old": "        return end is not None and utc_elapsed_seconds(end, now) > 0",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`return end is not None and utc_elapsed_seconds(end, now) >= 0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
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
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.6fd476aa.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.6fd476aa.json
new file mode 100644
index 0000000000..18155bd795
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.6fd476aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_dhw GUARD_OFF 6fd476aa",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                if warning is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user_sensors.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user_sensors.GUARD_OFF.b75e92ec.json
new file mode 100644
index 0000000000..c7f6fd4e5d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user_sensors.GUARD_OFF.b75e92ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user_sensors GUARD_OFF b75e92ec",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if user_input is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=24."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json
new file mode 100644
index 0000000000..12b9a19393
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset GUARD_OFF b7b9894a",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if saved.get(CONF_BUILDING_PRESET_ENABLED):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_absent_fallback.RETURN_DEL.c40c76be.json b/tests/mutation_ledger/killed_by/config_flow.py/_absent_fallback.RETURN_DEL.c40c76be.json
new file mode 100644
index 0000000000..bd5d76d28e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_absent_fallback.RETURN_DEL.c40c76be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_absent_fallback RETURN_DEL c40c76be",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return row.default",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_dhw_day_field_errors.GUARD_OFF.d841d0c0.json b/tests/mutation_ledger/killed_by/config_flow.py/_dhw_day_field_errors.GUARD_OFF.d841d0c0.json
new file mode 100644
index 0000000000..dd0317bc84
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_dhw_day_field_errors.GUARD_OFF.d841d0c0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_dhw_day_field_errors GUARD_OFF d841d0c0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if day_spec:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_number.GUARD_OFF.18e20562.json b/tests/mutation_ledger/killed_by/config_flow.py/_number.GUARD_OFF.18e20562.json
new file mode 100644
index 0000000000..eaf483bf6c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_number.GUARD_OFF.18e20562.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_number GUARD_OFF 18e20562",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if unit is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/const.py/topology_layout_valid.GUARD_OFF.404d2f2b.json b/tests/mutation_ledger/killed_by/const.py/topology_layout_valid.GUARD_OFF.404d2f2b.json
new file mode 100644
index 0000000000..ff3e925e96
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/const.py/topology_layout_valid.GUARD_OFF.404d2f2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/const.py:topology_layout_valid GUARD_OFF 404d2f2b",
+  "killed_by": "tests/features.py",
+  "old": "    if key == TOPOLOGY_TWO_TANK_4WAY:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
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
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_await_process.BOOLOP.6eef26a7.json b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.BOOLOP.6eef26a7.json
new file mode 100644
index 0000000000..7632a684c8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.BOOLOP.6eef26a7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_await_process BOOLOP 6eef26a7",
+  "killed_by": "tests/features.py",
+  "old": "            if _JOB_IN_WORKER is not None and _JOB_IN_WORKER[0] is cancelled:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if _JOB_IN_WORKER is not None or _JOB_IN_WORKER[0] is cancelled:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_await_process.GUARD_OFF.6eef26a7.json b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.GUARD_OFF.6eef26a7.json
new file mode 100644
index 0000000000..f7452ffdc9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.GUARD_OFF.6eef26a7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_await_process GUARD_OFF 6eef26a7",
+  "killed_by": "tests/features.py",
+  "old": "            if _JOB_IN_WORKER is not None and _JOB_IN_WORKER[0] is cancelled:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_await_process.RAISE_DEL.7456231f.json b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.RAISE_DEL.7456231f.json
new file mode 100644
index 0000000000..8003816179
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.RAISE_DEL.7456231f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_await_process RAISE_DEL 7456231f",
+  "killed_by": "tests/features.py",
+  "old": "        raise",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RAISE_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_await_process.RETURN_DEL.d16a64b1.json b/tests/mutation_ledger/killed_by/coordinator.py/_await_process.RETURN_DEL.d16a64b1.json
deleted file mode 100644
index bc9024ad62..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_await_process.RETURN_DEL.d16a64b1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_await_process RETURN_DEL d16a64b1",
-  "killed_by": "tests/features.py",
-  "old": "    return await hass.async_add_executor_job(_run_in_process, fn, args)",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.BOOLOP.15b519f7.json b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.BOOLOP.15b519f7.json
new file mode 100644
index 0000000000..f7af04375d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.BOOLOP.15b519f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_run_in_process BOOLOP 15b519f7",
+  "killed_by": "tests/deployment_shape.py",
+  "old": "                if cancelled is not None and cancelled.is_set():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if cancelled is not None or cancelled.is_set():`) took tests/deployment_shape.py from rc=0 failed=0 to rc=1 failed=18."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.BOOLOP.32278af9.json b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.BOOLOP.32278af9.json
new file mode 100644
index 0000000000..cbe89b27a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.BOOLOP.32278af9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_run_in_process BOOLOP 32278af9",
+  "killed_by": "tests/deployment_shape.py",
+  "old": "                    killed = cancelled is not None and cancelled.is_set()",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`killed = cancelled is not None or cancelled.is_set()`) took tests/deployment_shape.py from rc=0 failed=0 to rc=1 failed=18."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.GUARD_OFF.15b519f7.json b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.GUARD_OFF.15b519f7.json
new file mode 100644
index 0000000000..a18f36da1e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.GUARD_OFF.15b519f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_run_in_process GUARD_OFF 15b519f7",
+  "killed_by": "tests/features.py",
+  "old": "                if cancelled is not None and cancelled.is_set():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.GUARD_OFF.ab814ff1.json b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.GUARD_OFF.ab814ff1.json
new file mode 100644
index 0000000000..b8c70630ef
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_run_in_process.GUARD_OFF.ab814ff1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_run_in_process GUARD_OFF ab814ff1",
+  "killed_by": "tests/features.py",
+  "old": "            if killed:  # the cancel's kill landed after the reply: the transport arm reaps it",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # the cancel's kill landed after the reply: the transport arm reaps it`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_draws.py/@module.CONST.b3d87b3d.json b/tests/mutation_ledger/killed_by/dhw_draws.py/@module.CONST.b3d87b3d.json
new file mode 100644
index 0000000000..09e186c3dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_draws.py/@module.CONST.b3d87b3d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_draws.py:<module> CONST b3d87b3d",
+  "killed_by": "tests/features.py",
+  "old": "MAX_EVENTS_PER_WINDOW = 40",
+  "reason": "Recorded by `mutation_table.py --drain`: CONST (`MAX_EVENTS_PER_WINDOW = 80`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.355fcbc3.json b/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.355fcbc3.json
new file mode 100644
index 0000000000..b96d37c449
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.RETURN_DEL.355fcbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/disinfection.py:DisinfectionSwitch.turn_on RETURN_DEL 355fcbc3",
+  "killed_by": "tests/features.py",
+  "old": "        return True",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/_finite.GUARD_OFF.32e32c10.json b/tests/mutation_ledger/killed_by/entity.py/_finite.GUARD_OFF.32e32c10.json
new file mode 100644
index 0000000000..61ae3731c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/_finite.GUARD_OFF.32e32c10.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:_finite GUARD_OFF 32e32c10",
+  "killed_by": "tests/entities.py",
+  "old": "    if isinstance(value, np.ndarray):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.RETURN_DEL.a774c5c5.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.RETURN_DEL.a774c5c5.json
new file mode 100644
index 0000000000..005613574f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.RETURN_DEL.a774c5c5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_activation RETURN_DEL a774c5c5",
+  "killed_by": "tests/features.py",
+  "old": "            return self.state",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/freq_control.py/FrequencyWatchdog.note_report.CMP_BOUND.a49e54c6.json b/tests/mutation_ledger/killed_by/freq_control.py/FrequencyWatchdog.note_report.CMP_BOUND.a49e54c6.json
new file mode 100644
index 0000000000..8b5819dc93
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/freq_control.py/FrequencyWatchdog.note_report.CMP_BOUND.a49e54c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/freq_control.py:FrequencyWatchdog.note_report CMP_BOUND a49e54c6",
+  "killed_by": "tests/features.py",
+  "old": "        if self.strikes >= FREQ_WATCHDOG_TICKS:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if self.strikes > FREQ_WATCHDOG_TICKS:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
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
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/_slots_to_payload.GUARD_OFF.242aa734.json b/tests/mutation_ledger/killed_by/manual_plan.py/_slots_to_payload.GUARD_OFF.242aa734.json
new file mode 100644
index 0000000000..ce493e9e1c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/_slots_to_payload.GUARD_OFF.242aa734.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:_slots_to_payload GUARD_OFF 242aa734",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if slots is None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/modbus_prefill.py/infer.RETURN_DEL.703a0cfe.json b/tests/mutation_ledger/killed_by/modbus_prefill.py/infer.RETURN_DEL.703a0cfe.json
new file mode 100644
index 0000000000..caf9d259e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/modbus_prefill.py/infer.RETURN_DEL.703a0cfe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/modbus_prefill.py:infer RETURN_DEL 703a0cfe",
+  "killed_by": "tests/features_surface.py",
+  "old": "    return suggestions",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.65c77e76.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.65c77e76.json
new file mode 100644
index 0000000000..475f107ff3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pin_on_power.CLAMP_DROP.65c77e76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pin_on_power CLAMP_DROP 65c77e76",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return min(floor, upper)",
+  "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`return (floor)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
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
diff --git a/tests/mutation_ledger/killed_by/services.py/_hot_water_kept.GUARD_OFF.426478d7.json b/tests/mutation_ledger/killed_by/services.py/_hot_water_kept.GUARD_OFF.426478d7.json
new file mode 100644
index 0000000000..b668b596a1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_hot_water_kept.GUARD_OFF.426478d7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_hot_water_kept GUARD_OFF 426478d7",
+  "killed_by": "tests/features.py",
+  "old": "    if dhw_enabled_from_config(stored):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/_hot_water_kept.RETURN_DEL.3c5a6b0c.json b/tests/mutation_ledger/killed_by/services.py/_hot_water_kept.RETURN_DEL.3c5a6b0c.json
new file mode 100644
index 0000000000..4e7740ae3e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_hot_water_kept.RETURN_DEL.3c5a6b0c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_hot_water_kept RETURN_DEL 3c5a6b0c",
+  "killed_by": "tests/features.py",
+  "old": "    return {k: v for k, v in updates.items() if k not in hot_water_keys}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.28a26c5d.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.28a26c5d.json
new file mode 100644
index 0000000000..221a93268a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.28a26c5d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_schedule GUARD_OFF 28a26c5d",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if not own:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.e47f4a01.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.e47f4a01.json
new file mode 100644
index 0000000000..d8c592d5a4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.e47f4a01.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_schedule GUARD_OFF e47f4a01",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not updated:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/@module.CONST.ad6e2476.json b/tests/mutation_ledger/killed_by/snapshots.py/@module.CONST.ad6e2476.json
new file mode 100644
index 0000000000..9dcd9a8d80
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/@module.CONST.ad6e2476.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:<module> CONST ad6e2476",
+  "killed_by": "tests/features_surface.py",
+  "old": "RING_SIZE = 8",
+  "reason": "Recorded by `mutant_run.py --spec` with `python3 tests/features_surface.py` at 02163db814: CONST (`RING_SIZE = 16`) KILLED, its NULL SURVIVED, failing the check 'the ring keeps the last eight weekly snapshots, taken or loaded'; the same spec at merge base 8a9c9a5e5 SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.BOOLOP.f70f59c9.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.BOOLOP.f70f59c9.json
new file mode 100644
index 0000000000..8305a919e2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.BOOLOP.f70f59c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.best_restore BOOLOP f70f59c9",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if self.alarmed and self._streak_started:",
+  "reason": "Recorded by `mutant_run.py --spec` with `python3 tests/features_surface.py` at 02163db814: BOOLOP (`if self.alarmed or self._streak_started:`) KILLED, its NULL SURVIVED, failing the check 'before the alarm raises, restore keeps a snapshot taken inside the streak'; the same spec at merge base 8a9c9a5e5 SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.CMP_BOUND.c2b4c0a7.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.CMP_BOUND.c2b4c0a7.json
new file mode 100644
index 0000000000..848ba8eb40
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.CMP_BOUND.c2b4c0a7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.best_restore CMP_BOUND c2b4c0a7",
+  "killed_by": "tests/features_surface.py",
+  "old": "                if not taken_day or taken_day >= self._streak_started:",
+  "reason": "Recorded by `mutant_run.py --spec` with `python3 tests/features_surface.py` at 02163db814: CMP_BOUND (`if not taken_day or taken_day > self._streak_started:`) KILLED, its NULL SURVIVED, failing the check 'during an alarm, a snapshot taken on the streak's first day is skipped for an older one'; the same spec at merge base 8a9c9a5e5 SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.GUARD_OFF.d44ac013.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.GUARD_OFF.d44ac013.json
new file mode 100644
index 0000000000..45ab58c8ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.GUARD_OFF.d44ac013.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.best_restore GUARD_OFF d44ac013",
+  "killed_by": "tests/features_surface.py",
+  "old": "                if accuracy is not None:",
+  "reason": "Recorded by `mutant_run.py --spec` with `python3 tests/features_surface.py` at 02163db814: GUARD_OFF (`if False:`) KILLED, its NULL SURVIVED, failing the check 'restore warns once on a malformed accuracy field and never on an absent one'; the same spec at merge base 8a9c9a5e5 SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.RETURN_DEL.d7923b87.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.RETURN_DEL.d7923b87.json
new file mode 100644
index 0000000000..16758f06c5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.best_restore.RETURN_DEL.d7923b87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.best_restore RETURN_DEL d7923b87",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return None",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.CMP_BOUND.c96c879e.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.CMP_BOUND.c96c879e.json
new file mode 100644
index 0000000000..211a8aafbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.CMP_BOUND.c96c879e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias CMP_BOUND c96c879e",
+  "killed_by": "tests/features_surface.py",
+  "old": "            and abs(float(bias)) > BIAS_BAND_C",
+  "reason": "Recorded by `mutant_run.py --spec` with `python3 tests/features_surface.py` at 02163db814: CMP_BOUND (`and abs(float(bias)) >= BIAS_BAND_C`) KILLED, its NULL SURVIVED, failing the check 'a bias exactly on the band edge never counts toward the drift alarm; one ulp over does'; the same spec at merge base 8a9c9a5e5 SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.GUARD_OFF.dae67f9d.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.GUARD_OFF.dae67f9d.json
new file mode 100644
index 0000000000..d7b350371d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.GUARD_OFF.dae67f9d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias GUARD_OFF dae67f9d",
+  "killed_by": "tests/features.py",
+  "old": "        if not out_of_band:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.RETURN_DEL.96c9f042.json b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.RETURN_DEL.96c9f042.json
new file mode 100644
index 0000000000..3d70f2c966
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/snapshots.py/SnapshotRing.observe_bias.RETURN_DEL.96c9f042.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias RETURN_DEL 96c9f042",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return False",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.9ba168ba.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.9ba168ba.json
new file mode 100644
index 0000000000..2c774b2edd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.9ba168ba.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._finish GUARD_OFF 9ba168ba",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self.result.completed:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): GUARD_OFF (`if False:`) fails the `R11-MUTPIN-sysid 9ba168ba` check of tests/guard_pins.py, which requires a completed seed-1000 A1 fit to log \"System identification complete\" at INFO; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._over_excursion.CMP_BOUND.99ddf8d0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._over_excursion.CMP_BOUND.99ddf8d0.json
new file mode 100644
index 0000000000..e871ea5c36
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._over_excursion.CMP_BOUND.99ddf8d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._over_excursion CMP_BOUND 99ddf8d0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and abs(room_temp - base) > self.config.max_excursion_c",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`>= self.config.max_excursion_c`) fails the `R11-MUTPIN-sysid 99ddf8d0` check of tests/guard_pins.py, which requires a move of exactly max_excursion_c (dyadic 20.5 - 20.0 against 0.5) not to be over it; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.CLAMP_DROP.1d68a67f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.CLAMP_DROP.1d68a67f.json
new file mode 100644
index 0000000000..031bd61bff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.CLAMP_DROP.1d68a67f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power CLAMP_DROP 1d68a67f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        cop = max(cop, 0.1)",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CLAMP_DROP (`cop = (cop)`) fails the `R11-MUTPIN-sysid 1d68a67f` check of tests/guard_pins.py, which requires a reported COP of 0.05 to size as 0.1 does (200 kW, the A1 cell); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.CMP_BOUND.508ee035.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.CMP_BOUND.508ee035.json
new file mode 100644
index 0000000000..4db3db7901
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.CMP_BOUND.508ee035.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power CMP_BOUND 508ee035",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                while hi - lo > 0.01:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`while hi - lo >= 0.01:`) fails the `R11-MUTPIN-sysid 508ee035` check of tests/guard_pins.py, which requires the bisection to stop at an exact 0.01 kW bracket (predictor patched to fit only q <= 0.005 from 0.32): orig None, mutant 0.005; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.d11be060.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.d11be060.json
new file mode 100644
index 0000000000..e8c96e0836
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.d11be060.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power GUARD_OFF d11be060",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if best is not None:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): GUARD_OFF (`if False:`) fails the `R11-MUTPIN-sysid d11be060` check of tests/guard_pins.py, which requires a sized step to log the one-state prediction at DEBUG; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.fits.CMP_BOUND.3896349a.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.fits.CMP_BOUND.3896349a.json
new file mode 100644
index 0000000000..de22d0eb4a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.fits.CMP_BOUND.3896349a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power.fits CMP_BOUND 3896349a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return peak <= bound and final <= bound",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): both CMP_BOUND mutants (`peak < bound`, `final < bound`) fails the `R11-MUTPIN-sysid 3896349a` check of tests/guard_pins.py, which requires a predicted (bound, bound) excursion (predictor patched to max_excursion_c) to admit the full 6.0 kW; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.d7b0d9bd.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.d7b0d9bd.json
new file mode 100644
index 0000000000..62286e191b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.d7b0d9bd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND d7b0d9bd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        dt = utc_elapsed_seconds(rows[-1].when, rows[-2].when) / 3600.0 if len(rows) > 1 else 0.25",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`if len(rows) >= 1`) fails the `R11-MUTPIN-sysid d7b0d9bd` check of tests/guard_pins.py, which requires one settle row to return None without raising (mutant: IndexError on rows[-2]); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.0eeb79b8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.0eeb79b8.json
new file mode 100644
index 0000000000..794fa72e8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.0eeb79b8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 0eeb79b8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    if ua_ss > 0.0 and abs(ua_ss - ua) / ua > 0.10:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): the CMP_BOUND mutant `ua_ss >= 0.0` fails the `R11-MUTPIN-sysid 0eeb79b8` check of tests/guard_pins.py, which requires a noise-free heat-sink house (true gains -0.1 kW, fitted gains clipped to 0, so an unheated settle reads ua_ss = 0) to complete; the mutant refuses it as drift. NULL mutant survived. The anchor's other CMP_BOUND mutant, `abs(ua_ss - ua) / ua >= 0.10`, differs only where that ratio is exactly 0.10. Measured: on an A1-plant series whose last settle power p moves the outcome, bisecting p to adjacent floats (3.6959430403294373 completes, ...378 refuses) and walking 1500 ulps either side, the original and the mutant agree at all 3000 inputs, so the ratio steps over 0.10 and the tie is not computed. No check kills it, so a per-site re-drive of that mutant does not reproduce this pin; the ledger holds one disposition per anchor (Carry: R11-MUTATION-SURVIVOR-ROUTING)."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8ea824b2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8ea824b2.json
new file mode 100644
index 0000000000..bd6604513f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8ea824b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 8ea824b2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if h_prev <= 1e-6:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`if h_prev < 1e-6:`) fails the `R11-MUTPIN-sysid 8ea824b2` check of tests/guard_pins.py, which requires a sample repeated exactly 3600 us (1e-6 h) later to move the seed-1000 A1 UA by under 1e-6 relative (orig 1.6e-7, mutant 2.1e-4); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9174794d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9174794d.json
new file mode 100644
index 0000000000..2e1683b333
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9174794d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 9174794d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4 and excursion > 1e-9:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): the CMP_BOUND mutant `a.shape[1] > 4` fails the `R11-MUTPIN-sysid 9174794d` check of tests/guard_pins.py, which requires the seed-1000 A1 fit's confidence to be drift-span tempered below 0.70 (orig 0.603, mutant 0.767); NULL mutant survived. The anchor's other CMP_BOUND mutant, `excursion >= 1e-9`, differs only where a fit's delta-column range less its fitted drift ramp is exactly 1e-9 K, a float of solved quantities; no input constructing it was found, and none was searched for (the 036bc6d8 walk measured a solved coefficient stepping a median 4.5e7 ulps of its bound per input ulp). No check kills it, so a per-site re-drive of that mutant does not reproduce this pin; the ledger holds one disposition per anchor (Carry: R11-MUTATION-SURVIVOR-ROUTING)."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.f030484a.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.f030484a.json
new file mode 100644
index 0000000000..85139365e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.f030484a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND f030484a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if sigma2 > 0.0 and sigma2 > x1_spread2 / 9.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): the CMP_BOUND mutant `sigma2 >= x1_spread2 / 9.0` fails the `R11-MUTPIN-sysid f030484a` check of tests/guard_pins.py, which builds the exact tie from dyadic rooms (sigma2 = x1_spread2 / 9 = 1/6, no solve on either side) and requires it not to be refused as noise; NULL mutant survived. The anchor's other CMP_BOUND mutant, `sigma2 >= 0.0`, is equivalent: it differs only at sigma2 == 0, where the second conjunct reads 0 > x1_spread2 / 9 for a variance times n/(n-1) >= 0, false under both (NaN compares false under both). No check kills it, so a per-site re-drive of that mutant does not reproduce this pin; the ledger holds one disposition per anchor (Carry: R11-MUTATION-SURVIVOR-ROUTING)."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.036bc6d8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.036bc6d8.json
new file mode 100644
index 0000000000..85a41d861f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.036bc6d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 036bc6d8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if one_over_c <= 1e-6 or ua_over_c <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.d2773033.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.d2773033.json
new file mode 100644
index 0000000000..4bfbdda51a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.d2773033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF d2773033",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.e0931a59.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.e0931a59.json
new file mode 100644
index 0000000000..2554a93986
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.e0931a59.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF e0931a59",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_declared_night_halfwidth.CMP_BOUND.950dc213.json b/tests/mutation_ledger/killed_by/sysid.py/_declared_night_halfwidth.CMP_BOUND.950dc213.json
new file mode 100644
index 0000000000..935b37e9fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_declared_night_halfwidth.CMP_BOUND.950dc213.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_declared_night_halfwidth CMP_BOUND 950dc213",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    hold = (baseline - r0) / (r1 - r0) if abs(r1 - r0) > 1e-12 else 0.0",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`abs(r1 - r0) >= 1e-12`) fails the `R11-MUTPIN-sysid 950dc213` check of tests/guard_pins.py, which requires a 1e-12 K response of the first two _valve_drive probes (patched) to hold at 0 kW, the night equal to a flat response (the mutant divides by 1e-12); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.eb89783b.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.eb89783b.json
new file mode 100644
index 0000000000..df6c49891f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.eb89783b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CLAMP_DROP eb89783b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                damping = max(damping * 0.3, 1e-12)",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CLAMP_DROP (`damping = (damping * 0.3)`) fails the `R11-MUTPIN-sysid eb89783b` check of tests/guard_pins.py, which requires the barely-seen x1 of [x0^3, 1e-7 x1^3] to stay above 1e-4 after 60 iterations (orig 6.8e-4, mutant 3.2e-7); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.32465940.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.32465940.json
new file mode 100644
index 0000000000..f3b52d317f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.32465940.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CMP_BOUND 32465940",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if np.isfinite(next_cost) and next_cost < cost:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`next_cost <= cost`) fails the `R11-MUTPIN-sysid 32465940` check of tests/guard_pins.py, which requires a tied-cost step on the flat residual round(x, 1) from 0.95 - 5e-7 to be refused (mutant walks to 0.9499906); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.5bc864cc.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.5bc864cc.json
new file mode 100644
index 0000000000..b4e24e00ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.5bc864cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CMP_BOUND 5bc864cc",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not accepted or float(np.max(np.abs(delta))) < 1e-10:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`... <= 1e-10:`) fails the `R11-MUTPIN-sysid 5bc864cc` check of tests/guard_pins.py, which requires a first step of exactly 1e-10 (c found by nextafter search) not to stop the solve (orig cost 8.9e-30, mutant 1.0e-24, bar 1e-26); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.7e1c5191.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.7e1c5191.json
new file mode 100644
index 0000000000..be86ef8951
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.7e1c5191.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth CMP_BOUND 7e1c5191",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not np.isfinite(var_ua) or var_ua < 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`var_ua <= 0.0`) fails the `R11-MUTPIN-sysid 7e1c5191` check of tests/guard_pins.py, which requires a zero UA variance (s_noise 0) to give a 0.0 half-width (mutant inf); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion.CLAMP_DROP.f55b7c97.json b/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion.CLAMP_DROP.f55b7c97.json
new file mode 100644
index 0000000000..ef43831378
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion.CLAMP_DROP.f55b7c97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_predict_step_excursion CLAMP_DROP f55b7c97",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    peak = max(abs(after_step - baseline), abs(after_relax - baseline))",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CLAMP_DROP (`peak = (abs(after_step - baseline))`) fails the `R11-MUTPIN-sysid f55b7c97` check of tests/guard_pins.py, which requires the peak of an unheated step to be the relax end (orig 1.307 K, mutant 0.667 K); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion.CMP_BOUND.7e3f92fd.json b/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion.CMP_BOUND.7e3f92fd.json
new file mode 100644
index 0000000000..0f5f61d876
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion.CMP_BOUND.7e3f92fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_predict_step_excursion CMP_BOUND 7e3f92fd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if ua <= 1e-9 or capacity <= 1e-9:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): both CMP_BOUND mutants (`ua < 1e-9`, `capacity < 1e-9`) fails the `R11-MUTPIN-sysid 7e3f92fd` check of tests/guard_pins.py, which requires (inf, inf) for a UA and for a room mass exactly at 1e-9 (mutants: (0.32, 0.32), (17.0, 17.0)); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion_plant.CMP_BOUND.ccc76a52.json b/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion_plant.CMP_BOUND.ccc76a52.json
new file mode 100644
index 0000000000..07a9f71e0b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_predict_step_excursion_plant.CMP_BOUND.ccc76a52.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_predict_step_excursion_plant CMP_BOUND ccc76a52",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        while remaining > 1e-12:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): CMP_BOUND (`while remaining >= 1e-12:`) fails the `R11-MUTPIN-sysid ccc76a52` check of tests/guard_pins.py, which requires a 1e-12 h step at 1e6 kW to predict exactly what no step does (the mutant integrates it: 3e-8 K); NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ebe7af8b.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ebe7af8b.json
new file mode 100644
index 0000000000..c9437ae471
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ebe7af8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND ebe7af8b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (-0.5 <= gains_kw <= 2.0):",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): both CMP_BOUND mutants (`-0.5 < gains_kw`, `gains_kw < 2.0`) fails the `R11-MUTPIN-sysid ebe7af8b` check of tests/guard_pins.py, which requires gains of exactly -0.5 and 2.0 kW to be accepted; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.f262c256.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.f262c256.json
new file mode 100644
index 0000000000..27a525ea6b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.f262c256.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND f262c256",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if ua <= 1e-6 or room_cap <= 1e-6:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-sysid): both CMP_BOUND mutants (`ua < 1e-6`, `room_cap < 1e-6`) fails the `R11-MUTPIN-sysid f262c256` check of tests/guard_pins.py, which requires a UA and a room mass exactly at 1e-6 to be refused as implausible signs; NULL mutant survived."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ebe7af8b.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ebe7af8b.json
new file mode 100644
index 0000000000..c104d6dced
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ebe7af8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal GUARD_OFF ebe7af8b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (-0.5 <= gains_kw <= 2.0):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.GUARD_OFF.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.GUARD_OFF.72abb7dd.json
new file mode 100644
index 0000000000..80a969b597
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.GUARD_OFF.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_tau_fast GUARD_OFF 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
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
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json
new file mode 100644
index 0000000000..3be2dbfecf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.75061fb1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 75061fb1",
+  "killed_by": "tests/features.py",
+  "old": "        if not two_tank:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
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
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/night_advice.RETURN_DEL.b07efa94.json b/tests/mutation_ledger/killed_by/wood_fuel.py/night_advice.RETURN_DEL.b07efa94.json
new file mode 100644
index 0000000000..33ad1a848b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/night_advice.RETURN_DEL.b07efa94.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:night_advice RETURN_DEL b07efa94",
+  "killed_by": "tests/wood_advisor.py",
+  "old": "    return {\"action\": \"none\", \"text\": \"\", \"when\": None, \"reason\": \"\"}",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/wood_advisor.py from rc=0 failed=0 to rc=1 failed=1."
+}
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
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.BOOLOP.e0931a59.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.BOOLOP.e0931a59.json
new file mode 100644
index 0000000000..7b69f047dc
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.BOOLOP.e0931a59.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify BOOLOP e0931a59",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:",
+  "reason": "Equivalent (BOOLOP `drift_c_per_h is not None or a.shape[1] >= 4`). drift_c_per_h is not None exactly when the main path ran: it sets drift from solution[3] whenever the solution has 4 entries, which is always when a has 4 columns; the fallback sets drift to None and narrows a to 2 columns. The two operands are therefore equal, and `and` and `or` agree (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CLAMP_DROP.6d84603f.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CLAMP_DROP.6d84603f.json
new file mode 100644
index 0000000000..0540c45e1b
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CLAMP_DROP.6d84603f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 6d84603f",
+  "old": "            dof = max(len(rows) - n_cols, 1)",
+  "reason": "Equivalent (CLAMP_DROP of `dof = max(len(rows) - n_cols, 1)`). identify refuses fewer than 5 rows (`not enough usable intervals`) before this line, and every row has 4 entries, so n_cols is 4 and len(rows) - n_cols >= 1: the max never binds (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CLAMP_DROP.79ab3a2f.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CLAMP_DROP.79ab3a2f.json
new file mode 100644
index 0000000000..e9aed9c9eb
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CLAMP_DROP.79ab3a2f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 79ab3a2f",
+  "old": "        x1_spread2 = float(np.var(a[:, 0])) * n_rows / max(n_rows - 1.0, 1.0)",
+  "reason": "Equivalent (CLAMP_DROP of `max(n_rows - 1.0, 1.0)`). n_rows is len(rows) >= 5 here (the 5-row refusal precedes it), so n_rows - 1.0 >= 4.0 and the max never binds (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.036bc6d8.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.036bc6d8.json
new file mode 100644
index 0000000000..77f00bf9f4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.036bc6d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 036bc6d8",
+  "old": "        if one_over_c <= 1e-6 or ua_over_c <= 1e-6:",
+  "reason": "Equivalent on every float input reached (both CMP_BOUND mutants, `one_over_c < 1e-6` and `ua_over_c < 1e-6`). They differ only where a coefficient solved by np.linalg.solve and unscaled by col_scale is exactly 1e-6; there the original refuses as implausible signs and the mutant later as out of band, so the tie would be observable if computed. Measured: on a noise-free series with UA/C near 1e-6, walking one room reading 3000 ulps upward crosses the bound (both refusals seen) with 0 inputs where original and mutants disagree, and a 400-ulp walk shows the solved UA/C moving a median 4.5e7 ulps of 1e-6 per input ulp (range -6.7e8 to 9.5e8), so the solve steps over the bound and the tie is not computed; any input that did land on it would be specific to one BLAS kernel's rounding (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.b175344d.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.b175344d.json
new file mode 100644
index 0000000000..c3ec4f26c0
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.b175344d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND b175344d",
+  "old": "        if solution.shape[0] >= 3:",
+  "reason": "Equivalent (CMP_BOUND `solution.shape[0] > 3`). The solution has 4 entries on the main path (n_cols is 4) and 2 on the two-column fallback (`a[:, :2]`), never 3, so `>= 3` and `> 3` agree on every reachable shape (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.e3918152.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.e3918152.json
new file mode 100644
index 0000000000..73a2c03579
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.identify.CMP_BOUND.e3918152.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e3918152",
+  "old": "        if sigma2 > 0.0:",
+  "reason": "Equivalent (CMP_BOUND `if sigma2 >= 0.0:`). The two differ only at sigma2 == 0.0, where the mutant subtracts n_rows * 0.0 / col_scale[0]**2 == 0.0 from gram[0, 0] and 0.0 * sum(1/dts) / col_scale[0] == 0.0 from rhs[0] (dts > 1e-3 and col_scale >= 1e-12, so both products are finite zeros); x - 0.0 == x. A NaN sigma2 fails both comparisons (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.step.RETURN_DEL.440ee7e3~3.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.step.RETURN_DEL.440ee7e3~3.json
new file mode 100644
index 0000000000..15f1d385c1
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification.step.RETURN_DEL.440ee7e3~3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.step RETURN_DEL 440ee7e3#3",
+  "old": "            return None",
+  "reason": "Equivalent (RETURN_DEL of the `return None` after the step/relax over-excursion abort). The line is reached only in PHASE_STEP or PHASE_RELAX (an inactive fit returned at the top, ARMED became SETTLING, SETTLING returned), where `abort` is active and sets PHASE_ABORTED. With the return deleted, execution skips the `phase == PHASE_STEP` and `phase == PHASE_RELAX` branches and reaches step()'s own final `return None`: same return value, same state, no side effect between (R11-MUTPIN-sysid, design a15b43a7).",
+  "verdict": "equivalent"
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
index 040386177d..87b1a108fe 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -24,6 +24,11 @@
     "old": "    if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/away.py:_apply_return CMP_BOUND a4138d66": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if hours_left <= recovery_hours + RECOVERY_MARGIN_HOURS:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/away.py:_holiday_span BOOLOP db3d0dd6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if end.time() == datetime.min.time() and end > start:",
@@ -54,6 +59,11 @@
     "old": "    return None",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/away.py:resolve GUARD_OFF a98a7246": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if return_time is None:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/away.py:resolve RETURN_DEL 874a6461": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        return state",
@@ -64,6 +74,11 @@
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
@@ -94,6 +109,11 @@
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
@@ -104,6 +124,21 @@
     "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if fitted_high is not None and number_value > fitted_high:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 994e9389": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if fitted_low is not None and number_value < fitted_low:",
+    "run": "47803733511"
+  },
+  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit GUARD_OFF 26d4c6be": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if low is None and high is None:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL ccab1713": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            return \"cannot_connect\"",
@@ -119,6 +154,11 @@
     "old": "    if area <= 0.0 or capacity <= 0.0:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CLAMP_DROP 38072755": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        dt_h = max(ctx._opt_config.time_step_minutes, 1.0) / 60.0",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CMP_BOUND 789d92ca": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if damp <= 1e-9:",
@@ -154,6 +194,11 @@
     "old": "        if not trajectory:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_lead_predictions GUARD_OFF 43fd1c3a": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if not trajectory:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF 6deb0603": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if modelled_cop <= 0.1:",
@@ -169,6 +214,16 @@
     "old": "        if not entity_id:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._predicted_next_room_temp CLAMP_DROP 30397d3b": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        idx = min(steps, len(trajectory) - 1)",
+    "run": "47803733511"
+  },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_measured_production GUARD_OFF 84888766": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if not entity_id:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command CLAMP_DROP f237d800": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)",
@@ -189,11 +244,21 @@
     "old": "        if worst_margin_c <= 0.0:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/curve_learning.py:CurveLearner.record_day CMP_BOUND 6308b707": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if worst_margin_c < COMFORT_MARGIN_C:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/defrost.py:<module> CONST 589096c2": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "DEFROST_DUTY_MAX = 0.30",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/defrost.py:DefrostWindow._accrue CMP_BOUND 81049507": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "            if delta is not None and delta > 0:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/defrost.py:_interp_position CMP_BOUND 21c73b80": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if value < centers[i + 1]:",
@@ -219,6 +284,11 @@
     "old": "            if observed < self.cooling_rate",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics RETURN_DEL d7923b87": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        return None",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_usage GUARD_OFF be57bd74": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if weekend:",
@@ -239,6 +309,11 @@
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
@@ -254,11 +329,21 @@
     "old": "                need = (need + drawn - gain - rise) / max(decay, 1e-6)",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND 8496f2c5": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if c_dhw > 0.0 and legionella_step is not None and n_steps > 0 and (",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND dfc0f176": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "            and n_steps > 0",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND e14c5dd0": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "            and interval_hours > 0",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_window_floors CMP_BOUND fe4dab0c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "                    if p90 is not None and np.isfinite(p90) and count > 0:",
@@ -274,6 +359,16 @@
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
@@ -284,6 +379,11 @@
     "old": "                    if runnable > plan[j] + room_kw + 1e-9:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize CMP_BOUND ba2a512c": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if start <= last_end:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize CMP_BOUND c73643dc": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:",
@@ -304,6 +404,11 @@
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
@@ -319,6 +424,11 @@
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
@@ -329,10 +439,10 @@
     "old": "    if spec is None:",
     "run": "47590023953"
   },
-  "custom_components/heatpump_optimizer/drift.py:Cusum.update CMP_BOUND 6f85c405": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if self.tripped and self.stat <= release_at:",
-    "run": "47457229117"
+  "custom_components/heatpump_optimizer/dhw_schedule.py:windows_for_day CMP_BOUND 423a8bc5": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        override = day_overrides[index] if index < len(day_overrides) else None",
+    "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._activate GUARD_OFF 2e99ab69": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
@@ -359,6 +469,21 @@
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
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 82516875": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if denom < WOOD_TANK_MIN_MARGIN:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat CLAMP_DROP 5a8220c3": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            fade = 1.0 - i / max(horizon_steps, 1)",
@@ -374,6 +499,11 @@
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
@@ -404,6 +534,21 @@
     "old": "                if span > 0",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyWatchdog.note_report GUARD_OFF 370bfee6": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if reported is None or not np.isfinite(reported):",
+    "run": "47803733511"
+  },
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
@@ -414,6 +559,11 @@
     "old": "            return reading",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/inputs.py:_value_in_model_units GUARD_OFF 7f8163c5": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if unit is not None and str(unit).strip() not in POWER_UNIT_TO_KW:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/inputs.py:age_of CMP_BOUND 4ad3ceeb": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    return None if age is None or age < timedelta(0) else age",
@@ -424,6 +574,11 @@
     "old": "    if isinstance(raw, bool):",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.is_expired CMP_BOUND 3514ea5b": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 1375fd1e": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if not isinstance(raw, (list, tuple)):",
@@ -434,6 +589,16 @@
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 845bf38d": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if total_weight < 0.5 * requested:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 9e74df4f": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if total_weight <= 0:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over GUARD_OFF ddea020a": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if not self.times:",
@@ -454,11 +619,6 @@
     "old": "        n_12h = min(int(12 / dt_hours), n)",
     "run": "47454846151"
   },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory GUARD_OFF 2641a2a6": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if n == 0:",
-    "run": "47457229117"
-  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND 384d6fb8": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if hi <= lo:",
@@ -479,10 +639,10 @@
     "old": "        initial_power = np.clip(initial_power, p_min, p_max)",
     "run": "47725304194"
   },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw CMP_BOUND ac159d7b": {
-    "head": "3f27f27d600a4427b574d282377658979ecb700f",
-    "old": "                    for idx in np.where(optimal_dhw > 0.1)[0][:48].tolist()",
-    "run": "47590023953"
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP 40f9510e": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            filtered.append(round(float(np.clip(effective, d_min, d_max)), 1))",
+    "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 36d40b7b": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
@@ -499,16 +659,41 @@
     "old": "                steps = min(planned.size, req.size)",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pv_surplus_list CMP_BOUND 45535842": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if not np.any(self._pv_surplus > 1e-6):",
+    "run": "47803733511"
+  },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 100f498e": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "                pin = float(space_pins[i]) if i < len(space_pins) else float(\"nan\")",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 60d71c27": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    if i < len(temp_min_bounds)",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps GUARD_OFF 495d6b24": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if p.two_tank_modelled:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._terminal_cost_batch.cost_batch CMP_BOUND a1e0230e": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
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
@@ -519,26 +704,36 @@
     "old": "                            if not _pin_is_free(value) and value < 0.5:",
     "run": "47725304194"
   },
-  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 5fc3725f": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                if dhw_pins is not None:",
-    "run": "47454846151"
-  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 9d25ee00": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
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
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons CLAMP_DROP c87a208a": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    for i in range(min(len(out), len(pins))):",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP a8295e2d": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    + buffer_deficit / max(cop_buffer, 1e-6)",
@@ -574,6 +769,21 @@
     "old": "            return window_changed",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/presets.py:BuildingPreset.validate GUARD_OFF 0bd58a3c": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if self.era not in _ERA_LOSS_W_PER_M2K:",
+    "run": "47803733511"
+  },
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
@@ -584,6 +794,11 @@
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
@@ -609,6 +824,11 @@
     "old": "        if entity_id and value is not None:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/sensor.py:ContractComparisonSensor._waiting_for GUARD_OFF 5642b8d2": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if not data:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/sensor.py:ContractComparisonSensor._waiting_for RETURN_DEL d7923b87": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        return None",
@@ -619,21 +839,51 @@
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
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/sensor.py:PlanNarrativeSensor.native_value GUARD_OFF 24942fa2": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if not isinstance(items, list):",
+    "run": "47803733511"
+  },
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
@@ -644,26 +894,51 @@
     "old": "        return {}",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/sensor.py:_PlanSensorBase._plan GUARD_OFF 65794b62": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        if not self.coordinator.data:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/sensor.py:_gap_probe_terms CMP_BOUND 89e9abd3": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        sum(1 for value in hp_vals if value > 0.0) / len(hp_vals)",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/snapshots.py:<module> CONST ad6e2476": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "RING_SIZE = 8",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.best_restore RETURN_DEL d7923b87": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        return None",
+    "run": "47803733511"
+  },
+  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias CMP_BOUND c96c879e": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            and abs(float(bias)) > BIAS_BAND_C",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias RETURN_DEL 96c9f042": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        return False",
     "run": "47590023953"
   },
-  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power CLAMP_DROP 1d68a67f": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        cop = max(cop, 0.1)",
-    "run": "47725304194"
+  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power.fits CMP_BOUND 3896349a": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "            return peak <= bound and final <= bound",
+    "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 79ab3a2f": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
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
@@ -684,11 +959,26 @@
     "old": "    peak = max(abs(after_step - baseline), abs(after_relax - baseline))",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND ebe7af8b": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if not (-0.5 <= gains_kw <= 2.0):",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND f262c256": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if ua <= 1e-6 or room_cap <= 1e-6:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/tariff.py:_one_per_day CMP_BOUND b77e0794": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "        elif day not in best or kw > best[day][0]:",
+    "run": "47957158879"
+  },
+  "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CMP_BOUND 6bee434a": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if not np.any(x > 0):",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CLAMP_DROP 8322628c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        z = np.clip((x - mid[:, None]) / scale[:, None], -60.0, 60.0)",
@@ -699,6 +989,11 @@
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
@@ -719,6 +1014,16 @@
     "old": "                        cond_scale = (drawn > delivered) & (delivered > 0.0)",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 8e515e12": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "                        zero = np.where(delivered <= 0.0, 0.0, 1.0)",
+    "run": "47803733511"
+  },
+  "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.clamp CMP_BOUND 55e7d0fb": {
+    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
+    "old": "            if not np.isfinite(value) or value < THERMAL_MASS_FLOOR:",
+    "run": "47957158879"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.seasonal_inlet_temp CMP_BOUND 855229b8": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if swing <= 0.0:",
@@ -729,6 +1034,21 @@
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
+  "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 63e4e0a8": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "        if drawn > available > 0.0:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:_wood_share_vec CMP_BOUND 5ab630c7": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    r2 = (~r1) & (hp_temp > flow_set)",
@@ -739,6 +1059,11 @@
     "old": "    span = max(dhw_setpoint - inlet_temp, 1e-6)",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction CMP_BOUND 356d41c6": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    if draw_kw <= 0.0:",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CLAMP_DROP 89ce35db": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    t_surface_min = dew_point_for_pressure(e / max(surface_rh_limit, 0.05))",
@@ -774,6 +1099,11 @@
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
@@ -794,6 +1124,11 @@
     "old": "    if len(timestamps) >= 2:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CLAMP_DROP 22e27c2e": {
+    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
+    "old": "    n = min(len(prices), len(timestamps), cop_n)",
+    "run": "47803733511"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CMP_BOUND a02b3552": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if n <= 0:",
@@ -813,5 +1148,10 @@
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
diff --git a/tests/requirements-coverage.txt b/tests/requirements-coverage.txt
index c4a900f1b1..2d60753670 100644
--- a/tests/requirements-coverage.txt
+++ b/tests/requirements-coverage.txt
@@ -11,123 +11,123 @@
 #     --no-header --no-annotate -o <body>
 # and replace everything below the blank line that ends this header.
 
-coverage==7.17.5 \
-    --hash=sha256:014e08347c3a1f09f57a0ad74924b3a10aa9d0d2760058931eb2702a8fc560d6 \
-    --hash=sha256:01d78da09cda8740bb17977fc219f3abd8f7960ea55318bdb74e5779b01c15e2 \
-    --hash=sha256:036fa857625e01d8f9a7ce2bdfa694c19ec13ef9756a77fa9f6f56223d644935 \
-    --hash=sha256:0814542b125a3c9b41ea02d11546a674489be24b407e91b35b3c1e42db6b7e95 \
-    --hash=sha256:0a05d25d059ae015e3b8d2a85110891511622614bf531de8d08729ee27ba6e8d \
-    --hash=sha256:0a64c637ad6db4eac3294640f93f41ec33b2f7f9a49db7f8edf9fc6d77e0b14e \
-    --hash=sha256:0df3a304f7f6dc7f1b85a7fc84e61fc7d904e10694ead41bbf8eae79d4e53a81 \
-    --hash=sha256:0f605c954327319522b50b61408fba593d6583f70cb30965cdddc9bb7d3d6c16 \
-    --hash=sha256:1079ee97fa14df13d2b11ffc0a7e80a802bcfce8a4d866e5b3eca9865b4fe76f \
-    --hash=sha256:12d072a6b2f9894931025e0f03005b647396168ec42f27184e44959a111928cd \
-    --hash=sha256:2159895411611102d12dedc933f8040b037478c23aa5425f969b364989ac0a33 \
-    --hash=sha256:219f209e43837621966bb871fb39bfe5afcd55cad59d3b3a87150e9783a23239 \
-    --hash=sha256:2299da8f6a468fd8abdc5a182c64fb7d8c33f53261a1f058beea3a5eb4a3a023 \
-    --hash=sha256:277bdc01a01445f864b61be72e0fc96cf080911dfe89559431f3db633e56ccec \
-    --hash=sha256:28224f47e98cddc7e0f94c3a584385e06108c9d98c440057fc6dcab07fef451e \
-    --hash=sha256:2a7c84a272caf2995a9ed2afd1bbf025157ef423a2d12634915cf58cdab519ee \
-    --hash=sha256:2bce160fa8f257b6b9e9d3f0d87c47d30b3e349b547d0356104d076d73bbadcd \
-    --hash=sha256:2c20575c47361245fca2ed82583f7a926a83b25ea330fb2f2ea08e7b5202ddbc \
-    --hash=sha256:302aca43a47692b2348c18c0300f9ce86915564955f3a60532c436d96cf5f09f \
-    --hash=sha256:3c9f9b79a46f348bc004e4cfa6aabba5d6775e65e7ed881ad559809b282bbbe4 \
-    --hash=sha256:401137e7e800d02ae69bb9658ac30d93b7be913962e9d4ec4540dba7a9388d5a \
-    --hash=sha256:44486fe799d58b8bc73414bc0550461e47c2fd376e5bc875955d9ccd614950b2 \
-    --hash=sha256:45ecc567c5d1467d3f37d40d63c4057bc6e1f5d0b800403ed9752cbce948be89 \
-    --hash=sha256:45f260e732d0d3242569e59603a52420d597f4a428e6dc7ed032356e4ebb72cd \
-    --hash=sha256:479acdfcbde3f7d3f5548fc9c6ffdef57a2c9a8aa2b39c26381bc288036e869f \
-    --hash=sha256:4a43b2060a35fd30efd0585359d499a10cc595b1ae75560502fe875985bcfab1 \
-    --hash=sha256:4b47222f9727cd1476518ce6daaec7cf7c13f72eaeef8b1f8bb68f98b2372094 \
-    --hash=sha256:4bc0cf5a6c95af7b9ea4e8f0401d5f156e74d2c8daa055f46eb16685af208c48 \
-    --hash=sha256:4f41d35b798714a2e79ec2097d6b03c92cd3b7de58e422fce7a1ca2c0c25b276 \
-    --hash=sha256:4fec87aace4b883a6f2602057126e7ca2ebb882a99687ffba48f101d167a24da \
-    --hash=sha256:551a380787f691b65f2db738cbdcfb1c37dca498344bb745d7a4a90620ce695a \
-    --hash=sha256:562e949ec34246edb13109cfd041ed0c13bab00ce51395eb71774618c5a45983 \
-    --hash=sha256:5673c1ad0ac38437deaf6770276e3905f694514df655791db69f2ad8278ce5c0 \
-    --hash=sha256:59c3f3fa4cfd26582ad4fb95550ad91a6b5e9ae9344924131ae23e11d1db8c01 \
-    --hash=sha256:5cabd42e2fd215cf8b4dae255eb7e73f51a72bcc83e305dc36b962b3e5d70705 \
-    --hash=sha256:5de638cf08bb9686c7f2e4838ade3d23476d541b4bc61ad0e6eb8d7a3d2e1365 \
-    --hash=sha256:60748019cd4ac9cb4d0cff25c9fc598d592bce92a43c674408779c63ff3b1838 \
-    --hash=sha256:6365cc9f34508faeaaf59ff82b45f6bbda0c823c731039edabc2bd8e774879a7 \
-    --hash=sha256:63a8196970e27f78fd92fa585e9d5945bdfea6c9c1131b2fda46f15b93556b3c \
-    --hash=sha256:63b3245ed59a692de79462101671212e412b0b983a242051b0d7ad64805f621f \
-    --hash=sha256:647de3a0c079fd2c104dd49ecb2cb903af4c3733a9ef774a4b782f65e8f7471e \
-    --hash=sha256:655873262abc58dfb0524e12e32fb329d9de0cbf55128b49c14397ace9516e79 \
-    --hash=sha256:67856f41645c1a671f63372cf136c0d5faed4d207dcd5a64cce56310445d8432 \
-    --hash=sha256:68ec3bd2816a899291a0c6e352d588cb280653c499cb7cfaf730f4e146713c02 \
-    --hash=sha256:6b7b859da1eed3e6a97b471696f10224e35dbea988daa3fbb351cacc49fb4839 \
-    --hash=sha256:6c0d5ad70799eab377517ec2c0643254b9f2051c34a05a2c238ca80730c5243e \
-    --hash=sha256:6eba03b3d76a84f22643db5b3c0c5673fb997d7cf026def24160ada5f986c285 \
-    --hash=sha256:6fcca534f5b4f92fc8bfcd6d32b3ed92eac972df05d5a52e4ee30f48bd5cd5a7 \
-    --hash=sha256:74b0023f43bb9e5e567d74d1e5214e7f1bc5bfaa3f82401ccbb0e61df3248a1e \
-    --hash=sha256:74b1037a6fd6531644b5753498528fd8b0d73d5fb12b73dcabb0680b03e15a79 \
-    --hash=sha256:762e05954e70010aec3943ef76f57153d23fc6fc45c19cfce2575b43c94333b7 \
-    --hash=sha256:768a2708a99f2914cb0c55aca585266cc8e34816479b80f4c6dc0097c776dfa9 \
-    --hash=sha256:775fba38029a831766df513d2fe1b152b8da55424e06a93731ccbf30a49a4302 \
-    --hash=sha256:78ce2e17be3aa4106bde5302f51a9cd306321bc76c31158ed4297fa0ee3c4203 \
-    --hash=sha256:7ec64d07e59c514e1cd630a2ff6ab2a7f9f4d5bf67a2a68a892da28f6be823d3 \
-    --hash=sha256:7f3dbd41a1e3bb34c9124538b529f8eb2c58d41db75e9dec02a2a552475183af \
-    --hash=sha256:86bd1104afcd9e2662db9e1ceee43244c3e3326b5cc35e639e27eb3279291516 \
-    --hash=sha256:876e9baf231e2ee8094472cba165f91ea8702e1a5fbc1258369b995f6778730d \
-    --hash=sha256:89394efb4327c667733f65ab48482f1d27615864e89d4a19c232d275b8fe522a \
-    --hash=sha256:8b8e8e62c0961611f8ffdd7d50b15667c3fcd4b72a3f902d3d39b471540dba25 \
-    --hash=sha256:8d7300c015ea3feb71e68047d6fbe9b0f370f1c70aeae4ef425c8b5d7db196c5 \
-    --hash=sha256:8db5fc4cc2c2da481baf0f3af6be98dcb5f19780f257234b9250d0031231ba44 \
-    --hash=sha256:8fcaa4bb75eea24a48ebfd5ef902e38ffd37f87cdf687214d38790a18b11dc0d \
-    --hash=sha256:93aac8e16e5beb17c2598483d2b250a00913121080a0e34b8ccea4909c4c63c8 \
-    --hash=sha256:941145d4a6841b17dd0f05b6a87d919fc9748442889f197dd7a7ba0c4378a852 \
-    --hash=sha256:948278203cbf4852b210e2ddd1e37de54a2c9140b1dde46d77333f357943560c \
-    --hash=sha256:94d743e8431478a96291cdf2de4ff38458a4d3ffb008fb056d6d70493a9c82f8 \
-    --hash=sha256:96ab6477bdde34353b4be2b1496a28c0658a10f940289fbc99423d6764aa9f5d \
-    --hash=sha256:99dfc48db472e0885aa5e68ff51378a7bb92dcb6fd3bdd2451974f2b3c6d1de4 \
-    --hash=sha256:9df0a56a23d69866eb988f552f6744c3e217c6cfda26123dec5baed84bbc95ca \
-    --hash=sha256:a0d6bb2076e78915d73b4e7dd494bb5c539c07bf62f51d765f12ef7d8d124940 \
-    --hash=sha256:a0dadbcd473b9e2a2572827620066da0dc80f0b6f629d87b538154d4c23beacb \
-    --hash=sha256:a15d56e90773263335fd38cfec0079ee0373d5de1ee6c59af7c96b7a87304743 \
-    --hash=sha256:a6e38e0c7c3e8ebf0b05ecfaff20adaee5a40d22c7db5a2db934609af162f920 \
-    --hash=sha256:a8d155703b4bd33ddeddb5508fee89b1b95bd36a22b39e521869b19da8db2416 \
-    --hash=sha256:ac784c23ba11bce498fef814490e3af201294888db7c072acb1a3e52c7da3b57 \
-    --hash=sha256:ae6506a87165a9fcd9d901ed76e655b509fa8300b36b2d235d7b57e09f6e79e9 \
-    --hash=sha256:af026eec5cea4a5d63666232c22740df7bb8e996f715fb2f6bcbbb58befb8cd0 \
-    --hash=sha256:b02abbcbf204919bdcb856c185596f0e17d5c917d2aff9782c2ec5981a12d804 \
-    --hash=sha256:b05d66ad09cec4ccd02aa4cbb829993868066669e0eb5f075b357eaf79f0688f \
-    --hash=sha256:b384354a86ff4ca35c9979a9eb8d4acaa1c5e227bafa8c9b73a4b7ed6702b2ca \
-    --hash=sha256:b505712c60167c8b13111ca33b70956e2de2dbcb728044c8312cb42b11c575fa \
-    --hash=sha256:b51642f3eb888a6c0b9403c5b5b7d0040bb739321ff9eecb42f5c92bd5c1c5d8 \
-    --hash=sha256:b9b1f8cc6d68a5f169bb5af16a83f7c965cd76016a1ab674f3ab85e7a288fd71 \
-    --hash=sha256:bbf955e8e412ee8d04bbf1e63f531a2861754dfa6929e725edb00bc1a87776b5 \
-    --hash=sha256:bc6542dc7a25ffd0380174aaba42cdc31346c76ea5c67b6bffc585400378d815 \
-    --hash=sha256:bf6919429058f6a7ebc150f89c147a705af7af205bd1803a9ec402967d17d939 \
-    --hash=sha256:bf704353a9da00a67bc5965ba46dee91ee472a54369ebc267eeaacfe85ebc0db \
-    --hash=sha256:bfd8c631698c3b7fd2e9c03f89ef5c08601dad7271dfd8bf27a48b65baca2f61 \
-    --hash=sha256:c0e2a3e4e729c74333a68d8fc47b0eacddcc017429614808a90d08f25b091ac2 \
-    --hash=sha256:c5d34ab7fe49b121e258ebdc2696d2455e76a79f0f637960ea7cc9ad56621fd1 \
-    --hash=sha256:c76d974162f46d6c2d17cba2b7057bc01c39febbe2ab044cd83e165eefc47d0b \
-    --hash=sha256:d0f8017c68922bff9e079c636e2289b7ac03cd5e0c87387add53aafc54560ea8 \
-    --hash=sha256:d1509908115683c92428ab9da815f3f096a6fac847725acf16844c2ac3a5e8b3 \
-    --hash=sha256:d21495570f2f8a909eea9b399bf1b110f45303282bb85d70d1c1eb7ad112c581 \
-    --hash=sha256:d30fe4c37231567cb52eac75580aa8e219d201cd027f8db0d17de538e62a8b3e \
-    --hash=sha256:d3caf635361353eeb945681648e0dd705067b070d1fcc4eb32473002471f947b \
-    --hash=sha256:d5ed84b9099d944cd3f0e5a3c2bb1e1d800de516f0b93c5f47fa6ad994751e9e \
-    --hash=sha256:d6b65dc9fb9f596740e6ded1b6ef4e1d4dfaef55259f045e5a9bc0ae5c1bc574 \
-    --hash=sha256:d78dda8748a0402277888deb81dd7070944234f32092c73fc19972e8281dae0b \
-    --hash=sha256:d7c5ace6c1bbb76b3731d03eed8909cb452bd234e67e5613775f790b39a8f335 \
-    --hash=sha256:d9440a5094b3848e86671adf65b0369dc709f5d8c9ad6cef69ade6c87ba566e7 \
-    --hash=sha256:db1a9b95feb7a9fbe9a05e32ba5af8ffc558ee0f97fbc133597f734f55c5cd96 \
-    --hash=sha256:dbc3ccad8cb181e5c09fe26d7d81374bf044392940f3cfee31b22042f5f94e9e \
-    --hash=sha256:dbfaa788877be4e15a7baaf5ac8cb1c2ddd8dbfca08c2f9ece099bc30c1ae986 \
-    --hash=sha256:dccefbf7fbadc70b22f2f983797b7b50e46a093c60fa500853c1370c691aa725 \
-    --hash=sha256:dd7213a8aaeb071a95bfe8457dfbe4cfaa2ef41dacb8f0df5fba926381f2d44e \
-    --hash=sha256:e0057a44d88c407f4a75bdb6f0a3caf08274337183ca02a41d03ade284ffc224 \
-    --hash=sha256:e0c7ac769aa95e169386786e7b7f40857f5a66cbebc0ff7070418d857c4a19d4 \
-    --hash=sha256:eb9821f67564105ac4e0b67eda3ced8acf80a905748d1484e11292b623a08d03 \
-    --hash=sha256:ee6685ab93e0d8997aeb27bd52611fb13f85c631761ad8a3439a85eddcc23ad0 \
-    --hash=sha256:eedecb7de6b34e98408ef29a3552a4cc4211802165989eede7779e183bc1092a \
-    --hash=sha256:f10693c98af789de9e0e167695a5542fcaf75a831c8af22e91fe20fe31547c12 \
-    --hash=sha256:f106e1b972f274ac6c3c94da3d2542a7215daf3109e24f5c745adef5bff4e18a \
-    --hash=sha256:f3c892bf8861acd9e8fe18060672ad736d0ec983ad1f64c12eb0abd6cf17b02e \
-    --hash=sha256:f4500a44d9dd25f6f702a447c631fdf0c6a6897e578358e0dc70f40e1e0839d9 \
-    --hash=sha256:f5fb98e77259c8ae4c30dfbc954011544237badbf8392453cb7ad7a511db4272 \
-    --hash=sha256:f614dec8b19edd02b8cd909b6f06ff98fab95236393be168e662b73dc86f092f \
-    --hash=sha256:f6a8e268767e8bd3fbe5cc91f727fd347ca96b5e4b46016f112786b9048aa91d
+coverage==7.18.0 \
+    --hash=sha256:019291ddc4e663c4e3c9ca2e93b4928333d117019c9760b827b287dd8f88e1c2 \
+    --hash=sha256:041b7da73462294b32e63d85556a58f28465e3b5b368069553d3e4f5414852e6 \
+    --hash=sha256:04551c389f9941280d58ca7b43fb81c9be68e50e91d6fe020ec0196a69b82b4e \
+    --hash=sha256:06a9051f33f4cf66f7ef1764ec080ab15b6ecbbfcaf02acadc92d92daac7d796 \
+    --hash=sha256:0b1a94f1d4015a3e566c815cb1bfd25be6a7a5a07ec7e3fc7dd97e1ab8bbac4a \
+    --hash=sha256:14574d625824113d0447912fe0b67ac98f89c2fbd53e4216d00f832b76b05bd6 \
+    --hash=sha256:186da9badea00c533b5442eedd817f58dbd788ca1828209c8aece222f2184dc0 \
+    --hash=sha256:18f9e6d346c55eaff13c1ba0c1d0326dfc9db68d3311e8e34ce93ebb57e48d7c \
+    --hash=sha256:19aa1b39a7d428bc8cab0e5bb5a92bd6c016b924b56c9a85b01c8c2f45324db3 \
+    --hash=sha256:1b7aee404e53abeab4dd6985556d5f87a229e8c372dd4fd52704e9f70898317c \
+    --hash=sha256:1db58dff2e82d1a9ad588570e7c57867d618a2ebb688241fea98d67fb59224f8 \
+    --hash=sha256:21df0391e721d8788466d83bf231850f4a4c49ddc9a6a77759667389937ffdf2 \
+    --hash=sha256:23370fcef3c15189a7b5a972d7a6f71afd3395750ae19dd26ea4fe78ec53c61d \
+    --hash=sha256:26996b004aa04573ed8c2db6e440860de319a9f6253498fbc5cc960fb6153853 \
+    --hash=sha256:26af02eb583c0ad1156f9ae4165c83070ff6931530cec800a011be8270489c79 \
+    --hash=sha256:290dd85ee7e43a99a110c8e7506eb8f6943b651fb56f02600ba67a4c2f96be53 \
+    --hash=sha256:2aee866f8a232d4378f533f5635251678b479b670994b48d61360842d9023cab \
+    --hash=sha256:2bb2c054130632f2688f8543d1e5d441735e59503bfde2b4161b368583f7702a \
+    --hash=sha256:2c584b32f9e7cffd87ce0939e1637f36a3bf0a30e3c8c52f665efdf1c0b34b1e \
+    --hash=sha256:2d8676820aeac97239e08227a284c6562dbd35db6dd7e982ef8bf9f4e32f9229 \
+    --hash=sha256:2da02772eae0d083f07d621e8206260138beefaddf3c85edf216abcd4342e455 \
+    --hash=sha256:2f35c2418de025bad5c2a1fdc9481198115bd10582e82f9ce2115e99291fb5a2 \
+    --hash=sha256:2fbaabe5efa61a5d44145d7b37764e9f073723d0645a374826458d1f795b3661 \
+    --hash=sha256:304971d13d32d460eae3a48e66de8f6bd087a887e7e3772ebf892c661825be6b \
+    --hash=sha256:3346e60d6230829db2e6b2a8c199d6aa6efd864a095d3717a740dc0f6a6fd6b1 \
+    --hash=sha256:345b0afbeb6ae1925422592e420c7288584f1cdddefa602527f856c421ecde04 \
+    --hash=sha256:37bf304bd3ff00d6f28156152b35e7285e4de3b6f163ada9be7bdee9f496aec6 \
+    --hash=sha256:38297b0de0c445856bfc11a704ff240198585aaa03d8c7bfa9f0a69433abbe88 \
+    --hash=sha256:3b2ebbcaa57828ae51d08d3b07541a1eaee6b3538405dfd6e00566ba5fd305be \
+    --hash=sha256:410a5327098c8c6a96c7af17cdc703df019de5c56855b7a45829dbbdf4b8f582 \
+    --hash=sha256:425f0b8fa746ecaf110ed3f831295feaf67d6ee539b9887d17c07504d0d464e8 \
+    --hash=sha256:43689bb7c4d8ab3a54ba1d923bd9282e50604e8691be9dc0484b47af16e58686 \
+    --hash=sha256:4552d064c6779d14705518193da97fc9b373d2ac1713ec463dfc38c95f4e81ad \
+    --hash=sha256:47d1d451e107f836bae9d39bcf8e45cb0bf576d9a5cec8064518e48c6aeb3391 \
+    --hash=sha256:487033703c29cdaa3618e1e8d2442317c0045b8c8d18be34acc6d60106ca9268 \
+    --hash=sha256:4c057e15c980989c8602aff25dbf02f632fa60fae28cef3564e689d135dd2ebd \
+    --hash=sha256:4fcc541be778613d134caf9fabb2f6c7b39204e880f7b3d6d8a17461cb5d3849 \
+    --hash=sha256:5106a4dd74d92f94a99c61c86ff3f13eed6cd2fab7e112e9b5f3d38e430e91f7 \
+    --hash=sha256:511edacf9589f9df6dfe82bafa270bca89380da897bf4d431e27007b29b4c0dc \
+    --hash=sha256:5188bcd8c4bd257696d937f3b7926f644549fd49dba62bbf8c867b122162760a \
+    --hash=sha256:53f00c1d9fee5218ae770fc003b8ae6233c2ca6962a4411312383cd6ccc01ea3 \
+    --hash=sha256:5731cd3bc436802fd8ebec2913eef852c90e2ed1556684cfbb3665ea932312b8 \
+    --hash=sha256:57b9a3dbaf80c7d55ee42f56020bec896b2c7ce320bca5a27f339956bf2564a6 \
+    --hash=sha256:58ddff21a6a4e9aef487c5cc72124b1a2c75452df9b23075934a02580f28e06c \
+    --hash=sha256:5cdaf8f88abeeb4675055aa33eba6e982b9f5a803556deb198e8e22a3dfb8087 \
+    --hash=sha256:5e1b10461c0e9029b3c4d53abfc0794deda32500607f2238d798a0255be14444 \
+    --hash=sha256:5e859cd08cbbcfca8a94a471a7ee52c238e2c497923e98ad6da816a615bff904 \
+    --hash=sha256:5fe7960d3b39675efea1272b10cc3988a7b307c5bf75367bf5d9ff9637a5f28a \
+    --hash=sha256:61a01578d43e3bc88b9686cf736ea9127430db5a6060b3b45858c1eef3455128 \
+    --hash=sha256:65e88bd482732ae640b324898afb82a28432859d2d1548fa2ebd2a8e6c0a4a30 \
+    --hash=sha256:6b37f74ab85356ead041f036c1607f09cc00ef34ef3c21b0e4144476414a7c64 \
+    --hash=sha256:6f7cfb050bb23f64113178776918024c8d0a2f7f54cd9b700e9903bece84e898 \
+    --hash=sha256:7252429bd59b0da6e7f4bb0d0a407eea9e526d358b72feb5a39e0d79ae5f29b3 \
+    --hash=sha256:738f79c92c5f49808d89983fd110c51d5ef14a0dee2530030550e073a41705c8 \
+    --hash=sha256:73c9b20f8e4df974260f150c5e4aefad62f1fac9d78bed38592ed2681b885910 \
+    --hash=sha256:7577a67a99b049c75159de953661d939b94beb70eb4b2184523ce4919bb8a567 \
+    --hash=sha256:760fe2423a55d0307efbd990c978ea2e75a4777dca8217e9fa2f886265f29bdb \
+    --hash=sha256:78acddd1aed34874013c9071384616f890c73a2c586d5fca738e94c49e2afb14 \
+    --hash=sha256:798fe514dc1c7f5b4f1ae2de844fe9d67b302331ee32b47337de811a174715a3 \
+    --hash=sha256:7a90f20668cc0a1aedef26d366a0116fed09cb60efcfd4c48effb0f80637cff6 \
+    --hash=sha256:7bb6963bdbe18d8d2786dac131c83a704b7c6a1768ff520d25b0bb5d3189918c \
+    --hash=sha256:7d07c2f9aa5dabe9220a78e50cfc6e38abc23c4273cfa5d0b40b9e3fc06f3451 \
+    --hash=sha256:7d25a73b2ae9f353f78dbb50295688a70c7c0b82b225d80210a99ea986c9d352 \
+    --hash=sha256:7d891f7e3b5f4f698cdcf9faba0c1a8aa546ab0c50cf0eecbe286cabe23e16f8 \
+    --hash=sha256:80d6d63a0a8f0f19b6af7fcd6be4b086bb6fb945c35ecc8e89363f145cee01d2 \
+    --hash=sha256:8369e55eaf84968595bf12257bfe577a10ddc52749d4ce885da14a0b0c70dfaa \
+    --hash=sha256:85930db02b6a00aaf15cb5ba2ac4b58beeeb78a1a639ca98d11ae1cff071078e \
+    --hash=sha256:87d3f47400b417932abc384b4f9bc3de6e3f2850676efad14d9b634f25d1c5d1 \
+    --hash=sha256:8fff70fbec357e1d392568772b4a242cc7dc54d76d30915090ebf8919e73a5fc \
+    --hash=sha256:901fe85f528b9054e6aa80e4d05662e9223a95f19406c4a53e56dd12849b57b2 \
+    --hash=sha256:906976f9915913302d207d6788c83bffcb05307806fc910e6c7eb4f842a225b4 \
+    --hash=sha256:941f02f81d96c5cc7bf501e682d1914b7d99edb07795534181dca89a6646d8c7 \
+    --hash=sha256:950ecfce98dfece283e1477908911f10f91c8cfdb0e7d31d009d9f27ffe0f4ed \
+    --hash=sha256:971b8eea5046be5707d287977f3cff5c7d8143029a0e0e631af3075f0effa65f \
+    --hash=sha256:97761b08a88c99365e7b8f4df487b1476c71c03f441a699009daeb42628ee5b2 \
+    --hash=sha256:978156935e95ad1bd421925a8cbf8dd2f7ca3f960e27bf79fdcff8f27d55c655 \
+    --hash=sha256:9a63d93b51d8c9b39c202a6a6efe783cbc44264191471e02a50f1a978fbe9cc4 \
+    --hash=sha256:9d4881f069484ec0de1696ba4f1a66ea04faff948b8aa8a1172462a319111f37 \
+    --hash=sha256:9d6bcde38a2748b492df0592e87a15fa5e649a2366218740a43ac42ba4c4ac00 \
+    --hash=sha256:9df6c16283323cc1f141773bf89a3f2466156db1ccce19ff885a41b5a47037de \
+    --hash=sha256:a228e48ba4ae337846f321702939ea3e74025e3b3cbb20c8ef920f2f8a73cc71 \
+    --hash=sha256:a28e71a2bc34bef6ae8e0bb03425cc8be334fc47ca564c1818947299f806f1c3 \
+    --hash=sha256:a29b2a1141aa6a6c6bb373014d93680776afa718bcfb60247e5b36b4d4e5fb2e \
+    --hash=sha256:a610b3c9680dd04afdcce900e76407c6ff876f3cdfb0e2fe20d946c28ff794dc \
+    --hash=sha256:a776021fbd363521ea5f74967e0f01f3af43b194d96f05eb1dd6c9b01eebf4dd \
+    --hash=sha256:a7b56b62e0dcb0932e1c8935dd8ab8ea608d9c3e341c79ca42338b423cf2ba3f \
+    --hash=sha256:a989777145597f07f5db8c2e8768e3638f3a8049bcfeeb56f61fd70ccfdd8655 \
+    --hash=sha256:acaba0e9d5dae44236ec929d295137036ec6caa43d4dc805928b8d7e0995c9b6 \
+    --hash=sha256:ae11683de228222196da81936450c109e9575fec48ed5658ff0fd6f47a7bc40a \
+    --hash=sha256:b4f867fe47373534b6caed43cbe3882a0f14766aa272e448a1cfc78595538185 \
+    --hash=sha256:b61fe81af35aad950288659937d23bcabe33800bb2a7da2b98d714bb24e244a9 \
+    --hash=sha256:bbbce08e600454d5f53bb3698711d764ca699fb715be548dac9f40ff3b2420ab \
+    --hash=sha256:bf7c3853c43eae22049fe5d5f49cc8613dfc763035afbf9aadcde7c32dc1c554 \
+    --hash=sha256:c5db509ec59c974654c7e1e6491094074b307ec348e5ebf0848265bcc864756b \
+    --hash=sha256:c81ae6c62807cca4aa5df15912f77c2c35584ed5f2b0273953f99789a98d6247 \
+    --hash=sha256:cb93ebd8505845ff3dccfc8f4224e92494bd66e4cb6630c49c29a0c4753d1a65 \
+    --hash=sha256:cc7bbd5784fb9590958a51b0cd0a562209151514700d322294550a86753b6f68 \
+    --hash=sha256:cfb497d3fa36b4e47a3a549d7e62caf617d7caded5c969058c6898c9e615c5f0 \
+    --hash=sha256:d17fd0c367201117165d1f8919b44be3830040da05f7b2ae8c8205514216a29e \
+    --hash=sha256:d1a1a25e4b1090df14e09d75f6d9d72540533861ddc1c42e496aa00a92a49155 \
+    --hash=sha256:d302b62af4b90a0242b705c6c8cb3fa6d56c16917efc8931942cd80ab7af9f42 \
+    --hash=sha256:dc04ce588a8e277b5c10033ff870736424ae6ef84594efa6ee67116c1411e5a6 \
+    --hash=sha256:dd7258fab7dbc3bedcc94d6e9d4431408e390f080687b3463dbee3147715867f \
+    --hash=sha256:df7e6a9aea715fe265c34a16215ca5687f4ea9be6f60ff0466e92dcba0b9d42b \
+    --hash=sha256:e138c8bad1cb41e473616af1aec9f0af2c577eb5545c61c5316c3a7f8c16f7cc \
+    --hash=sha256:e36cbf67badda80444ed4ebb37cc3408ed9ea2841afe7673abb39eb99ca5955a \
+    --hash=sha256:e6437adddfdf5a9661b3f841fb37d548fa0a65c4d31c58b1f642d2b5d05bd62d \
+    --hash=sha256:e7fc6ceb1d818c81246ef0885f5bf27b0eb9086a03ef1dfa709500a8311ebf2a \
+    --hash=sha256:e8319b9c65a5a2b0f0f84c062d1181d9335d5cc62e7e3a0206c7540ec65dba8b \
+    --hash=sha256:e9cf9e831e7d7245a6788889baa36b3480fd254adb434bb7ce1c40a419237c58 \
+    --hash=sha256:ed7bcaec8d49ac2a81fb38f007416a6eadb911b93132cd5bc3060c1aa4d6ee3b \
+    --hash=sha256:ee99c0421e1fd46082ea1331b0ac2953fc0503651b49f4c012623023ba046fe4 \
+    --hash=sha256:efeadfafa2b6387035dd3b7f091cc92eef42ad1be9e3736c3c50e2189ea3661d \
+    --hash=sha256:f3ceab01a6d5626aa305eb0c8237b62d6a6e42913105eb11edb57523c1f032c6 \
+    --hash=sha256:f6643a015a3a78c6a0f8f46e2e5bab123587fd0f46273a74864dcf4168f52e07 \
+    --hash=sha256:fad89bdc436ac0f9735d4c48e20955d66e24d1d5b059ef542d94ff639db657e3 \
+    --hash=sha256:fc467f7c53eff1963f8cc42141786a4bbabcbe9c0cd7ebd1437e6002f15e9cda \
+    --hash=sha256:fd52df836d1e645e5ec32739c95daa4bfae697d2b3e84dea10918023c8891a40 \
+    --hash=sha256:fef0517d326cc1010b5999af6d4940fc47b3d6e67fc8e4ff3b1430ba2f0cd312
diff --git a/tests/requirements-typing.txt b/tests/requirements-typing.txt
index 8b2b082f53..b9c9f5249f 100644
--- a/tests/requirements-typing.txt
+++ b/tests/requirements-typing.txt
@@ -402,70 +402,51 @@ awesomeversion==25.8.0 \
 backoff==2.2.1 \
     --hash=sha256:03f829f5bb1923180821643f8753b0502c3b682293992485b0eef2807afa5cba \
     --hash=sha256:63579f9a0628e06278f7e47b7d7d5b6ce20dc65c5e96a6f3ca99a6adca0396e8
-bcrypt==5.0.0 \
-    --hash=sha256:046ad6db88edb3c5ece4369af997938fb1c19d6a699b9c1b27b0db432faae4c4 \
-    --hash=sha256:0c418ca99fd47e9c59a301744d63328f17798b5947b0f791e9af3c1c499c2d0a \
-    --hash=sha256:0c8e093ea2532601a6f686edbc2c6b2ec24131ff5c52f7610dd64fa4553b5464 \
-    --hash=sha256:0cae4cb350934dfd74c020525eeae0a5f79257e8a201c0c176f4b84fdbf2a4b4 \
-    --hash=sha256:137c5156524328a24b9fac1cb5db0ba618bc97d11970b39184c1d87dc4bf1746 \
-    --hash=sha256:200af71bc25f22006f4069060c88ed36f8aa4ff7f53e67ff04d2ab3f1e79a5b2 \
-    --hash=sha256:212139484ab3207b1f0c00633d3be92fef3c5f0af17cad155679d03ff2ee1e41 \
-    --hash=sha256:2b732e7d388fa22d48920baa267ba5d97cca38070b69c0e2d37087b381c681fd \
-    --hash=sha256:35a77ec55b541e5e583eb3436ffbbf53b0ffa1fa16ca6782279daf95d146dcd9 \
-    --hash=sha256:38cac74101777a6a7d3b3e3cfefa57089b5ada650dce2baf0cbdd9d65db22a9e \
-    --hash=sha256:3abeb543874b2c0524ff40c57a4e14e5d3a66ff33fb423529c88f180fd756538 \
-    --hash=sha256:3ca8a166b1140436e058298a34d88032ab62f15aae1c598580333dc21d27ef10 \
-    --hash=sha256:3cf67a804fc66fc217e6914a5635000259fbbbb12e78a99488e4d5ba445a71eb \
-    --hash=sha256:4870a52610537037adb382444fefd3706d96d663ac44cbb2f37e3919dca3d7ef \
-    --hash=sha256:48f753100931605686f74e27a7b49238122aa761a9aefe9373265b8b7aa43ea4 \
-    --hash=sha256:4bfd2a34de661f34d0bda43c3e4e79df586e4716ef401fe31ea39d69d581ef23 \
-    --hash=sha256:560ddb6ec730386e7b3b26b8b4c88197aaed924430e7b74666a586ac997249ef \
-    --hash=sha256:5b1589f4839a0899c146e8892efe320c0fa096568abd9b95593efac50a87cb75 \
-    --hash=sha256:5feebf85a9cefda32966d8171f5db7e3ba964b77fdfe31919622256f80f9cf42 \
-    --hash=sha256:611f0a17aa4a25a69362dcc299fda5c8a3d4f160e2abb3831041feb77393a14a \
-    --hash=sha256:61afc381250c3182d9078551e3ac3a41da14154fbff647ddf52a769f588c4172 \
-    --hash=sha256:64d7ce196203e468c457c37ec22390f1a61c85c6f0b8160fd752940ccfb3a683 \
-    --hash=sha256:64ee8434b0da054d830fa8e89e1c8bf30061d539044a39524ff7dec90481e5c2 \
-    --hash=sha256:6b8f520b61e8781efee73cba14e3e8c9556ccfb375623f4f97429544734545b4 \
-    --hash=sha256:741449132f64b3524e95cd30e5cd3343006ce146088f074f31ab26b94e6c75ba \
-    --hash=sha256:744d3c6b164caa658adcb72cb8cc9ad9b4b75c7db507ab4bc2480474a51989da \
-    --hash=sha256:79cfa161eda8d2ddf29acad370356b47f02387153b11d46042e93a0a95127493 \
-    --hash=sha256:7aeef54b60ceddb6f30ee3db090351ecf0d40ec6e2abf41430997407a46d2254 \
-    --hash=sha256:7edda91d5ab52b15636d9c30da87d2cc84f426c72b9dba7a9b4fe142ba11f534 \
-    --hash=sha256:7f277a4b3390ab4bebe597800a90da0edae882c6196d3038a73adf446c4f969f \
-    --hash=sha256:7f4c94dec1b5ab5d522750cb059bb9409ea8872d4494fd152b53cca99f1ddd8c \
-    --hash=sha256:801cad5ccb6b87d1b430f183269b94c24f248dddbbc5c1f78b6ed231743e001c \
-    --hash=sha256:83e787d7a84dbbfba6f250dd7a5efd689e935f03dd83b0f919d39349e1f23f83 \
-    --hash=sha256:89042e61b5e808b67daf24a434d89bab164d4de1746b37a8d173b6b14f3db9ff \
-    --hash=sha256:92864f54fb48b4c718fc92a32825d0e42265a627f956bc0361fe869f1adc3e7d \
-    --hash=sha256:9d52ed507c2488eddd6a95bccee4e808d3234fa78dd370e24bac65a21212b861 \
-    --hash=sha256:9fffdb387abe6aa775af36ef16f55e318dcda4194ddbf82007a6f21da29de8f5 \
-    --hash=sha256:a28bc05039bdf3289d757f49d616ab3efe8cf40d8e8001ccdd621cd4f98f4fc9 \
-    --hash=sha256:a5393eae5722bcef046a990b84dff02b954904c36a194f6cfc817d7dca6c6f0b \
-    --hash=sha256:a71f70ee269671460b37a449f5ff26982a6f2ba493b3eabdd687b4bf35f875ac \
-    --hash=sha256:b17366316c654e1ad0306a6858e189fc835eca39f7eb2cafd6aaca8ce0c40a2e \
-    --hash=sha256:baade0a5657654c2984468efb7d6c110db87ea63ef5a4b54732e7e337253e44f \
-    --hash=sha256:c2388ca94ffee269b6038d48747f4ce8df0ffbea43f31abfa18ac72f0218effb \
-    --hash=sha256:c58b56cdfb03202b3bcc9fd8daee8e8e9b6d7e3163aa97c631dfcfcc24d36c86 \
-    --hash=sha256:cde08734f12c6a4e28dc6755cd11d3bdfea608d93d958fffbe95a7026ebe4980 \
-    --hash=sha256:d79e5c65dcc9af213594d6f7f1fa2c98ad3fc10431e7aa53c176b441943efbdd \
-    --hash=sha256:d8d65b564ec849643d9f7ea05c6d9f0cd7ca23bdd4ac0c2dbef1104ab504543d \
-    --hash=sha256:db99dca3b1fdc3db87d7c57eac0c82281242d1eabf19dcb8a6b10eb29a2e72d1 \
-    --hash=sha256:dcd58e2b3a908b5ecc9b9df2f0085592506ac2d5110786018ee5e160f28e0911 \
-    --hash=sha256:dd19cf5184a90c873009244586396a6a884d591a5323f0e8a5922560718d4993 \
-    --hash=sha256:ddb4e1500f6efdd402218ffe34d040a1196c072e07929b9820f363a1fd1f4191 \
-    --hash=sha256:e3cf5b2560c7b5a142286f69bde914494b6d8f901aaa71e453078388a50881c4 \
-    --hash=sha256:ed2e1365e31fc73f1825fa830f1c8f8917ca1b3ca6185773b349c20fd606cec2 \
-    --hash=sha256:edfcdcedd0d0f05850c52ba3127b1fce70b9f89e0fe5ff16517df7e81fa3cbb8 \
-    --hash=sha256:f0ce778135f60799d89c9693b9b398819d15f1921ba15fe719acb3178215a7db \
-    --hash=sha256:f2347d3534e76bf50bca5500989d6c1d05ed64b440408057a37673282c654927 \
-    --hash=sha256:f3c08197f3039bec79cee59a606d62b96b16669cff3949f21e74796b6e3cd2be \
-    --hash=sha256:f632fd56fc4e61564f78b46a2269153122db34988e78b6be8b32d28507b7eaeb \
-    --hash=sha256:f6984a24db30548fd39a44360532898c33528b74aedf81c26cf29c51ee47057e \
-    --hash=sha256:f70aadb7a809305226daedf75d90379c397b094755a710d7014b8b117df1ebbf \
-    --hash=sha256:f748f7c2d6fd375cc93d3fba7ef4a9e3a092421b8dbf34d8d4dc06be9492dfdd \
-    --hash=sha256:f8429e1c410b4073944f03bd778a9e066e7fad723564a52ff91841d278dfc822 \
-    --hash=sha256:fc746432b951e92b58317af8e0ca746efe93e66555f1b40888865ef5bf56446b
+bcrypt==5.1.0 \
+    --hash=sha256:05bc6d3286cead22e7d7dbeecf92b9ba083d491fb11da7ea65a3bab7ce6f76fa \
+    --hash=sha256:081f9caee97adbb235767434b2cb810538c15787eb787cca2b359e886f033491 \
+    --hash=sha256:088f061aa74280dae264c12aa4cc15fce2fd68cc5ffc140bc236cfbfbaf77951 \
+    --hash=sha256:124a9bdaad305f845432112ed085e97ade92e37903b3e6e2ed5588290034eec9 \
+    --hash=sha256:1257143a8f62de7662780e24ff4a982f21ac7eda32e55c534d18ceecb5054a7d \
+    --hash=sha256:14a693a7c6923afb74ace3a41e248bc4df472e89bd84008cd5e8f97f2bfd0138 \
+    --hash=sha256:236b3d3bfd6dba1ad0caacca18742db57b855a6c56c791c28ffe72f412b4fa2a \
+    --hash=sha256:2af663381d5f8846b05b05b375ec6f86f6d483990f4b902e95cf287ed86a8e77 \
+    --hash=sha256:2c192e4c1e740bd145e2bdec244ea1dfba243405c361abcfd7eaf15b2442f226 \
+    --hash=sha256:2cbd0443b01716ec6e4843a189cfad35de62d1085d199d34cc3b0edbe07a1fbb \
+    --hash=sha256:352350dfe9ac4923f45fadc50c5fe5563e000b3206bca722b7351fc97aaf472f \
+    --hash=sha256:3a6ec9d0f7252345a9eb48b6b635708171b26f20791d7ee7dc3ee958d3a3d3b0 \
+    --hash=sha256:4342a19d6587c247ebb5a7f51d10aa55c0c629b8d7eb73cf818feb217c96d0ac \
+    --hash=sha256:43958e9c22d2a89d100aa9c9554e78976cea1e80fe6f08a6d14553523242e6d0 \
+    --hash=sha256:47ce523a558766795d047deae0f217264620bd2a2ea267fad4253821dbfaf698 \
+    --hash=sha256:4f6ab4e0925b89f90e17a23ac0db458b878672b571de6f174a6071421a6907e5 \
+    --hash=sha256:516dda021fffcead050780c5cd1c80093b3ec8450f778bf897226238db444e97 \
+    --hash=sha256:540cfbf562d7adfc01e4902994c253903d833bdad492e6e09994994f653019ed \
+    --hash=sha256:6458880e768f574e4f19b54d45b748a2057060ec6133b2c766e01a1c0593a23c \
+    --hash=sha256:683440259772001f822fb7fe43c9f22a4ef40f044a018923dcd40b36a782f3af \
+    --hash=sha256:6af0425b0053453aa8adce6de4ececdb4f7fd42bbc0952c31ffed4267667f364 \
+    --hash=sha256:94536a823dcbd2656ff9f3b8453d4f393ac49e2634a4dade2c3e95e7bfc8cb79 \
+    --hash=sha256:94d3ea7f564708a9f8fe462efd4066c8373a111ee341f1a7ee292f37c7856fce \
+    --hash=sha256:9bc45445e51acaf2805a2c71cc0ed49197f81ad7198a2313b41d097e0740613d \
+    --hash=sha256:9cedd8db85d3d03ff0445798da4d29d31af67eb8ec993c378d43dcae994aff11 \
+    --hash=sha256:a8f74ea738f1a972397f3a073f8036f5ea8b1dc10f60feb1b9798576256bf7ae \
+    --hash=sha256:af2ca94022c194383f2ce348b865b263d9da264e410333126cb3967698f2b638 \
+    --hash=sha256:b19ba89098191de247dba905857c4cf7f1cbac85fe830aeb47d910b49d44a1a6 \
+    --hash=sha256:b33999b312607c3f6a2c3bc0433627ee2cc344963ae7cebc44b498a635179c27 \
+    --hash=sha256:b9c6d814b1996a97af85871c844cc09d9ad6263d4cb0dc0236689a0a5a8a981c \
+    --hash=sha256:ca3a9bbafb9481e6366c4e02f4614dfc9e2fc8fd05182c8f1c18fa0b7b54794a \
+    --hash=sha256:ce574cba34282a0df81c6310dcbf9cc6fe161f8b5620f6166590b15471bda4e4 \
+    --hash=sha256:d497c73675042f02e5efe964001a333f4a914a4dd5aede5917920d3bbfb9bfd9 \
+    --hash=sha256:d7501b1b5b95860bd457a7ece3d6fc2b4350d14d62f12ff5f93d12dc9dafca86 \
+    --hash=sha256:d9e79c79748f58817e1b74dcf9b6d838b6079e4b6a5065bb8a2dd8dcc4e62629 \
+    --hash=sha256:dad6c598951f44e0810aea4e858e220271dd86eed85f1835a39c6ed7214daa37 \
+    --hash=sha256:e19a36196219cd287af428f8ad7491314c52fae576587a67a990d9127751bfbd \
+    --hash=sha256:e81d3d5bf4609b108c6a47b4d0b673e009a3cb3d3262e2db3cf659ac26ed0fc5 \
+    --hash=sha256:f01707635525780669cd74d9e2dd0e0cd1c31c35bcf0bd6792852aad0da86ae2 \
+    --hash=sha256:f304b0d2fb3aa7db7ca10c8703197668e3686c51ddfd6df3a5bbe2072c3cebe4 \
+    --hash=sha256:fb7b3401321344a9516bca01054cb21c053df695ddd1dfe966e77368cf758242 \
+    --hash=sha256:fc53cd712d3146ad91d9977e279fc9c953f728b7945416e33f76df8a94d54910 \
+    --hash=sha256:fccf7eba8e03af36a77895b9e321aaadac745b5b265fd1a6c571ab1c584819fe \
+    --hash=sha256:ffa870f2f875386728501e8d3d3202c47bc99b8e6ce40f37adcb0e480db1cd37
 bleak==3.1.0 \
     --hash=sha256:3cb08e03039f6e477c276252540416b287d4e3de63a86732780ff93a2f6e73ef \
     --hash=sha256:e37fd30c4691c908d31c8b92ca55b92a22ab924a77c35579822c859042992145
@@ -541,12 +522,12 @@ bluetooth-data-tools==1.29.24 \
     --hash=sha256:f3cd96de927ddf3ec44813a829eea7ac1aea53592c0d1355866b4f5170026cd6 \
     --hash=sha256:f54ef148ad751eaf1686380b48847fec7f95c7a12c1593b8b062d92f38619e3d \
     --hash=sha256:fe6ef046b7182e7bc083f43835f8768c842d99f136cb6af1eeb9201928521608
-boto3==1.44.12 \
-    --hash=sha256:7459cd7a476eef9a5a8044f5cd6b2dfa47cef0fcb74aefa951e154c5102b1199 \
-    --hash=sha256:9f1cf241303edb523af912ebdc001e0563301d9ba8eef076d25fe9a8bfb6efaf
-botocore==1.44.12 \
-    --hash=sha256:5806bb66bf167fa3172f4ddf78b088db9b22653702537b19969d02d2c3301ee5 \
-    --hash=sha256:d5df4cf868f2c4050999a0e6bc94e0a039017e719f4e27b2a8e87053856787b9
+boto3==1.44.18 \
+    --hash=sha256:232b51762ec4dc19e3d309f06494b5107101fd487aac9a976f7dfab2a2277304 \
+    --hash=sha256:f5a718e7a500dbbaa4a229d64f60f3251f66b1d7923eafc7943ac35ffd156797
+botocore==1.44.18 \
+    --hash=sha256:300bc45095e810c5d915cefacdd6ea9ef786fe566aa4e221bf0449b4e0e95076 \
+    --hash=sha256:c78f0a2346b4700d77702530d04c1fed525ef0bb9723218eb8a7cfeae07b6b28
 btsocket==0.3.0 \
     --hash=sha256:7ea495de0ff883f0d9f8eea59c72ca7fed492994df668fe476b84d814a147a0d \
     --hash=sha256:949821c1b580a88e73804ad610f5173d6ae258e7b4e389da4f94d614344f1a9c
@@ -910,66 +891,69 @@ ciso8601==2.4.1 \
     --hash=sha256:fedb48c008b1c6559f22588929ccd331ea25cd78b33f8f77364b512c8c0db415
 cronsim==2.9 \
     --hash=sha256:fcee664c9a206ac06913d8fc4b41b5fc1bd9c38b8242b0d5cb14d21f142b8bda
-cryptography==50.0.2 \
-    --hash=sha256:0ddc924c04591c2811ca024d62ecad4f7f6f08af8939c211438f48a16bd23602 \
-    --hash=sha256:0ec5f09541743261e66e291b4a0cbf0fb2997aeaab6d9e9c740b9dba1b58d1c2 \
-    --hash=sha256:0ecbc5652bdb6fc9eaf89a7d196e20941adfe812f43bc4ca05d9150496821047 \
-    --hash=sha256:1981f1db4630889b9ef7803fadef12b056f428cb6b85c27ba57b774793b6093c \
-    --hash=sha256:1ba34f04897fcdaa73f74145c25f3ec146fbd56593853e88adc2e811303c5f42 \
-    --hash=sha256:241449bf940a5d27309bd317e6f9a2af6932113818bb2b8f5c59ddc7ef16da18 \
-    --hash=sha256:25784ce8b9621c90c643efb9e1e2162ab3b0224cae446ad5e70e7fcb1ce18b51 \
-    --hash=sha256:3dc4fd8058cea1644971207d530e1a03a184a805ffc8ebdddf0599d78a331b81 \
-    --hash=sha256:4061c0079120205fb760c58acab6443e217307dcf05e3702cf970e0689972856 \
-    --hash=sha256:4a20ce1e5cb4284a86692fdcba7cb8754185c6b2e5c56fcef3751cf451d3cdc2 \
-    --hash=sha256:4e81d95e5bafc2d6e34e4bed780e53e4d5b9a2f928573428aa4d35fbec1eb0de \
-    --hash=sha256:58a0c478eeca76fe5e07993c5a0703def34a6dc6a0cda4f5564639b33112ffe7 \
-    --hash=sha256:58ddb5a8e3179d12f19e4ea34d2d32e9d63a4baa142c875c1eb59f41b7243acd \
-    --hash=sha256:630ebfea3bf689d075f82316324ff7433dc447fe6bc1bfc76524b74b4a9567d2 \
-    --hash=sha256:6f8700550aa1474a91e5dc07049c46f98b423b5b1ddd0483e0b51362eeeaf5be \
-    --hash=sha256:78198641e5be9521beea5aa782bb551a58068d10e6eb04c9c680c1b69f2e7d45 \
-    --hash=sha256:79def8d059362e7831389ed3be0ecdf58a89386e1271e35dd9f5af84e81bffd0 \
-    --hash=sha256:7a8701d6b584d76e909e3d305b7d126b41439876a5aaf76cddc67fc230eafa2e \
-    --hash=sha256:7afa5a6602a9f29af1f3a2965f831bae7c9d5d597b7cbb716d41ab3b7d89879c \
-    --hash=sha256:7b46165bb56eb4704e2eaaf86f3c940d19154535d9b0ca7d6d590b04060e00d5 \
-    --hash=sha256:7b75de3c8b3be1cdb1052747c929440c3eea46c1bc2cb8a6e3a48388e9b7b452 \
-    --hash=sha256:7c6d0330c472d96f6a6afe24d80dfdf15176c33096f0a4397ae4c60f3dd3be48 \
-    --hash=sha256:828d49b0ff5a0e3975865571c5d91dbbdd0d38d8289b249a163e9425413a5e05 \
-    --hash=sha256:84f964e537f916e2cc85199e5a88742e964939b575ac8598b3f9d6cc416cdaf1 \
-    --hash=sha256:85d0d9a31b9098e98534226d5686b47264b95e62ce459dc2e62fdfc809f9fe93 \
-    --hash=sha256:87e9ce85beb6b328ba370cc6e6aea483c92617b4c95b1d33a49297eb662bfb04 \
-    --hash=sha256:8c71ba2cd31fc93748c38e1b613200ff1c2665cbfd5341fe3a61cfde35a1430e \
-    --hash=sha256:92e665960f25fcdc73725b9cec7a3824f279ba97a98653afe9ffac2e43668f67 \
-    --hash=sha256:94e5e9f108ee10471288214d3d233fbfbb492840a8457eb85178d643ddeb32c7 \
-    --hash=sha256:9c8402a82ea0dc4ceeab793db05f0fafa8ca139ca34fcde5df0f596103c74107 \
-    --hash=sha256:9dab55f57c74c3cad24c323bacbbd04be4705ba6eb0d92e920b1fc4837ed5079 \
-    --hash=sha256:a582ab2ae1d34f67112cadc86702774c9ea4374df6bca6afe672817203c99134 \
-    --hash=sha256:a6557e5f38e065ca9fbdaf7cfc7435ecb1d113aa81a022d1b51921ee7432e227 \
-    --hash=sha256:a9f7355e6fab51f6c369b86fb7571cffa05edee2c2121e0380a37fb9ac1cd5c1 \
-    --hash=sha256:ab50ee449bf968271e820086f10a33d101dd060370abc10bcd22279be2656539 \
-    --hash=sha256:ac9ed99d81760c62fe89d5f0815cdfa1ba9a35141cf30f1c2d044f04b4803d2e \
-    --hash=sha256:b13478603dcd0a2479ff8e87e2c19a7d525734686fe3c49542472293a204212d \
-    --hash=sha256:c423ab384a46c4dff7217b2ea5ba2e11cffdeab6441acd04cf65a369caf0366c \
-    --hash=sha256:c5e67125c7dca78d199ec4e116aa93dbb83494808ecbb8211a2cb09b1bf41dbd \
-    --hash=sha256:c71be1cbfa5cd9a41ee452acf1eccd82b2c05950358b106ec8ceb83411d1a020 \
-    --hash=sha256:cbc8738fd8526d80f35cb3a40d41f41a2e7030bb3b18b09a6778ef63d291c2fd \
-    --hash=sha256:ce47f66801c20ec6c6632453bb5960fe38939e9306970b48b3a5a26de7745d94 \
-    --hash=sha256:d370b8d1dfcdf7130178137f6fbee6140774a1acc6cacefc4b42643ec11d0a3a \
-    --hash=sha256:d38cdff612d06fa6a32840d5e1b1f7a27cee4a349aa9085d94a67789d6bfd408 \
-    --hash=sha256:d8947001be83df1394050758ce0e745dd74fb134eef0a4b5124208dfc3a68c37 \
-    --hash=sha256:deb9fde5c60e437ee4821bc9bc39ff31b42135c27e1dc61ef0a629389c1de62e \
-    --hash=sha256:dfe9763530994147d9af1def057a5b9658b00e8f8fe8743d144d1e0911c2e454 \
-    --hash=sha256:e105ab60406787da31fccc883fc0f733af1efd78f0136a4599692c4083a73d0c \
-    --hash=sha256:e275096ea1e60cc595cda2836fd4a6c725d1125108b868be17f53684d164e2cc \
-    --hash=sha256:edc3342adf8f697fc5f59c887a304356f147b397809440ed64e2fa6af2f50f37 \
-    --hash=sha256:ee247f5c245c9a2fe7c8e2214e295918838e44e00a45a6718451e4004219e767 \
-    --hash=sha256:eef4c2f3423810b3070ab391f85436d2f8bbfcb286ac15cbc73190b3563b1f1a \
-    --hash=sha256:f21e8a22c8605750c7af886bab299a363721264061b4ac0a30efb73cfd58efc5 \
-    --hash=sha256:f265528741e048bce55c3463ed721fb0aa45a5888d8add8cfeccb3035451bbdc \
-    --hash=sha256:f2f9bd7f90c64fe89253f0a2c05e3c4856072660429ce8831b4235bf29403a67 \
-    --hash=sha256:f785f6161f202ab04d8ca194158968798e480ca058943907972da5f12e2881e8 \
-    --hash=sha256:f9f6143a8c75945eb960d9eb98905a441394abfa24afaae239d514ffb2586480 \
-    --hash=sha256:fa8f5efb344d6908a1ce62f4a24e2e5780f825d6f53f5f50ec5ffacac72936cb \
-    --hash=sha256:fdd28f912fccfec1846a94e2e1e8f9b0012f557f0c46fe4f3eb0d7a87afcf90b
+cryptography==51.0.0 \
+    --hash=sha256:007677e0c867b98b5c94e1e907a8414deb35df684af772cffde4b02b78e898ee \
+    --hash=sha256:0078bf2dd3721c224299553d04cb6655ce80618346911c22bf98dab8e84aeaf2 \
+    --hash=sha256:03831c5b3f75173083478bf02b4c478e3c9df14768d85bd1502bf5f8475cb989 \
+    --hash=sha256:08c6df8cd70b341716b5e579220faba357fd17679987ac26820592daff36396d \
+    --hash=sha256:12a73c2270a45e622c35426c9c9886b4d923e249da38e8236e55d4021e79f5e8 \
+    --hash=sha256:16ac4f6d99bc5d1c5f21c37414b0c2feedc0fc6db8c8121f58a14941b8796e28 \
+    --hash=sha256:22442939a9710f178a80b08f7c16f18528937c9ab4f937a5c71af1fb462a954b \
+    --hash=sha256:25d1c32715cdd1580e981916c7ea59609b3f107796813377b9febfff8d9355cb \
+    --hash=sha256:2ba0ff8bcdc3f3da7440568ae98ebd9ca66047ffc0d9d690b4caf9faa9d8154f \
+    --hash=sha256:30e3a43bc2e8365d9674ad4259ae4d8921f81e8a8e6a8d31b73118a3f4abbe21 \
+    --hash=sha256:319bd6145cb7b91648cd9f928d11316ede0b233abed955de058d844436e6693b \
+    --hash=sha256:328c29e3a8f5666ab36c117292387caa9826444adcc0092404b1e98e37824121 \
+    --hash=sha256:3898e3430c0dcdaae7baa136c9c9c309db4b98dd6113fe4284518285a0fe13d0 \
+    --hash=sha256:3d2573b7f3ff3d26d5ea1a6dc2d856f759d5a5a61d584d28b388cb35305b2a99 \
+    --hash=sha256:3dd1512019d97b817b7c6f1ca30e9b23ac75c23485057c00388ad5fca9a903a2 \
+    --hash=sha256:4476bb2a35b4d803d91fd0744db900db19860d8cabe3027ba166a2dbef00ef9c \
+    --hash=sha256:46073c86a52cf41af1053805513879cc0d045a50d9e17b10cd59e28a9291360d \
+    --hash=sha256:474dc22c8ebf7eb1c7fa3a5ac64e459e830301de37d63838e03f7c6e488dde68 \
+    --hash=sha256:51e66c9b84f2ad66593037b34b5e1301a1fb91bbb82c0e5c03fa4dd6c8451140 \
+    --hash=sha256:53abe5f651e5413469c7b67dc4ee0a39b856c63474d0600feb7df17dcd786235 \
+    --hash=sha256:58d983eeb5813ada63995aa492d03e74e3529532397c4eec6919b8976107f62e \
+    --hash=sha256:62397b8cf8f451775384317245259e571889d1fb386f44e38270bbd785f11514 \
+    --hash=sha256:625b3525aa9d5d6533d3a4c6d16cbfc2fb399f6eebce03cce4bda4aa23ac6b13 \
+    --hash=sha256:6486d026e6ca12fa9908849e82b48485d2ef7506bc5a6f3f588a334f318831b9 \
+    --hash=sha256:70963ef18bb8e87c1db79ec86f5e15a72a0fd2487f1cb55341f7e5b9a3e81656 \
+    --hash=sha256:71d2dc15b4ed9b29e432fde509cafb03787cfeb04119dc1053e7af1ba6ba85c2 \
+    --hash=sha256:737415559b4dcd89487e84d3bf1960e80c9d5f4a0b7bf565d82cf2658762c499 \
+    --hash=sha256:755418d59e38def1d63670a59bacb7316b51fa061e0213c4d6111779f5a79ec1 \
+    --hash=sha256:76efc1321741ca418fde630ed3403e281b286db6ecaccf74b5f84bb6b462a57d \
+    --hash=sha256:7a989952cf8699bd290574e12e0c743b7d3ddafcd30d6d040f22ecad4c16f3bd \
+    --hash=sha256:7c46e943c80e7ece7a5820b282d75173ae14a08e809e5cd3e5fdaa86c4c58fcb \
+    --hash=sha256:82514ea9b5e16715c8c1c758170b691ba36ecb4224088b9f6e85acf4f89ca690 \
+    --hash=sha256:85f1a7e52e11eb4c6080862c1e9585b90b55f065abe3e72ac8096fdc74a543a0 \
+    --hash=sha256:8671127e4eee73f3d67b1e64f7f88fd202d127f01d1b6ad76187881095fc427c \
+    --hash=sha256:8f5676bf6cbd9ada7a24bd0e799acd64e806d8555fad50cae351b29ef52a2a43 \
+    --hash=sha256:8fee66fa5555fb4971c199a77ef398e36c4b38c7ecf7307d3034235a49e09d55 \
+    --hash=sha256:929ff8f2db503e280c3bc051deb6c191cd16a37bcf4389f8535ed8e663fca062 \
+    --hash=sha256:973d0073dfce49d4dfa13cec33bc3d01d771743ce8753822152f5b8c1e8350d4 \
+    --hash=sha256:9d9e753e740d4435d19fc16411acd4b0d1f5318773b5e4ce03bbf1ce11aa42e3 \
+    --hash=sha256:a07a2e5d26fc430e61013026a98d72025cb84354ead9f28302232ecc5facb946 \
+    --hash=sha256:a1c141af084c6db07111b95bd923e41176888ed190310b2d71d725dd78605e54 \
+    --hash=sha256:a7ca779c55fecaf4bd19da6244b547f1f890f33b099d409975b9428a00951f77 \
+    --hash=sha256:aa8b383bce542756f53b30129531061bf235879e8d2b62e916168865a530070e \
+    --hash=sha256:ceab773e137cf710445de136cd4ac3f5befdd8bc88d11e109b2a59aad7c581ab \
+    --hash=sha256:cf3337d021cb846fbe5aee10d215c586bf519990f0a81f014c06eda11d9ffbf7 \
+    --hash=sha256:d25a5503a318d2170fed51052eff2ecb370d93be02e9ce76b851017461bfd359 \
+    --hash=sha256:d377381691102a232e35e8f9a2e43db430e059c62a4b39c747826e630ad694c4 \
+    --hash=sha256:d44b24206285d3dd974b72a46656a2d396bc209695df22146771540ff16ecc10 \
+    --hash=sha256:d517635b914155d942115e8561a6fcabfd3f7e1c729218014d8b48e74d23fbca \
+    --hash=sha256:d8fff3b8bc172b64e02ece0d06afb10fd998edb1f3d9e07c44fcfbd634c985fd \
+    --hash=sha256:d9773a19c57126d255a7fa3ca00138e2cc829fbfa3e69b1b268a32bfefa4999b \
+    --hash=sha256:e032d1c25a1be1967c4e6ccf5531a7a59dcba3c2d8ab6070831bd7b59d4d18ef \
+    --hash=sha256:e0de4d4939458eb3e8efac86b398959959930babc6931572792f9ba8e5c5d47d \
+    --hash=sha256:ea66d4ae1199830d75f9a0a53ae019b923d41a8822a3f93949cac46b041f5dfa \
+    --hash=sha256:ec2dae4de10ffb3679e1b3428e9ddb78b6aa9e8212bd2386cc923c117682c989 \
+    --hash=sha256:eef8e1b3a6b787fbc128545cf805d9bdbd6cf5e36eb0a77e64b588843cd4b386 \
+    --hash=sha256:f709e56f2f734f5b636f7bee7142a1c0028f2330ec851d38dc283ed618f2c873 \
+    --hash=sha256:f757462a434cacd8ce84f669b6ff375bf4dcf15588bbba66fa8fd0ddb8b6483d \
+    --hash=sha256:f8434b57c5dcca187a0421e271ebd51ac0df08f463bc8588c91edf289880357b \
+    --hash=sha256:fcaa9b98387a833007393c001d9700111350e923585c791f2bf49d3fe666981c \
+    --hash=sha256:fd40a5dd73f51d1e9ffb9dde628ea03390b184ab13189cd48f1c97299ae9f9be \
+    --hash=sha256:febadd893784b9d2039eeda1454424775927a5b0b0615f9230c0b0fda08405ca
 dbus-fast==5.2.0 \
     --hash=sha256:0858d3f0a9b9fe506e6847c8200e85fda4b62319aa5712e61dfa696f19e0d1f3 \
     --hash=sha256:0a772708d25c11e980642781f603882e3dc51b5767be19075ffc5a484c4d3411 \
@@ -1287,68 +1271,68 @@ greenlet==3.5.6 \
     --hash=sha256:fdacf26402389bdd89857ad3c045a26fe8f3314f9a8b28226f82f88463a65b77 \
     --hash=sha256:fe3170a69fe039b18ad18171e66faa9a75f6fe9d78f968fd9b54e09fbd714d81 \
     --hash=sha256:fea4427d1ffdb3b523d7daa6712038428a4c16c450b9777bdd1221cfee0eab49
-grpcio==1.85.4 \
-    --hash=sha256:04cd455414321fcbe3c7ca87dd908d53e6d09fc98a265faa9d1c5561f4bed5a3 \
-    --hash=sha256:077c1cf5709fa6050b45e3aa58084c199442110c6172dfb42ef8a42104f92183 \
-    --hash=sha256:079ff0804bef1620e68fa5e0e071b9af1cb3fa83eb6949a2749a54114078a6c7 \
-    --hash=sha256:0988d60f32439566cb4e66be42e2c6bf6e1403177d41256dd87b4a34ab8c95f7 \
-    --hash=sha256:0b35526d76f0c4adc5878e9f7a4d9a2904df77c442c78a1c744a8c321bf19d2f \
-    --hash=sha256:0b682bd6be9a621fb30e04364b0236f830e713add877c6d09527142a636adfe9 \
-    --hash=sha256:0d5202bae602cf80f762c3cb5bf9390577ac3e00e6a3aadce5b7aadd0f2acb57 \
-    --hash=sha256:12279daab9d1777165bf2150da1ae27b53e50ae72775fd8a87863d046eeec01c \
-    --hash=sha256:1336d6e9a4db60f17d6ed34ff94e9d987ba70faf1f6fd3897b335d58552eb96b \
-    --hash=sha256:157eff419b9ddeb5662106a2f940590bb70d82f3efc229e9347ae839e0bee0a4 \
-    --hash=sha256:19e40e78581a00fff8d8e53c0c0faef4aa53eb93937cf79b0f312db0148053bd \
-    --hash=sha256:2499a2a8b1eac38b2845849a2b566b3d424ccb6dc5b11659c9dc71a3e486621a \
-    --hash=sha256:2a471210eace83a9f2cd7445700a7f41eab2c261bfd56e02330105476200e47b \
-    --hash=sha256:2bad38694cffb899a8dc059704d997b1926065cb213135263151d5a7e89d813f \
-    --hash=sha256:2e8d4afceac7a89563e9effa59aa41b2ce866c781aba8feae950a750b50c9da5 \
-    --hash=sha256:305e3783e3b31f92283d6d2aec75c73387cf4c93602c7c0334f3a89ae38741d3 \
-    --hash=sha256:38509ee4053ee7561cc35afc57af236bfeaf5056d96be6bbaf1d294ac3f90535 \
-    --hash=sha256:39a5ec3806267c429612830990439c0998b908b0b06af9117e1feb2ff165d982 \
-    --hash=sha256:414cc472c74e3a2d633c752f4883b3a08f0c982b38c734a735de34b60cea91b0 \
-    --hash=sha256:430ab5e72d230d571cc30b4fbf60cf626c443ac39860092f76dfaff28bf0f300 \
-    --hash=sha256:435706a011b14c4c1837f113de5e4c088cdcd8bfe417c2aecfb978242a7ac70f \
-    --hash=sha256:45c4efd77dbfbb92cfebe493518c7e2a97ef3f4da2673508f81214b7493d7cca \
-    --hash=sha256:473e1094f86b0969b79ef26d68036c53a3027bb592df2bc459862303a8a5a529 \
-    --hash=sha256:50478e311857e6aa8ed8d5d4df029dc814e8d7a01b49670156cf1d1e75d15476 \
-    --hash=sha256:52dfabe3169170c653adb33093ffea597cb557ff5c16273a9023314430852dd7 \
-    --hash=sha256:56d2108453468b0cf0653762de4de4a7b8d3b093e85905d3cb18b6990c4e8402 \
-    --hash=sha256:5c4add0f3c0a0dfb46b98331b3d6f656e280c5554a78812a65cca8387780f388 \
-    --hash=sha256:74a09c600c533d2c958a84f1f7b681668183b8b26779b3e93d60d53e98ed5a46 \
-    --hash=sha256:7641626c41e0353c2057e62c3901a6acc4ebea34a1b1501157a34530f78dcd4e \
-    --hash=sha256:7a871bc77acf14d75e7926f1d2ae445e02bb9ff71d61c5d0901c0adcacd2ca87 \
-    --hash=sha256:7efdd6c51365c98b274b2d7ed16d3e786787b7685b16402995e1aa141778e3db \
-    --hash=sha256:7f0063de01c843c065e725fcc8d43561f5bbb3acdf804733c545730e64b8ef1b \
-    --hash=sha256:8265d8c3f725cbd24599d5ca27e3aa188a1234c3b85505e6531a07f43b34d029 \
-    --hash=sha256:8296f87b625f42873fbf29e1c93d453381376095bcead3ac5d33d9d68f935826 \
-    --hash=sha256:867b17777910c92baa3cef2a1f91d661a250a85e9ea4d664a0ebe05bc97d2bcf \
-    --hash=sha256:887d9bed52d9974149d7f108f5a064951cb9b72524aa5fdb0248334fc9ebb8c2 \
-    --hash=sha256:893ab605f59a97056d8dfbd648439cd8aaf1ce3c8720b099978efa9bff574099 \
-    --hash=sha256:9d90638d13d8fa2cf32eda5ab8ad648ddcb1ba32dd6c05a57a52f1c98903b778 \
-    --hash=sha256:9e4ef3195d98fb8bcca12ca7ca37736c9b62b477d7fa9ca044fc989f2e8580b3 \
-    --hash=sha256:9e78838f07c74cfb51bd71cb48ffc863ba6303ddcdbe462e840fb6d75c979cf1 \
-    --hash=sha256:a5e3e7aedec1df34bd65e8ba71da8f2d1d7da7beb0bb12b749481eaf9869486a \
-    --hash=sha256:a6d1c849a084846c1a0c8b8496024d8dd41d9cb964d5ffd73e8a316f315de19f \
-    --hash=sha256:a94b14d02f6c1a2434092aa9b70f1c1f758320f6917a11a11bc7a35b2866f9b2 \
-    --hash=sha256:af28a0ce17fddd712a8373552c7126aa56d5d518fdc9d089d9338403b2caada6 \
-    --hash=sha256:bafcdec12b152d83b0129d628568435e5db73396ee43292adddda0d08e52761f \
-    --hash=sha256:bc2d0a5876c4cbeaf9576db1f36fcee2810c506a0b677608f505e7c8c82a605f \
-    --hash=sha256:c8fecb1115ed4188eaca570f2111f9573e75f89a3096c696e31014e1f608a655 \
-    --hash=sha256:cb33c14aed353483b053e85614befd7862db0db27e32c54666436827a45eaf74 \
-    --hash=sha256:d656a4e6d18ad7f3451575a7e897559377c2b9b8d95dcdd77083971b3b0edf33 \
-    --hash=sha256:d9b21ccb14c89638504a9e1ec23d970d2ba761a400a4e1722cac52b8f570c5e2 \
-    --hash=sha256:e2b5d191750e2af2012c3e7077b0dea4a0d0dd83c45edddb9306c63d45c27fc4 \
-    --hash=sha256:e7db4cdcb310d8b3c5536b41c5d6f639b3242355761d730068b975b98d3917b4 \
-    --hash=sha256:e821083c72a2e89d58cecd3e5a84491ed2d533e2d898e46a86a63cb5723d5ac3 \
-    --hash=sha256:ea41b3e068191891579101a1ec7360385109840ff85c3109a7b28e287cc573e3 \
-    --hash=sha256:f1c2213e59e45a342ee71bb593265fffa9027a4c8cf00f8cf3cc217bc3c75a78 \
-    --hash=sha256:f279c333de857630e12ce2751672cb0825d1df2f6f2ec209d0d40f86a26e4ac3 \
-    --hash=sha256:f8465854ab700b4f85ab2abe9a18337b3b85bbbeced019567a0d963eaab94aee \
-    --hash=sha256:fb6badd7220f355ac0fc142b986d389e437df7507e4c92b5492efd0b2dcd149d \
-    --hash=sha256:fc549152a9816e12d29743753e009516bfbf472f3437413eaeb1f03b939a0de0 \
-    --hash=sha256:fdd65fe8df4462a32f9f575ab9642f7f7f2cda157a6a7903d20824ab288c8d1d \
-    --hash=sha256:fdef87319acc8cf73b31c0c010139a4c2b68452772cde86e63634a1100eafe20
+grpcio==1.86.0 \
+    --hash=sha256:0108144acfc20b248ff6c015fa08aaf74d4f8c306f652d51a1d84dfe8f84c8d5 \
+    --hash=sha256:03d72aae6f35a5b6b6f00fe077153e2ddeb47cd936d791f0a236b587a425816f \
+    --hash=sha256:05f5422dff0c76a84ea882ad3bfdff57c3e451ef86b41998e1157dd090818601 \
+    --hash=sha256:06a04a04d1da86161175bc529ecce34ff7a7a7befa8551bd3da766eba344b84e \
+    --hash=sha256:124fc5cba154306621afd7cd392ede7609ade119075fe59e574b0976e5f770c7 \
+    --hash=sha256:127090b9b9eda3884aa909f52956f0db271156465ee1df8050c77e1356cca20e \
+    --hash=sha256:1cc260ef6da895a237eb2331014b6ac49f1ea92c36e6eeaebbf3f6f662284d83 \
+    --hash=sha256:1eba68c2861d971eb527852fcacaee98f0458c5247ba70166b235fdd81fe70e8 \
+    --hash=sha256:1f6260eff94727f229b3d9888108437605867780ab3ada4ad111d8a59ec41746 \
+    --hash=sha256:1fff0d62aac08d0646398cf20f412165821343c67915f12cddd61b36d2a164de \
+    --hash=sha256:252acbb3d7998a86d3f20ef9f6f0cf875a4be161f3ec1371ca2688e7dc04b501 \
+    --hash=sha256:25be6bea70594c519ca6cd3c10c12572f5bb1f341b501f27994d20b538ffaacb \
+    --hash=sha256:279e35b453bd56c33b372e1d70a5b7af47749c2b2c8045d6a51e462f4b386e18 \
+    --hash=sha256:2a9477cea42980b084f7291be7557ddf227abe0506e2fa1a472763a45ad26880 \
+    --hash=sha256:2abff0d9fc4ddf18b9cc5ad9c6464065eadd8166dbf752ca8321f69932173975 \
+    --hash=sha256:3010ca98899cda6d8de08cfb8a853c178f323d1129a338f74517034933156f75 \
+    --hash=sha256:34bda042fee510e7fc30c4c7b4e817cba2e75cad47f6ab007595289c36ad1638 \
+    --hash=sha256:3764a1f737bc31853148de29c3f13ef046296f6964384f6dd2305ad7874d28d0 \
+    --hash=sha256:3b00206d1f5235394105cd1b1fa940fc7c374b6f092d114ee88f7afaba35f831 \
+    --hash=sha256:3d7fe49fadd809f39ed3ee4efd521416e702e925fce8d44ae9dd871664f18c60 \
+    --hash=sha256:3eab914117329874ce1b1906c64046d5059ac86a04679198ec9313571fd1a37d \
+    --hash=sha256:47ff57b52b733cf9b1e25efa7050d565286a9adaa0b86cda93ead1a61fb8138b \
+    --hash=sha256:4d8c823c00cb3e04cdad1371195feb71bd481fda8a2288ab861470a712ce9e2d \
+    --hash=sha256:4dd2a0c9fc196a1151e12e541ca96d5c0eadff9d6bc0d0a5dd21feb0decc61da \
+    --hash=sha256:542d4c139283b6789041d49017560e7f912f89c0d065f44925a810b4287ea6ac \
+    --hash=sha256:548ea59c81a96cb4b6f6fcc3053f699936a863c627a45384d38c5b70c3a36dd9 \
+    --hash=sha256:575c25ca0ab31c218d7df321b26d5b4254923d020ad947d8bf88e349cc3aea97 \
+    --hash=sha256:57c2ce15038c54822956bacc7747aa705ae39e85d82a8c35ef5a26a4e680438d \
+    --hash=sha256:5a4bce60490d6a89fd519d864c1109162b9d10ddab7e2d59f1d8df1e78519f4a \
+    --hash=sha256:661b058cbd13c49d8d4c2120b83c217c7a6eceff9aa38913a11ca8be12dc6df4 \
+    --hash=sha256:6cad3d405f2e6e4d2d3fbfe067bd9831cc1e90a7425c759534ff7ce4d60721b0 \
+    --hash=sha256:6e1c88c0ec8b04e38dcd8e42396d9558c6eacb7ec7efae1ac2821bcdaabef7f2 \
+    --hash=sha256:6f40704bafe7c785756ab1fd10224d8fafde8b23dd6ae850a5e7073efcbdf336 \
+    --hash=sha256:6ffdcf7164314fa12b3776089a173224d17f40df5609c8d7386aaab758be2c4c \
+    --hash=sha256:7142c2f150e6196367fc85ad83b5b56c9bdef987bd05eecadf7f112d93e43f76 \
+    --hash=sha256:7cd192868525e6fd09c4f25ff7363fb4957ca59f4305f7e432573da088038648 \
+    --hash=sha256:802155da8a7e1c607ddc82ffb7dd6f7fc2418e032169e1d1b3554c214e2c9284 \
+    --hash=sha256:880c388602a5f6589728bb9ece688114b1f2db22fce8f0325c278f68997af2c8 \
+    --hash=sha256:89c611fed8c28cc7963d92ce5364f4f380c8928186db90b636046aa52944cd5c \
+    --hash=sha256:8e77318897f99c91a1169bd563a69aa99de55ff75a2b6f1e4602593d5b3e7261 \
+    --hash=sha256:8eaa374e482c2f46cea30a1c53e46697d2ade19290fa6632956203d8f7ccd501 \
+    --hash=sha256:95320480e43edb6795cdccc3316dffbf4d6c81e1cca0849f37b6791882ba39be \
+    --hash=sha256:9940acd2a95d461ebe1943ed42b80a035069cf5821fa79a743ba1cd82065a240 \
+    --hash=sha256:9b4d0de8df5d8e58c6086d2c2e988bd6e9fa0d26dff4cfb14cd1404c018f3410 \
+    --hash=sha256:a57fcc5c3aabc0070880187a6c49d422af7525fee4be230b60dd1f608e8da997 \
+    --hash=sha256:a7d969459deb815cbb8e2a3c3a445df1836c55c32f2a94f208bb09c9ce8d4580 \
+    --hash=sha256:a918758e4721e6d0b1586ae9ccfbffcba811d46ff886aea618390ad702f39bf4 \
+    --hash=sha256:b1f9f2bdb8d9c744e3d3f6fc5f2317dd42338d824f5fe967a7f3de898c874815 \
+    --hash=sha256:c3b041af9830f9433eeca3bba534e2001a17be64b5d48786773be2818c99c174 \
+    --hash=sha256:cb4523c25d1d0ef582c27e5007cbae30c29e392a2e5b533f24830f4088a71ce8 \
+    --hash=sha256:d0346dfab4babf8741b403eb52bc266c832959a81fb566b9eeb6e9ab3827b7e3 \
+    --hash=sha256:d25d1b81de0475430a50677d7e89775a486f5901aa047426d2903fdebd38ef98 \
+    --hash=sha256:d624be31244efd7a8e819cb9b4c0b072483b77adc1809be5c0abf4f8b5c9adcf \
+    --hash=sha256:d822d38ac70742b5f1788b06529bdd243c1c172b8d3c05ab16f7b20e711e2f8e \
+    --hash=sha256:dc77c6f0c20d78ed200e07d7f2a0dee94b18e54aa8e79f1b5d35c041a71b1500 \
+    --hash=sha256:ddf72d915b1a2d5e2d1ff38b8d317c6163e556cfadd6eb4029494cb254bf6b7b \
+    --hash=sha256:e235c7ea8edcb317b73df6e131a0f230d7d2d53747c60be5c360a86a7b938dba \
+    --hash=sha256:e59c68f643224faac2e62e0d77d08329d7ae81a75badef7da816f34f60d24128 \
+    --hash=sha256:ed6430f75d8db431623dfd389da761066fe832e5b61c0954a2ae87a45f2b64b5 \
+    --hash=sha256:fb281b74217d180c67ae8a074520d31be3144f0182c3c65ae44ab6bc9e80cbae \
+    --hash=sha256:ff1af6568b843f50109adffaefdc3349f6cc8a105aa9eac27d2dfc7901569919
 h11==0.16.0 \
     --hash=sha256:4e35b956cf45792e4caa5885e69fba00bdbc6ffafbfa020300e549b208ee5ff1 \
     --hash=sha256:63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
@@ -1413,30 +1397,30 @@ habluetooth==7.1.3 \
     --hash=sha256:eab75b5667a4b6a794589642bf080d2c68a83ebb9d93dba3e8083470bc8babc2 \
     --hash=sha256:f008cb0811f5b19927748cab0c51de55a7fdea4dddec7a685779318b9f6bc90f \
     --hash=sha256:f01cb142eec77d5f0b6ac4401f58964cb329faa2290aae42084f298f8cd3fdf0
-hass-nabucasa==2.9.0 \
-    --hash=sha256:99999d097fb7c01fc6b71a47670ad1e3858892e235bdae2c66001bcb3bea5525 \
-    --hash=sha256:b9372eab79c51d734ea7b2fa51974893018f60ffdcd9f71462550adcf266f1e5
+hass-nabucasa==2.9.1 \
+    --hash=sha256:32fce895689b58933db91f45b655ba54f1362e7995ffeac9bd48c12ea1edca9c \
+    --hash=sha256:41f640fbba4a82da2b7de68902af7d8fa631ff9a04008c901a8ad12dd3b68173
 home-assistant-bluetooth==2.0.0 \
     --hash=sha256:3febd16b194812b156024d9bc8ce8ec7622cdd8d159047cac504cc77ca034ea1 \
     --hash=sha256:8d7c2ac48c303adacad73cb6cdfe7710f2fccd2a367d4c3106acf301b0d22b91
-homeassistant==2026.11.3 \
-    --hash=sha256:1812e29d14ae255441427abdbbb14941e753689f7add6c967f9d6075fd97348d \
-    --hash=sha256:8b437172121d48919e9487f2fb91a78e4e0466f2e52f68e0a98a2ee72a1c55d1
+homeassistant==2026.12.0 \
+    --hash=sha256:6d43f624e72ece375d844c640a4f8e1a15869f29f65215f2b7503ba7043249df \
+    --hash=sha256:e7ed81f2a9e6176b7258ba1866291a6577a9dc1ae44ce191d6be512fe2dc232c
 homeassistant-stubs==2026.9.3 \
     --hash=sha256:829563ada8b7f680a669b2cd9427c37af9d9d9acb9fada12741bb9edf9992576 \
     --hash=sha256:85e2446adbf15c102eb41bd5bbec9e1ca34f2febbd80be5f4fb3bcf82555fbdf
 httpcore==1.0.9 \
     --hash=sha256:2d400746a40668fc9dec9810239072b40b4484b640a8c38fd654a024c7a1bf55 \
     --hash=sha256:6e34463af53fd2ab5d807f399a9b45ea31c3dfa2276f15a2c3f00afff6e176e8
-httpcore2==2.16.2 \
-    --hash=sha256:16051ae2a42f776007543f32de9349a317b23d2cbb4e1456b4bac0e88b87419a \
-    --hash=sha256:6c519d0f7b44f7269fa9bbb4d2763db395a4a2370f046d8e8e0a4b38227815d2
-httpx==0.28.1 \
-    --hash=sha256:75e98c5f16b0f35b567856f597f06ff2270a374470a5c2392242528e3e3e42fc \
-    --hash=sha256:d909fcccc110f8c7faf814ca82a9a4d816bc5a6dbfea25d6591d6985b8ba59ad
-httpx2==2.16.2 \
-    --hash=sha256:748b615678f07d8e3b183efe81ad13b655ca88bfc56ce4589219b2d442860574 \
-    --hash=sha256:f05c13aade4c45dbf1c9060647a1058f0acad62398fad96e741269edb33d46f5
+httpcore2==2.17.0 \
+    --hash=sha256:72e3674317e5d6bdfc4ca5ea52e4b05302b0b185f95eecfb7dd9399230c51a6f \
+    --hash=sha256:cf652b1f8e892ada4ab189b395c444ca3afbea4cb9a05f9a8359431228c0d040
+httpx==0.29.0 \
+    --hash=sha256:6734dcf742ced6e8018e45d3f9f7728975b6b3e1085a24f3e2c056069d858bd1 \
+    --hash=sha256:700928ee6c1f4213795e67c47eba8f8553639069fea89199f71d654e38edc593
+httpx2==2.17.0 \
+    --hash=sha256:4345a932391496a082b65929f72260dbc9ce5cd2d21bcb28d00f0569935a6eb1 \
+    --hash=sha256:807d9eb393c8d8c20accf33a6a596343dfda6c7cdbcb972ed4163c900dcdf89f
 icmplib==3.0.4 \
     --hash=sha256:336b75c6c23c5ce99ddec33f718fab09661f6ad698e35b6f1fc7cc0ecf809398 \
     --hash=sha256:57868f2cdb011418c0e1d5586b16d1fabd206569fe9652654c27b6b2d6a316de
@@ -2564,12 +2548,12 @@ pynacl==1.6.2 \
     --hash=sha256:d071c6a9a4c94d79eb665db4ce5cedc537faf74f2355e4d502591d850d3913c0 \
     --hash=sha256:d29bfe37e20e015a7d8b23cfc8bd6aa7909c92a1b8f41ee416bbb3e79ef182b2 \
     --hash=sha256:fe9847ca47d287af41e82be1dd5e23023d3c31a951da134121ab02e42ac218c9
-pyopenssl==26.4.0 \
-    --hash=sha256:28dfcce0162b9211413e26dfbfdf1d24317fbeba18fc93c12400a1856b2a0bc7 \
-    --hash=sha256:f0eb0cb2d581d3ad2b9c489468485e7f2ab6727d08401bcf9d824c3caddf3c1c
-pyrfc3339==2.1.1 \
-    --hash=sha256:4973172cb8b29c14caca7f76e6a52890d9e59ec2722dd5eb29b7fdd9fda2232f \
-    --hash=sha256:b144d63819bd4c1ebf9cb57e12f4cba567fcf23d6e8f2f829ba9c7810ea4b951
+pyopenssl==26.5.1 \
+    --hash=sha256:390635a570ced549027a8cad18315b2a08c6c6fa06a71d6ad0cd3bb40bb1fcaa \
+    --hash=sha256:4bac4bdf7c4a8004318afbf6291b0a67da0ac5c83c70a277215cd7a846f5df1c
+pyrfc3339==2.1.2 \
+    --hash=sha256:87a8c8567da96b618e5604e9a9e9bf6eaaa9cf676181b78edb63d29a00f110f9 \
+    --hash=sha256:c2db465c924229de372e1480da8c32d9b9658b39485daa2fc5467e263f5eb3be
 pyric==0.1.6.3 \
     --hash=sha256:b539b01cafebd2406c00097f94525ea0f8ecd1dd92f7731f43eac0ef16c2ccc9
 pyserial==3.5 \
@@ -2660,121 +2644,121 @@ pyyaml==6.0.4 \
     --hash=sha256:f1a4a85b419f5cb6470dd4be5f766bc59532f11b9c22c076b58a0348f05dca5f \
     --hash=sha256:f5c410f9e2ffc9286279a46f2e8c107edaf3b1123510af59c828a9c15b23c9db \
     --hash=sha256:f617e4e5c619fef5284335b24e3af3a77ce08dc5c389ff4b25033bb2749032b7
-regex==2026.11.25 \
-    --hash=sha256:0106ef9a24711b55c16eaccbfc424d569171a33e49c87b76c6ed953491b5e10e \
-    --hash=sha256:0115f4c16874c33ca151825796f9072e8479a15ca478b037f7a66274fb5b49bb \
-    --hash=sha256:036ae3dd8d501bd3b4daa47b17a2c1e4450b9707bf8e44b0a9b57d25ddd4c1b0 \
-    --hash=sha256:0638ad7ea6af26a17292f052a6eb0c883705e6dce257c3acc7a6b2bf035b7262 \
-    --hash=sha256:0ae36434bd171d7d138a5b9607ab03568f3ef39bd7e608017c41b5785a3b94af \
-    --hash=sha256:0cbe655d0760f0c35b3bc96b735958482299e38628c34c7f984e37ee646c0f3b \
-    --hash=sha256:0cdcd5a496f0d237a6b72b3ddedbe977a5389285899323aa9996889bc65f9ac2 \
-    --hash=sha256:0df60c883951880070720095b047d276818209c7e2c429a87d147478e7ed7e10 \
-    --hash=sha256:0fa194d796d1b566780d110fb9554e024951bc7e32bcfb828e824f43bd363525 \
-    --hash=sha256:107c35771878cf1cbc8de852fad98c31f0a57b9d4d556253a6a9b1f46eb3e910 \
-    --hash=sha256:172a9e24d11f83b9b7c117d649d3aca945654c9f0e7b82bc58432e1587153961 \
-    --hash=sha256:1b2558bd9b7e859b12dc1a9ea42f2a7e7689e44b02bf8cf20cbda099e9b91d22 \
-    --hash=sha256:2362337c8e770f9953e4fcacd497ede2266034d05f39b1924df31b531b50dcae \
-    --hash=sha256:25ff1f5932bf9b7f730d7645e5f1b805c5af1b035dd2463ff4d2790db144cdd1 \
-    --hash=sha256:2761609703da9991302e5bfa055e9443c355674442e20c2f1fe6ed9cd5974e5d \
-    --hash=sha256:28c3ef2d3f01573d6073b120117a2bc913384dd8191c76304148ba35416a0860 \
-    --hash=sha256:28cc5ed191729f90c9c34a80f10881205f4face5f85bfdabbbb64376fe84bbb4 \
-    --hash=sha256:2b7c11b0b87784e8788e57a327ca42a46b9c872e1149fb76139faab08d856eaf \
-    --hash=sha256:2beed38818535e4f2c93e809819decf0768f2290ebb3ba71aa83e0aef8a08120 \
-    --hash=sha256:2c965bb604d1a0b41afc13e17dc08bf1a7e60cccf96ba7cb35d28627aa64d5eb \
-    --hash=sha256:2e15e2991c4bcb5e52cbdd4660c60fc73d805671aa70b4cf5800167ed5e1caf9 \
-    --hash=sha256:2fae87c56eb07b595bcc9a0b5a769bf2ce28255ac69274d92caff5851bd78d6c \
-    --hash=sha256:3035b65568abb6d5984e137ce96d2e4fe98847cfabec09d7de5529c4afe2d436 \
-    --hash=sha256:30e9b4acf05340c6546988aa2f89407271fa3817b94cc7347c8c3753b88e288c \
-    --hash=sha256:32ff2775978074ab8f8545d3bd06d5db431573c84b1f8af05c94547b71fe0f21 \
-    --hash=sha256:33c7e04ea304141e2eb631d1f6843c5fa8c7f929299fc8c135729f43d5f1bc5d \
-    --hash=sha256:350b61e6e623ada1e7ecd1c4fe9b5f62739520d631dd18f260f220580b19a80f \
-    --hash=sha256:390db23deb9b207af2f995866f6547754fea5509a5708f7cf03a451e7213e32d \
-    --hash=sha256:3bcee2794059f4837d0fc4efb4f13fec7303c0c3f73ee1e3c80a3f1d6d02ad79 \
-    --hash=sha256:3d5a2bc8e35ce4ef1bab2a5c883bb15ab94dcbc8c2a1f46746e85d5f94aaf586 \
-    --hash=sha256:3e3a064fadee3ca0658258f3b94cb3cd39b7d81c2573117f2d467b9e58e8bb27 \
-    --hash=sha256:3fcadb67603da90bc3924e14eab9c13498fe438772b0ce43c425b261ab8bb779 \
-    --hash=sha256:41e8af4901110956eef9dd3aaaeb827a93d6a4a2def130f210c14f479bf94186 \
-    --hash=sha256:46621191673997662fa8a83fe992c607a026740271de73ca7e2b501793a1746d \
-    --hash=sha256:477c12d6aeb1c9bc64cff1d12930d0ac602e29102874b33ba866f7c851e1753b \
-    --hash=sha256:4a1741e7c48ce011ab9902c56dfe3d22bfe4d157c1ff70809f2191db2330144f \
-    --hash=sha256:4dd9412f1f4110a86985d637c4b8188c05bf4c60ce9f3c76f1026d3b4800506f \
-    --hash=sha256:4fa638c71088f8576ae56045f468c1f6ee7ef4e39d93cd81723eb390aee015df \
-    --hash=sha256:53c52450e5e92fceb23a4f10ecac4de31bf026fa41769c69db2e493c5b17989a \
-    --hash=sha256:544c87eb49bdef2069561c678ad7ed81998a4f026f9349db9e1cd09dfbb2968f \
-    --hash=sha256:551fafbe6eea758decf5d092d17d337dda4dacafcd9a5217718c9b6de5aaaaaa \
-    --hash=sha256:55c6d6e8e07cc90282046f30b4983aa9ffb47c8a35687ef6dbd02128190dcd70 \
-    --hash=sha256:55e51870b2c9c886ff35b6ba9b6c347cac637395daf7725549920b45d6594e04 \
-    --hash=sha256:55e5af78bfa1d45613451cfcf71340561b3f46ba12f6bd69bbe97e03018d51b2 \
-    --hash=sha256:58f352a5eb5d490bf33899bcf0c9a494c462c2361803f0233a36e407807eb6ca \
-    --hash=sha256:5a1e00b4c20f891c73f2d7876466386a6d0265bc6a07a44cd91b39fe6079f880 \
-    --hash=sha256:5b9e701281509047881d411b9fa84c5ca49207f0d1c2099f80f19244ee13df92 \
-    --hash=sha256:5ce17b6509a07141ef598e8ccbd321a48ab3705644bc4d1dfb94202d75104cd9 \
-    --hash=sha256:5eb2476890382d036eb66926bd5bf6607084507d2fad62beb3776866053d9fe6 \
-    --hash=sha256:62e262fa38e97bfaab449ff0386988e1b316110ab421345331bcd64df2c5aa4c \
-    --hash=sha256:6311692b3a004966b179316ee7ed2eae0814897efe77c9c61a5c63bef53012fd \
-    --hash=sha256:63657f12028add3eb6424ac46060b67e80e84ee23ff03ff1a169d6bd4be1e0d1 \
-    --hash=sha256:6f076dccd11c41c14064229eb3c2e1f1fb711782f558777194e9ab917bc64fe6 \
-    --hash=sha256:70df56deca24d25e3dc3d0559d2cbfc058225205f786413ed2a8f33c77127035 \
-    --hash=sha256:70ecb2a84eea54ee60a06b17b0a7a3ca6891ea34d49cdb8d34e8140299636acd \
-    --hash=sha256:7497344c407e69eee788618e55a67281705c10a3da122b29bd0d6ad2e11e3d17 \
-    --hash=sha256:78ac899483690c7b5981afd519f0806e5b4303e9e3055f8d40b02dbd5b94cb43 \
-    --hash=sha256:78c3f95a9ef90205d25a65519c282a8b2d23546dc91c257d96a6a620c7c9d1fc \
-    --hash=sha256:7af60e7494bdffceaf3d8ded53241058d97912bb495b0d06d87060dfcb84bdf4 \
-    --hash=sha256:7ecfb3fe9d1ba9123747e0593f300129b77a2270453eecfb80c5f9f33d0ba6de \
-    --hash=sha256:8ab0e6f9657f7460c886af5e0781372cee243705c31fab29dc43379860853902 \
-    --hash=sha256:8ade7b854a64f60b383248ae1a71991d578f3da388cde4cc9719936e00cd974a \
-    --hash=sha256:8c93bf0e876ca19d6d26a81db5a62a416388dc4d92f1ee1d3295476042d05324 \
-    --hash=sha256:9069362b3e3ad61f2a38e7df7c94d71f49fd48c101dcb3e442497c176932fd40 \
-    --hash=sha256:925b78c3f4c2e39cf51d432150b6fc9467894ecc95f8a3ea1103fa5280bec08e \
-    --hash=sha256:926dfacdb973c502b55da4c29623cd0cb2fd5227b4cd75291c3a0b22c0cc7183 \
-    --hash=sha256:9311589de48e9a664588afb43036db8963b475a4e70377139c1502720aa1a40a \
-    --hash=sha256:9907c02eef3602a8917c16ae40b8ff7a089ebbfaf0ed3f1e8c73351806a78a2f \
-    --hash=sha256:9c210b085aabc41b2b6440b198822656f6453c059b7c9a8679955fb2d9c956fa \
-    --hash=sha256:9c4daf771f8fe945144cd479c999559c3c0d4c8cb7ade9025ce44562a6b82b69 \
-    --hash=sha256:9d0a5a25ede7a05c716e57459d592f1e4ffc40b1bacc164b8b74084bde313a7a \
-    --hash=sha256:9e20b85219d89d07359d800e2b77038e6c0998e34b7de23acf218f39acc18ca7 \
-    --hash=sha256:9e9179544aefc7ec0db23a54b0f9eb9afc9a45110deeac024f16d2efd8b2e79b \
-    --hash=sha256:9f012919f1e5a5a3626b8fad585a1df87fde28484e9304d1eae3193939c6cd02 \
-    --hash=sha256:a21de09d9b11d61ffa254d3b6a3d2386f2b3ebd9b1c67841fe31da758953bf31 \
-    --hash=sha256:a443e6160c1f04738b6979a1a8983c578c2b53ca1c98e1fc2a39b3988a07aef3 \
-    --hash=sha256:a623979964d4623c23f488079e38ceb166faba6892c12c8715435b8c378b727f \
-    --hash=sha256:aa00a255e068d61e205485c2413bfa62e36555dd1d246c02fe7d382b91a61a76 \
-    --hash=sha256:ac0ce45ad2deb12c125762bdad5e489d42e83e29f8fd45eca2f08e3a55c60bcc \
-    --hash=sha256:b3c1116c7bc61a7144583089332ce91b33337cad3aebfd50ced117f45328e2f4 \
-    --hash=sha256:b4b068f0c1e69f04c69c2c7c047f94d8343a5b1ba90512b43068ac192a3e1765 \
-    --hash=sha256:b6011ac3f986faa86c6c946e46c7c2f895e3db0ce2ee13d39eb611051468e774 \
-    --hash=sha256:b8092f2ac3e23455826df939804bb2187d5f5d5e3e3e1256542f31971d442970 \
-    --hash=sha256:c38aa91921224ef128e43764983655543d8c6cd11dc1d2c7912b9f5cdbb6e1a6 \
-    --hash=sha256:c3a5b2f6a5fbdbf8be027b2c62d67a67fce46acdde362ee00cdc7394e6031063 \
-    --hash=sha256:c40c3ddf08d4c7d73f49305ac82f9c5e573ffae2271bb8e6e17c9e45e892abf5 \
-    --hash=sha256:c5c7b014a56f67a91d421f6ee67583973d76ab4c2eda777ea597bc937b21e6e0 \
-    --hash=sha256:ca1138b5d6a14e4d403d979fdeddbfbca4f61cdc148ab5a350696a64e9e67b2a \
-    --hash=sha256:ca8a21c1e66e72cc4d21c9ab12629ad3f696b8d8f4d70654294d1e219ef653e5 \
-    --hash=sha256:cc93755167512431dd371faa87c7b7109bbb583cf4720e05ecd4b81fea84fa26 \
-    --hash=sha256:cc985135d666fb73d0c6d5847d98953e10f78d770882ac48ccac29777abd9cf7 \
-    --hash=sha256:ce6066a055664c8475b85ab46b74adeaffb6281c83ef6f50df079ac86ebe1bbd \
-    --hash=sha256:cff6170b5df5ca2ea1f3a9e04eec1e1371da35f6a8696a64c8f89ac275b402a3 \
-    --hash=sha256:d3c40add70ae031f1b4922f30c4ecdc32db3adaa80f4c1ea1129fe1f43e881df \
-    --hash=sha256:d3ea8d9698f13f3fd08c65f9bed0bb07bcfff80b61dfa14d86b8cc398f886588 \
-    --hash=sha256:d7d7f795cee31a68df89de39bada55784d5f4186d12485d7b689547c01922e7c \
-    --hash=sha256:d9c71646bbdea21925a31a710ea0b0c52d5fe92d18870f59561619e3b118b13c \
-    --hash=sha256:dbbc36073967d6134bc95ffd75add09fcda784b0d8c1f4d38907091e7fcbf336 \
-    --hash=sha256:de9dc164e9937dc7b7228dbc6113adb7bec5ce5b6ce150ea576a3024e8708843 \
-    --hash=sha256:ded3e3fb03e5d3f355e481d0cbd56c01ecdeb504f850fee3044e5c1c449d72a9 \
-    --hash=sha256:e0027c0aa9622bd30de8ab918f9fba713dfda714fdd4f59b476f22d58bc0ad2d \
-    --hash=sha256:e8f3c8b122c5ba50de9469c4aeb77ca0b12ea20cc7162a463eb9b0028b20c916 \
-    --hash=sha256:ea59e34dafc84af1747280ea7fd0e8d6ecb6be5cbfd85009cdeead2ae4faa8ee \
-    --hash=sha256:edc38e9c4f5645245bf18ebd56888fbf9653f063693c9e62ed8676e6326bd666 \
-    --hash=sha256:f07cf9bfecf966443b8b570a7a65e97ff5352c8a804256facb2145ff8e09d95d \
-    --hash=sha256:f126ce7c1207058aed2cd875ab242867cb4f2bef06f49af69431af0a77e0ff51 \
-    --hash=sha256:f134964219841ef2f6a0cc262a8afd7ee97539df3d3d54de6859d45b1b47f4bc \
-    --hash=sha256:f1594d917658492718c0653c6bd418134fb3a380de56a1df9c33e3cae0d25f10 \
-    --hash=sha256:f23936a1667efc970c907e2ce762f39e72c188c55bc508ee67969a650527f416 \
-    --hash=sha256:f5f083a0d66c129ecbab9ec677ceee7254672f08a7cebda49f172dbb5b96acf4 \
-    --hash=sha256:f61f961d158c3ead28f95ae7adb92027c37da2f14bed3b4887c7623fcba759ff \
-    --hash=sha256:f8b7aa413685fe1c4c2c435bbdf6530d8e5970dd7d90a39c48a828030c7aaac8 \
-    --hash=sha256:fd5308c9dacb99ea0512106ded59992f271c6e0f2b7dea505df5ee0906f27321 \
-    --hash=sha256:fe6822dc36d11f59cd5cdb4544491c2a62842ec7a929904304da5a71ff7e0ed0
+regex==2026.12.2 \
+    --hash=sha256:0070573c5253d4b9c887b83d06f4712d230aaf369df52b352eef2c4164f02e2a \
+    --hash=sha256:00724d8afb0b6263969f940eb8c802f3d36cabfaf1477dd6d5a085b6af471eb0 \
+    --hash=sha256:0184f8c1e9f505adc966d2714ae6b42cbd218c787a6346d47f5c91172db31de3 \
+    --hash=sha256:088e8165daa59a38730a2a4b06aa64023110b509b5ce8597f72ca67b58950944 \
+    --hash=sha256:089fb247c53650cf542d63f1aee06d1b2dd5fc1778dda28f73ac864cb6001f75 \
+    --hash=sha256:0c74ceb2065f3e7b6b28506a13db7320fbf5c10f113271bc1147b8f393229649 \
+    --hash=sha256:0cf7d3fb6f9d3df364b4604877fca8ac5d525d3dda88897b5e34f9a7b1120853 \
+    --hash=sha256:0e1e8eec1a43b7a9cba6f7f464e8f66d9e382d2167f7aec0622025dfe4772854 \
+    --hash=sha256:0f847b085c17a97f20ab73cc295057ade38cc48067fb81d82a9a1f84f4d8a9a4 \
+    --hash=sha256:0f936d294db51e03444eebf1f59b7293ee37d8293d876ed82032a4214667701c \
+    --hash=sha256:0ff6861d4ecc74e108914dabc939bbae995c6c06602170d4a6f20e486ffa5107 \
+    --hash=sha256:11b330b6e1dd90cd0ffe28cfdc84d503a79046c18fbf454c8d642838dca0bfe0 \
+    --hash=sha256:1b542941080c4f0af5dd7fcf2d62369683ae93ddc36b1dd80d021ccc61397ee2 \
+    --hash=sha256:1b616ba52d528074d32f9f58a076016fd154c303d0b472497127eb22635c4f83 \
+    --hash=sha256:1d7cb427e5d86beb77bfa298a648f6079a31b261baec467b15b134b33c31fed1 \
+    --hash=sha256:1da15b5c757a6c417d2887a2b8765f3ddd83f169b84a500f041f483208b2d8fc \
+    --hash=sha256:1fe6512f71257fe9f3c887147671da5ebe4b50785658b5da8aa292df939c3b6d \
+    --hash=sha256:23419759711f7086915a2fdb537fbc8389a4f390dbba82c01cab2aad18b6a78a \
+    --hash=sha256:2598eb7d574f826ce5e502d251593604fc8d762364550a287fc6057d16c807b0 \
+    --hash=sha256:2713fe49b55a1ed9387c97140b3b007b217ebfaccfbeaaa3d77c749734bcc32e \
+    --hash=sha256:2c62e8fd583dbe46dfffccfafa6e19f5ab1a42ca525bca8cbf3c88ab1538653e \
+    --hash=sha256:2e3dc4ca9d0f67813b2bc9eb14c08159ee89cc1a2811e683eec8767e1973ecc5 \
+    --hash=sha256:2e4ae56cd87297b9bb1aa8f6b3191adca8456194e30969488318d258c3e9b113 \
+    --hash=sha256:31b4ab5ef59d02e8e0838a4b69f71e2d863534c1efc81dbbb03a560cbba38470 \
+    --hash=sha256:321a6eb0bec56d3efd192b0ae95a927c9cfcbe0b7b347bd6c29f22c2f329854a \
+    --hash=sha256:345408fa198b3e818baf8080e6860d2e97daaba943c82cebb8adb1ffeb112276 \
+    --hash=sha256:39d1cd7f592a56cacd2a7c90286964a3adf2bce1d3f1ed0e2f24dd45b218606d \
+    --hash=sha256:3aa51c6c8a79e2bbcc1816eb9a17b034bc770f5974a0717cafe41a0566ad65d3 \
+    --hash=sha256:3b23ef34c2d75c819d41140c4f6bf5d897c368432ebb41e922175061a32d6637 \
+    --hash=sha256:42a73a3e4e5c9cfb33dafd8e529721039969ca74d4621c762c2863233bc7e8e8 \
+    --hash=sha256:432a79d263bf931c9d90e8db1dde14f5e32e3c73f3b5bfe0e21e04f9e9c9d250 \
+    --hash=sha256:43dac5a38dd1138f21a86c0c20cdde26695003630d0f134f0d68e9a1b53a5abf \
+    --hash=sha256:45b0fc418c74cc959608b08eb6ed45fa58b9c9f0f80b1ec82026494666221207 \
+    --hash=sha256:47c8bee937aa27f683ff4ee4b58fd6247427cf247b4fb998bf7ac331bc75d15d \
+    --hash=sha256:49e3ffc3249998497bdde7f3dd3eefa7ad83b6c69b4f2954cc3f93eb5841aa90 \
+    --hash=sha256:4d98797223d2e85c8a10200fe90491974355b3c3a640976a62b0cd8a4a1880c3 \
+    --hash=sha256:4e6e0a5898286d9ce750413eb4122276515d1fc5a449d4e14a4125c63546f59a \
+    --hash=sha256:50ac7e4949934575a5fc4e2bde51e73495491ec74e3c130d1dcbb945203aa499 \
+    --hash=sha256:54b58631714c9b26dcc3329b0cbe359d34f89e613b395cec4c85e42195a767fd \
+    --hash=sha256:54d5528b44320d4c8ef3a4dd940f3e65f55787c614480fe6c043b6092f2031e1 \
+    --hash=sha256:55ac9b6eac4df28db209ae7d04ba00f6aacf7701d8f0a7a5a0b9aecd2f67fa83 \
+    --hash=sha256:565136846c9b50c54bcb77e7243ad088353a14eb68b288884fc6f3295983235f \
+    --hash=sha256:56a7b1741e9f018353db06828f7b4df1cb4c99532611767687aa107ee99a51ea \
+    --hash=sha256:58abee9044e5ce0186b2e134abe8e989c01827780e86db0d81af084688c3393f \
+    --hash=sha256:5b563809b5b37505cd844a6ae49cf6a8a8b5d542c2d01b3261bb02ae3a235032 \
+    --hash=sha256:62e1ef95a16e388ad59735a1a7296116c8a768ed4b8e710b8df793938269f681 \
+    --hash=sha256:642702ec141b1b8a56cb30217a06674dbd8270b12f0a1e704b18117ee04737bd \
+    --hash=sha256:644d49c31e2af56176bf8f1e7936696924b254e25169a78c66605287fbe09d99 \
+    --hash=sha256:64a0b46f5f1b3dc0513f97271eaf2bfeb8be1677f3797b50ac86c8bb328688f5 \
+    --hash=sha256:64b741dcea5eeaf8a3647049e5da368914173cf069fb7992b2147c229d3120fd \
+    --hash=sha256:66e373c6b92b90f977e3d5f32080ed58b861ca6fcf66a27b146f237edf0c0412 \
+    --hash=sha256:68352b8cdf32e6a884e3d29b5780f23556ced639e3751221c0c6ca53d7574c3f \
+    --hash=sha256:6854b2b29e6e125b47b6847c2631173f00c2f7c56cffab7805bccd2fd0d5fe6a \
+    --hash=sha256:6b3a8c7c12b1e6988d699fb20108209365db8a94f2c0e7034897345af057bc3c \
+    --hash=sha256:6bcc7d206a1f28730167d7802f43408788c020281035cf15bec2f29289d64907 \
+    --hash=sha256:6beaaa8f4a4fa590c085396ee9768e18e9412272eba86e7945effee55f4d5a19 \
+    --hash=sha256:6c404ba6156adf26e28cba4909387f3830d3b9d41e328e87a63b20fcdc2bd27c \
+    --hash=sha256:6cec95d069ee179cfacd032435486a0399510eedebbbf36488636b0514705f1e \
+    --hash=sha256:6ee749249b63f8fb8fba18710a79565a7c59d40b5d57cb7b4a366eb30af7b4e9 \
+    --hash=sha256:6f05b065152fc4aca94235e1b4a7ef1e49f968e74c401ab16b3605dd86a73841 \
+    --hash=sha256:6faa9fcb7fabaa13e8e4b2a9accc3653d1f7277098cf0deed6c7f1c015fba17c \
+    --hash=sha256:70ad25e9d6795029c85026a642acdde1e3d103643273e08ecde52bc98932d92e \
+    --hash=sha256:70bd15ab5eb2eaef0a5a6cd98a80b913cb24a9c1797e3e649a54f71365f4f9f9 \
+    --hash=sha256:729275423e60fca4fa12f56905236c3b659615569670289098c44cc17168147b \
+    --hash=sha256:73c33a053dea2e80934de746cd5694151b297315784c7c77c937b5980bc562ec \
+    --hash=sha256:76d74a7a27af14862353bd362b90e65ca1cfbf1931ca80aa73d41795a1de9be5 \
+    --hash=sha256:797f3853cf69f09c0eb7f53ef844be65efdb9e0e71365c8e16e3d7b093e0b5cd \
+    --hash=sha256:7bdefdfed2116f9a22aab0b11a4cf874fa0461861e43d967f6a9358588d4a2e1 \
+    --hash=sha256:7ddca92b5f20386ce92f490761122139c3573ea44426a86577d28d694e3488f1 \
+    --hash=sha256:841a0272011b5460542bd2aa60edffa9b0901fb6b6e07ab116066833e94b4b0d \
+    --hash=sha256:867c425d1ae16151f400bdbcf4988f4ce681fbe732fd25e443f64b9b98f77a8f \
+    --hash=sha256:8714564bcd743e99231dd556bc002d908062d9985cf01add2997e8f98f10c590 \
+    --hash=sha256:898da7982e66ac6f07bb51b0f66bc50df83061d910094b488a94427c7035a273 \
+    --hash=sha256:8b2431399acfa6140cbf3eb4db751d858438be4b3c4be35049be4fc188119ed9 \
+    --hash=sha256:8ce743acf4c35e5b69e499326476ee0d6b0a44551fc2a6f6de85749646438389 \
+    --hash=sha256:95d967d13ef9d244398b3702497dca621fd8368587f03929d30b576f00065f5a \
+    --hash=sha256:95dcc3c72900a9aafb2648deee22aa088cb8ac96cc261923b69cf82a46be61f9 \
+    --hash=sha256:9628caa93f2dae602e241ba98379b3cad71e676c06e801bf78945ae4b5034667 \
+    --hash=sha256:9aa0dbc9973e4d6063365e1223866588ec21383e3920e611bd109e722d4e3cf1 \
+    --hash=sha256:9ac257e77ae1b982389c2573a95992ed10910827dac4803356667e83c7f34d4a \
+    --hash=sha256:a0e6bec53d7cc711cdebe44d7079b7c1dc9f114819e8db45313d652aa2cc8e8a \
+    --hash=sha256:a365b773ebcca4d841361a968021e9b681f61a12bf7383206619c74af808508b \
+    --hash=sha256:a41ff3a6f83cdc5313064a785046af9e3a401474030cda3fa40f5709cb3227fb \
+    --hash=sha256:a630105f0c5d02b586fbdb10738c52e8118bd5056b62df05499533c9d3c5391d \
+    --hash=sha256:aa3812c3643614b589c72b63d3975ce7fa6b96b514316a988689cf0a48f048b6 \
+    --hash=sha256:acb97985e1ca143d01d44c459d52742d63bc843182e8c56d92111621e5923e17 \
+    --hash=sha256:b68e317aaaf5d008f20c3ffc355bcc77c793819bdc7b5410ca186b473b0813ee \
+    --hash=sha256:b871550bc7496c8f2e13b9ac8715ba7b2195776cb52e0d8554291622b80c6122 \
+    --hash=sha256:b8e8d4f7f5c5ad37c36de4a03c6b5205a8bfcb0c29aa8f1368f0fd83422b99d5 \
+    --hash=sha256:be2d2f55f001b03374750100ef1073486cd3304a900e23bbf29ed9cda9f1f3c6 \
+    --hash=sha256:c26c528b861062865dfd9651bc80a194447692a05f7d9035c1a3b7cc8db61700 \
+    --hash=sha256:c2c1ebba97bcb7dce7bad6cdd31e4f046ab2f7c4e636dc2377a3088d56f45383 \
+    --hash=sha256:c3943b2ee9733e5e2daceba470c9defcaa4a3a0b444fe7f9f10067850df63966 \
+    --hash=sha256:c4f8f548f76b57b03c6f687ad90bf17fab532487f61f22d11953df8b9cc0a2d2 \
+    --hash=sha256:c789320349eb1546a3fac5a2ff3aaa78db32eee8002fbec9b2c53517493c07b9 \
+    --hash=sha256:c7d9ff282c20ca911dad4db9f26593bbd9553a46d8d53caa95b29019d7ad66e8 \
+    --hash=sha256:cc27b9346a90c33d2020cc104409a47e16d83e592f38dd047e59732d1f765910 \
+    --hash=sha256:cd9f14157a05616fa821b904c0e9db830fd0bebe9c224a961115058fc5cfe73c \
+    --hash=sha256:cf9ee9ca479c33c257c3538fa25d18e5216f59f9519fe613235b009edd2e0919 \
+    --hash=sha256:cfed7b33895ad0bc8a0ee28d7304aac27f3de5e9e206efac4265b55003e46ec0 \
+    --hash=sha256:d591ad293ffc8c73d3380f1c1e92dff2d9537ef645d0a5ca38911e31ecaa619f \
+    --hash=sha256:d7b8f6e87ba7b715006f284cdfb81dcfb8f6a2f6f5eadc455e0aeed860981eb2 \
+    --hash=sha256:d8fb5fa6b8af3384b5b972ddd51846f8787f87c98d49268c796fc941b5efbe09 \
+    --hash=sha256:db28a597e7fb4a1aa7b74a4741afd704f0bfd6b654f4c3b153c462bef38c1f00 \
+    --hash=sha256:df70e0dd7b7ecea888bd9653e8246da6388294d24d87f322f3e36ec9745ccb8d \
+    --hash=sha256:e004886df48746588a3f8876c9e996da019483a6a2e7941d08e3adffd8000172 \
+    --hash=sha256:e1a7e74aa115c2b7e5662bdfc94d120159afedbd7af5d83f79e384a323253c80 \
+    --hash=sha256:e385ea92d3fb68ff499aeefc286ff66892f8e91ef4545ddc0a2cf4d42eeb0c5c \
+    --hash=sha256:eaec4c1bd84b9936c57b86924046bd2e51d736055a10f7aeebef500074dc99d0 \
+    --hash=sha256:f39899ddf03398d43607c863b5502f0ef2224fb8d24535c4320cb64392744c39 \
+    --hash=sha256:f56efbd38b9a49dca5e10f4c7abdb054578ab12fa34130843ffc71f668c6c208 \
+    --hash=sha256:f682256faf0d9fe1bf73ebbd525c0e390c5f68135f52098c22ac82d2bdb574cd \
+    --hash=sha256:f814f955236aa5520afb48e98d87133c8f234738f0b57cd44c1a4e1aba4795bd \
+    --hash=sha256:fc7bc643df9b65325e38c797d3e19a8bf70e88318f0bfb5490dda4fb3d50dd5e
 requests==2.34.2 \
     --hash=sha256:2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0 \
     --hash=sha256:f288924cae4e29463698d6d60bc6a4da69c89185ad1e0bcc4104f584e960b9ed
@@ -2950,26 +2934,26 @@ urllib3==2.8.0 \
 usb-devices==0.5.1 \
     --hash=sha256:8ef45c401490391a3651b3ba748eb213a654ac165be10a0786ab963668c49cc3 \
     --hash=sha256:e77e7972b5ac6a883b3778b0273d9582c5b8ae847ac78fba3d080dd4a4cc69ad
-uv==0.13.10 \
-    --hash=sha256:19a76fd50a6a2bba38ee088d8336566856569be08196865f98132a08806581fc \
-    --hash=sha256:2a9ff188b442419c7aadebc445fcc1f287b25f99af50fa6d563b90cc0047b7cf \
-    --hash=sha256:30e75714a9cff3aa56281c7bf533a4e93cb5bdfcc0325d3aae54b9106460bd63 \
-    --hash=sha256:3bf1c1b13cac2533a342ca16b1c5f41347cd399404c9477a04ff79c5f7cb4dea \
-    --hash=sha256:50bee2a59ea9422b493aabc0cde9288f58fbcf6e8d688c30c4ecd8309459cac1 \
-    --hash=sha256:5bcf77c50760146ff7b41022ab7aeb1954d42dd47b89fad36b43a1a8a43da994 \
-    --hash=sha256:771a749b34477501092c9fe6d5e52f45cef944d875b0f2e2c989047a2ee647ab \
-    --hash=sha256:7cc9c41b43d583e34c781fd3446405b06e9c5fa2db468ce2a534d353db6429e5 \
-    --hash=sha256:7fa025c4b0f33b9a5357252e1be058d94157e13bfb8ae45d7e27cfce3759c65d \
-    --hash=sha256:8b0a15613aae9a3e1c134bb5ee706583af0addced7eb1add992f8b1b3e3a92a0 \
-    --hash=sha256:a52ee170c00d4de1d42026c4dbb00c5d7f327edcf2b2bddeecd0cfb169868ac7 \
-    --hash=sha256:a9636b4430a9b8a37ecc4d85111d1fd2560ef616edf5301b84f474073bf89e2f \
-    --hash=sha256:bf7174b00c88879d4a1019b51256bbdb2dd61c55c7dc896031e16d090e380ce6 \
-    --hash=sha256:c85a2ecb62d09d61904f5405b525fcc51f971d081f8508a881fa2f9bae7543a7 \
-    --hash=sha256:d87b9cf8165f2b3cc596e856b5bf794da9cfad6d1b110ca9d87eed42a15b3684 \
-    --hash=sha256:e52a1af7f97b717572f9e2bd69e54eb253b2c88a705500e35811c21106c439d4 \
-    --hash=sha256:e89dd26ea831dde70639ba0a798fa04a4c7c0226fd2b241da86218bfa370e495 \
-    --hash=sha256:ee3bca6523ed93c3ae0d1a90c2733be307f5f7cc5287c746214e93a3bae0da13 \
-    --hash=sha256:ee403b6bbcfda1bc7db269be5c40c1624df27b3b838d3f8a416648e00e2de5d4
+uv==0.13.12 \
+    --hash=sha256:09bd9067661d4b2967c694043d514527a96edcb3e639af7e28c00b1bc57983dc \
+    --hash=sha256:18ce80a310574733178d4886cf1f2c9f7a33f3db7a2114c7488a72b059701306 \
+    --hash=sha256:1ebad2400b2531a047c4fc290ed73e8bbf9ab8dd30d69f7192b991865efc0dc2 \
+    --hash=sha256:2339b389eb42ab303e0e9fd9990c94a410d9cdbafa0b5a564cdd9773c893a0b6 \
+    --hash=sha256:5bce122984d771498cec574f7631e70aa46709b8c1356af97436e47c2561fd44 \
+    --hash=sha256:5e0bbb0cdb487e5f24d4bdf3aef4ac47b272c8a8b5357984cddb42914a9a027e \
+    --hash=sha256:6122dd1196dc2fcd236c4d13a327eeae995ec62bf3b85428c8aef7c72ccf0808 \
+    --hash=sha256:749a1b181ccfc14fca46e452b7700c7e401f23423a4c6e58ac65a2f722d119f8 \
+    --hash=sha256:90312f3e4f7e2d8c7b2476ad8014029db15d533d5e093f6bc92ed4d8753c8c34 \
+    --hash=sha256:94a74a08f5cf1723dc6f4ea8f51a21e99b48dc42f8c920e05ab939f57ef12dba \
+    --hash=sha256:b2901f0d8648dcbb7133dce535373c0d5a260782f63af3942d5935d0f10cf4b7 \
+    --hash=sha256:b474962e22ab0a1ee00921698763df427e944c166e27b0699c7f87db4dc80f7a \
+    --hash=sha256:b936899bf70be332514f79d405d9c5ffaf9b3a76b9a300b6d377e3b5bc6ecb83 \
+    --hash=sha256:ba12ae5734b5a354ed85fd973889936f8879bba858f66e53c97194a6698ec9fd \
+    --hash=sha256:e39f6f52175e621249f25623e6827694e63bd008006a9d54e1059ea06e2ed45b \
+    --hash=sha256:e5f0790f65cd19bd5c3ec442887559f427f230ff079b40f6410c5bdbfe2942ce \
+    --hash=sha256:ea089187bcc07ea7556072c008be5d29c527dfa697386dc49afe82a5ea3632b4 \
+    --hash=sha256:eb96dacbdf28bb9850da383be8407c7444bd83775941885fd6f5477565c687bf \
+    --hash=sha256:fcf03c6860b993162402801f766741503429abd2a9278d5a24686864a07cd154
 voluptuous==0.16.0 \
     --hash=sha256:006535e22fed944aec17bef6e8725472476194743c87bd233e912eb463f8ff05 \
     --hash=sha256:ee342095263e1b5afbd4d418cb5adc92810eebfd07696bb033a261210df33db4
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
index f5110f8898..9b58bb0f10 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16979,
+ "class_excess_loc": 16929,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,11 +12,11 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7618,
+ "max_class_loc": 7588,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21658,
+ "module_excess_loc": 21481,
  "name_kept_members": 38,
  "recorded_at": "0dca3ae40a2b4215429fef610fdf3c5f73770c04",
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
diff --git a/tests/worker_deadlines.py b/tests/worker_deadlines.py
index 955c788d90..4d6fb71484 100644
--- a/tests/worker_deadlines.py
+++ b/tests/worker_deadlines.py
@@ -83,8 +83,237 @@ def _solve(optimizer):
     return raised, returned, hass, [r for r in sink.records if r.levelno >= 30]
 
 
+def _wt_null_lock():
+    """A no-op context for a tree with no ``_JOB_LOCK`` (the merge base)."""
+    import contextlib
+
+    return contextlib.nullcontext()
+
+
+def _cancelled_awaits(R, _parent: int) -> None:
+    """D14-s3-02: an await cancelled under its job takes the job with it.
+
+    An entry unload cancels its refresh (``async_shutdown``), but the executor
+    thread ran on, holding ``_PROCESS_LOCK`` while the worker finished a solve
+    nobody would read, and the reloaded entry's first solve waited it out. Real
+    worker, real loop, a real thread pool, as Home Assistant runs the executor.
+    """
+    import concurrent.futures as _cf
+    import time as _ct
+
+    job_s, cancel_after_s, bound_s = 6.0, 0.5, 3.0
+
+    class _PoolHass:
+        def __init__(self, loop, pool):
+            self.loop, self.pool = loop, pool
+
+        async def async_add_executor_job(self, fn, *args):
+            return await self.loop.run_in_executor(self.pool, fn, *args)
+
+    async def _arm(peer_first: bool):
+        pool = _cf.ThreadPoolExecutor(4)
+        hass = _PoolHass(_asyncio.get_running_loop(), pool)
+        try:
+            pid_before = await _coord._await_process(hass, _os.getpid)
+            peer = (_asyncio.ensure_future(_coord._await_process(hass, _ct.sleep, job_s))
+                    if peer_first else None)
+            await _asyncio.sleep(0.1)
+            doomed = _asyncio.ensure_future(_coord._await_process(hass, _ct.sleep, job_s))
+            await _asyncio.sleep(cancel_after_s)
+            doomed.cancel()
+            began = _ct.monotonic()
+            peer_out = await peer if peer is not None else None
+            peer_done = _ct.monotonic()
+            peer_pid = await _coord._await_process(hass, _os.getpid)
+            nxt_pid = await _coord._await_process(hass, _os.getpid)
+            done = _ct.monotonic()
+            return {
+                "pid_before": pid_before, "peer_out": peer_out, "peer_pid": peer_pid,
+                "after_peer": done - peer_done, "since_cancel": done - began,
+                "next_pid": nxt_pid, "cancelled": doomed.cancelled(),
+            }
+        finally:
+            pool.shutdown(wait=True)
+
+    alone = _asyncio.run(_arm(False))
+    R.check(
+        "an await cancelled with its job in the worker: the next job does not wait it out",
+        alone["cancelled"] and alone["since_cancel"] < bound_s
+        and alone["next_pid"] not in (alone["pid_before"], _parent),
+        f"{alone!r} (job {job_s} s, cancelled at {cancel_after_s} s, bound {bound_s} s)",
+    )
+    queued = _asyncio.run(_arm(True))
+
+    async def _late_cancel():
+        # The cancel lands after the reply was read, before the job left the
+        # worker: the kill hits a worker whose handle is still installed.
+        pool = _cf.ThreadPoolExecutor(2)
+        loop = _asyncio.get_running_loop()
+        hass = _PoolHass(loop, pool)
+        await _coord._await_process(hass, _os.getpid)
+        real_read = _coord._read_reply
+        task = None
+
+        def _read_then_cancel(stdout):
+            reply = real_read(stdout)
+            loop.call_soon_threadsafe(task.cancel)
+            job = getattr(_coord, "_JOB_IN_WORKER", None)
+            began = _ct.monotonic()
+            while job is not None and not job[0].is_set() and _ct.monotonic() - began < 5:
+                _ct.sleep(0.01)
+            with getattr(_coord, "_JOB_LOCK", _wt_null_lock()):
+                pass  # the cancel's kill has been sent once it lets go
+            return reply
+
+        _coord._read_reply = _read_then_cancel
+        try:
+            task = _asyncio.ensure_future(_coord._await_process(hass, _os.getpid))
+            try:
+                await task
+            except _asyncio.CancelledError:
+                pass
+            pool.shutdown(wait=True)
+        finally:
+            _coord._read_reply = real_read
+        handle = _coord._PROCESS_WORKER
+        return {"cancelled": task.cancelled(), "handle_dead": handle is not None and handle.poll() is not None}
+
+    late = _asyncio.run(_late_cancel())
+
+    async def _cancel_after_leave():
+        # The cancel lands once the job has left the worker, before its await
+        # resumes: the worker is idle and serves the next job, so it is spared.
+        pool = _cf.ThreadPoolExecutor(2)
+        loop = _asyncio.get_running_loop()
+        hass = _PoolHass(loop, pool)
+        await _coord._await_process(hass, _os.getpid)
+        real_run = _coord._run_in_process
+        task = None
+
+        def _run_then_cancel(*a):
+            out = real_run(*a)
+            loop.call_soon_threadsafe(task.cancel)
+            began = _ct.monotonic()
+            while len(a) > 2 and not a[2].is_set() and _ct.monotonic() - began < 5:
+                _ct.sleep(0.01)
+            with getattr(_coord, "_JOB_LOCK", _wt_null_lock()):
+                pass
+            return out
+
+        _coord._run_in_process = _run_then_cancel
+        try:
+            task = _asyncio.ensure_future(_coord._await_process(hass, _os.getpid))
+            try:
+                await task
+            except _asyncio.CancelledError:
+                pass
+            pool.shutdown(wait=True)
+        finally:
+            _coord._run_in_process = real_run
+        handle = _coord._PROCESS_WORKER
+        return {"cancelled": task.cancelled(), "handle_alive": handle is not None and handle.poll() is None}
+
+    left = _asyncio.run(_cancel_after_leave())
+    R.check(
+        "a cancel landing after the job left the worker spares the idle worker",
+        left["cancelled"] and left["handle_alive"],
+        f"{left!r}",
+    )
+    import subprocess as _wt_sp
+
+    first = _wt_sp.run(
+        [sys.executable, "-c", (
+            "import asyncio\n"
+            "import custom_components.heatpump_optimizer.coordinator as c\n"
+            "class H:\n"
+            "    async def async_add_executor_job(self, fn, *a):\n"
+            "        await asyncio.Event().wait()\n"
+            "async def main():\n"
+            "    t = asyncio.ensure_future(c._await_process(H(), len))\n"
+            "    await asyncio.sleep(0.05)\n"
+            "    t.cancel()\n"
+            "    try:\n"
+            "        await t\n"
+            "    except asyncio.CancelledError:\n"
+            "        print('CANCELLED')\n"
+            "asyncio.run(main())\n")],
+        cwd=_root, capture_output=True, text=True, timeout=120,
+        env={**_os.environ, "PYTHONPATH": _os.pathsep.join([str(_Path(_root) / "tests" / "hastub"), _root])},
+    )
+    R.check(
+        "a fresh interpreter's first await, cancelled before any job ran, raises CancelledError",
+        first.stdout.strip() == "CANCELLED",
+        f"rc={first.returncode} out={first.stdout.strip()!r} err={first.stderr.strip()[-300:]!r}",
+    )
+    R.check(
+        "a cancel landing after the reply leaves no dead worker installed for the next job",
+        late["cancelled"] and not late["handle_dead"],
+        f"{late!r}",
+    )
+    R.check(
+        "a cancelled job queued behind a peer's never runs, and the peer's job is not killed",
+        queued["cancelled"] and queued["peer_out"] is None
+        and queued["peer_pid"] == queued["pid_before"] == queued["next_pid"]
+        and queued["after_peer"] < bound_s,
+        f"{queued!r} (job {job_s} s, cancelled at {cancel_after_s} s, bound {bound_s} s)",
+    )
+
+
+def unload_mid_solve(R, make_coord) -> None:
+    """D14-s3-02 on the unload's own route: ``async_shutdown`` mid-solve.
+
+    ``make_coord`` builds a coordinator whose refresh reaches the worker
+    (``tests/features_plan.py``'s ``_uf_coord``). Its solve is a ``SleepyOptimizer`` so the job is
+    in the worker when the shutdown lands; the executor is a real thread pool.
+    """
+    import concurrent.futures as _cf
+    import time as _ut
+
+    job_s, bound_s = 6.0, 3.0
+    coord = make_coord()
+    mod = sys.modules[type(coord).__module__]
+
+    async def _drive():
+        loop, pool = _asyncio.get_running_loop(), _cf.ThreadPoolExecutor(4)
+
+        async def _executor(fn, *args):
+            return await loop.run_in_executor(pool, fn, *args)
+
+        coord.hass.async_add_executor_job = _executor
+        saved_seed = mod._warm_seeded
+        mod._warm_seeded = lambda _c, _o: _harness.SleepyOptimizer(job_s)
+        try:
+            refresh = coord.hass.async_create_task(coord._async_update_data())
+            began = _ut.monotonic()
+            while not mod._PROCESS_LOCK.locked() and _ut.monotonic() - began < 30:
+                await _asyncio.sleep(0.02)
+            in_worker = mod._PROCESS_LOCK.locked()
+            await _asyncio.sleep(0.3)
+            await coord.async_shutdown()
+            shut = _ut.monotonic()
+            pid = await mod._await_process(coord.hass, _os.getpid)
+            wall = _ut.monotonic() - shut
+            try:
+                await _asyncio.wait_for(refresh, timeout=job_s * 2)
+            except (_asyncio.CancelledError, Exception):  # noqa: BLE001
+                pass
+            return {"in_worker": in_worker, "next_job_wall": round(wall, 2),
+                    "next_pid": pid, "refresh_cancelled": refresh.cancelled()}
+        finally:
+            mod._warm_seeded = saved_seed
+            pool.shutdown(wait=True)
+
+    out = _asyncio.run(_drive())
+    R.check(
+        "an entry unload mid-solve reaps its job: the next job does not wait out the orphan",
+        out["in_worker"] and out["refresh_cancelled"] and out["next_job_wall"] < bound_s,
+        f"{out!r} (job {job_s} s, bound {bound_s} s)",
+    )
+
+
 def run(R, _parent: int) -> None:
     """Record every check on ``R``; ``_parent`` is the test process's pid."""
+    _cancelled_awaits(R, _parent)
     R.section("worker read timeout — a silent worker is reaped, not waited on")
 
     # ``_run_in_process`` blocked in ``pickle.load`` with no deadline while it held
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
diff --git a/tools/audit/seat/INSTRUMENTS.md b/tools/audit/seat/INSTRUMENTS.md
index a63f4ceff1..9ed7b084b3 100644
--- a/tools/audit/seat/INSTRUMENTS.md
+++ b/tools/audit/seat/INSTRUMENTS.md
@@ -125,6 +125,7 @@ standing-seat liveness step keep the seats alive.
 - [`train.sh`](instruments/train.sh.md) — one invocation shape for `merge_train.py batch`
 - [`state_docs.py`](instruments/state_docs.py.md) — one call regenerates the four state docs (`plan_table.py`, `merge_throughput.py flow`, `resume_doc.py`, `handover_prompt.py`), commits exactly their outputs to the orphan ref `handoff/audit-r<N>-plan` at `handoff/round<N>/state/`, N the roster's round
 - [`plan_public.py`](instruments/plan_public.py.md) — stages the ongoing round's plan page from the newest state ref for the public site, refusing a page that would publish a host path or a tool's attribution
+- [`churn_guard.py`](instruments/churn_guard.py.md) — the loop detector over every open pull request: blocked verdicts, pushes, remerge-reds and stale merge verdicts counted against calibrated thresholds, ranked by downstream impact, owed on the board through the beat `churn` row, and the critical path's merge verdict fronted in the live train
 - [`bottleneck_check.py`](instruments/bottleneck_check.py.md) — prints one `BOTTLENECK:` line per flow metric past the owner's threshold, with a suggested action the orchestrator decides on, and nothing when none is
 - [`selftest_absorb.py`](instruments/selftest_absorb.py.md) — the actor half of main's self-test table repair: absorbs the `selftest-closures` artifacts of main's red or owed push runs at main's tip and force-pushes the one standing ref `handoff/selftest-absorb`; `land` (`.github/workflows/selftest-absorb.yml`) opens and merges that table-only pull request behind its guard and `verify`, its mechanical review; the beatd row `selftest-absorb` monitors without pushing
 - [`scorecard.py`](instruments/scorecard.py.md) — report-only convergence lines (gate and run health, first-verdict yield, machinery blocks, train skips, hotfix share, size, escapes, detection delay, seat cost, and round_metrics.py's reads over the open round), each but the hotfix naming measure held to a null control, written daily to `S/beatd/scorecard.txt`
diff --git a/tools/audit/seat/beat_jobs.py b/tools/audit/seat/beat_jobs.py
index e3fb937ba6..272b8d573e 100644
--- a/tools/audit/seat/beat_jobs.py
+++ b/tools/audit/seat/beat_jobs.py
@@ -44,7 +44,8 @@ ROWS (the job table's `interval_s` in brackets):
                      counts only once a second board in a row carries it (a
                      read between open_pr's two pushes is transient). One pass
                      per board: an unchanged provenance line is no pass.
-  owed-check [1800]  owed_unactioned.py once per sweep, never per tick pass:
+  owed-check [1800]  owed_unactioned.py once per sweep, never per tick pass (the board, and
+                     the churn row's level through `--churn`):
                      `UNACTIONED <key> sweeps=<n>` on rc 1, `UNREADABLE` on 2.
   roster-drain [120] one `roster_queue.py pass` over `S/roster-drain.queue`:
                      that module owns the keys, the two op classes (gating
@@ -127,6 +128,13 @@ ROWS (the job table's `interval_s` in brackets):
                      grace (owner directive tvofi 2026-11-09, "never let the critical path or
                      outside PRs slip, ever"); `cp-owed: UNREADABLE` on a non-zero rc, never
                      its partial lines.
+  churn [900]        churn_guard.py `scan --repo R --checkout <repo> --memory state/churn.json`: its
+                     `LEVEL` lines (every flagged open pull request's CHURN or CHURN-CP line,
+                     owed by owed-check through `--churn`) are the row's level, and each
+                     CHURN, CHURN-CP, CHURN-CLEAR and CHURN-ACT transition goes to events.txt
+                     (each unique by its episode, counts and reminder bucket, so the dedupe
+                     never drops one); `churn: UNREADABLE` on a non-zero rc, never its partial
+                     lines and no event (R11-CHURN-GUARD, which replaced the overlay's 15-minute loop).
   bottleneck [1800]  bottleneck_check.py `--checkout <repo> --train-log
                      <train_log> --wip-cap <plan_slots> --memory
                      state/bottleneck.json`: its `BOTTLENECK:` and
@@ -193,7 +201,7 @@ from pathlib import Path
 sys.path.insert(0, str(Path(__file__).resolve().parent))
 
 ROWS = ("tick-digest", "owed-check", "roster-drain", "plan-beat", "gantt", "verdict-audit", "pulse",
-        "cancel-sweep", "disk", "opener", "loop-cwd", "head-watch", "audit-dispatch", "outside-intake", "cp-owed", "bottleneck",
+        "cancel-sweep", "disk", "opener", "loop-cwd", "head-watch", "audit-dispatch", "outside-intake", "cp-owed", "churn", "bottleneck",
         "scorecard", "ci-attempt", "toolchain-promote", "darwin-selftest", "selftest-absorb")
 #: roster-drain starts no op past this many seconds into a pass; the rest wait for the next pass. At
 #: most half the row's timeout_s in beatd.jobs.json (the self-test pins it), so an op started just
@@ -385,7 +393,8 @@ def owed_check(ctx: Ctx) -> None:
     if got is None:
         return
     rc, out, err = ctx.py("tools/audit/seat/owed_unactioned.py", "--tick", str(ctx.board),
-                          "--state", str(ctx.digest / "state" / "owed-unactioned.json"), "--acks", got[0])
+                          "--state", str(ctx.digest / "state" / "owed-unactioned.json"), "--acks", got[0],
+                          "--churn", str(ctx.digest / "jobs" / "churn"))
     if rc == 0:
         return write_job(ctx, "owed-check", [])
     if rc == 1:
@@ -672,6 +681,22 @@ def cp_owed(ctx: Ctx) -> None:
     write_job(ctx, "cp-owed", [ln for ln in out.splitlines() if ln.startswith("CP-OWED ")])
 
 
+def churn(ctx: Ctx) -> None:
+    """churn_guard.py scan: the flagged set is the level, each transition line an event."""
+    got = ctx.need("churn", "repo")
+    if got is None:
+        return
+    rc, out, err = ctx.py("tools/audit/seat/churn_guard.py", "scan", "--repo", got[0], "--checkout", str(ctx.repo),
+                          "--memory", str(ctx.digest / "state" / "churn.json"))
+    if rc != 0:
+        why = next((ln for ln in out.splitlines() if ln.startswith("churn: UNREADABLE")), None)
+        return write_job(ctx, "churn", [why or f"churn: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
+    for ln in out.splitlines():
+        if ln.startswith("CHURN"):
+            event(ctx, ln)
+    write_job(ctx, "churn", [ln[len("LEVEL "):] for ln in out.splitlines() if ln.startswith("LEVEL CHURN")])
+
+
 def bottleneck(ctx: Ctx) -> None:
     """bottleneck_check.py: one line per flow metric past its threshold, held once per trip by its memory."""
     got = ctx.need("bottleneck", "train_log", "plan_slots")
@@ -859,7 +884,7 @@ def selftest_absorb(ctx: Ctx) -> None:
 RUN = {"tick-digest": tick_digest, "owed-check": owed_check, "roster-drain": roster_drain,
        "plan-beat": plan_beat, "gantt": gantt, "verdict-audit": verdict_audit, "pulse": pulse, "cancel-sweep": cancel_sweep, "disk": disk,
        "opener": opener, "loop-cwd": loop_cwd, "head-watch": head_watch, "audit-dispatch": audit_dispatch,
-       "outside-intake": outside_intake, "cp-owed": cp_owed, "bottleneck": bottleneck, "scorecard": scorecard,
+       "outside-intake": outside_intake, "cp-owed": cp_owed, "churn": churn, "bottleneck": bottleneck, "scorecard": scorecard,
        "ci-attempt": ci_attempt, "toolchain-promote": toolchain_promote,
        "darwin-selftest": darwin_selftest, "selftest-absorb": selftest_absorb}
 
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index c05ef20b74..ad7c349ac7 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -269,7 +269,7 @@ def cases(bj) -> dict[str, bool]:
     a = f.calls[0]
     res["owed-check: the instrument is handed the board and the ledger"] = (
         arg(a, "--tick") == str(c.board) and arg(a, "--acks") == str(c.state / "ledger")
-        and arg(a, "--state").endswith("owed-unactioned.json"))
+        and arg(a, "--state").endswith("owed-unactioned.json") and arg(a, "--churn") == str(c.digest / "jobs" / "churn"))
     c, f = fresh(overlay={"repo": "o/r", "seat_ledger": ""})
     bj.owed_check(c)
     res["a row whose overlay key is empty says so, and runs nothing"] = (
@@ -770,6 +770,43 @@ def cases(bj) -> dict[str, bool]:
     res["cp-owed: the table row runs every 300 s, under the shortest grace, and takes no class lock"] = (
         len(row) == 1 and row[0]["interval_s"] <= 300 and row[0]["class"] is None)
 
+    # churn
+    ch = "CHURN-CP #3907 9a1622a9 ep=1 score=45 MAIN-ABSORB RR,LV B72=1 B24=0 H72=13 RR=3 LV=909299b6 hold-owed"
+    clr = "CHURN-CLEAR #4067 ae663b90 ep=2"
+    c, f = fresh(overlay={"repo": "o/r"},
+                 answers={"churn_guard.py": (0, f"LEVEL {ch}\n{ch}\n{clr}\nnote\n", "")})
+    pre = "CHURN" not in digest(c)
+    bj.churn(c)
+    v = (f.calls or [[]])[0]
+    ev = [ln.split(" ", 1)[-1] for ln in bj.read(c.digest / "events.txt").splitlines()]
+    res["churn: the LEVEL lines are the row's level, the repo, checkout and memory are handed on"] = (
+        pre and digest(c) == ch + "\n" and "scan" in v and arg(v, "--repo") == "o/r"
+        and arg(v, "--checkout") == str(root) and arg(v, "--memory") == str(c.digest / "state" / "churn.json"))
+    res["churn: each transition line reaches events.txt, a LEVEL line does not"] = ev == [ch, clr]
+    bj.churn(c)
+    res["churn: a re-printed transition is one events line"] = (
+        [ln.split(" ", 1)[-1] for ln in bj.read(c.digest / "events.txt").splitlines()] == [ch, clr])
+    c, f = fresh(overlay={"repo": "o/r"},
+                 answers={"churn_guard.py": (2, f"LEVEL {ch}\n{ch}\nchurn: UNREADABLE fetch: refused\n", "")})
+    bj.churn(c)
+    res["churn: rc 2 is its UNREADABLE line alone: no level line, no event"] = (
+        digest(c) == "churn: UNREADABLE fetch: refused\n" and not (c.digest / "events.txt").exists())
+    c, f = fresh(overlay={"seat_ledger": "/l"})
+    bj.churn(c)
+    res["churn: an overlay with no repo is UNREADABLE and runs nothing"] = (
+        digest(c) == "churn: UNREADABLE overlay lacks repo\n" and f.ran("churn_guard.py") == 0)
+    c, f = fresh(overlay={"repo": "o/r"}, answers={"churn_guard.py": (0, "", "")})
+    bj.churn(c)
+    res["churn null: nothing flagged writes no byte"] = not files(c) and f.ran("churn_guard.py") == 1
+    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "churn"]
+    res["churn: the table row runs every 900 s with GH_TOKEN and takes no class lock"] = (
+        len(row) == 1 and row[0]["interval_s"] == 900 and row[0]["class"] is None
+        and row[0]["env_pass"] == ["GH_TOKEN"] and row[0]["argv"][3] == "churn")
+    table = {j["argv"][3] for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"]
+             if "tools/audit/seat/beat_jobs.py" in j["argv"]}
+    res["every ROWS entry has its beatd.jobs.json row, and every beat_jobs.py row is in ROWS"] = (
+        table == set(bj.ROWS) and set(bj.RUN) == set(bj.ROWS))
+
     # pulse
     ok = "PULSE opener ok fine\npulse: 1 arms, 0 stopped, 0 unreadable at 2026-11-01T09:00:00Z\n"
     c, f = fresh(answers={"pulse.py": (0, ok, "")})
@@ -1373,6 +1410,16 @@ MUTANTS = {
     "cp_owed_rc_ignored": ('    if rc != 0:\n        why = next((ln for ln in out.splitlines() if ln.startswith("cp-owed: UNREADABLE"))',
                            '    if False:\n        why = next((ln for ln in out.splitlines() if ln.startswith("cp-owed: UNREADABLE"))',
                            "cp-owed: rc 2 is its UNREADABLE line, never its partial lines"),
+    "churn_level_unfiltered": ('    write_job(ctx, "churn", [ln[len("LEVEL "):] for ln in out.splitlines() if ln.startswith("LEVEL CHURN")])',
+                               '    write_job(ctx, "churn", out.splitlines())',
+                               "churn: the LEVEL lines are the row's level, the repo, checkout and memory are handed on"),
+    "churn_rc_ignored": ('    if rc != 0:\n        why = next((ln for ln in out.splitlines() if ln.startswith("churn: UNREADABLE"))',
+                         '    if False:\n        why = next((ln for ln in out.splitlines() if ln.startswith("churn: UNREADABLE"))',
+                         "churn: rc 2 is its UNREADABLE line alone: no level line, no event"),
+    "churn_no_event": ('            event(ctx, ln)\n    write_job(ctx, "churn"', '            pass\n    write_job(ctx, "churn"',
+                       "churn: each transition line reaches events.txt, a LEVEL line does not"),
+    "owed_check_no_churn": ('"--acks", got[0],\n                          "--churn"', '"--acks", got[0],\n                          "--churn-x"',
+                            "owed-check: the instrument is handed the board and the ledger"),
     "cp_owed_ledger_optional": ('got = ctx.need("cp-owed", "repo", "fire_ledger")', 'got = ctx.need("cp-owed", "repo", "repo")',
                                 "cp-owed: an overlay with no fire_ledger is UNREADABLE and runs nothing"),
     "verdict_rc_ignored": ('    if rc != 0:\n        return write_job(ctx, "verdict-audit",', '    if False:\n        return write_job(ctx, "verdict-audit",',
diff --git a/tools/audit/seat/beatd.jobs.json b/tools/audit/seat/beatd.jobs.json
index 93980d056f..c60e36c2d3 100644
--- a/tools/audit/seat/beatd.jobs.json
+++ b/tools/audit/seat/beatd.jobs.json
@@ -300,6 +300,26 @@
       "class": null,
       "kind": "periodic"
     },
+    {
+      "name": "churn",
+      "argv": [
+        "python3",
+        "-I",
+        "tools/audit/seat/beat_jobs.py",
+        "churn",
+        "--state",
+        "$S"
+      ],
+      "cwd": "orch",
+      "interval_s": 900,
+      "timeout_s": 300,
+      "heartbeat_s": null,
+      "env_pass": [
+        "GH_TOKEN"
+      ],
+      "class": null,
+      "kind": "periodic"
+    },
     {
       "name": "bottleneck",
       "argv": [
diff --git a/tools/audit/seat/churn_guard.py b/tools/audit/seat/churn_guard.py
new file mode 100644
index 0000000000..15784593a6
--- /dev/null
+++ b/tools/audit/seat/churn_guard.py
@@ -0,0 +1,457 @@
+#!/usr/bin/env python3
+"""churn_guard.py -- the loop detector over every open pull request: counts repetitions, ranks by impact.
+
+    python3 -I tools/audit/seat/churn_guard.py scan --repo O/R --checkout DIR --memory FILE [--roster-ref REF] [--now ISO]
+    python3 -I tools/audit/seat/churn_guard.py replay --fixture DIR --now ISO
+    python3 -I tools/audit/seat/churn_guard.py --self-test
+
+WHY THIS EXISTS (R11-CHURN-GUARD; design/r11-churn-guard f47e3a54, approved at
+design-verdict 98c279f1). No instrument counted repetitions: owed_watch.py's cp-owed arm
+fires once per step past its grace, so one critical-path pull request drew one owed line
+per step, each reading "in flight", while its merge verdicts went stale at moved heads and
+its head moved past forty times in ten days (process state (a), defect-root-cause.md).
+This module alone decides the five rules, the score, the cause class, the emission and the
+one action; beat_jobs.py's `churn` row runs `scan`, owed_unactioned.py `--churn` keys its
+lines. It edits no other instrument.
+
+THE RULES, per open pull request, over the window lo = max(created_at, now - WINDOW_S):
+nothing older than the pull request counts, and nothing after `now` (replay).
+  B72  blocked verdicts on verdict/<n> (`Fix review: blocked <head40> <class>:` in the commit
+       subject) at or after lo: >= B72_MIN.
+  B24  the same from max(lo, now - DAY_S), of ONE class: >= B24_MIN.
+  H72  pushes: first-parent commits of the head not on main, committer time >= lo,
+       clustered by PUSH_GAP_S: >= H72_MIN. Only commits that survive on the live head
+       count, so a force-push that rewrites history lowers H72.
+  RR   first-parent merges whose second parent is on main, in the window, whose failed
+       check-runs include a name `merge_train.py owed-reds` prints under RED_PREFIXES (less
+       EXCLUDED_REDS), prefix-matched so a matrix leg counts; or whose sha a blocked verdict
+       names: >= RR_MIN. The red set is read each pass, never copied.
+  LV   the newest merge verdict at or after lo names a head that is not the live head and
+       is at least LV_AGE_S old.
+Score = 30 x cp + 10 x cp dependents + 3 x other dependents + 2 x held. cp is
+`roster_lib.dispatch_rank <= RANK_TOP` (exactly gate_priority's derived priority >= 1, the
+critical path included); dependents are open roster groups whose `after` names the group
+(a closeout group is a plain one); held is the open pull requests whose group shares a
+`hot_files` basename with this one, less a file `.gitattributes` gives a `merge=<driver>` that
+resolves (a bare `merge`, `-merge`, `merge=`, `merge=text` and `merge=binary` resolve nothing: NO_DRIVER).
+Cause, first match: RR MAIN-ABSORB; LV whose first head move after the verdict is a
+github-actions[bot] commit AUTOFIX-RACE; B72/B24 REVIEW-BLOCK; else HEAD-CHURN.
+
+THE LINES, highest score first, then by number:
+  CHURN-CP #<n> <head8> ep=<k> score=<s> <CAUSE> <rules> B72=.. B24=..[:<class>] H72=.. RR=.. LV=<v8|->
+     [remind=<k>] [hold-owed] [front-owed <why>]          (CHURN for cp 0)
+  CHURN-CLEAR #<n> <head8> ep=<k>                          once, when a flagged one closes or drops
+  CHURN-ACT #<n> front <head8> rc=<rc> <the add's first line>
+`scan` prints every flagged pull request's current line as `LEVEL <line>` (the owed set, no
+`remind=`) and each transition plain: a line is new when its key (head8 and the five counts)
+is new or changed, again when remind = (now - first) // REMIND_S grows, and `ep` grows on each
+unflagged -> flagged transition, so every printed line is unique (beat_jobs.event dedupes on
+the whole history). An unreadable read prints exactly one `churn: UNREADABLE <what>` line,
+exit 2, and writes no memory: never partial lines.
+
+THE ACTION (design section 3). A CHURN-CP line whose newest verdict is `merge <live head40>`,
+with no open `train-stop` (merge_train.open_train_stops, the sweep's own read) and a live
+train (merge_train.live_train_dir), runs `train.sh add <n> <head40> --repo O/R --state-dir
+<live> --front --only --checkout <checkout>` once per (n, head40) that returned rc 0. A failed
+precondition, or an add that did not return 0, is the tail `front-owed <why>`, owed as the
+line is. The relay hold is never written here: a CHURN-CP MAIN-ABSORB line carries
+`hold-owed` and the orchestrator decides (cloud_relay.sh's writer rule stands).
+"""
+from __future__ import annotations
+
+import argparse
+import collections
+import datetime
+import json
+import os
+import re
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+SEAT = Path(__file__).resolve().parent
+if str(SEAT) not in sys.path:
+    sys.path.insert(0, str(SEAT))
+import roster_lib  # noqa: E402
+
+WINDOW_S, DAY_S = 72 * 3600, 24 * 3600
+B72_MIN, B24_MIN, H72_MIN, RR_MIN = 3, 2, 15, 3
+LV_AGE_S = 6 * 3600
+PUSH_GAP_S = 600       # commits closer than this are one push (design section 5's gap sensitivity)
+REMIND_S = LV_AGE_S    # a standing line is printed again once per this
+RED_PREFIXES = ("tests / ", "governance / ")
+EXCLUDED_REDS = ("tests / mutation", "gate")  # the pin-autofix job and the edit-kind gate
+BOT = "github-actions[bot]"
+VERDICT = re.compile(r"Fix review: (merge|blocked) ([0-9a-f]{40})(?: ([A-Za-z][\w-]*):)?")
+TMP_REF = "refs/churn"
+TAIL = 120             # the characters of a failed read's output an UNREADABLE line quotes
+NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")  # `merge` values that resolve nothing
+
+
+class Unreadable(Exception):
+    pass
+
+
+def _t(iso: str) -> float:
+    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
+
+
+# ------------------------------------------------------------------ the pure core
+def parse_verdict(subject: str):
+    """(kind, head40, class) of a verdict commit subject, or None."""
+    m = VERDICT.search(subject)
+    return (m[1], m[2], m[3] or "") if m else None
+
+
+def pushes(times: list) -> int:
+    """Commit times clustered by PUSH_GAP_S: one push per cluster."""
+    ts = sorted(times)
+    return sum(1 for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > PUSH_GAP_S)
+
+
+def red_hit(failed: list, reds: list) -> bool:
+    """A failed check-run name under one owed red: equal, or a matrix leg of it."""
+    owed = [red for red in reds if red.startswith(RED_PREFIXES) and red not in EXCLUDED_REDS]
+    return any(name == red or (name.startswith(red.removesuffix(")"))
+                               and name[len(red.removesuffix(")")):][:1] in (",", " ", ")"))
+               for red in owed for name in failed)
+
+
+def counts(pr: dict, reds: list, now: float) -> dict:
+    """The five counts of one pull request at `now`; nothing before created or after now counts."""
+    lo = max(pr["created"], now - WINDOW_S)
+    day = max(lo, now - DAY_S)
+    commits = [c for c in pr["commits"] if c[1] <= now]  # [sha, t, author, main_merge], newest first
+    head = commits[0][0] if commits else pr["head"]
+    vs = [v for v in pr["verdicts"] if lo <= v[0] <= now]  # [t, kind, head40, class]
+    blocked = [v for v in vs if v[1] == "blocked"]
+    by = collections.Counter(v[3] for v in blocked if v[0] >= day)
+    cls, b24 = max(sorted(by.items()), key=lambda kv: kv[1], default=("", 0))
+    named = {v[2] for v in blocked}
+    rr = sum(1 for c in commits if c[3] and c[1] >= lo
+             and (red_hit(pr["failed"].get(c[0], []), reds) or c[0] in named))
+    merges = [v for v in vs if v[1] == "merge"]
+    newest = max(merges, key=lambda v: v[0]) if merges else None
+    lv = newest if newest and newest[2] != head and now - newest[0] >= LV_AGE_S else None
+    after = [c for c in commits if lv and c[1] > lv[0]]
+    return {"head": head, "B72": len(blocked), "B24": b24, "cls": cls if b24 else "",
+            "H72": pushes([c[1] for c in commits if c[1] >= lo]), "RR": rr,
+            "LV": lv[2] if lv else "", "bot": bool(after) and min(after, key=lambda c: c[1])[2] == BOT,
+            "merge_at_head": newest_is(pr, now, ["merge", head])}
+
+
+def newest_is(pr: dict, now: float, kind_head: list) -> bool:
+    """The newest verdict on verdict/<n> at `now`, whatever its age, is <kind> <head40>."""
+    vs = [v for v in pr["verdicts"] if v[0] <= now]
+    return bool(vs) and list(max(vs, key=lambda v: v[0])[1:3]) == kind_head
+
+
+def rules(c: dict) -> list:
+    return [r for r, on in (("B72", c["B72"] >= B72_MIN), ("B24", c["B24"] >= B24_MIN),
+                            ("H72", c["H72"] >= H72_MIN), ("RR", c["RR"] >= RR_MIN),
+                            ("LV", bool(c["LV"]))) if on]
+
+
+def cause(c: dict, fired: list) -> str:
+    if "RR" in fired:
+        return "MAIN-ABSORB"
+    if "LV" in fired and c["bot"]:
+        return "AUTOFIX-RACE"
+    if "B72" in fired or "B24" in fired:
+        return "REVIEW-BLOCK"
+    return "HEAD-CHURN"
+
+
+def score(pr: dict) -> int:
+    return 30 * pr["cp"] + 10 * pr["cp_dependents"] + 3 * pr["other_dependents"] + 2 * pr["held"]
+
+
+def key_of(c: dict) -> str:
+    return " ".join([c["head"][:8], *(str(c[k]) for k in ("B72", "B24", "H72", "RR")), c["LV"][:8] or "-"])
+
+
+def line(pr: dict, c: dict, fired: list, ep: int) -> str:
+    return (f"{'CHURN-CP' if pr['cp'] else 'CHURN'} #{pr['number']} {c['head'][:8]} ep={ep} score={score(pr)} "
+            f"{cause(c, fired)} {','.join(fired)} B72={c['B72']} B24={c['B24']}{':' + c['cls'] if c['cls'] else ''} "
+            f"H72={c['H72']} RR={c['RR']} LV={c['LV'][:8] or '-'}")
+
+
+def evaluate(world: dict, now: float) -> list:
+    """(pr, counts, fired) per open pull request, flagged or not."""
+    return [(pr, c, rules(c)) for pr in world["prs"] for c in [counts(pr, world["reds"], now)]]
+
+
+def emit(evaluated: list, mem: dict, now: float, act=None) -> "tuple[list, list, dict]":
+    """(level lines, event lines, new memory). `act(pr, c)` returns the line's action tails."""
+    old, new, level, events = mem.get("prs", {}), {}, [], []
+    order = sorted(evaluated, key=lambda e: (-score(e[0]), e[0]["number"]))
+    for pr, c, fired in order:
+        n, m = str(pr["number"]), dict(old.get(str(pr["number"]), {"ep": 0, "flagged": False}))
+        if not fired:
+            if m["flagged"]:
+                events.append(f"CHURN-CLEAR #{n} {c['head'][:8]} ep={m['ep']}")
+            new[n] = {"ep": m["ep"], "flagged": False}
+            continue
+        if not m["flagged"]:
+            m.update(ep=m["ep"] + 1, flagged=True, key=None)
+        k = key_of(c)
+        if m.get("key") != k:
+            m.update(key=k, first=now, remind=0)
+            tell = ""
+        else:
+            r = int((now - m["first"]) // REMIND_S)
+            tell = f" remind={r}" if r > m["remind"] else None
+            m["remind"] = max(r, m["remind"])
+        base = line(pr, c, fired, m["ep"])
+        tails = act(pr, c, cause(c, fired)) if act else []
+        level.append(" ".join([base, *tails]))
+        if tell is not None:
+            events.append(" ".join([base + tell, *tails]))
+        new[n] = m
+    for n, m in old.items():  # closed since the last pass
+        if n not in new and m.get("flagged"):
+            events.append(f"CHURN-CLEAR #{n} {(m.get('key') or '-')[:8]} ep={m['ep']}")
+    return level, events, dict(mem, prs=new)
+
+
+# ------------------------------------------------------------------ the action
+def sh(argv, cwd=None):
+    try:
+        p = subprocess.run(argv, capture_output=True, text=True, cwd=cwd, timeout=240)
+    except (OSError, subprocess.TimeoutExpired) as e:
+        return 127, f"{e.__class__.__name__}: {e}"
+    return p.returncode, p.stdout + p.stderr
+
+
+def train_hooks():
+    """merge_train's own stop read and live-train read; imported, never copied."""
+    import merge_train
+    return merge_train.open_train_stops, merge_train.live_train_dir
+
+
+def actor(repo: str, checkout: str, mem: dict, events: list, run=sh, hooks=train_hooks):
+    """The `act` emit calls: the front add on a CHURN-CP line at a merge verdict, else owed tails."""
+    tried = set(mem.setdefault("fronted", []))
+
+    def act(pr, c, why):
+        tails = ["hold-owed"] if pr["cp"] and why == "MAIN-ABSORB" else []
+        if not pr["cp"] or not c["merge_at_head"]:
+            return tails
+        pair = f"{pr['number']}:{c['head']}"
+        if pair in tried:
+            return tails
+        stops, live_dir = hooks()
+        try:
+            if stops():
+                return tails + ["front-owed train-stop"]
+        except Exception as e:  # ledger.Unreadable, whatever module raised it
+            if type(e).__name__ != "Unreadable":
+                raise
+            return tails + ["front-owed ledger-unreadable"]
+        live = live_dir(repo)
+        if not live or not os.path.isdir(live):
+            return tails + ["front-owed no-live-train"]
+        rc, out = run(["bash", os.path.join(checkout, "tools/audit/seat/train.sh"), "add", str(pr["number"]),
+                       c["head"], "--repo", repo, "--state-dir", live, "--front", "--only", "--checkout", checkout])
+        first = next((ln for ln in out.splitlines() if ln.strip() and not ln.startswith("mandate:")), "")
+        events.append(f"CHURN-ACT #{pr['number']} front {c['head'][:8]} rc={rc} {first[:160]}".rstrip())
+        if rc != 0 or "ADD REFUSED" in out:
+            return tails + [f"front-owed add-rc{rc}"]
+        tried.add(pair)
+        mem["fronted"] = sorted(tried)
+        return tails
+    return act
+
+
+# ------------------------------------------------------------------ the reads
+def tail(out: str) -> str:
+    return out.strip()[-TAIL:]
+
+
+def gh_pages(run, path: str, what: str, pick=lambda got: got) -> list:
+    """Every page of one paginated gh read (per_page=100, from page 1); Unreadable names `what`."""
+    items, page = [], 1
+    while True:
+        rc, out = run(["gh", "api", f"{path}per_page=100&page={page}"])
+        try:
+            got = pick(json.loads(out)) if rc == 0 else None
+            if not isinstance(got, list):
+                raise ValueError(tail(out))
+        except (ValueError, KeyError, TypeError) as e:
+            raise Unreadable(f"{what}: rc={rc} {e}")
+        items += got
+        if len(got) < 100:
+            return items
+        page += 1
+
+
+def git_read(run, checkout: str, what: str, *args) -> str:
+    """One git read's output; a nonzero exit is Unreadable naming `what`."""
+    rc, out = run(["git", "-C", checkout, *args])
+    if rc:
+        raise Unreadable(f"{what}: {tail(out)}")
+    return out
+
+
+def standing(roster: dict, crit: set, gids: dict, hot: dict, n: int) -> dict:
+    """cp, its dependents split by cp, and held, of pull request n: the score's roster terms."""
+    gid = gids[n]
+    deps = [g for g in roster_lib.open_groups(roster).values() if gid and gid in (g.get("after") or [])]
+    cpd = sum(roster_lib.dispatch_rank(roster, g["group"], crit) <= roster_lib.RANK_TOP for g in deps)
+    held = sum(1 for q, qg in gids.items() if q != n and qg and qg != gid and hot.get(gid, set()) & hot.get(qg, set()))
+    return {"cp": int(gid is not None and roster_lib.dispatch_rank(roster, gid, crit) <= roster_lib.RANK_TOP),
+            "cp_dependents": cpd, "other_dependents": len(deps) - cpd, "held": held}
+
+
+def read_world(repo: str, checkout: str, roster_ref, cache: dict, now: float, run=sh) -> dict:
+    """Every input of one pass, read over gh and git; Unreadable names the first read that failed."""
+    git = lambda what, *a: git_read(run, checkout, what, *a)
+    prs = gh_pages(run, f"repos/{repo}/pulls?state=open&", "open pull requests")
+    rc, out = run([sys.executable, "-I", os.path.join(checkout, "tools/audit/seat/merge_train.py"),
+                   "owed-reds", "--repo", repo])
+    if rc != 0:
+        raise Unreadable(f"owed-reds rc={rc}: {(out.strip().splitlines() or [''])[-1][:TAIL]}")
+    reds = [ln.strip() for ln in out.splitlines() if ln.strip()]
+    ref = roster_lib.reader_ref(checkout, roster_ref)
+    try:
+        roster = roster_lib.show_roster(checkout, ref)
+    except (roster_lib.RosterNotFound, ValueError) as e:
+        raise Unreadable(f"roster at {ref}: {e}")
+    crit, why = roster_lib.critical_path_read(checkout, ref)
+    if crit is None:
+        raise Unreadable(f"critical path: {why}")
+    have = {ln.split()[1] for ln in git("ls-remote verdict", "ls-remote", "origin", "refs/heads/verdict/*").splitlines()
+            if len(ln.split()) == 2}
+    specs = [f"+refs/heads/main:{TMP_REF}/main"]
+    for p in prs:
+        specs.append(f"+refs/pull/{p['number']}/head:{TMP_REF}/pull/{p['number']}")
+        if f"refs/heads/verdict/{p['number']}" in have:
+            specs.append(f"+refs/heads/verdict/{p['number']}:{TMP_REF}/verdict/{p['number']}")
+    git("fetch", "fetch", "-q", "--no-tags", "origin", *specs)
+    world = {"reds": reds, "prs": []}
+    gids = {p["number"]: roster_lib.group_for_branch(roster, p["head"]["ref"] or "")
+            or roster_lib.group_for_pr(roster, p["number"]) for p in prs}
+    hot = hot_files(roster, checkout, run)
+    for p in prs:
+        n, head = p["number"], p["head"]["sha"]
+        commits = []
+        for ln in git(f"#{n} commits", "log", "--first-parent", "--format=%H %ct %P%x09%an",
+                      f"{TMP_REF}/pull/{n}", f"^{TMP_REF}/main").splitlines():
+            meta, _, author = ln.partition("\t")
+            sha, t, *parents = meta.split()
+            main_merge = len(parents) == 2 and run(["git", "-C", checkout, "merge-base", "--is-ancestor",
+                                                    parents[1], f"{TMP_REF}/main"])[0] == 0
+            commits.append([sha, float(t), author, main_merge])
+        verdicts = []
+        if f"refs/heads/verdict/{n}" in have:
+            for ln in git(f"verdict/{n}", "log", "--format=%ct%x09%s", f"{TMP_REF}/verdict/{n}").splitlines():
+                t, _, subj = ln.partition("\t")
+                v = parse_verdict(subj)
+                if v:
+                    verdicts.append([float(t), *v])
+        created = _t(p["created_at"])
+        failed = {c[0]: check_reds(repo, c[0], cache, run) for c in commits
+                  if c[3] and c[1] >= max(created, now - WINDOW_S)}
+        world["prs"].append({"number": n, "created": created, "head": head, "gid": gids[n],
+                             **standing(roster, crit, gids, hot, n),
+                             "verdicts": verdicts, "commits": commits, "failed": failed})
+    return world
+
+
+def check_reds(repo: str, sha: str, cache: dict, run=sh) -> list:
+    """The failed check-run names at one sha, cached once every run there completed."""
+    if sha in cache:
+        return cache[sha]
+    runs = gh_pages(run, f"repos/{repo}/commits/{sha}/check-runs?", f"check-runs {sha[:12]}",
+                    lambda got: got["check_runs"])
+    failed = sorted({r["name"] for r in runs if r.get("conclusion") in ("failure", "timed_out")})
+    if all(r.get("status") == "completed" for r in runs):
+        cache[sha] = failed
+    return failed
+
+
+def hot_files(roster: dict, checkout: str, run=sh) -> dict:
+    """{group: hot-file basenames no merge driver resolves}, for the open groups."""
+    attr, out = {}, {}
+    for gid, g in roster_lib.open_groups(roster).items():
+        keep = set()
+        for base in g.get("hot_files") or []:
+            path = next((f for f in g.get("files") or [] if os.path.basename(f) == base), base)
+            if path not in attr:
+                rc, o = run(["git", "-C", checkout, "check-attr", "merge", "--", path])
+                # `merge=` prints "<path>: merge: ": strip() would drop the empty value
+                attr[path] = rc == 0 and o.rstrip("\r\n").rsplit(": ", 1)[-1] not in NO_DRIVER
+            if not attr[path]:
+                keep.add(base)
+        out[gid] = keep
+    return out
+
+
+# ------------------------------------------------------------------ the passes
+def scan(repo: str, checkout: str, memory: str, roster_ref, now: float, run=sh, hooks=train_hooks, out=print) -> int:
+    try:
+        mem = json.loads(Path(memory).read_text())
+    except FileNotFoundError:
+        mem = {}
+    except (OSError, ValueError) as e:
+        out(f"churn: UNREADABLE memory {memory}: {e}")
+        return 2
+    try:
+        cache = dict(mem.get("checks", {}))
+        world = read_world(repo, checkout, roster_ref, cache, now, run)
+    except Unreadable as e:
+        out(f"churn: UNREADABLE {e}")
+        return 2
+    mem["checks"] = cache
+    events: list = []
+    level, emitted, mem = emit(evaluate(world, now), mem, now, actor(repo, checkout, mem, events, run, hooks))
+    for ln in level:
+        out(f"LEVEL {ln}")
+    for ln in emitted + events:
+        out(ln)
+    d = os.path.dirname(os.path.abspath(memory))
+    os.makedirs(d, exist_ok=True)
+    fd, tmp = tempfile.mkstemp(dir=d, prefix=".churn.")
+    with os.fdopen(fd, "w") as fh:
+        json.dump(mem, fh, sort_keys=True)
+    os.replace(tmp, memory)
+    return 0
+
+
+def replay(fixture: str, now: float, out=print) -> int:
+    """The rules and the score over a frozen world (world.json); no action, no memory."""
+    world = json.loads((Path(fixture) / "world.json").read_text())
+    level, events, _ = emit(evaluate(world, now), {}, now)
+    for ln in level:
+        out(f"LEVEL {ln}")
+    for ln in events:
+        out(ln)
+    return 0
+
+
+def main(argv=None) -> int:
+    if (argv if argv is not None else sys.argv[1:])[:1] == ["--self-test"]:
+        import churn_guard_selftest
+        return churn_guard_selftest.run(Path(__file__))
+    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
+    ap.add_argument("cmd", choices=("scan", "replay"))
+    ap.add_argument("--repo")
+    ap.add_argument("--checkout", default=".")
+    ap.add_argument("--memory")
+    ap.add_argument("--roster-ref")
+    ap.add_argument("--fixture")
+    ap.add_argument("--now")
+    a = ap.parse_args(argv)
+    now = _t(a.now) if a.now else datetime.datetime.now(datetime.timezone.utc).timestamp()
+    if a.cmd == "replay":
+        if not (a.fixture and a.now):
+            ap.error("replay needs --fixture and --now")
+        return replay(a.fixture, now)
+    if not (a.repo and a.memory):
+        ap.error("scan needs --repo and --memory")
+    return scan(a.repo, os.path.abspath(a.checkout), a.memory, a.roster_ref, now)
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/tools/audit/seat/churn_guard_selftest.py b/tools/audit/seat/churn_guard_selftest.py
new file mode 100644
index 0000000000..bcf625f012
--- /dev/null
+++ b/tools/audit/seat/churn_guard_selftest.py
@@ -0,0 +1,720 @@
+"""The cases and mutants of churn_guard.py's self-test, kept beside it.
+
+Run through churn_guard.py's own flag, which governance.yml's
+gantt-and-verdict-audit step names. Hermetic: the rules, the emission and the
+action run in-process on literal worlds with the train's stop read and live-train
+read injected; the reader runs over a throwaway origin with gh and owed-reds
+answered by a fake and every git read real; the replay reads the tracked frozen
+world under fixtures/churn_3907/. Each planted case is paired with its null.
+MUTANTS plants one edit per decided site in a temp copy of churn_guard.py and
+expects the named case to fail; a mutant that crashes the cases is no kill.
+"""
+from __future__ import annotations
+
+import contextlib
+import importlib.util
+import io
+import json
+import os
+import subprocess
+import sys
+import tempfile
+import time
+from pathlib import Path
+
+HERE = Path(__file__).resolve().parent
+NOW = 1_800_000_000.0
+H = 3600.0
+REDS = ["tests / fast (3.14)", "tests / mutation", "governance / policy-docs", "gate", "codeql / Analyze (python)"]
+
+
+def load(path: Path, name: str):
+    spec = importlib.util.spec_from_file_location(name, path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def sha(i) -> str:
+    return f"{i:040x}"
+
+
+def mk(n=1, cp=0, created=NOW - 100 * H, verdicts=(), commits=None, failed=None, deps=(0, 0), held=0):
+    commits = commits if commits is not None else [[sha(900 + n), NOW - H, "dev", False]]
+    return {"number": n, "created": created, "head": commits[0][0] if commits else sha(1), "gid": None, "cp": cp,
+            "cp_dependents": deps[0], "other_dependents": deps[1], "held": held,
+            "verdicts": [list(v) for v in verdicts], "commits": commits, "failed": failed or {}}
+
+
+def blocks(k, cls=None, age=H):
+    return [[NOW - age - i, "blocked", sha(500 + i), cls or f"c{i}"] for i in range(k)]
+
+
+def push_commits(k, gap=601.0):
+    return [[sha(100 + i), NOW - 60 - i * gap, "dev", False] for i in range(k)]
+
+
+def merges(k, failed_names):
+    cs = [[sha(300 + i), NOW - (i + 1) * H, "dev", True] for i in range(k)]
+    return cs, {c[0]: list(failed_names) for c in cs}
+
+
+def fired(cg, pr, reds=REDS):
+    return cg.rules(cg.counts(pr, reds, NOW))
+
+
+def cases(cg) -> "dict[str, bool]":
+    res: dict = {}
+
+    # -- the rules at threshold and threshold - 1
+    res["B72: three blocked verdicts in 72 h fire"] = "B72" in fired(cg, mk(verdicts=blocks(3)))
+    res["B72 null: two do not"] = fired(cg, mk(verdicts=blocks(2))) == []
+    res["B24: two blocked verdicts of one class in 24 h fire"] = "B24" in fired(cg, mk(verdicts=blocks(2, "tests-red")))
+    res["B24 null: three blocks of three classes in 24 h are no B24"] = (
+        fired(cg, mk(verdicts=blocks(3))) == ["B72"])
+    res["B24 null: two of one class 25 h ago are no B24"] = (
+        fired(cg, mk(verdicts=blocks(2, "tests-red", age=25 * H))) == [])
+    res["H72: fifteen pushes fire"] = fired(cg, mk(commits=push_commits(15))) == ["H72"]
+    res["H72 null: fourteen pushes do not"] = fired(cg, mk(commits=push_commits(14))) == []
+    res["H72 null: thirty commits 599 s apart are a few pushes"] = (
+        cg.counts(mk(commits=push_commits(30, gap=599.0)), REDS, NOW)["H72"] == 1)
+    cs, fl = merges(3, ["tests / fast (3.14, 2/4)"])
+    res["RR: three main merges red on an owed tests job fire"] = fired(cg, mk(commits=cs, failed=fl)) == ["RR"]
+    cs2, fl2 = merges(2, ["tests / fast (3.14, 2/4)"])
+    res["RR null: two remerge-reds do not"] = fired(cg, mk(commits=cs2, failed=fl2)) == []
+    _, green = merges(3, [])
+    res["RR perturbation: the same merges with a green gate flag nothing"] = fired(cg, mk(commits=cs, failed=green)) == []
+    _, excl = merges(3, ["tests / mutation", "gate", "codeql / Analyze (python)", "tests / nightly-status"])
+    res["RR null: mutation, the gate, an unprefixed and an unowed red count nothing"] = (
+        fired(cg, mk(commits=cs, failed=excl)) == [])
+    named = [[NOW - 10 * H, "blocked", c[0], "tests-red"] for c in cs]
+    res["RR: a main merge a blocked verdict names counts"] = (
+        cg.counts(mk(commits=cs, failed=green, verdicts=named), REDS, NOW)["RR"] == 3)
+    res["red_hit: a matrix leg of an owed red counts, a longer name does not"] = (
+        cg.red_hit(["tests / fast (3.14, 1/4)"], ["tests / fast (3.14)"])
+        and not cg.red_hit(["tests / fastest"], ["tests / fast"]) and cg.red_hit(["tests / fast"], ["tests / fast"]))
+    off = [[NOW - 6 * H, "merge", sha(77), ""]]
+    res["LV: a merge verdict off the live head, 6 h old, fires"] = fired(cg, mk(verdicts=off)) == ["LV"]
+    res["LV null: the same verdict 5 h old does not"] = fired(cg, mk(verdicts=[[NOW - 5 * H, "merge", sha(77), ""]])) == []
+    res["LV null: a merge verdict at the live head does not"] = (
+        fired(cg, mk(verdicts=[[NOW - 9 * H, "merge", sha(901), ""]])) == [])
+    res["window: blocked verdicts older than the pull request count nothing"] = (
+        cg.counts(mk(created=NOW - 2 * H, verdicts=blocks(3, age=3 * H)), REDS, NOW)["B72"] == 0)
+    res["window: blocked verdicts older than 72 h count nothing"] = (
+        cg.counts(mk(verdicts=blocks(3, age=73 * H)), REDS, NOW)["B72"] == 0)
+    res["replay: a verdict after now counts nothing"] = (
+        cg.counts(mk(verdicts=blocks(3, age=-H)), REDS, NOW)["B72"] == 0)
+    null_pr = mk(verdicts=blocks(3)[:1] + [[NOW - 2 * H, "blocked", sha(1), "x"], [NOW - 3 * H, "merge", sha(77), ""]],
+                 commits=push_commits(14) + cs2, failed=fl2)
+    res["null set: a non-looping pull request (two classes, 14 pushes, 2 reds, a 3 h verdict) is silent"] = (
+        cg.emit(cg.evaluate({"reds": REDS, "prs": [null_pr]}, NOW), {}, NOW)[:2] == ([], []))
+
+    tie = [[NOW - H - i, "blocked", sha(600 + i), c] for i, c in enumerate(["zeta", "alpha", "zeta", "alpha"])]
+    res["B24: two classes tied in 24 h name the first in sorted order, whatever the list order"] = (
+        cg.counts(mk(verdicts=tie), REDS, NOW)["cls"] == "alpha")
+    old_rr = [[sha(310 + i), NOW - (73 + i) * H, "dev", True] for i in range(3)]
+    res["RR window: three red main merges older than 72 h count nothing"] = cg.counts(
+        mk(commits=[[sha(909), NOW - H, "dev", False]] + old_rr,
+           failed={c[0]: ["tests / fast (3.14, 1/4)"] for c in old_rr}), REDS, NOW)["RR"] == 0
+
+    # -- the boundaries: a commit at now, a merge at lo, two merge verdicts in list order, a bot commit at the verdict
+    res["boundary: a commit stamped exactly now is the live head"] = (
+        cg.counts(mk(commits=[[sha(950), NOW, "dev", False], [sha(951), NOW - H, "dev", False]]), REDS, NOW)["head"]
+        == sha(950))
+    at_lo = [[sha(300 + i), NOW - 10 * H + i, "dev", True] for i in range(3)]
+    res["boundary: a main merge exactly at the window floor counts"] = cg.counts(
+        mk(created=NOW - 10 * H, commits=at_lo, failed={c[0]: ["tests / fast (3.14, 1/4)"] for c in at_lo}),
+        REDS, NOW)["RR"] == 3
+    res["boundary: a push exactly at the window floor counts toward H72"] = cg.counts(
+        mk(created=NOW - 10 * H, commits=[[sha(960), NOW - H, "dev", False], [sha(961), NOW - 10 * H, "dev", False]]),
+        REDS, NOW)["H72"] == 2
+    at_now = mk(n=5, verdicts=[[NOW, "merge", sha(905), ""]])
+    res["boundary: a merge verdict stamped exactly now is the newest verdict at the head"] = (
+        cg.counts(at_now, REDS, NOW)["merge_at_head"] is True)
+    res["LV null: the newest of two merge verdicts is at the head, whatever the list order"] = fired(cg, mk(
+        verdicts=[[NOW - 9 * H, "merge", sha(77), ""], [NOW - 7 * H, "merge", sha(901), ""]])) == []
+    at_v = mk(commits=[[sha(903), NOW - 5 * H, "dev", False], [sha(902), NOW - 6 * H, cg.BOT, False],
+                       [sha(901), NOW - 8 * H, "dev", False]], verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
+    av = cg.counts(at_v, REDS, NOW)
+    res["cause null: a bot commit stamped at the verdict itself is no move after it (HEAD-CHURN)"] = (
+        cg.cause(av, cg.rules(av)) == "HEAD-CHURN")
+
+    # -- cause and score
+    c = cg.counts(mk(verdicts=off), REDS, NOW)
+    res["cause: LV alone is HEAD-CHURN"] = cg.cause(c, ["LV"]) == "HEAD-CHURN"
+    race = mk(commits=[[sha(902), NOW - 5 * H, cg.BOT, False], [sha(901), NOW - 7 * H, "dev", False]],
+              verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
+    rc_ = cg.counts(race, REDS, NOW)
+    res["cause: LV whose first move after the verdict is the bot is AUTOFIX-RACE"] = (
+        cg.cause(rc_, cg.rules(rc_)) == "AUTOFIX-RACE")
+    race2 = mk(commits=[[sha(903), NOW - H, "dev", False], [sha(902), NOW - 5 * H, cg.BOT, False],
+                        [sha(901), NOW - 7 * H, "dev", False]], verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
+    late = mk(commits=[[sha(903), NOW - H, cg.BOT, False], [sha(902), NOW - 5 * H, "dev", False],
+                       [sha(901), NOW - 7 * H, "dev", False]], verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
+    r2, l2 = cg.counts(race2, REDS, NOW), cg.counts(late, REDS, NOW)
+    res["cause: the FIRST move after the verdict decides: bot then dev is AUTOFIX-RACE, dev then bot is not"] = (
+        cg.cause(r2, cg.rules(r2)) == "AUTOFIX-RACE" and cg.cause(l2, cg.rules(l2)) == "HEAD-CHURN")
+    res["cause: RR outranks everything (MAIN-ABSORB), blocks are REVIEW-BLOCK"] = (
+        cg.cause(c, ["B72", "RR", "LV"]) == "MAIN-ABSORB" and cg.cause(c, ["B24", "H72"]) == "REVIEW-BLOCK")
+    res["score: 30 cp + 10 cp dependents + 3 others + 2 held"] = cg.score(mk(cp=1, deps=(1, 2), held=1)) == 48
+
+    # -- emission
+    def one(pr, mem, now=NOW):
+        return cg.emit(cg.evaluate({"reds": REDS, "prs": [pr] if pr else []}, now), mem, now)
+    flag = mk(n=7, verdicts=blocks(3))
+    lv1, ev1, m1 = one(flag, {})
+    res["emission: a first flag prints one line at ep=1, the level holds it"] = (
+        len(ev1) == 1 and ev1[0].startswith("CHURN #7 ") and " ep=1 " in ev1[0] and lv1 == ev1)
+    lv2, ev2, m2 = one(flag, m1)
+    res["emission: an unchanged key prints nothing and keeps its level"] = ev2 == [] and lv2 == lv1
+    moved = mk(n=7, verdicts=blocks(3), commits=[[sha(950), NOW - 60, "dev", False]] + flag["commits"])
+    _, ev3, _ = one(moved, m2)
+    res["emission: a new head re-emits"] = len(ev3) == 1 and f" {sha(950)[:8]} " in ev3[0]
+    flag6 = mk(n=7, verdicts=[[v[0] + 6 * H, *v[1:]] for v in blocks(3)])
+    _, ev4, m4 = one(flag6, m2, NOW + 6 * H)
+    res["emission: the reminder bucket re-emits with remind=1"] = len(ev4) == 1 and ev4[0].count(" remind=1") == 1
+    _, ev4b, _ = one(flag6, m4, NOW + 7 * H)
+    res["emission: a reminder already printed is not printed again in its bucket"] = ev4b == []
+    _, ev5, m5 = one(mk(n=7), m4, NOW + 6 * H)
+    _, ev6, _ = one(mk(n=7), m5, NOW + 6 * H)
+    res["emission: a drop prints one CHURN-CLEAR, then nothing"] = (
+        ev5 == [f"CHURN-CLEAR #7 {sha(907)[:8]} ep=1"] and ev6 == [])
+    _, ev7, m7 = one(flag, m5)
+    _, ev8, _ = one(mk(n=7), m7)
+    res["emission: a re-flag at an earlier key prints at ep=2, its CLEAR differs by ep"] = (
+        len(ev7) == 1 and " ep=2 " in ev7[0] and ev7[0] not in ev1 and ev8 == [f"CHURN-CLEAR #7 {sha(907)[:8]} ep=2"])
+    _, ev9, _ = one(None, m1)
+    res["emission: a flagged pull request that closed is cleared"] = ev9 == [f"CHURN-CLEAR #7 {sha(907)[:8]} ep=1"]
+    hi, lo_ = mk(n=9, verdicts=blocks(3)), mk(n=3, cp=1, verdicts=blocks(3))
+    lvo, _, _ = cg.emit(cg.evaluate({"reds": REDS, "prs": [hi, lo_]}, NOW), {}, NOW)
+    res["emission: lines are highest score first, CHURN-CP for cp 1"] = (
+        [ln.split()[:2] for ln in lvo] == [["CHURN-CP", "#3"], ["CHURN", "#9"]])
+    bj = load(HERE / "beat_jobs.py", "beat_jobs_for_churn")
+    with tempfile.TemporaryDirectory() as d:
+        ctx = bj.Ctx(Path(d), Path(d), run=lambda *a: (0, "", ""))
+        for ln in ev1 + ev5 + ev7 + ev8:
+            bj.event(ctx, ln)
+        got = [ln.split(" ", 1)[1] for ln in bj.read(ctx.digest / "events.txt").splitlines()]
+    res["emission: both episodes and both CLEARs at one head reach events.txt through beat_jobs.event"] = (
+        got == ev1 + ev5 + ev7 + ev8 and len(got) == 4)
+
+    # -- the action
+    v_head = [[NOW - 20 * H, "merge", sha(901), ""]]
+    cp_pr = mk(n=5, cp=1, verdicts=v_head, commits=[[sha(901), NOW - 60, "dev", False]] + push_commits(15)[1:]
+               + [[sha(990), NOW - 30 * H, "dev", False]])  # 16 pushes, the head at a merge verdict
+
+    class Unreadable(Exception):
+        pass
+
+    def acted(pr, stops=(), live="LIVE", rc=0, out="ADDED #5\n", mem=None, raise_=False):
+        calls, events = [], []
+        d = tempfile.mkdtemp()
+        live_dir = os.path.join(d, "train") if live == "LIVE" else live
+        if live == "LIVE":
+            os.makedirs(live_dir)
+
+        def stop_read():
+            if raise_:
+                raise Unreadable("bad row")
+            return list(stops)
+        hooks = lambda: (stop_read, lambda repo: live_dir)
+        run = lambda argv, cwd=None: (calls.append(argv), (rc, out))[1]
+        mem = mem if mem is not None else {}
+        act = cg.actor("o/r", "/co", mem, events, run, hooks)
+        level, _, mem = cg.emit(cg.evaluate({"reds": REDS, "prs": [pr]}, NOW), mem, NOW, act)
+        return calls, level or [""], events, mem, live_dir  # an unflagged pass fails a case, never crashes it
+    calls, level, events, mem, live_dir = acted(cp_pr)
+    a = calls[0] if calls else []
+    res["action: all four preconditions run exactly one train.sh add --front --only into the live train"] = (
+        len(calls) == 1 and a[:2] == ["bash", "/co/tools/audit/seat/train.sh"] and a[2:5] == ["add", "5", sha(901)]
+        and "--front" in a and "--only" in a and a[a.index("--state-dir") + 1] == live_dir
+        and a[a.index("--checkout") + 1] == "/co" and a[a.index("--repo") + 1] == "o/r"
+        and events == [f"CHURN-ACT #5 front {sha(901)[:8]} rc=0 ADDED #5"] and "front-owed" not in level[0])
+    calls2, _, _, _, _ = acted(cp_pr, mem=mem)
+    res["action: a second pass at the same (n, head40) adds nothing"] = calls2 == []
+    calls, level, _, _, _ = acted(cp_pr, stops=[("train-stop", "12", sha(2), "t", "x")])
+    res["action: an open train-stop adds nothing, the line owes front-owed train-stop"] = (
+        calls == [] and level[0].endswith(" front-owed train-stop"))
+    calls, level, _, _, _ = acted(cp_pr, raise_=True)
+    res["action: an unreadable ledger adds nothing, front-owed ledger-unreadable"] = (
+        calls == [] and level[0].endswith(" front-owed ledger-unreadable"))
+    def boom():
+        raise KeyError("a defect, not an unreadable ledger")
+    try:
+        cg.actor("o/r", "/co", {}, [], lambda *a, **k: (0, ""), lambda: (boom, lambda r: None))(cp_pr, cg.counts(
+            cp_pr, REDS, NOW), "HEAD-CHURN")
+        res["action: a stop read failing with anything but Unreadable propagates"] = False
+    except KeyError:
+        res["action: a stop read failing with anything but Unreadable propagates"] = True
+    calls, level, _, _, _ = acted(cp_pr, live=None)
+    res["action: no live train adds nothing and starts nothing, front-owed no-live-train"] = (
+        calls == [] and level[0].endswith(" front-owed no-live-train"))
+    off_head = dict(cp_pr, verdicts=[[NOW - 20 * H, "merge", sha(990), ""], [NOW - 30 * H, "merge", sha(901), ""]])
+    calls, level, _, _, _ = acted(off_head)
+    res["action: a newest verdict off the live head adds nothing and owes nothing"] = (
+        calls == [] and "front-owed" not in level[0])
+    newer_block = dict(cp_pr, verdicts=v_head + [[NOW - 2 * H, "blocked", sha(901), "x"]])
+    res["action: a newer blocked verdict at the head adds nothing"] = acted(newer_block)[0] == []
+    calls, level, ev_f, mem3, _ = acted(cp_pr, rc=2, out="mandate: none\n\ntrain.sh: checkout behind origin/main\n")
+    calls4 = acted(cp_pr, mem=mem3)[0]
+    res["action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"] = (
+        len(calls) == 1 and level[0].endswith(" front-owed add-rc2") and len(calls4) == 1)
+    res["action: CHURN-ACT quotes the add's first line past the mandate banner and blank lines"] = (
+        ev_f == [f"CHURN-ACT #5 front {sha(901)[:8]} rc=2 train.sh: checkout behind origin/main"])
+    calls, level, _, _, _ = acted(cp_pr, rc=1, out="ADD REFUSED #5 admit: x\n")
+    res["action: ADD REFUSED owes front-owed add-rc1"] = level[0].endswith(" front-owed add-rc1")
+    calls, level, _, _, _ = acted(dict(cp_pr, cp=0))
+    res["action null: a CHURN line (cp 0) adds nothing"] = calls == [] and level[0].startswith("CHURN #5")
+    rr_cp = mk(n=6, cp=1, commits=cs, failed=fl)
+    _, level, _, _, _ = acted(rr_cp)
+    _, level0, _, _, _ = acted(dict(rr_cp, cp=0))
+    res["hold: a CHURN-CP MAIN-ABSORB line carries hold-owed, a CHURN one does not"] = (
+        level[0].endswith(" hold-owed") and "hold-owed" not in level0[0])
+    with tempfile.TemporaryDirectory() as tmp:
+        # A path under a private directory the test never creates: absent when the child runs.
+        out = subprocess.run([sys.executable, "-I", "-c",
+                              "import os, signal, sys; sys.path.insert(0, sys.argv[1]); before = signal.getsignal(signal.SIGTERM);"
+                              " import churn_guard; s, l = churn_guard.train_hooks();"
+                              " print(callable(s), callable(l), signal.getsignal(signal.SIGTERM) == before,"
+                              " os.path.exists(os.environ['HPO_STATE_DIR']))", str(HERE)],
+                             capture_output=True, text=True,
+                             env=dict(os.environ, HPO_STATE_DIR=os.path.join(tmp, "state")))
+    res["import: merge_train under python3 -I gives both reads, no signal handler, no state dir (n10)"] = (
+        out.returncode == 0 and out.stdout.split() == ["True", "True", "True", "False"] and out.stderr == "")
+
+    with tempfile.TemporaryDirectory() as d:
+        rc_sh, out_sh = cg.sh([os.path.join(d, "no-such-binary")])
+    res["sh: a command that cannot start is rc 127 and its exception, never a crash"] = (
+        rc_sh == 127 and out_sh.startswith("FileNotFoundError: "))
+    res.update(self_test_reads(cg))
+    res.update(self_test_cli(cg))
+    res.update(self_test_reader(cg))
+    res.update(self_test_ci_priority())
+    res.update(self_test_replay(cg))
+    return res
+
+
+def self_test_reads(cg) -> "dict[str, bool]":
+    """The read helpers on fake answers: pagination, the failed-read message, check-runs, hot files, standing."""
+    res = {}
+
+    def pager(total, rc=0):
+        """The API's slicing: `total` rows served `per_page` at a time, the page size the read asks for."""
+        asked = []
+
+        def run(argv, cwd=None):
+            q = dict(kv.split("=", 1) for kv in argv[2].split("?", 1)[1].split("&") if "=" in kv)
+            per, page = int(q["per_page"]), int(q["page"])
+            asked.append((per, page))
+            return rc, json.dumps(list(range(total))[(page - 1) * per:page * per])
+        return run, asked
+    run, asked = pager(203)
+    got = cg.gh_pages(run, "repos/o/r/pulls?state=open&", "w")
+    res["pages: 203 rows read as pages 1, 2, 3 of 100 and stop at the short one"] = (
+        asked == [(100, 1), (100, 2), (100, 3)] and got == list(range(203)))
+    run, asked = pager(99)
+    res["pages null: a short first page is the last"] = (
+        cg.gh_pages(run, "p?", "w") == list(range(99)) and asked == [(100, 1)])
+
+    def why(run, what="w", pick=lambda g: g):
+        try:
+            cg.gh_pages(run, "p?", what, pick)
+        except cg.Unreadable as e:
+            return str(e)
+        return None
+    long_out = json.dumps({"message": "x" * 300 + "END"})
+    res["pages: a page that is no list is Unreadable quoting the output's last TAIL characters"] = (
+        why(lambda a, cwd=None: (0, long_out)) == f"w: rc=0 {long_out[-120:]}" and cg.TAIL == 120)
+    res["pages: a nonzero gh exit is Unreadable"] = why(lambda a, cwd=None: (1, "[]")) is not None
+    res["pages: check-runs whose body lacks the list is Unreadable"] = all(
+        why(lambda a, cwd=None, o=o: (0, o), "c", lambda g: g["check_runs"]) is not None
+        for o in ("{}", "[]", json.dumps({"check_runs": {}}), "not json"))
+    try:
+        cg.git_read(lambda a, cwd=None: (128, "  fatal: " + "y" * 200 + "  "), "/co", "fetch", "fetch")
+        res["git_read: a nonzero git exit is Unreadable naming the read"] = False
+    except cg.Unreadable as e:
+        res["git_read: a nonzero git exit is Unreadable naming the read"] = str(e) == "fetch: " + "y" * 120
+    res["git_read null: rc 0 returns the output"] = cg.git_read(lambda a, cwd=None: (0, "out"), "/co", "w") == "out"
+
+    def checks(runs):
+        return lambda a, cwd=None: (0, json.dumps({"check_runs": runs}))
+    cache: dict = {}
+    pending = [{"name": "tests / a", "status": "completed", "conclusion": "timed_out"},
+               {"name": "tests / b", "status": "in_progress", "conclusion": None},
+               {"name": "tests / c", "status": "completed", "conclusion": "success"}]
+    got = cg.check_reds("o/r", sha(1), cache, checks(pending))
+    res["check-runs: timed_out is red, success is not, and a sha with a run in progress is not cached"] = (
+        got == ["tests / a"] and cache == {})
+    done = [dict(r, status="completed", conclusion="failure" if r["name"] == "tests / b" else r["conclusion"])
+            for r in pending]
+    res["check-runs null: once every run completed the sha is cached"] = (
+        cg.check_reds("o/r", sha(1), cache, checks(done)) == ["tests / a", "tests / b"]
+        and cache == {sha(1): ["tests / a", "tests / b"]})
+
+    # literal, never read from cg.NO_DRIVER: dropping a member there must fail here (git prints `merge: ` for `merge=`)
+    values = {"unspecified": True, "unset": True, "set": True, "text": True, "binary": True, "": True,
+              "ledgermerge": False, "union": False, "claimnotes": False}
+    roster = {"groups": [{"group": f"G{i}", "hot_files": [f"f{i}.py"], "files": [f"d/f{i}.py"],
+                          "resume": {"stage": "fixing"}} for i in range(len(values) + 1)]}
+    answers = {f"d/f{i}.py": (0, f"d/f{i}.py: merge: {v}\n") for i, v in enumerate(values)}
+    answers[f"d/f{len(values)}.py"] = (1, "fatal: not a git repository")
+    hot = cg.hot_files(roster, "/co", lambda a, cwd=None: answers[a[-1]])
+    want = {f"G{i}": ({f"f{i}.py"} if keep else set()) for i, keep in enumerate(values.values())}
+    want[f"G{len(values)}"] = {f"f{len(values)}.py"}
+    res[f"hot files: {len(values)} merge values plus a failed read, held unless a named driver resolves"] = hot == want
+
+    groups = [{"group": "G-A", "resume": {"stage": "fixing"}},
+              {"group": "G-B", "resume": {"stage": "fixing"}},
+              {"group": "G-D", "after": ["G-A"], "resume": {"stage": "not-started"}},
+              {"group": "G-E", "after": ["G-A"], "resume": {"stage": "not-started"}},
+              {"group": "G-F", "after": ["G-A"], "resume": {"stage": "done"}}]
+    gids = {1: "G-A", 2: "G-B", 3: "G-A", 4: None}
+    hot = {"G-A": {"h.py"}, "G-B": {"h.py"}}
+    st = cg.standing({"groups": groups}, {"g-a", "g-d"}, gids, hot, 1)
+    res["standing: cp, one cp dependent and one other (a done one neither), held by the other group only"] = (
+        st == {"cp": 1, "cp_dependents": 1, "other_dependents": 1, "held": 1})
+    res["standing null: a pull request with no group is cp 0, no dependents, holds nobody"] = (
+        cg.standing({"groups": groups}, {"g-a"}, gids, hot, 4)
+        == {"cp": 0, "cp_dependents": 0, "other_dependents": 0, "held": 0})
+    return res
+
+
+def self_test_cli(cg) -> "dict[str, bool]":
+    """main()'s argument contract, and the script's exit through `python3 -I`."""
+    res = {}
+    fixture, iso = str(HERE / "fixtures" / "churn_3907"), "2026-12-04T21:00:00Z"
+
+    def cli(argv):
+        buf = io.StringIO()
+        try:
+            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
+                rc = cg.main(argv)
+        except SystemExit as e:
+            rc = ("exit", e.code)
+        except Exception as e:  # a crash fails the case, never the run
+            rc = ("crash", e.__class__.__name__)
+        return rc, buf.getvalue().splitlines()
+    want: list = []
+    rc_r = cg.replay(fixture, cg._t(iso), want.append)
+    res["replay: rc 0, the level lines and the first-flag events both printed"] = (
+        rc_r == 0 and any(ln.startswith("LEVEL ") for ln in want)
+        and [ln for ln in want if not ln.startswith("LEVEL ")] == [ln[6:] for ln in want if ln.startswith("LEVEL ")])
+    res["cli: replay --fixture --now prints replay's lines, rc 0"] = cli(["replay", "--fixture", fixture, "--now", iso]) == (
+        0, want)
+    res["cli: replay without --now or --fixture, scan without --repo or --memory, an unknown command exit 2"] = all(
+        cli(a)[0] == ("exit", 2) for a in (["replay", "--fixture", fixture], ["replay", "--now", iso],
+                                           ["scan", "--repo", "o/r"], ["scan", "--memory", "m"], ["bogus"]))
+    rc_h, help_ = cli(["--help"])
+    res["cli: --help exits 0 with the module's first line"] = (
+        rc_h == ("exit", 0) and " ".join(cg.__doc__.splitlines()[0].split()) in " ".join(" ".join(help_).split()))
+    got = []
+    real = cg.scan
+    cg.scan = lambda *a: (got.append(a), 7)[1]
+    try:
+        t0 = time.time()
+        rc1, _ = cli(["scan", "--repo", "o/r", "--memory", "m.json", "--checkout", "co", "--roster-ref", "R", "--now", iso])
+        rc2, _ = cli(["scan", "--repo", "o/r", "--memory", "m.json"])
+        t1 = time.time()
+    finally:
+        cg.scan = real
+    res["cli: scan passes repo, the absolute checkout, memory, roster ref and --now, and returns scan's rc"] = (
+        rc1 == 7 and got[:1] == [("o/r", os.path.abspath("co"), "m.json", "R", cg._t(iso))])
+    res["cli: scan with no --now or --checkout reads now from the clock and the checkout as ."] = (
+        rc2 == 7 and len(got) == 2 and got[1][:4] == ("o/r", os.path.abspath("."), "m.json", None)
+        and t0 - 1 <= got[1][4] <= t1 + 1)
+    p = subprocess.run([sys.executable, "-I", cg.__file__, "replay", "--fixture", fixture, "--now", iso],
+                       capture_output=True, text=True)
+    res["cli: the script under python3 -I prints replay's lines and exits 0"] = (
+        p.returncode == 0 and p.stdout.splitlines() == want)
+    p = subprocess.run([sys.executable, "-I", cg.__file__, "replay", "--now", iso], capture_output=True, text=True)
+    res["cli null: the script exits 2 on a refused argument"] = p.returncode == 2
+    with tempfile.TemporaryDirectory() as d:
+        bad = Path(d) / "mem.json"
+        bad.write_text("{not json")
+        p = subprocess.run([sys.executable, "-I", cg.__file__, "scan", "--repo", "o/r", "--memory", str(bad),
+                            "--checkout", d], capture_output=True, text=True)
+    res["cli: the script's exit status is scan's: an unreadable memory exits 2 with its one line"] = (
+        p.returncode == 2 and p.stdout.startswith(f"churn: UNREADABLE memory {bad}") and len(p.stdout.splitlines()) == 1)
+    return res
+
+
+def self_test_ci_priority() -> "dict[str, bool]":
+    """The guard's cp (dispatch_rank) against ci_priority's cp-hotfix tier over one fixture roster."""
+    import ci_priority
+    import roster_lib as rl
+    roster = {"groups": [{"group": "R1-HOTFIX-A", "resume": {"stage": "not-started"}},
+                         {"group": "R1-OUT", "source": "outside", "resume": {"stage": "not-started"}},
+                         {"group": "R1-CP", "resume": {"stage": "not-started"}},
+                         {"group": "R1-PLAIN", "resume": {"stage": "not-started"}}]}
+    crit = {"r1-cp", "r1-gone"}
+    setting = {"major_savings_h": 1}
+    agree = all((rl.dispatch_rank(roster, g["group"], crit) <= rl.RANK_TOP)
+                == (ci_priority.tier(g["group"], crit, roster, setting) == "cp-hotfix") for g in roster["groups"])
+    return {"ci_priority: cp-hotfix is the guard's cp floor on every rostered group": agree,
+            "ci_priority: the one pinned difference, a critical id the roster does not hold (RANK_TOP, not cp-hotfix)": (
+                rl.dispatch_rank(roster, "R1-GONE", crit) == rl.RANK_TOP
+                and ci_priority.tier("R1-GONE", crit, roster, setting) != "cp-hotfix")}
+
+
+def self_test_replay(cg) -> "dict[str, bool]":
+    lines: list = []
+    cg.replay(str(HERE / "fixtures" / "churn_3907"), cg._t("2026-12-04T21:00:00Z"), lines.append)
+    p = lines[0].split() if lines else []
+    world = json.loads((HERE / "fixtures" / "churn_3907" / "world.json").read_text())
+    pr = next(x for x in world["prs"] if x["number"] == 3907)
+    green = dict(pr, failed={k: [] for k in pr["failed"]}, verdicts=[v for v in pr["verdicts"] if v[1] == "merge"])
+    t1 = cg._t("2026-12-04T21:00:00Z")
+    quiet: list = []
+    cg.replay(str(HERE / "fixtures" / "churn_3907"), cg._t("2026-12-05T19:55:00Z"), quiet.append)
+    return {"replay: #3907 frozen at 2026-12-04T21:00Z fires CHURN-CP MAIN-ABSORB with LV 909299b6 and RR 3": (
+                p[:2] == ["LEVEL", "CHURN-CP"] and p[2] == "#3907" and "MAIN-ABSORB" in p
+                and set(p[p.index("MAIN-ABSORB") + 1].split(",")) == {"RR", "LV"} and "RR=3" in p
+                and "LV=909299b6" in p and "score=45" in p),
+            "replay perturbation: #3907's merges with a green gate and no blocks lose RR": (
+                "RR" not in cg.rules(cg.counts(green, world["reds"], t1))),
+            "replay null: the clean control #4106 at 2026-12-05T19:55Z is silent": (
+                not any("#4106" in ln for ln in quiet) and any("#3907" in ln for ln in quiet))}
+
+
+def self_test_reader(cg) -> "dict[str, bool]":
+    """scan over a throwaway origin: every git read real, gh and owed-reds faked."""
+    sys.path.insert(0, str(HERE.parents[2] / "tests"))
+    from throwaway_git import throwaway_git_clone, throwaway_git_environ, throwaway_git_init
+    import roster_lib
+    res = {}
+    with tempfile.TemporaryDirectory() as d, throwaway_git_environ():
+        o, co = Path(d) / "o", Path(d) / "c"
+        throwaway_git_init(o, "-q", "-b", "main")
+
+        def g(*a, when=None):
+            env = dict(os.environ, **({"GIT_COMMITTER_DATE": f"@{int(when)} +0000",
+                                       "GIT_AUTHOR_DATE": f"@{int(when)} +0000"} if when else {}))
+            return subprocess.run(["git", *a], cwd=o, capture_output=True, text=True, check=True, env=env).stdout.strip()
+
+        def commit(name, text, when, msg="c"):
+            (o / name).parent.mkdir(parents=True, exist_ok=True)
+            (o / name).write_text(text)
+            g("add", "-A")
+            g("commit", "-qm", msg, when=when)
+            return g("rev-parse", "HEAD")
+        groups = [{"group": "G-A", "hot_files": ["hot.py", "shared.json"], "files": ["x/hot.py", "x/shared.json"],
+                   "after": [], "resume": {"stage": "fixing", "branch": "fix/g-a"}},
+                  {"group": "G-B", "hot_files": ["hot.py"], "files": ["x/hot.py"], "after": [],
+                   "resume": {"stage": "fixing", "branch": "fix/g-b"}},
+                  {"group": "G-C", "hot_files": ["shared.json"], "files": ["x/shared.json"], "after": [],
+                   "resume": {"stage": "fixing", "branch": "fix/g-c"}},
+                  {"group": "G-D", "after": ["G-A"], "resume": {"stage": "not-started"}},
+                  {"group": "G-E", "after": ["G-A"], "resume": {"stage": "done"}}]
+        # A bare `merge` is git's own text merge, no driver: x/hot.py still holds its sharer.
+        (o / ".gitattributes").write_text("x/shared.json merge=ledgermerge\nx/hot.py merge\n")
+        (o / roster_lib.CRITICAL_PATH_NAME).parent.mkdir(parents=True)
+        (o / roster_lib.CRITICAL_PATH_NAME).write_text(json.dumps({"critical": ["G-A"]}))
+        base = commit(f"{roster_lib.ROSTERS_DIR}/wave-r11-groups.json", json.dumps({"groups": groups}), NOW - 90 * H)
+        g("checkout", "-qb", "fix/g-a")
+        a1 = commit("a.txt", "1", NOW - 50 * H)
+        g("checkout", "-q", "main")
+        m2 = commit("m.txt", "2", NOW - 40 * H)
+        g("checkout", "-q", "fix/g-a")
+        g("merge", "-q", "--no-ff", "-m", "Merge main", "main", when=NOW - 30 * H)
+        am = g("rev-parse", "HEAD")
+        a3 = commit("a.txt", "3", NOW - 20 * H)
+        g("update-ref", "refs/pull/11/head", a3)
+        g("checkout", "-q", "--orphan", "verdict/11")
+        g("rm", "-rqf", ".")
+        for i, (when, subj) in enumerate([(NOW - 10 * H, f"verdict: #11 Fix review: blocked {a1} tests-red: x"),
+                                          (NOW - 9 * H, f"verdict: #11 Fix review: merge {am}"),
+                                          (NOW - 8 * H, "verdict: #11 a note with no verdict")]):
+            commit("VERDICT.md", str(i), when, msg=subj)
+        g("checkout", "-q", "-b", "side", base)
+        commit("side.txt", "s", NOW - 45 * H)
+        g("checkout", "-q", "-b", "fix/g-b", base)
+        g("merge", "-q", "--no-ff", "-m", "Merge side", "side", when=NOW - 44 * H)
+        bm = g("rev-parse", "HEAD")
+        g("update-ref", "refs/pull/12/head", commit("12.txt", "x", NOW - 5 * H))
+        g("checkout", "-q", "-b", "fix/g-c", base)
+        g("merge", "-q", "--no-ff", "-m", "Merge main", "main", when=NOW - 80 * H)
+        c_old = g("rev-parse", "HEAD")
+        g("checkout", "-q", "main")
+        commit("m.txt", "3", NOW - 75 * H)
+        g("checkout", "-q", "fix/g-c")
+        g("merge", "-q", "--no-ff", "-m", "Merge main", "main", when=NOW - 72 * H)  # exactly at the window floor
+        c_lo = g("rev-parse", "HEAD")
+        g("update-ref", "refs/pull/13/head", commit("13.txt", "x", NOW - 5 * H))
+        g("checkout", "-q", "--orphan", "bare")
+        g("rm", "-rqf", ".")
+        commit("README", "no roster here", NOW - 90 * H)
+        g("checkout", "-q", "-b", "badcrit", "main")
+        commit(roster_lib.CRITICAL_PATH_NAME, "not json", NOW - 90 * H)
+        g("checkout", "-q", "main")
+        throwaway_git_clone(o, co, "-q")
+        pulls = [{"number": n, "created_at": "2026-01-15T00:00:00Z", "draft": False, "head": {"sha": h, "ref": r}}
+                 for n, h, r in ((11, a3, "fix/g-a"), (12, g("rev-parse", "refs/pull/12/head"), "fix/g-b"),
+                                 (13, g("rev-parse", "refs/pull/13/head"), "fix/g-c"))]
+        seen = []
+
+        def fake(pulls_rc=0, reds_rc=0, extra=(), fail=None):
+            def run(argv, cwd=None):
+                seen.append(argv)
+                if argv[0] == "git" and fail and fail in argv:
+                    return 128, "fatal: the planted failure"
+                if argv[0] == "gh" and "/pulls?" in argv[2]:
+                    return pulls_rc, json.dumps(pulls + list(extra)) if not pulls_rc else "HTTP 502"
+                if argv[0] == "gh" and "/check-runs" in argv[2]:
+                    return 0, json.dumps({"check_runs": [{"name": "tests / fast (3.14, 1/4)", "status": "completed",
+                                                          "conclusion": "failure"},
+                                                         {"name": "gate", "status": "completed", "conclusion": "failure"}]})
+                if any(str(x).endswith("merge_train.py") for x in argv):
+                    return (2, "REFUSE ruleset: unreadable\n") if reds_rc else (0, "tests / fast (3.14)\ngate\n")
+                return cg.sh(argv, cwd)
+            return run
+        cache: dict = {}
+        world = cg.read_world("o/r", str(co), "origin/main", cache, NOW, fake())
+        w = {p["number"]: p for p in world["prs"]}
+        a = w[11]
+        res["reader: first-parent commits off main, the main merge marked by its second parent"] = (
+            [c[0] for c in a["commits"]] == [a3, am, a1] and [c[3] for c in a["commits"]] == [False, True, False])
+        res["reader: verdict subjects parsed, a note with none skipped"] = (
+            [v[1:] for v in a["verdicts"]] == [["merge", am, ""], ["blocked", a1, "tests-red"]])
+        res["reader: a main merge's failed check-runs read and cached once all completed"] = (
+            a["failed"] == {am: ["gate", "tests / fast (3.14, 1/4)"]} and cache[am] == a["failed"][am])
+        res["reader: a two-parent commit whose second parent is off main is no main merge"] = (
+            [c[0] for c in w[12]["commits"]][1:] == [bm] and w[12]["commits"][1][3] is False
+            and w[12]["failed"] == {} and bm not in cache)
+        res["reader: check-runs read for a main merge exactly at the window floor, none for one before it"] = (
+            [c[3] for c in w[13]["commits"]] == [False, True, True] and set(w[13]["failed"]) == {c_lo}
+            and c_old not in cache)
+        res["reader: cp from the critical path, a dependent counted, a done one not"] = (
+            a["cp"] == 1 and a["cp_dependents"] == 0 and a["other_dependents"] == 1 and w[12]["cp"] == 0)
+        res["reader: a shared hot file holds its sharer, one under a merge= driver holds nobody"] = (
+            a["held"] == 1 and w[12]["held"] == 1 and w[13]["held"] == 0)
+        res["reader: the red set is owed-reds' output"] = world["reds"] == ["tests / fast (3.14)", "gate"]
+        before = len(seen)
+        cg.read_world("o/r", str(co), "origin/main", cache, NOW, fake())
+        res["reader: a cached sha reads no check-runs again"] = not any(
+            x[0] == "gh" and "/check-runs" in x[2] for x in seen[before:])
+        for name, run in (("a pull request with no head ref (the fetch refspec missing)",
+                           fake(extra=[{"number": 14, "created_at": "2026-01-15T00:00:00Z",
+                                        "head": {"sha": a3, "ref": "fix/x"}}])),
+                          ("gh rc 1", fake(pulls_rc=1)), ("owed-reds rc 2", fake(reds_rc=2))):
+            mem, lines = Path(d) / f"mem-{len(res)}.json", []
+            rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, run, lambda: (lambda: [], lambda r: None),
+                         lines.append)
+            res[f"UNREADABLE: {name} is exactly one line, rc 2, no memory"] = (
+                rc == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE ") and not mem.exists())
+        for what, fail, ref in (("roster at origin/bare", None, "origin/bare"),
+                                ("critical path", None, "origin/badcrit"),
+                                ("ls-remote verdict", "ls-remote", "origin/main"),
+                                ("fetch", "fetch", "origin/main"),
+                                ("#11 commits", "--first-parent", "origin/main"),
+                                ("verdict/11", f"{cg.TMP_REF}/verdict/11", "origin/main")):
+            mem, lines = Path(d) / f"mem-{len(res)}.json", []
+            rc = cg.scan("o/r", str(co), str(mem), ref, NOW, fake(fail=fail), lambda: (lambda: [], lambda r: None),
+                         lines.append)
+            res[f"UNREADABLE: a failed {what} read is exactly one line naming it, rc 2, no memory"] = (
+                rc == 2 and len(lines) == 1 and lines[0].startswith(f"churn: UNREADABLE {what}") and not mem.exists())
+        mem, lines = Path(d) / "bad-mem.json", []
+        mem.write_text("{not json")
+        rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, fake(), lambda: (lambda: [], lambda r: None),
+                     lines.append)
+        res["UNREADABLE: a memory file that does not parse is one line, rc 2, the file untouched"] = (
+            rc == 2 and len(lines) == 1 and lines[0].startswith(f"churn: UNREADABLE memory {mem}")
+            and mem.read_text() == "{not json")
+        mem, lines = Path(d) / "new" / "dir" / "mem.json", []
+        rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, fake(), lambda: (lambda: [], lambda r: None),
+                     lines.append)
+        lv = [ln for ln in lines if ln.startswith("LEVEL ")]
+        res["scan: a readable pass levels and emits #11's stale merge verdict (LV), #12 and #13 silent, memory written"] = (
+            rc == 0 and len(lv) == 1 and lv[0].startswith(f"LEVEL CHURN-CP #11 {a3[:8]} ep=1 score=35 HEAD-CHURN LV ")
+            and lines[1:] == [lv[0][len("LEVEL "):]] and mem.exists())
+        written = json.loads(mem.read_text()) if mem.exists() else {}
+        res["scan: the memory, under a directory it creates, holds #11 flagged at ep 1 and the check cache, keys sorted"] = (
+            written.get("prs", {}).get("11", {}).get("flagged") is True and written["prs"]["11"]["ep"] == 1
+            and set(written.get("checks", {})) == set(cache) and mem.read_text() == json.dumps(written, sort_keys=True))
+    return res
+
+
+MUTANTS = {
+    "b72_threshold": ('("B72", c["B72"] >= B72_MIN)', '("B72", c["B72"] > B72_MIN)', "B72: three blocked verdicts in 72 h fire"),
+    "b24_threshold": ('("B24", c["B24"] >= B24_MIN)', '("B24", c["B24"] > B24_MIN)',
+                      "B24: two blocked verdicts of one class in 24 h fire"),
+    "b24_one_class": ('by = collections.Counter(v[3] for v in blocked if v[0] >= day)',
+                      'by = collections.Counter("" for v in blocked if v[0] >= day)',
+                      "B24 null: three blocks of three classes in 24 h are no B24"),
+    "b24_day": ("day = max(lo, now - DAY_S)", "day = lo", "B24 null: two of one class 25 h ago are no B24"),
+    "h72_threshold": ('("H72", c["H72"] >= H72_MIN)', '("H72", c["H72"] > H72_MIN)', "H72: fifteen pushes fire"),
+    "h72_gap": ("t - ts[i - 1] > PUSH_GAP_S", "t - ts[i - 1] > 0", "H72 null: thirty commits 599 s apart are a few pushes"),
+    "rr_threshold": ('("RR", c["RR"] >= RR_MIN)', '("RR", c["RR"] > RR_MIN)',
+                     "RR: three main merges red on an owed tests job fire"),
+    "rr_red_filter": ('if red.startswith(RED_PREFIXES) and red not in EXCLUDED_REDS]', 'if True]',
+                      "RR null: mutation, the gate, an unprefixed and an unowed red count nothing"),
+    "rr_red_dropped": ("(red_hit(pr[\"failed\"].get(c[0], []), reds) or c[0] in named)", "(c[0] in named)",
+                       "RR: three main merges red on an owed tests job fire"),
+    "rr_leg_boundary": ('and name[len(red.removesuffix(")")):][:1] in (",", " ", ")"))', ")",
+                        "red_hit: a matrix leg of an owed red counts, a longer name does not"),
+    "lo_floor": ("lo = max(pr[\"created\"], now - WINDOW_S)", "lo = now - WINDOW_S",
+                 "window: blocked verdicts older than the pull request count nothing"),
+    "future_ignored": ("vs = [v for v in pr[\"verdicts\"] if lo <= v[0] <= now]",
+                       "vs = [v for v in pr[\"verdicts\"] if lo <= v[0]]", "replay: a verdict after now counts nothing"),
+    "lv_age": ("now - newest[0] >= LV_AGE_S", "now - newest[0] >= 0", "LV null: the same verdict 5 h old does not"),
+    "lv_head": ("newest[2] != head and", "", "LV null: a merge verdict at the live head does not"),
+    "emission_key": ("        if m.get(\"key\") != k:", "        if m.get(\"key\") is None:", "emission: a new head re-emits"),
+    "ep_increment": ('m.update(ep=m["ep"] + 1, flagged=True, key=None)', 'm.update(ep=1, flagged=True, key=None)',
+                     "emission: a re-flag at an earlier key prints at ep=2, its CLEAR differs by ep"),
+    "reminder": ('tell = f" remind={r}" if r > m["remind"] else None', "tell = None",
+                 "emission: the reminder bucket re-emits with remind=1"),
+    "unreadable_partial": ("    except Unreadable as e:\n        out(f\"churn: UNREADABLE {e}\")\n        return 2\n    mem",
+                           "    except Unreadable as e:\n        out(f\"churn: UNREADABLE {e}\")\n        out(\"LEVEL x\")\n"
+                           "        return 2\n    mem", "UNREADABLE: gh rc 1 is exactly one line, rc 2, no memory"),
+    "owed_reds_rc": ("    if rc != 0:\n        raise Unreadable(f\"owed-reds", "    if False:\n        raise Unreadable(f\"owed-reds",
+                     "UNREADABLE: owed-reds rc 2 is exactly one line, rc 2, no memory"),
+    "merge_driver": ('not in NO_DRIVER', 'in ()',
+                     "reader: a shared hot file holds its sharer, one under a merge= driver holds nobody"),
+    "pre_b": ('if not pr["cp"] or not c["merge_at_head"]:', 'if not pr["cp"]:',
+              "action: a newest verdict off the live head adds nothing and owes nothing"),
+    "pre_c": ("            if stops():", "            if False:",
+              "action: an open train-stop adds nothing, the line owes front-owed train-stop"),
+    "pre_d": ("if not live or not os.path.isdir(live):", "if False:",
+              "action: no live train adds nothing and starts nothing, front-owed no-live-train"),
+    "only_flag": ('"--front", "--only", "--checkout"', '"--front", "--checkout"',
+                  "action: all four preconditions run exactly one train.sh add --front --only into the live train"),
+    "add_rc": ('if rc != 0 or "ADD REFUSED" in out:', 'if "ADD REFUSED" in out:',
+               "action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"),
+    "tried_pair": ("        if pair in tried:\n            return tails\n", "",
+                   "action: a second pass at the same (n, head40) adds nothing"),
+}
+
+
+def run(target: Path) -> int:
+    cg = load(target, "churn_guard_under_test")
+    res = cases(cg)
+    failed = 0
+    for name, ok in res.items():
+        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
+        failed += not ok
+    total = len(res)
+    src = target.read_text()
+    with tempfile.TemporaryDirectory() as d:
+        for i, (mname, (old, new, case)) in enumerate(MUTANTS.items()):
+            total += 1
+            if src.count(old) != 1 or case not in res:
+                print(f"  FAIL mutant {mname}: its site appears {src.count(old)} times or its case is unknown")
+                failed += 1
+                continue
+            p = Path(d) / f"m{i}.py"
+            p.write_text(src.replace(old, new))
+            try:
+                killed = cases(load(p, f"churn_guard_m{i}")).get(case) is False
+            except Exception as e:  # a crash is no kill
+                print(f"    mutant {mname} crashed: {e.__class__.__name__}: {e}")
+                killed = False
+            print(f"  {'ok  ' if killed else 'FAIL'} mutant {mname} killed by: {case}")
+            failed += not killed
+    print(f"churn_guard self-test: {total} checks, {failed} failed")
+    if failed:  # raised here, so the exit status does not rest on churn_guard.py's own `sys.exit(main())` line
+        raise SystemExit(1)
+    return 0
+
+
+if __name__ == "__main__":  # a second entry, so a mutant of churn_guard.py's own `__main__` lines meets a check
+    sys.path.insert(0, str(HERE))
+    sys.exit(run(HERE / "churn_guard.py"))
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index ee5ce94c73..e45ade0e92 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -6,6 +6,7 @@
         [--env-id ID] [--model M] [--repo OWNER/NAME] [--overlay FILE] [--out FILE] [--publish]
     python3 -I tools/audit/seat/cloud_dispatch.py --role reviewer|fixer|probe --group G --model M \
         [--roster-ref REF] [--head <40-hex>] [--pr N] [--nonce N] [--overlay FILE]
+    python3 -I tools/audit/seat/cloud_dispatch.py pace [--record] [LABEL]   # before each fire: 0 fire, 3 hold
     python3 -I tools/audit/seat/cloud_dispatch.py --self-test
 
 THE GROUP PATH (`--group`, or `dispatch_group()` for a caller that hosts it) takes
@@ -70,6 +71,7 @@ import os
 import re
 import subprocess
 import sys
+import time
 from pathlib import Path
 
 HERE = Path(__file__).resolve().parent
@@ -89,6 +91,7 @@ roster_lib = _sibling("roster_lib")
 topic_grammar = _sibling("topic_grammar")  # the one composition of a ref name from a group id
 proof_watch = _sibling("proof_watch")  # the bus-nonce line's one Python reader
 token_ledger = _sibling("token_ledger")  # the seat-key line every payload carries
+gh_read = _sibling("gh_read")  # the rate rule's one owner: `budget`, `below_floor`
 HOME = re.compile(ref_privacy.HOME_DIR)
 LOWER_HEX = frozenset("0123456789abcdef")
 
@@ -834,6 +837,98 @@ def stage_refusal(role: str, group_id: str, group: dict, repo_dir: str, environ)
     return None
 
 
+# THE FIRE PACER (R11-CI-RATE-BUDGET). On 2026-12-06 the shared token's core bucket
+# was spent by cloud seats started in a burst: 12:45-13:14Z it consumed about 4760
+# calls while about 12 seats started, against a baseline of about 1.4k/h measured
+# 12:35-12:45Z with few fires. Each constant below is one term of the floor.
+#: A cloud seat's core calls in its first half hour: (4760 - 1400 * 29 / 60) / 12
+#: = (4760 - 677) / 12 = 340. The excess over the baseline, shared by the starts.
+SEAT_CORE_CALLS = 340
+#: The window a seat's start-up cost lands in (that half hour), and the fires one
+#: window may start: 3 a window is 6 an hour, 6 * 340 + 1400 = 3440 an hour, under
+#: the 4000 a 5000 bucket spends before the refusers' trip below.
+PACE_WINDOW_S = 1800
+FIRES_PER_WINDOW = 3
+#: What the train and the beat rows spend over one window at the 1.4k/h baseline.
+TRAIN_RESERVE_CALLS = 1400 * PACE_WINDOW_S // 3600
+#: The fraction of the limit at which the existing refusers stop (orchestrator_tick's
+#: RATE_FLOOR, ci_probe's and sweep_driver's 20 %): a fire never spends into it.
+REFUSER_FLOOR = 0.20
+#: One line per fire, `<epoch> <label>`, under $HPO_STATE_DIR.
+FIRE_LOG = "cloud_fires.log"
+#: The `gh` runner the pacer reads rate_limit through; the self-test stubs it.
+RATE_RUN = gh_read._run_captured
+
+
+def core_floor(limit: int) -> int:
+    """The core calls a fire must leave: the refusers' trip, the train's reserve over a
+    window, and the start-up cost of every seat a window may start."""
+    return round(REFUSER_FLOOR * limit) + TRAIN_RESERVE_CALLS + SEAT_CORE_CALLS * FIRES_PER_WINDOW
+
+
+def _utc(epoch: float) -> str:
+    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))
+
+
+def _fires(environ) -> "list[float] | None":
+    """The fire log's epochs, or None when there is none to read (no HPO_STATE_DIR: a
+    cloud seat), said on stderr as `stage_refusal` says its queue."""
+    state = environ.get("HPO_STATE_DIR")
+    try:
+        text = (Path(state) / FIRE_LOG).read_text() if state else None
+    except FileNotFoundError:
+        text = ""
+    except OSError as e:
+        text, state = None, f"{state} ({e.strerror or e})"
+    if text is None:
+        print(f"cloud_dispatch: the fire log was not read ({state or 'no HPO_STATE_DIR'}); "
+              "no window check", file=sys.stderr)
+        return None
+    return [float(f[0]) for f in (ln.split() for ln in text.splitlines()) if f and f[0].isdigit()]
+
+
+def pace_hold(environ, now: float) -> "tuple[str, float] | None":
+    """Why a fire must hold at `now`, and the earliest epoch it may go; None to fire.
+    The core bucket is read once (gh_read.budget); an unreadable answer is below the
+    floor (gh_read.below_floor). Then at most FIRES_PER_WINDOW in PACE_WINDOW_S."""
+    buckets = gh_read.budget(RATE_RUN)
+    limit, remaining, reset = (buckets or {}).get("core", (0, 0, 0))
+    if not limit:  # no reset to name: read again past the watchers' 60 s API floor
+        return "rate_limit was not read, which is below every floor", now + 60
+    floor = core_floor(limit)
+    if gh_read.below_floor(buckets, floor / limit, ("core",)):
+        return (f"core remaining {remaining} is below the floor {floor} "
+                f"(reset {_utc(reset)})", float(reset))
+    fires = sorted(t for t in _fires(environ) or [] if now - t < PACE_WINDOW_S)
+    if len(fires) >= FIRES_PER_WINDOW:
+        go = fires[-FIRES_PER_WINDOW] + PACE_WINDOW_S
+        return (f"{len(fires)} fires in the last {PACE_WINDOW_S} s, at most {FIRES_PER_WINDOW}", go)
+    return None
+
+
+def pace_refusal(environ) -> None:
+    """Refuse a mint the pacer would hold, in one line naming the earliest fire."""
+    held = pace_hold(environ, time.time())
+    if held:
+        raise Refusal(f"PACED: {held[0]}; earliest fire {_utc(held[1])}")
+
+
+def pace(argv: list[str], environ, now: float) -> int:
+    """`pace [--record] [LABEL]`: exit 0 and fire (with --record, its log line written),
+    or exit 3 and hold, printing the earliest fire time."""
+    record = "--record" in argv
+    label = " ".join(a for a in argv if a != "--record") or "fire"
+    held = pace_hold(environ, now)
+    if held:
+        print(f"pace: hold: {held[0]}; earliest fire {_utc(held[1])}")
+        return 3
+    if record and environ.get("HPO_STATE_DIR"):
+        with open(Path(environ["HPO_STATE_DIR"]) / FIRE_LOG, "a") as f:
+            f.write(f"{int(now)} {label}\n")
+    print(f"pace: fire {_utc(now)}")
+    return 0
+
+
 def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
                    roster_ref: str | None = None, head: str = "", pr: str = "", nonce: str = "",
                    overlay: str | None = None, environ=None, design_exempt: str = "",
@@ -934,6 +1029,7 @@ def dispatch_group(role: str, group_id: str, model: str, *, repo_dir: str = ".",
                 + "".join(f"\n{ln}\n" for ln in (dline, pline) if ln),
                 reviewed_head=reviewed_head)
     head = head or _git(repo_dir, "rev-parse", f"{HEAD_REF}^{{commit}}").strip()
+    pace_refusal(environ)
     if role == "reviewer":
         render(role, head, **args, nonce=BUS_PROBE_NONCE)  # every other refusal, before the bus records
         nonce = _bus_dispatch(repo_dir, pr, head, model, nonce, environ, reviewed_head)
@@ -1013,6 +1109,12 @@ def _group_checks(check) -> None:
     env = {"HPO_CLOUD_ENV_ID": "env_x", "HPO_CLOUD_MODEL": "ignored"}
     users = "/" + "Users/"
     with tempfile.TemporaryDirectory() as td, throwaway_git_environ():
+        # bus.sh dispatch reads the pull request and its check-runs through HPO_BUS_GH: a failing
+        # recorder keeps the self-test offline (the real gh spent 8 core calls a run on the shared token).
+        bus_gh, bus_log = Path(td) / "bus-gh", Path(td) / "bus-gh.log"
+        bus_gh.write_text(f'#!/bin/sh\nprintf "%s\\n" "$*" >> "{bus_log}"\nexit 1\n')
+        bus_gh.chmod(0o755)
+        env["HPO_BUS_GH"] = str(bus_gh)
         origin, work = Path(td) / "origin.git", Path(td) / "work"
         throwaway_git_init(origin, "-q", "--bare")
         throwaway_git_init(work, "-q", "-b", "main")
@@ -1098,6 +1200,16 @@ def _group_checks(check) -> None:
             stage_refusal("fixer", "R10-PEND", pend, str(work), {})
         check("dispatch: a seat with no drain state says the queue was not read, and does not refuse on it",
               "drain queue was not read (no HPO_STATE_DIR)" in err.getvalue())
+        global RATE_RUN
+        ample, RATE_RUN = RATE_RUN, rate_stub(10)
+        try:
+            check("dispatch: a mint below the core floor is refused PACED and publishes nothing, a reviewer's "
+                  "before the bus records",
+                  reason("R10-L", model="opus").startswith("PACED: core remaining 10 is below the floor 2720")
+                  and reason("R10-X", role="reviewer", head=tip, pr="7").startswith("PACED")
+                  and not git(work, "ls-remote", str(origin), "refs/heads/dispatch/fixer-r10-l").strip())
+        finally:
+            RATE_RUN = ample
 
         @contextlib.contextmanager
         def _env(extra):  # main() reads os.environ, as the orchestrator's shell gives it
@@ -1237,6 +1349,18 @@ def _group_checks(check) -> None:
             rc = main([*flags, "--publish"])
         check("the printed line round-trips to a payload byte-identical to the flag path's --publish",
               rc == 0 and fetched(line, "PAYLOAD.json") == old.getvalue().rstrip("\n"))
+        refs = git(work, "ls-remote", "--heads", "origin")
+        saved_rate, RATE_RUN = RATE_RUN, rate_stub(10)
+        paced_err = io.StringIO()
+        try:
+            with contextlib.chdir(work), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(paced_err):
+                paced = main([*flags, "--publish"])
+        finally:
+            RATE_RUN = saved_rate
+        check("the flag path's --publish below the floor refuses in one PACED line and publishes nothing",
+              paced != 0 and paced_err.getvalue().startswith("cloud_dispatch: refused: PACED:")
+              and paced_err.getvalue().count("\n") == 1
+              and git(work, "ls-remote", "--heads", "origin") == refs)
         content = lambda text: json.loads(text)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
         msg = fetched(line, "PROMPT.md")
         ptr = content(fetched(line, "PAYLOAD.json"))
@@ -1690,6 +1814,8 @@ def _group_checks(check) -> None:
         check("a re-dispatch from a second clone fast-forwards the existing ref",
               again == line and git(work, "rev-parse", "FETCH_HEAD").strip() != tip_before
               and git(work, "merge-base", "--is-ancestor", tip_before, "FETCH_HEAD") == "")
+        check("every GitHub read the group path's bus dispatches made went to the stand-in, none to gh",
+              bus_log.exists() and "pulls/7" in bus_log.read_text())
 
 
 
@@ -1732,6 +1858,133 @@ def _flag_checks(check) -> None:
         globals()["dispatch_group"] = real
 
 
+def rate_stub(remaining: int, limit: int = 5000, reset: int = 1796571339, code: int = 0):
+    """A `gh api rate_limit` runner answering one core bucket, offline."""
+    body = json.dumps({"resources": {"core": {"limit": limit, "remaining": remaining, "reset": reset, "used": 0}}})
+    return lambda argv: (code, body if argv == ["gh", "api", "rate_limit"] else "")
+
+
+def _pace_checks(check) -> None:
+    """The fire pacer (R11-CI-RATE-BUDGET), offline: rate_limit is a stub, the fire log a temp dir."""
+    import contextlib
+    import io
+    import tempfile
+    global RATE_RUN
+    real, now = RATE_RUN, 1_796_000_000.0
+    floor = core_floor(5000)
+
+    def held(remaining, environ=None, **kw):
+        global RATE_RUN
+        RATE_RUN = rate_stub(remaining, **kw)
+        with contextlib.redirect_stderr(io.StringIO()):
+            return pace_hold({} if environ is None else environ, now)
+    try:
+        check("the floor at a 5000 bucket is 1000 + 700 + 3 * 340 = 2720", floor == 2720)
+        check("remaining at the floor fires (null control for the floor)", held(floor) is None)
+        got = held(floor - 1)
+        check("one below the floor holds, naming remaining, the floor and the reset UTC, until the reset",
+              got is not None and f"core remaining {floor - 1} is below the floor {floor}" in got[0]
+              and "2026-12-06T15:35:39Z" in got[0] and got[1] == 1796571339.0)
+        check("the floor scales its refuser term with the limit: 15000 holds below 3000 + 700 + 1020",
+              held(4719, limit=15000) is not None and held(4720, limit=15000) is None)
+        check("an unreadable rate_limit holds, whatever it says, naming the read and re-reading 60 s on",
+              held(14000, code=1) == ("rate_limit was not read, which is below every floor", now + 60))
+        RATE_RUN = lambda argv: (0, "not json")  # noqa: E731
+        with contextlib.redirect_stderr(io.StringIO()):
+            check("a rate_limit answer that does not parse holds as unread",
+                  pace_hold({}, now) == ("rate_limit was not read, which is below every floor", now + 60))
+        RATE_RUN = lambda argv: (0, json.dumps({"resources": {"graphql": {"limit": 5000, "remaining": 5000, "reset": 1}}}))  # noqa: E731
+        with contextlib.redirect_stderr(io.StringIO()):
+            check("an answer with no core bucket holds as unread", pace_hold({}, now)[0].startswith("rate_limit was not read"))
+        with tempfile.TemporaryDirectory() as td:
+            env = {"HPO_STATE_DIR": td}
+            log = Path(td) / FIRE_LOG
+            check("ample quota and no log fires", held(14000, env) is None)
+            log.write_text("".join(f"{int(now - 60 * i)} dispatch/x-{i}\n" for i in (1, 2)))
+            check(f"{FIRES_PER_WINDOW - 1} fires in the window fire (null control for the window)", held(14000, env) is None)
+            log.write_text(log.read_text() + f"{int(now - 600)} dispatch/x-3\n")
+            got = held(14000, env)
+            check(f"{FIRES_PER_WINDOW} fires in the window hold until the oldest leaves it",
+                  got is not None and got[1] == now + 1200 and "3 fires in the last 1800 s, at most 3" in got[0])
+            log.write_text("".join(f"{int(now - age)} x\n" for age in (100, 400, 900, 1700)))
+            got = held(14000, env)
+            check("four fires in the window hold until 900 s after now, when the earliest of the newest three leaves",
+                  got is not None and got[1] == now + 900
+                  and "4 fires in the last 1800 s, at most 3" in got[0])
+            log.write_text(f"{int(now - 1800)} old\n{int(now - 60)} a\n{int(now - 120)} b\n")
+            check("a fire 1800 s old has left the window", held(14000, env) is None)
+            log.write_text(f"{int(now - 1799)} edge\n{int(now - 60)} a\n{int(now - 120)} b\n")
+            check("a fire one second inside the window counts", held(14000, env) is not None)
+            log.write_text("")
+            RATE_RUN = rate_stub(14000)
+            out = io.StringIO()
+            with contextlib.redirect_stdout(out):
+                rc = pace(["--record", "dispatch/fixer-t"], env, now)
+            check("pace --record with ample quota fires (0) and writes exactly its one log line",
+                  rc == 0 and log.read_text() == f"{int(now)} dispatch/fixer-t\n" and os.listdir(td) == [FIRE_LOG])
+            RATE_RUN = rate_stub(10)
+            with contextlib.redirect_stdout(out):
+                rc = pace(["--record"], env, now)
+            check("pace holds (3) below the floor, prints the earliest fire, and writes nothing",
+                  rc == 3 and "pace: hold: core remaining 10" in out.getvalue()
+                  and "earliest fire 2026-12-06T15:35:39Z" in out.getvalue()
+                  and log.read_text() == f"{int(now)} dispatch/fixer-t\n")
+            kept = "1 kept\n"
+            log.write_text(kept)
+            RATE_RUN = rate_stub(14000)
+            bare = io.StringIO()
+            with contextlib.redirect_stdout(bare):
+                rc = pace([], env, now)
+            check("pace with no --record fires and leaves the fire log byte-identical",
+                  rc == 0 and log.read_text() == kept and bare.getvalue().startswith("pace: fire "))
+            labelled = io.StringIO()
+            with contextlib.redirect_stdout(labelled):
+                rc = pace(["--record"], env, now)
+            check("pace --record with no label appends one line whose label is the bytes ' fire'",
+                  rc == 0 and log.read_text() == kept + f"{int(now)} fire\n")
+            log.unlink()
+            missing = io.StringIO()
+            with contextlib.redirect_stderr(missing):
+                got = pace_hold(env, now)
+            check("a missing fire log is an empty window: nothing is said and the fire is not held",
+                  got is None and missing.getvalue() == "")
+        err = io.StringIO()
+        RATE_RUN = rate_stub(14000)
+        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
+            rc = pace(["--record"], {}, now)
+        check("with no HPO_STATE_DIR (a cloud seat) the window is said, not refused on, and nothing written",
+              rc == 0 and "fire log was not read (no HPO_STATE_DIR)" in err.getvalue())
+        out, saved = io.StringIO(), os.environ.get("HPO_STATE_DIR")
+        with tempfile.TemporaryDirectory() as td:
+            os.environ["HPO_STATE_DIR"] = td  # the orchestrator's call: this process's environment and clock
+            try:
+                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
+                    rc = main(["pace", "--record", "dispatch/fixer-cli"])
+            finally:
+                os.environ.pop("HPO_STATE_DIR") if saved is None else os.environ.update(HPO_STATE_DIR=saved)
+            fired = (Path(td) / FIRE_LOG).read_text().split()
+        check("`cloud_dispatch.py pace --record <label>` from the command line fires on ample quota (0), "
+              "logging the label at the process clock",
+              rc == 0 and out.getvalue().startswith("pace: fire 20") and fired[1:] == ["dispatch/fixer-cli"]
+              and abs(int(fired[0]) - time.time()) < 600)
+        with tempfile.NamedTemporaryFile() as nf:
+            err = io.StringIO()
+            with contextlib.redirect_stderr(err):
+                got = pace_hold({"HPO_STATE_DIR": nf.name}, now)
+            check("a fire log that cannot be read is said with its error, and not refused on",
+                  got is None and f"fire log was not read ({nf.name} (" in err.getvalue())
+        RATE_RUN = rate_stub(10)
+        refused = ""
+        try:
+            pace_refusal({})
+        except Refusal as e:
+            refused = str(e)
+        check("a mint below the floor is refused in one PACED line", refused.startswith("PACED: core remaining 10")
+              and "\n" not in refused)
+    finally:
+        RATE_RUN = real
+
+
 def self_test() -> int:
     passed = failed = 0
 
@@ -2008,8 +2261,14 @@ def self_test() -> int:
           "FIND-ME" in render("fixer", head, **base, topic="t", brief="FIND-ME")["job_config"]["ccr"]
           ["events"][0]["data"]["message"]["content"])
     check("the rendered text carries no home directory", HOME.search(json.dumps(ok)) is None)
-    _flag_checks(check)
-    _group_checks(check)
+    global RATE_RUN
+    real, RATE_RUN = RATE_RUN, rate_stub(14000)  # every mint below, offline and fired
+    try:
+        _flag_checks(check)
+        _pace_checks(check)
+        _group_checks(check)
+    finally:
+        RATE_RUN = real
     print(f"cloud_dispatch self-test: {passed + failed} checks, {failed} failed")
     return 1 if failed else 0
 
@@ -2067,6 +2326,8 @@ def _parser() -> argparse.ArgumentParser:
 def main(argv: list[str]) -> int:
     if argv == ["--self-test"]:
         return self_test()
+    if argv[:1] == ["pace"]:
+        return pace(argv[1:], os.environ, time.time())
     ap = _parser()
     args = ap.parse_args(argv)
     try:
@@ -2096,6 +2357,7 @@ def main(argv: list[str]) -> int:
                      reviewed_head=args.reviewed_head, **_config(args))
         if args.publish:
             ref = dispatch_ref(args.role, args.topic, args.pr)
+            pace_refusal(os.environ)
             if args.role == "fixer":  # a hand brief re-dispatching a split part keeps the part's line
                 known["brief"] = inherit_part(_prev_prompt(".", ref), brief)
             payload = publish_seat(".", ref, args.role, args.head, **known)
diff --git a/tools/audit/seat/fixtures/churn_3907/world.json b/tools/audit/seat/fixtures/churn_3907/world.json
new file mode 100644
index 0000000000..b37b6ec738
--- /dev/null
+++ b/tools/audit/seat/fixtures/churn_3907/world.json
@@ -0,0 +1,724 @@
+{
+ "_comment": "churn_guard.py replay's frozen world: #3907 at 2026-12-04T21:00:00Z (first-parent commits of 9f9a4990 off main at that time, verdict/3907 at 7ef6ab50 truncated to it, check-run conclusions completed by it) and the clean control #4106 at 2026-12-05T19:55:00Z; reds = merge_train.py owed-reds on 2026-12-05; cp and dependents from the round roster at 6fb985dd (design section 5). Each pull request's _frozen names the refs it was read from.",
+ "prs": [
+  {
+   "_frozen": {
+    "at": "2026-12-04T21:00:00Z",
+    "head_ref": "9f9a499011ba879b5abc998e2e02d6e8d3f0a870",
+    "main_at": "8a3ed5e2e89f19e1ab251fc98511d541fa6bd897",
+    "verdict_ref": "7ef6ab500c52f0e703094854a1fcc2e4ccaa1fca"
+   },
+   "commits": [
+    [
+     "9a1622a9dc55bcc977083ad23335231c54146fe5",
+     1796416015.0,
+     "github-actions[bot]",
+     true
+    ],
+    [
+     "7cd654bd0b572ef5ab7837890e18681524481dd8",
+     1796408905.0,
+     "github-actions[bot]",
+     true
+    ],
+    [
+     "27873884c7dd7ed209ee7a4474bec76d4c5a867a",
+     1796393478.0,
+     "tvofi",
+     true
+    ],
+    [
+     "258b50511488628b99a512b6032964ce0107fa4d",
+     1796349276.0,
+     "tvofi",
+     true
+    ],
+    [
+     "880305b8f20691c2773b56d0372c8f91875cf07b",
+     1796349273.0,
+     "tvofi",
+     false
+    ],
+    [
+     "a88965769668e7d0e5430a6f62e3dfed78d90e0d",
+     1796337208.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "8d25d2c5647be87de4c9fffc6fdec335222a9c1d",
+     1796310202.0,
+     "tvofi",
+     true
+    ],
+    [
+     "4bcd9eea76552645c60ddcd5efd6a24e9ac57964",
+     1796310200.0,
+     "tvofi",
+     false
+    ],
+    [
+     "9d313a333fce56153519a19d45d8d965daf7458c",
+     1796257016.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "7144d7884c98a7a61d14a50f4db0e3dd42a25e7e",
+     1796224533.0,
+     "tvofi",
+     false
+    ],
+    [
+     "ed81004e799cfb625df23876c457a1f6087c68b7",
+     1796218878.0,
+     "tvofi",
+     false
+    ],
+    [
+     "ed3d797fe717589c3bdcb079379a00d103e2a5cd",
+     1796218275.0,
+     "tvofi",
+     true
+    ],
+    [
+     "909299b612adf9f952d08214bdfc8059e2be335a",
+     1796195799.0,
+     "tvofi",
+     false
+    ],
+    [
+     "6f4295fedf3ddef90b55b263ec97ecda23f181cb",
+     1796179142.0,
+     "tvofi",
+     false
+    ],
+    [
+     "f20b87f84bfa0588916d2c58b0df4ea80bdfd9d5",
+     1796174324.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "02cc0ddf0e01bf9103feffd683f9ff7a9e7f4816",
+     1796128086.0,
+     "tvofi",
+     true
+    ],
+    [
+     "fdc41f499e95a240dd70630e33132edf82cb5fb6",
+     1796111250.0,
+     "tvofi",
+     true
+    ],
+    [
+     "f1c4ce4082e1be85351d123e2425fe0076ba566c",
+     1796100784.0,
+     "tvofi",
+     true
+    ],
+    [
+     "b976ba9c0fb382c413ac60ed221ac6db4fd7118c",
+     1796086381.0,
+     "tvofi",
+     false
+    ],
+    [
+     "bdaa5d8c7491c3824f5278e9b464efbb184e5a8a",
+     1796057901.0,
+     "tvofi",
+     true
+    ],
+    [
+     "a72f846271c28c4c4fe886ce2f7aa15711b7c0fa",
+     1796057896.0,
+     "tvofi",
+     false
+    ],
+    [
+     "38a556747c3fcea4f118d9466da5ee0d3e1d565b",
+     1796045430.0,
+     "tvofi",
+     true
+    ],
+    [
+     "05d1f9a20d2b1207d1fb5418b59267be55c66b8c",
+     1796045429.0,
+     "tvofi",
+     false
+    ],
+    [
+     "030f36576b5a6ceac09f6120551f0e1144e10ac6",
+     1796036317.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "f344041697405d7e408a5879cd6386f3415d3fa5",
+     1796024267.0,
+     "tvofi",
+     false
+    ],
+    [
+     "97ded21e78fc9ae06d120b2b0ab4a051fcea2281",
+     1796008398.0,
+     "tvofi",
+     false
+    ],
+    [
+     "235b29b1c2c28c53d93d8ed47c530f40620abe4a",
+     1795990360.0,
+     "tvofi",
+     false
+    ],
+    [
+     "6a354d0ed5539474f8528caab4c7d0c26e19a049",
+     1795980854.0,
+     "tvofi",
+     true
+    ],
+    [
+     "51ec1012cf613e477f27af80db55d47546bd9349",
+     1795980852.0,
+     "tvofi",
+     false
+    ],
+    [
+     "8cd47bdde5abdef26f961447aa12fed763eaeee3",
+     1795964487.0,
+     "tvofi",
+     false
+    ],
+    [
+     "9b009b7453439161376e728800ec98c541a62326",
+     1795956190.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "2e095242e21b132bd4722bd75990844283da6840",
+     1795951829.0,
+     "tvofi",
+     true
+    ],
+    [
+     "06491443d5e941db37a442b7b5b61773f80675b1",
+     1795948096.0,
+     "tvofi",
+     true
+    ],
+    [
+     "93ec047a1b597484821a7770deba3ebbfebc168d",
+     1795940465.0,
+     "tvofi",
+     true
+    ],
+    [
+     "4721cd36754ee34204e4307916c8dc1bc0e5317d",
+     1795932043.0,
+     "tvofi",
+     true
+    ],
+    [
+     "b70b1acb07d4bfefcbf6fcba3a43f28f86b46d85",
+     1795932041.0,
+     "tvofi",
+     false
+    ],
+    [
+     "4eb26dc4af608fb60e504989ea344677ac0e862f",
+     1795905464.0,
+     "tvofi",
+     true
+    ],
+    [
+     "8c3f64114f6eb60679562cbd6e0f6a1fdab4b588",
+     1795885758.0,
+     "tvofi",
+     true
+    ],
+    [
+     "b4ec753ae11812d765b174cf943c0f48213e207e",
+     1795885755.0,
+     "tvofi",
+     false
+    ],
+    [
+     "a493b1f00dd500f330b05538b6279765195067c6",
+     1795874943.0,
+     "tvofi",
+     false
+    ],
+    [
+     "90b1fb1da7327eafed1f1dd7f225cf0007f6095a",
+     1795872476.0,
+     "tvofi",
+     true
+    ],
+    [
+     "8a4501245c91e9853081ae9b4a442c9885308430",
+     1795872475.0,
+     "tvofi",
+     false
+    ],
+    [
+     "6ade1643e20a9518e7600703c348abe46feba4a1",
+     1795859139.0,
+     "tvofi",
+     false
+    ],
+    [
+     "46cdd1f9191180fc1f420a0d5eedd0f758b947ad",
+     1795675106.0,
+     "tvofi",
+     false
+    ],
+    [
+     "4ded335674c641878a08b5ee3cba1c5c75863e55",
+     1795667654.0,
+     "tvofi",
+     false
+    ],
+    [
+     "c1d1056a0cecd9f70acfc41fa81fcdc1d8373c53",
+     1795666817.0,
+     "tvofi",
+     false
+    ],
+    [
+     "2c6174a723a1917c90bcdb09128c8d4f528fc228",
+     1795665928.0,
+     "tvofi",
+     true
+    ],
+    [
+     "b0313f213ad282889d25c72fa756e7927283c9ad",
+     1795641466.0,
+     "tvofi",
+     true
+    ],
+    [
+     "18849164a8da98e53ea605e9ca642331094aa302",
+     1795630617.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "89316354b58d509c89c30a66524934efdcec0e54",
+     1795627743.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "6e6b19d03909de6de7252563f1d17533e6e08c2d",
+     1795624725.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "5b0a009fde79b73f56e5c454cc33578f55ee0141",
+     1795624634.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "bac243c128fe8a41fb461f4c8cd8fcd6a3f63520",
+     1795624061.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "703db6bd565f99cf913a4b455c5938992697369d",
+     1795622858.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "d7ef0d51b7a5bc7f01babc36138dbcc1d7362690",
+     1795622002.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "a394952848d44ea22fa8270b14b9246512518aa0",
+     1795621970.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "10f987ccdd7343a4cb61cdb3ebdf30ef79dcf5a6",
+     1795621924.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "fe546780f9067529a2dac000285decd6cbfda632",
+     1795621189.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "e07d8c80883e5348e0a9273d7fe90e321bdcd015",
+     1795621074.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "08343ae82b0d8d3a5a6c836f4c625bd276373672",
+     1795621033.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "b69c9b82d14290348cceeada785f55a3f85bf4c3",
+     1795620607.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "d972dae309a4891b304cba17a222173326b200d8",
+     1795619558.0,
+     "hpo-fixer",
+     true
+    ]
+   ],
+   "cp": 1,
+   "cp_dependents": 0,
+   "created": 1795667648.0,
+   "failed": {
+    "258b50511488628b99a512b6032964ce0107fa4d": [
+     "gate",
+     "tests / mutation",
+     "tests / nightly-status"
+    ],
+    "27873884c7dd7ed209ee7a4474bec76d4c5a867a": [
+     "gate",
+     "tests / fast (3.14, 2/4)",
+     "tests / mutation",
+     "tests / mutation-autofix",
+     "tests / nightly-status"
+    ],
+    "7cd654bd0b572ef5ab7837890e18681524481dd8": [
+     "gate",
+     "governance / instrument-self-tests",
+     "tests / fast (3.14, 2/4)",
+     "tests / mutation",
+     "tests / mutation-autofix",
+     "tests / nightly-status"
+    ],
+    "8d25d2c5647be87de4c9fffc6fdec335222a9c1d": [
+     "gate",
+     "tests / mutation",
+     "tests / mutation-autofix",
+     "tests / nightly-status"
+    ],
+    "9a1622a9dc55bcc977083ad23335231c54146fe5": [
+     "tests / fast (3.14, 4/4)",
+     "tests / mutation",
+     "tests / nightly-status",
+     "tests / replay"
+    ],
+    "ed3d797fe717589c3bdcb079379a00d103e2a5cd": []
+   },
+   "gid": null,
+   "head": "9a1622a9dc55bcc977083ad23335231c54146fe5",
+   "held": 0,
+   "number": 3907,
+   "other_dependents": 5,
+   "verdicts": [
+    [
+     1796223404.0,
+     "blocked",
+     "ed81004e799cfb625df23876c457a1f6087c68b7",
+     "tests-red"
+    ],
+    [
+     1796202579.0,
+     "merge",
+     "909299b612adf9f952d08214bdfc8059e2be335a",
+     ""
+    ],
+    [
+     1796049110.0,
+     "blocked",
+     "38a556747c3fcea4f118d9466da5ee0d3e1d565b",
+     "tests-lost"
+    ],
+    [
+     1795977315.0,
+     "blocked",
+     "8cd47bdde5abdef26f961447aa12fed763eaeee3",
+     "introduced-red"
+    ],
+    [
+     1795927580.0,
+     "blocked",
+     "4eb26dc4af608fb60e504989ea344677ac0e862f",
+     "introduced-red"
+    ],
+    [
+     1795893126.0,
+     "blocked",
+     "8c3f64114f6eb60679562cbd6e0f6a1fdab4b588",
+     "introduced-red"
+    ],
+    [
+     1795862378.0,
+     "blocked",
+     "6ade1643e20a9518e7600703c348abe46feba4a1",
+     "mutation-vacuous"
+    ],
+    [
+     1795679079.0,
+     "blocked",
+     "46cdd1f9191180fc1f420a0d5eedd0f758b947ad",
+     "introduced-red"
+    ]
+   ]
+  },
+  {
+   "_frozen": {
+    "at": "2026-12-05T19:55:00Z",
+    "head_ref": "a5d6c53088c438d49effbfa085f0b39dad7b5820",
+    "main_at": "004f30d3f57ac9e9c82076b3eeba6d30821c2e62",
+    "verdict_ref": "194793fc422d16e51a43fb419240714a0b6d5917"
+   },
+   "commits": [
+    [
+     "6afe7c97e4f808a7a50b7463b8b1e4163e252ef1",
+     1796495703.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "eaaca4829d8f68c734aaeadcfe71b86692b459e9",
+     1796477685.0,
+     "github-actions[bot]",
+     false
+    ],
+    [
+     "38be59b15f9e8dbfc8215d305a2b379bcdbf6cc2",
+     1796475200.0,
+     "tvofi",
+     true
+    ],
+    [
+     "c539696cc39dc1f39feddcbe3184e16f1494f493",
+     1796463454.0,
+     "tvofi",
+     false
+    ],
+    [
+     "1e341d6381694e8fad114db2561557dc16c3e84e",
+     1796463119.0,
+     "tvofi",
+     true
+    ],
+    [
+     "d8e1ed30f6cee1e623a66ed2ec1a95c4a3f99e23",
+     1796443906.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "62949ab91c7353a9e24c105239d9b08435672720",
+     1796441268.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "8b9bbf70b5e418cfeeba8bbe4cd14fc6eacd1afc",
+     1796441195.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "e88ca1b5d7b665efcde94e5847ac45d812febafd",
+     1796438855.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "b30367bf548cb0130763c51a44a71d8b32cd74ef",
+     1796438086.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "56ac96979a7dfde2332d50b725d722e52b46dfdf",
+     1796434981.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "5fbf759c0c5c5ef8081c2536369959a31ec1ae4a",
+     1796434927.0,
+     "hpo-fixer",
+     true
+    ],
+    [
+     "d9f364e5164b6f6c4fd64b6a20b30ffdf564a7e1",
+     1796434909.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "c43b27adfeb1b511a03969db7667c45eb61e7caf",
+     1796320439.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "227bcdb08c9cb8af520ce867e288caa0e71b996e",
+     1796318604.0,
+     "hpo-fixer",
+     true
+    ],
+    [
+     "62795d960881612f25ec7e5310d78366a83e3cf5",
+     1796209748.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "fd66d364c9c8c39feeb321a945207af8b2ad3800",
+     1796208710.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "790fffba89b5c3b8cbfa4c1cb620f78859259cbc",
+     1796208561.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "ce1849aaabdafb80b80c1e7d319dc978e069239d",
+     1796207571.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "e45816435bc12ea5dd057bee77c9fb41be388221",
+     1796207490.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "7f616054554cfba9c8a8889e74d70d1a80291329",
+     1796206472.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "deeeb447845aa56dacd7f24e490802b6cd5483ee",
+     1796206390.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "8693dee892d445e4e512fc783ae3a9bb07d88a5d",
+     1796206314.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "ad1b4bf2092380fb0851efe0ea08263e43c99191",
+     1796206168.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "9bd10388395087b89f518d9efc8ade2121a121ac",
+     1796206072.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "e77d792b448ba254daef54f3d06bc451c54901e7",
+     1796204241.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "dba1fd794b094459fb3928f5004a7c73d197f0e7",
+     1796204209.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "2090658531fba7db5f8aaed823445e950282494f",
+     1796204008.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "084b378003c747203ce2c264c789d88db9487d8a",
+     1796203655.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "f26c12afbe786621ffa6236a527a057bc400030e",
+     1796203562.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "7e0b48229fae7dda4997e2dbbc351426d68c048e",
+     1796203546.0,
+     "hpo-fixer",
+     false
+    ],
+    [
+     "6f7484658fdc901906b5fd8c1e533f6a24ff2640",
+     1796202834.0,
+     "hpo-fixer",
+     false
+    ]
+   ],
+   "cp": 1,
+   "cp_dependents": 0,
+   "created": 1796463444.0,
+   "failed": {
+    "38be59b15f9e8dbfc8215d305a2b379bcdbf6cc2": [
+     "gate",
+     "pr-contract / pr-contract",
+     "tests / closures",
+     "tests / mutation",
+     "tests / replay"
+    ]
+   },
+   "gid": null,
+   "head": "6afe7c97e4f808a7a50b7463b8b1e4163e252ef1",
+   "held": 0,
+   "number": 4106,
+   "other_dependents": 1,
+   "verdicts": []
+  }
+ ],
+ "reds": [
+  "arch-score / arch-score",
+  "budget-raise-gate / budget-raise-gate",
+  "codeql / Analyze (actions)",
+  "codeql / Analyze (javascript-typescript)",
+  "codeql / Analyze (python)",
+  "gate",
+  "governance / env-matrix",
+  "governance / policy-docs",
+  "governance / wave-script",
+  "hassfest / hassfest",
+  "pr-contract / pr-contract",
+  "tests / arch-instrument",
+  "tests / briefs",
+  "tests / browser",
+  "tests / closure-scope",
+  "tests / closures",
+  "tests / coverage",
+  "tests / coverage-ratchet",
+  "tests / fast (3.14)",
+  "tests / mutation",
+  "tests / typing",
+  "validate / validate-hacs"
+ ]
+}
diff --git a/tools/audit/seat/gh_read.py b/tools/audit/seat/gh_read.py
index a273f47afd..d30fc42f01 100644
--- a/tools/audit/seat/gh_read.py
+++ b/tools/audit/seat/gh_read.py
@@ -51,6 +51,9 @@ shared token). Three things, each used by that one stream:
                     answer (a secondary limit's Retry-After, a spent bucket's
                     reset): the scan pauses at its cursor on one, whatever the
                     wait, where `retry` would refuse a long one.
+  refusal_wait      the same for any reader, its own `-i` headers first, else off gh's
+                    plain status line with the core reset `rate_limit` names: the
+                    wait before ANY further read (churn_guard's not-before).
 BATCH reads between two budget checks and MIN_GAP_S between two reads are the
 scan's pace; `is_query` admits a GraphQL document that only queries.
 """
@@ -481,6 +484,33 @@ def rate_wait(out: str, now: Callable[[], float] = time.time) -> float | None:
     return max(wait or 0.0, 0.0)
 
 
+#: The wait after a secondary limit that names no Retry-After: GitHub's documented
+#: minimum ("wait at least one minute"); also the wait when no reset can be read.
+SECONDARY_WAIT_S = 60.0
+
+
+def refusal_wait(out: str, run, now: Callable[[], float] = time.time) -> float | None:
+    """The wait (s) before ANY further read after a failed read that is a rate-limit
+    refusal (a 429, or a 403 naming a rate limit), at least 0; None for any other
+    failure. The response's own headers first (`rate_wait`, `gh api -i` output); else,
+    off gh's plain status line, the core bucket's reset read from `rate_limit` (free);
+    a secondary limit, or a reset that cannot be read, waits SECONDARY_WAIT_S."""
+    wait = rate_wait(out, now)
+    if wait is not None:
+        return wait
+    status = None
+    for line in out.splitlines():
+        m = GH_STATUS.search(line) or GO_STATUS.search(line)
+        if m:
+            status = (int(m.group("code")), line)
+    if status is None or not rate_limited(*status):
+        return None
+    core = None if SECONDARY in status[1].lower() else (budget(run) or {}).get("core")
+    if not core or core[1] > 0:
+        return SECONDARY_WAIT_S
+    return max(core[2] - now(), 0.0)
+
+
 def read_conditional(run, path: str, etag: str = "", sleep=time.sleep, note=lambda line: None,
                      now: Callable[[], float] = time.time):
     """One page under the read rule -> (state, body, etag, raw): `fresh` with the body and
@@ -934,6 +964,29 @@ def self_test() -> int:
     check("null control: a permission 403, a 404 and output with no status line name no rate-limit wait",
           rate_wait(perm, lambda: 1000.0) is None and rate_wait(inc(404, [], "{}"), lambda: 1000.0) is None
           and rate_wait("gh: Not Found (HTTP 404)", lambda: 1000.0) is None and cond([(1, perm)])[0][0] == "failed")
+    rl0 = json.dumps({"resources": {"core": {"limit": 5000, "remaining": 0, "reset": 1900}}})
+    rl_run = lambda argv: (0, rl0) if argv == ["gh", "api", "rate_limit"] else (1, "")  # noqa: E731
+    primary = "{\"message\":\"API rate limit exceeded for user ID 1.\"}\ngh: API rate limit exceeded for user ID 1. (HTTP 403)\n"
+    check("refusal_wait: a plain gh primary-limit 403 waits until the core reset that rate_limit names",
+          refusal_wait(primary, rl_run, lambda: 1000.0) == 900.0
+          and refusal_wait("gh: HTTP 429\n", rl_run, lambda: 1000.0) == 900.0
+          and refusal_wait(primary, rl_run, lambda: 2000.0) == 0.0)
+    trailing_limit = "gh: Not Found (HTTP 404)\ngh: API rate limit exceeded for user ID 1. (HTTP 403)\n"
+    trailing_other = "gh: API rate limit exceeded for user ID 1. (HTTP 403)\ngh: Not Found (HTTP 404)\n"
+    check("refusal_wait: of two status lines the last decides; a trailing primary limit waits 900 s and a trailing 404 does not",
+          refusal_wait(trailing_limit, rl_run, lambda: 1000.0) == 900.0
+          and refusal_wait(trailing_other, rl_run, lambda: 1000.0) is None)
+    check("refusal_wait: a secondary limit, a bucket not spent and an unread rate_limit wait SECONDARY_WAIT_S, 60 s",
+          refusal_wait("gh: You have exceeded a secondary rate limit. (HTTP 403)", rl_run, lambda: 1000.0) == 60.0
+          and refusal_wait(primary, lambda argv: (0, rl0.replace('"remaining": 0', '"remaining": 7')), lambda: 1000.0) == SECONDARY_WAIT_S
+          and refusal_wait(primary, lambda argv: (1, ""), lambda: 1000.0) == SECONDARY_WAIT_S)
+    check("refusal_wait: an -i answer's own reset is read before rate_limit",
+          refusal_wait(inc(403, [("X-Ratelimit-Remaining", "0"), ("X-Ratelimit-Reset", "1600")], '{"message": "API rate limit exceeded"}'),
+                       lambda argv: (1, ""), lambda: 1000.0) == 600.0)
+    check("refusal_wait null control: a permission 403, a 404, a 502, a transport error and no status are not rate limits",
+          all(refusal_wait(t, rl_run, lambda: 1000.0) is None for t in (
+              "gh: Resource not accessible by integration (HTTP 403)", "gh: Not Found (HTTP 404)", "gh: HTTP 502",
+              'Get "https://api.github.com/x": net/http: timeout', "")))
     check("parse_included reads the status, lower-cases header names and keeps the body; no status line gives None",
           parse_included(inc(200, [("ETag", "x"), ("Link", "<u>; rel=next")], "b\n\nc")) == (200, {"etag": "x", "link": "<u>; rel=next"}, "b\n\nc")
           and parse_included("[1]\n")[0] is None)
diff --git a/tools/audit/seat/instruments/beat_jobs.py.md b/tools/audit/seat/instruments/beat_jobs.py.md
index 08b60e2b7a..66de93faba 100644
--- a/tools/audit/seat/instruments/beat_jobs.py.md
+++ b/tools/audit/seat/instruments/beat_jobs.py.md
@@ -21,7 +21,7 @@
   `disk` (`worktree_gc.sh` under the floor), `opener` (one `open_driver.py
   --board` pass, its refusals and `STUCK` forwarded) `head-watch`
   (`HEAD-MOVED` events) and `audit-dispatch` (one `DISPATCH: planted-defect-audit
-  arm=<arm> cut=<span>` line per sustained `would-trip` of a guardrail arm, never twice while the arm stays tripped; a failed run's `UNREADABLE` clears on the next readable run) and `outside-intake` (`outside_intake.py list` from the overlay's `intake_since`, with a cursor under `state/`: its `OUTSIDE` lines) and `bottleneck` (`bottleneck_check.py` with the beat checkout, the overlay's `train_log`, the `plan_slots` cap and `--memory state/bottleneck.json`: its `BOTTLENECK:` and `BOTTLENECK-UNREADABLE:` lines, each new once per trip; a failed run is `bottleneck: UNREADABLE`) and `scorecard` (`round_metrics.py produce`, then `scorecard.py report` into `S/beatd/scorecard.txt`; only a failure reaches the digest) and `ci-attempt` (one `gh api` read of ci.yml's newest 100 runs: a `CI-ATTEMPT: run <id> at attempt >= 20 on <branch> (#<pr>)` line per run re-attempted that often, R10-RCA-SWEEP-SETTLE-LOOP countermeasure B). `toolchain-promote` (`toolchain.py promote` with the overlay's `repo` and the beat checkout: a promotion of `toolchain/stable` or nothing newer writes nothing, `PROMOTE-HELD` is its line, a refusal or failed read is `toolchain-promote: rc=<n>`; the last answer is kept in `S/beatd/toolchain.txt`). `darwin-selftest` (Darwin hosts only; one cycle per `origin/main` tip runs `prepr.sh --self-test` and the `--self-test` of every `tools/audit/seat` script `selftest_wiring.py` reports as self-testing and wired, with CI's plain `python3`; each pass holds a heavy slot of `tests/gate_lock.py` around a detached worktree it makes and removes, starts no self-test past `DARWIN_PASS_BUDGET_S` and resumes the same tip next pass, because one whole cycle outlasts the row's `timeout_s` on a Mac; a finished cycle writes one `darwin-selftest: RED <instrument> <first FAIL line>` per red, nothing when green; CI runs these on Linux only, so this finds a Darwin-only red after the merge and prevents none; the host's beat is the macOS leg, no paid runner). `selftest-absorb` (`selftest_absorb.py beat --push` with the overlay's `repo`, its scratch clone under `state/`: `OWED selftest-absorb <n> read(s) <m> step(s) on handoff/selftest-absorb` while main's measured self-test reads wait on that standing ref, `RECORD-OWED: selftest-absorb ...` for a refusal absorb cannot repair, `PUSH-REFUSED` or `UNREADABLE`; nothing when main is clean). `plan-beat` hands the overlay's `train_log` to `state_docs.py --train-log`. Each writes only actionable lines to
+  arm=<arm> cut=<span>` line per sustained `would-trip` of a guardrail arm, never twice while the arm stays tripped; a failed run's `UNREADABLE` clears on the next readable run) and `outside-intake` (`outside_intake.py list` from the overlay's `intake_since`, with a cursor under `state/`: its `OUTSIDE` lines) and `churn` (`churn_guard.py scan` with the overlay's `repo`, the beat checkout and `--memory state/churn.json`, every 900 s: its `LEVEL` lines are the row's level, owed by `owed-check` through `--churn`; each `CHURN`, `CHURN-CP`, `CHURN-CLEAR` and `CHURN-ACT` transition to `events.txt`; a non-zero rc is its one `churn: UNREADABLE` line) and `bottleneck` (`bottleneck_check.py` with the beat checkout, the overlay's `train_log`, the `plan_slots` cap and `--memory state/bottleneck.json`: its `BOTTLENECK:` and `BOTTLENECK-UNREADABLE:` lines, each new once per trip; a failed run is `bottleneck: UNREADABLE`) and `scorecard` (`round_metrics.py produce`, then `scorecard.py report` into `S/beatd/scorecard.txt`; only a failure reaches the digest) and `ci-attempt` (one `gh api` read of ci.yml's newest 100 runs: a `CI-ATTEMPT: run <id> at attempt >= 20 on <branch> (#<pr>)` line per run re-attempted that often, R10-RCA-SWEEP-SETTLE-LOOP countermeasure B). `toolchain-promote` (`toolchain.py promote` with the overlay's `repo` and the beat checkout: a promotion of `toolchain/stable` or nothing newer writes nothing, `PROMOTE-HELD` is its line, a refusal or failed read is `toolchain-promote: rc=<n>`; the last answer is kept in `S/beatd/toolchain.txt`). `darwin-selftest` (Darwin hosts only; one cycle per `origin/main` tip runs `prepr.sh --self-test` and the `--self-test` of every `tools/audit/seat` script `selftest_wiring.py` reports as self-testing and wired, with CI's plain `python3`; each pass holds a heavy slot of `tests/gate_lock.py` around a detached worktree it makes and removes, starts no self-test past `DARWIN_PASS_BUDGET_S` and resumes the same tip next pass, because one whole cycle outlasts the row's `timeout_s` on a Mac; a finished cycle writes one `darwin-selftest: RED <instrument> <first FAIL line>` per red, nothing when green; CI runs these on Linux only, so this finds a Darwin-only red after the merge and prevents none; the host's beat is the macOS leg, no paid runner). `selftest-absorb` (`selftest_absorb.py beat --push` with the overlay's `repo`, its scratch clone under `state/`: `OWED selftest-absorb <n> read(s) <m> step(s) on handoff/selftest-absorb` while main's measured self-test reads wait on that standing ref, `RECORD-OWED: selftest-absorb ...` for a refusal absorb cannot repair, `PUSH-REFUSED` or `UNREADABLE`; nothing when main is clean). `plan-beat` hands the overlay's `train_log` to `state_docs.py --train-log`. Each writes only actionable lines to
   `S/digest/jobs/<row>`; `fold` concatenates them into `S/digest/digest.txt`,
   diffs `new.txt` and `gone.txt`, and touches `new.stamp` only on a new line,
   so the orchestrator's one wake reads `new.stamp` and `events.txt`. A null
diff --git a/tools/audit/seat/instruments/churn_guard.py.md b/tools/audit/seat/instruments/churn_guard.py.md
new file mode 100644
index 0000000000..a72269bb92
--- /dev/null
+++ b/tools/audit/seat/instruments/churn_guard.py.md
@@ -0,0 +1,45 @@
+# `churn_guard.py`
+
+- `churn_guard.py` — the loop detector over every open pull request
+  (R11-CHURN-GUARD, design `design/r11-churn-guard` f47e3a54). `scan --repo O/R
+  --checkout DIR --memory FILE [--roster-ref REF]` reads one open-pull-request
+  list, one fetch of each `refs/pull/<n>/head`, each existing `verdict/<n>` and
+  main into `refs/churn/`, the failed check-runs of each main merge in the window
+  (cached by sha once every run completed), `merge_train.py owed-reds`, and the
+  round roster and `critical-path.json` through `roster_lib`; no host path. It
+  counts, per pull request, from `max(created_at, now - 72 h)`: B72 (3 blocked
+  verdicts), B24 (2 of one class in 24 h), H72 (15 pushes, commits within
+  `PUSH_GAP_S` = 600 s one push), RR (3 main merges red on an owed `tests / ` or
+  `governance / ` job, less `tests / mutation` and `gate`, or named by a blocked
+  verdict) and LV (the newest merge verdict off the live head, 6 h old). Score
+  `30 cp + 10 cp-dependents + 3 other dependents + 2 held` (cp is
+  `roster_lib.dispatch_rank <= RANK_TOP`; held counts open pull requests sharing a
+  `hot_files` basename no `merge=<driver>` resolves: a bare `merge`, `-merge`,
+  `merge=`, `merge=text` and `merge=binary` resolve nothing, so they hold). Prints `LEVEL CHURN[-CP] ...`
+  for every flagged pull request (the beat `churn` row's level, owed through
+  `owed_unactioned.py --churn` until `DISPOSED CHURN <UTC> #<n> <head8> ep=<k>
+  [ttl=<h>] <action>`), and the transitions `CHURN[-CP]` (new key, or a new
+  `REMIND_S` = 6 h bucket as `remind=<k>`), `CHURN-CLEAR` and `CHURN-ACT`, each
+  unique by its episode `ep=<k>`. On a CHURN-CP line whose newest verdict is
+  `merge <live head>`, with no open `train-stop` (`merge_train.open_train_stops`)
+  and a live train (`merge_train.live_train_dir`), it runs `train.sh add <n>
+  <head> --front --only --state-dir <live> --checkout <checkout>` once per (n,
+  head) that returned rc 0; otherwise the tail `front-owed <why>` (`train-stop`,
+  `ledger-unreadable`, `no-live-train`, `add-rc<k>`). It never writes the relay's
+  handoff hold: a CHURN-CP MAIN-ABSORB line carries `hold-owed` and the
+  orchestrator decides. ci_priority.py's `cp-hotfix` tier agrees with its cp on
+  every rostered group; the one difference, a critical-path id the roster does not
+  hold, is RANK_TOP here and not cp-hotfix there, and the guard follows
+  `dispatch_rank` (the gate's definition). Exit 2 with exactly one `churn:
+  UNREADABLE <what>` line, no memory written, on any failed read (`owed-reds` rc
+  2 included: RR is never silently 0). Limits: H72 counts only commits that
+  survive on the live head, so a force-push that rewrites history lowers it (the
+  activity API counts pushes exactly, #4067 12 there against 14 at 600 s, but
+  cannot replay and costs a read per pull request); the exposed CHURN-CP set is
+  `S/digest/jobs/churn`. `replay --fixture fixtures/churn_3907 --now ISO` runs the
+  rules on the frozen world (#3907 at 2026-12-04T21:00Z fires CHURN-CP
+  MAIN-ABSORB with RR 3 and LV 909299b6; #4106 at 2026-12-05T19:55Z is silent).
+  `--self-test` (`churn_guard_selftest.py`, run by governance.yml's
+  gantt-and-verdict-audit step) drives each rule at its threshold and one under,
+  the null set, the perturbations, emission, every action precondition, the reader
+  over a throwaway origin, and one mutant per decided site.
diff --git a/tools/audit/seat/instruments/cloud_dispatch.py.md b/tools/audit/seat/instruments/cloud_dispatch.py.md
index 939105084e..ace6a9f087 100644
--- a/tools/audit/seat/instruments/cloud_dispatch.py.md
+++ b/tools/audit/seat/instruments/cloud_dispatch.py.md
@@ -105,3 +105,24 @@ line adds that the design's parts are not the part line's: the part line is what
 builds, in the shape the design gives it.
 Every reviewer stop path, a setup refusal and a bounded CI wait included, pushes a verdict to
 its probe ref and reads it back.
+
+The fire pacer (R11-CI-RATE-BUDGET): every mint, `--group` and the flag path's
+`--publish`, reads `gh api rate_limit` once (free; `gh_read.budget`) and refuses
+in one `PACED:` line, naming core remaining, the floor and the reset UTC, when
+core remaining is below `core_floor(limit)`: the refusers' 20 % of the limit,
+the train's reserve over one window (`TRAIN_RESERVE_CALLS`) and
+`FIRES_PER_WINDOW` seats' start-up cost (`SEAT_CORE_CALLS`); the derivation of
+each is beside the constant. An unreadable answer is below the floor
+(`gh_read.below_floor`). It also refuses while `$HPO_STATE_DIR/cloud_fires.log`
+holds `FIRES_PER_WINDOW` fires younger than `PACE_WINDOW_S`; with no
+`HPO_STATE_DIR` (a cloud seat) the window is said on stderr and not refused on.
+The orchestrator fires the trigger outside the tree, so it runs, immediately
+before each fire:
+
+    python3 -I tools/audit/seat/cloud_dispatch.py pace --record dispatch/<role>-<topic>
+
+exit 0 `pace: fire <UTC>` with the fire's `<epoch> <label>` line appended to the
+log (fire now), or exit 3 `pace: hold: <why>; earliest fire <UTC>` with nothing
+written (fire at or after that time, and run `pace` again first). Without
+`--record` it only reads. `--self-test` drives the floor, the window and both
+exits against a stubbed `rate_limit`, offline.
diff --git a/tools/audit/seat/instruments/merge_train.py.md b/tools/audit/seat/instruments/merge_train.py.md
index 42073899c4..19126757bc 100644
--- a/tools/audit/seat/instruments/merge_train.py.md
+++ b/tools/audit/seat/instruments/merge_train.py.md
@@ -52,7 +52,8 @@
   bus.sh's post loads the train the moment it posts a merge verdict
   (`merge_train.py add --auto`, with `HPO_BUS_TRAIN_STATE` set);
   `sweep` is the slow backstop (`tick_loop.sh --sweep`, every 1800 s by
-  default): unless the ledger holds an open train-stop, it `add`s each head
+  default): unless the ledger holds an open train-stop (`open_train_stops`, the
+  one read of that rule, which `churn_guard.py`'s front add also calls), it `add`s each head
   `queue` admits that no sweep added at that head, into the live train's
   next batch or a bare `train.sh` launch it starts when none is live, never
   a second.
diff --git a/tools/audit/seat/instruments/owed_unactioned.py.md b/tools/audit/seat/instruments/owed_unactioned.py.md
index ed68650d99..4895c0fda8 100644
--- a/tools/audit/seat/instruments/owed_unactioned.py.md
+++ b/tools/audit/seat/instruments/owed_unactioned.py.md
@@ -18,4 +18,9 @@
   `sweep_template.md`. Exit 0 none unactioned, 1 the UNACTIONED block (each
   with a ready ack line), 2 UNREADABLE: no provenance line, a board older than
   `--max-board-min`, an owed line it cannot key, an unreadable state.
+  `--churn <S/digest/jobs/churn>` (the beat `owed-check` row passes it) adds
+  each flagged `CHURN[-CP] #<n> <head8> ep=<k>` line of `churn_guard.py`'s level,
+  keyed `churn:#<n>` on `<head8>.ep<k>` and covered, exactly, by `DISPOSED CHURN
+  <UTC> #<n> <head8> ep=<k> [ttl=<h>] <action>`; a new head or episode re-raises,
+  a `churn: UNREADABLE` level is owed as `churn:unreadable`.
   `--self-test` drives it offline.
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index 07b9e2d81b..be5f255071 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -5610,6 +5610,16 @@ def auto_train_argv(repo: str, state: "str | Path", mandate: "str | None") -> "l
             *(["--mandate", mandate] if mandate else [])]
 
 
+def open_train_stops(ledger_log: "str | None" = None) -> list:
+    """The obligations ledger's open `train-stop` rows (ledger.fold's (kind, subject, sha, when,
+    line) tuples), oldest first; raises ledger.Unreadable. The one read of the rule "an open
+    train-stop holds every autonomous add": the sweep and churn_guard.py's front add call it."""
+    sys.modules.setdefault("merge_train", sys.modules[__name__])  # ledger imports the train
+    import ledger
+    log = ledger_log or ledger.default_log()
+    return [ob for ob in ledger.fold(ledger.events(Path(log).parent, log))[0] if ob[0] == "train-stop"]
+
+
 def sweep(t: Train, train_argv: "list[str]", add=train_add, ledger_log: "str | None" = None) -> int:
     """One backstop sweep; its last line is `SWEEP HELD|REFUSED|DONE ...`. HELD:
     the obligations ledger holds an open `train-stop` (a stopped train is read
@@ -5617,11 +5627,9 @@ def sweep(t: Train, train_argv: "list[str]", add=train_add, ledger_log: "str | N
     `build_queue` admits is handed to `add`, unless an earlier sweep handed it
     over at the same head. rc 2 on REFUSED: an unreadable ledger or pull request
     list, or an `add` that could not start a train."""
-    sys.modules.setdefault("merge_train", sys.modules[__name__])  # ledger imports the train
     import ledger
-    log = ledger_log or ledger.default_log()
     try:
-        stops = [ob for ob in ledger.fold(ledger.events(Path(log).parent, log))[0] if ob[0] == "train-stop"]
+        stops = open_train_stops(ledger_log)
     except ledger.Unreadable as e:
         t.log(f"SWEEP REFUSED ledger: {e}")
         return 2
@@ -8415,6 +8423,17 @@ def _queue_self_test(check) -> None:
     rc, lines, calls, added = swept(world(), sl, events=[["open", "t", "train-stop", "12"]])
     check("sweep: an unreadable ledger refuses (rc 2), never reads as no obligation",
           rc == 2 and lines[-1].startswith("SWEEP REFUSED ledger") and not added)
+    lg = Path(tempfile.mkdtemp(dir=tmp.name))
+    (lg / "events.tsv").write_text("\t".join(stop) + "\n")
+    got = open_train_stops(str(lg / "cloud-relay.log"))
+    (lg / "events.tsv").write_text("\t".join(["open", "t", "train-stop", "12"]) + "\n")
+    try:
+        open_train_stops(str(lg / "cloud-relay.log"))
+        raised = False
+    except Exception as e:  # ledger.Unreadable
+        raised = type(e).__name__ == "Unreadable"
+    check("open_train_stops: the shared stop read returns the open train-stop and raises on a malformed row",
+          [ob[1] for ob in got] == ["12"] and raised)
     rc, lines, _, added = swept(world(list=(1, "HTTP 502")), st)
     check("sweep: an unreadable pull request list refuses (rc 2), nothing added",
           rc == 2 and "SWEEP REFUSED queue" in lines[-1] and not added)
diff --git a/tools/audit/seat/owed_unactioned.py b/tools/audit/seat/owed_unactioned.py
index a9ed8e4e88..408a250f49 100644
--- a/tools/audit/seat/owed_unactioned.py
+++ b/tools/audit/seat/owed_unactioned.py
@@ -2,7 +2,7 @@
 """Say which tick OWED lines have outlived a sweep with no live acknowledgement.
 
     python3 -I tools/audit/seat/owed_unactioned.py --tick <tick.txt> --state <state.json> \
-        [--acks <file>]... [--after 2] [--max-board-min 20] [--now <ISO>] [--no-write]
+        [--acks <file>]... [--churn <digest/jobs/churn>] [--after 2] [--max-board-min 20] [--now <ISO>] [--no-write]
     python3 -I tools/audit/seat/owed_unactioned.py --self-test
 
 WHY THIS EXISTS (dev/audit/rca/R10-RCA-OWED-UNACTIONED.md). The tick prints its
@@ -37,6 +37,17 @@ acknowledgement, and logging the tool's output acknowledges nothing. An acknowle
 most 12, the owner's OWNER FLAG threshold), so a handled line comes back and the
 handling is checked again. Free text in a queue file is not an acknowledgement.
 
+THE CHURN LEVEL (`--churn`, R11-CHURN-GUARD). The beat's churn row writes every flagged open
+pull request's `CHURN[-CP] #<n> <head8> ep=<k> ...` line (churn_guard.py) to its level file; each
+keys `churn:#<n>` with the id `<head8>.ep<k>`, counted per sweep as board lines are, and is
+acknowledged, exactly and never by prefix, by
+
+    DISPOSED CHURN <UTC ISO> #<n> <head8> ep=<k> [ttl=<hours>] <action taken; what it waits on>
+
+under OWED-ACK's rules, so a new head or a new episode re-raises. A missing level file is no
+flagged pull request; a `churn: UNREADABLE` level keys `churn:unreadable` (no id), owed until
+the row reads again; a line it cannot key is exit 2.
+
 EXIT. 0: no owed key is unactioned. 1: the UNACTIONED block, oldest first, each
 with a ready OWED-ACK line to fill in -- the sweep is not done. 2: cannot say --
 no tick file, no provenance line, a board older than --max-board-min, an owed
@@ -61,6 +72,8 @@ REF = re.compile(r"\b(?:refs/heads/)?(?:handoff-body|handoff|design)/(\S+)")
 # echo is not an acknowledgement, and a reason still holding a `<placeholder>` is refused.
 ACK = re.compile(r"^\s*(?:[-*]\s+)?OWED-ACK (\S+) (\S+) (\S+)(?: ttl=(\S+))? +(\S.*)$")
 PLACEHOLDER = re.compile(r"<[^<>]*>")
+CHURN = re.compile(r"^CHURN(?:-CP)? (#\d+) ([0-9a-f]{8}) ep=(\d+) ")
+DISPOSED = re.compile(r"^\s*(?:[-*]\s+)?DISPOSED CHURN (\S+) (#\d+) ([0-9a-f]{8}) ep=(\d+)(?: ttl=(\S+))? +(\S.*)$")
 ID_FLOOR = 7  # an id shorter than this covers a sha only by being the whole id
 TTL_DEFAULT, TTL_MAX = 1.0, 12.0
 
@@ -127,6 +140,25 @@ def key_of(line: str) -> "tuple[str, list[str]]":
     raise Unreadable(f"an owed line names no topic or pull request: {line[:120]}")
 
 
+def churn_keys(text: str) -> dict:
+    """{`churn:#<n>`: {"shas": [<head8>.ep<k>], "lines": [...]}} of the churn row's level."""
+    keys: dict = {}
+    for line in text.splitlines():
+        if not line.strip():
+            continue
+        m = CHURN.match(line)
+        if m:
+            k, ids = f"churn:{m.group(1)}", [f"{m.group(2)}.ep{m.group(3)}"]
+        elif line.startswith("churn: UNREADABLE"):
+            k, ids = "churn:unreadable", []
+        else:
+            raise Unreadable(f"a churn line it cannot key: {line[:120]}")
+        e = keys.setdefault(k, {"shas": [], "lines": []})
+        e["shas"] += [i for i in ids if i not in e["shas"]]
+        e["lines"].append(line)
+    return keys
+
+
 def board(text: str) -> "tuple[dt.datetime, dict]":
     lines = text.splitlines()
     m = BOARD.match(lines[0]) if lines else None
@@ -147,11 +179,15 @@ def acks(texts: list, now: dt.datetime) -> "tuple[dict, list[str]]":
     live, refused = {}, []
     for name, text in texts:
         for n, line in enumerate(text.splitlines(), 1):
-            if "OWED-ACK" not in line:
+            if "OWED-ACK" not in line and "DISPOSED CHURN" not in line:
                 continue
-            m = ACK.search(line)
+            disposed = "OWED-ACK" not in line
+            m = _Disposed.of(DISPOSED.search(line)) if disposed else ACK.search(line)
             why = None
-            if not m:
+            if not m and disposed:
+                why = ("not a line of its own: `DISPOSED CHURN <UTC ISO> #<n> <head8> ep=<k> [ttl=<h>] "
+                       "<action>`")
+            elif not m:
                 why = ("not a line of its own: `OWED-ACK <UTC ISO> <key> <id> [ttl=<h>] <reason>` "
                        "(the tool's own `ack:` echo is not one)")
             elif PLACEHOLDER.search(m.group(5)):
@@ -175,10 +211,25 @@ def acks(texts: list, now: dt.datetime) -> "tuple[dict, list[str]]":
     return live, refused
 
 
+class _Disposed:
+    """A DISPOSED CHURN match in ACK's group shape: (stamp, churn:#<n>, <head8>.ep<k>, ttl, reason)."""
+
+    def __init__(self, d):
+        self.parts = (None, d.group(1), f"churn:{d.group(2)}", f"{d.group(3)}.ep{d.group(4)}", d.group(5), d.group(6))
+
+    @classmethod
+    def of(cls, d):
+        return cls(d) if d else None
+
+    def group(self, i):
+        return self.parts[i]
+
+
 def run(tick: str, state_path: str, ack_texts: list, now: dt.datetime, after: int,
-        max_board_min: float, write: bool, out) -> int:
+        max_board_min: float, write: bool, out, churn: str = "") -> int:
     try:
         when, keys = board(tick)
+        keys.update(churn_keys(churn))
     except (Unreadable, ValueError) as e:
         out(f"UNREADABLE: {e}")
         return 2
@@ -225,7 +276,8 @@ def run(tick: str, state_path: str, ack_texts: list, now: dt.datetime, after: in
     for k, s in sorted(seen.items(), key=lambda kv: (kv[1]["first"], kv[0])):
         ids = keys[k]["shas"]
         cover = [a for a in live.get(k, []) if (a[0] == "-" and not ids) or any(
-            x == a[0] or (len(a[0]) >= ID_FLOOR and (x.startswith(a[0]) or a[0].startswith(x)))
+            x == a[0] or (not k.startswith("churn:") and len(a[0]) >= ID_FLOOR
+                          and (x.startswith(a[0]) or a[0].startswith(x)))
             for x in ids)]
         if cover:
             acked.append((k, max(cover, key=lambda a: a[1])))
@@ -244,7 +296,11 @@ def run(tick: str, state_path: str, ack_texts: list, now: dt.datetime, after: in
         for line in keys[k]["lines"]:
             out(f"      {line[:200]}")
         sha = keys[k]["shas"][0] if keys[k]["shas"] else "-"
-        out(f"      ack: OWED-ACK <UTC> {k} {sha} ttl=1 <next action, by whom; what it waits on>")
+        if k.startswith("churn:#"):
+            h8, ep = sha.split(".ep")
+            out(f"      ack: DISPOSED CHURN <UTC> {k[len('churn:'):]} {h8} ep={ep} ttl=1 <action taken; what it waits on>")
+        else:
+            out(f"      ack: OWED-ACK <UTC> {k} {sha} ttl=1 <next action, by whom; what it waits on>")
     return 1
 
 
@@ -275,11 +331,11 @@ def self_test() -> int:
              "9328902275ba97b94d71f1778cf23f1eb2df031c Fix review: blocked")
 
     with tempfile.TemporaryDirectory() as d:
-        def go(text, acks_=(), now=None, state="s.json", after=2, write=True):
+        def go(text, acks_=(), now=None, state="s.json", after=2, write=True, churn=""):
             lines: list = []
             rc = run(text, os.path.join(d, state), [("acks", a) for a in acks_],
                      now or utc(BOARD.match(text).group(1)) + dt.timedelta(minutes=1),
-                     after, 20, write, lines.append)
+                     after, 20, write, lines.append, churn)
             return rc, "\n".join(lines)
 
         # keying: one obligation per topic or pull request, whatever the line's shape
@@ -451,6 +507,37 @@ def self_test() -> int:
         check("null control: a board without the levels keys as before", set(board(
             tick(t0, beatd, held, disp, review, event))[1]) == {"r10-orch-beatd", "triage-s7-batch49",
                                                                  "#2896", "#2920"})
+        # R11-CHURN-GUARD: the churn row's level, keyed churn:#<n> on <head8>.ep<k>
+        cl = "CHURN-CP #3907 9a1622a9 ep=1 score=45 MAIN-ABSORB RR,LV B72=1 B24=0 H72=13 RR=3 LV=909299b6 hold-owed"
+        c0 = t0 + dt.timedelta(hours=8)
+        _, kc = board(tick(c0))
+        kc.update(churn_keys(cl + "\nCHURN #4099 3094bcb7 ep=12 score=0 REVIEW-BLOCK B24 B72=2 B24=2:x H72=3 RR=0 LV=-\n"))
+        check("churn: a CHURN-CP and a CHURN line key churn:#<n> on <head8>.ep<k>",
+              kc == {"churn:#3907": {"shas": ["9a1622a9.ep1"], "lines": [cl]},
+                     "churn:#4099": {"shas": ["3094bcb7.ep12"], "lines": [kc["churn:#4099"]["lines"][0]]}})
+        go(tick(c0), state="ch.json", churn=cl)
+        rcc, oc = go(tick(c0 + dt.timedelta(minutes=10)), state="ch.json", churn=cl)
+        check("churn: unactioned on the second sweep, with a ready DISPOSED CHURN line",
+              rcc == 1 and "churn:#3907  sweeps=2" in oc
+              and "ack: DISPOSED CHURN <UTC> #3907 9a1622a9 ep=1 ttl=1 " in oc)
+        disp = [f"DISPOSED CHURN {(c0 + dt.timedelta(minutes=15)).isoformat()} #3907 9a1622a9 ep=1 ttl=2 "
+                "held in cloud-handoff-hold; the train fronts it at its merge verdict"]
+        rcd, od = go(tick(c0 + dt.timedelta(minutes=20)), disp, state="ch.json", churn=cl)
+        check("churn: a DISPOSED CHURN line covers its (#n, head8, ep)", rcd == 0 and "1 acknowledged" in od)
+        for what, moved in (("a new head", cl.replace("9a1622a9", "7cd654bd")),
+                            ("a new episode", cl.replace("ep=1 ", "ep=2 ")),
+                            ("an episode the old id prefixes", cl.replace("ep=1 ", "ep=12 "))):
+            rce, _ = go(tick(c0 + dt.timedelta(minutes=30)), disp, state=f"ch-{what}.json", after=1, churn=moved)
+            check(f"churn: {what} re-raises past the disposition", rce == 1)
+        echo = ["      ack: DISPOSED CHURN 2026-10-29T01:00:00Z #3907 9a1622a9 ep=1 ttl=1 a real action"]
+        rcf, of_ = go(tick(c0 + dt.timedelta(minutes=30)), echo, state="ch-echo.json", after=1, churn=cl)
+        check("churn: the tool's indented echo of a disposition is refused and covers nothing",
+              rcf == 1 and "REFUSED ack" in of_)
+        rcu, ou = go(tick(c0), state="ch-un.json", after=1, churn="churn: UNREADABLE fetch: refused\n")
+        check("churn: an UNREADABLE level is owed as churn:unreadable", rcu == 1 and "churn:unreadable  sweeps=1" in ou)
+        check("churn: a level line it cannot key is exit 2",
+              go(tick(c0), state="ch-bad.json", churn="CHURN #x nothing\n")[0] == 2)
+        check("churn null: no level keys as before", board(tick(c0))[1] == {} and go(tick(c0), state="ch-0.json")[0] == 0)
         with open(os.path.join(d, "entry.json"), "w", encoding="utf-8") as fh:
             json.dump({"board": None, "keys": {"r10-orch-beatd": {"sweeps": 2}}}, fh)
         check("a malformed state entry: exit 2", go(tick(t0, beatd), state="entry.json")[0] == 2)
@@ -464,6 +551,7 @@ def main(argv: list) -> int:
     ap.add_argument("--tick")
     ap.add_argument("--state")
     ap.add_argument("--acks", action="append", default=[])
+    ap.add_argument("--churn", help="the beat churn row's level file (digest/jobs/churn)")
     ap.add_argument("--after", type=int, default=2)
     ap.add_argument("--max-board-min", type=float, default=20.0)
     ap.add_argument("--now")
@@ -481,11 +569,15 @@ def main(argv: list) -> int:
         for p in a.acks:
             with open(p, encoding="utf-8", errors="replace") as fh:
                 texts.append((os.path.basename(p), fh.read()))
+        churn = ""
+        if a.churn and os.path.exists(a.churn):  # the row writes no file until it flags a pull request
+            with open(a.churn, encoding="utf-8", errors="replace") as fh:
+                churn = fh.read()
     except OSError as e:
         print(f"UNREADABLE: {e}")
         return 2
     now = utc(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
-    return run(tick, a.state, texts, now, a.after, a.max_board_min, not a.no_write, print)
+    return run(tick, a.state, texts, now, a.after, a.max_board_min, not a.no_write, print, churn)
 
 
 if __name__ == "__main__":
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 3d0fd6fb08..dc8712e860 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -231,6 +231,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -442,6 +444,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
@@ -5347,6 +5350,7 @@
     "tools/audit/seat/beatd_shims/.gitattributes",
     "tools/audit/seat/fixtures/.gitattributes",
     "tools/audit/seat/fixtures/beat_jobs/.gitattributes",
+    "tools/audit/seat/fixtures/churn_3907/.gitattributes",
     "tools/audit/seat/fixtures/ci_critpath/.gitattributes",
     "tools/audit/seat/fixtures/ci_rerun/.gitattributes",
     "tools/audit/seat/fixtures/ci_rerun/pr3836/.gitattributes",
@@ -5484,6 +5488,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
@@ -5973,6 +5978,7 @@
     "dev/audit/rounds/round11/D11/s3/data",
     "dev/audit/rounds/round11/D11/s3/findings",
     "dev/audit/rounds/round11/D12",
+    "dev/audit/rounds/round11/D12-survey-p3",
     "dev/audit/rounds/round11/D12/s1",
     "dev/audit/rounds/round11/D12/s1/findings",
     "dev/audit/rounds/round11/D12/s1/out",
@@ -6665,6 +6671,7 @@
     "tests/mutation_ledger/killed_by/tariff.py",
     "tests/mutation_ledger/killed_by/thermal_model.py",
     "tests/mutation_ledger/killed_by/topology.py",
+    "tests/mutation_ledger/killed_by/valve_store.py",
     "tests/mutation_ledger/killed_by/wear.py",
     "tests/mutation_ledger/killed_by/whatif.py",
     "tests/mutation_ledger/killed_by/wood_fuel.py",
@@ -6717,6 +6724,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
     "tests/pwlane",
@@ -6735,6 +6743,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
@@ -6916,6 +6925,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -7283,28 +7294,45 @@
    "git": []
   },
   "gantt-and-verdict-audit": {
-   "run_sha": "16bbc5a7a78f977e26aabe9f3756fcab21ffc79c4ad03ac92f57d5a1fbfdc634",
+   "run_sha": "bae37501fc9694c34802656e7501cb9a999b9bd3a11247564cedc623230bd11a",
    "files": [
     "tests/throwaway_git.py",
+    "tools/audit/seat/beat_jobs.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
+    "tools/audit/seat/ci_priority.py",
+    "tools/audit/seat/fixtures/churn_3907/world.json",
+    "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/merge_train.py",
     "tools/audit/seat/owed_watch.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/sweep_gantt.py",
     "tools/audit/seat/topic_grammar.py",
-    "tools/audit/seat/verdict_audit.py"
+    "tools/audit/seat/verdict_audit.py",
+    "tools/ci/shards.py",
+    "tools/plan/replan.py",
+    "tools/release/stamp.py"
    ],
    "probes": [
     ".",
+    "<unknown>",
     "config",
     "objects",
     "refs",
     "tests",
     "tools",
     "tools/audit",
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/ci",
+    "tools/plan",
+    "tools/policy/policy_lint.mjs",
+    "tools/release"
    ],
    "dirs": [
     "tests",
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/ci",
+    "tools/release"
    ],
    "index": false,
    "objects": false,
@@ -7544,6 +7572,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -7940,6 +7970,8 @@
     "tools/audit/seat/beatd.py",
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
     "tools/audit/seat/ci_priority.py",
@@ -8095,6 +8127,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
@@ -8316,6 +8349,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -8647,6 +8682,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -8890,6 +8927,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -9616,6 +9655,7 @@
     "dev/audit/rounds/round11/D11/s3/.gitattributes",
     "dev/audit/rounds/round11/D11/s3/data/.gitattributes",
     "dev/audit/rounds/round11/D11/s3/findings/.gitattributes",
+    "dev/audit/rounds/round11/D12-survey-p3/.gitattributes",
     "dev/audit/rounds/round11/D12/.gitattributes",
     "dev/audit/rounds/round11/D12/s1/.gitattributes",
     "dev/audit/rounds/round11/D12/s1/findings/.gitattributes",
@@ -10217,6 +10257,7 @@
     "tools/audit/seat/beatd_shims/.gitattributes",
     "tools/audit/seat/fixtures/.gitattributes",
     "tools/audit/seat/fixtures/beat_jobs/.gitattributes",
+    "tools/audit/seat/fixtures/churn_3907/.gitattributes",
     "tools/audit/seat/fixtures/ci_critpath/.gitattributes",
     "tools/audit/seat/fixtures/ci_rerun/.gitattributes",
     "tools/audit/seat/fixtures/ci_rerun/pr3836/.gitattributes",
@@ -10360,6 +10401,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -10990,6 +11033,7 @@
     "dev/audit/rounds/round11/D11/s3/data",
     "dev/audit/rounds/round11/D11/s3/findings",
     "dev/audit/rounds/round11/D12",
+    "dev/audit/rounds/round11/D12-survey-p3",
     "dev/audit/rounds/round11/D12/s1",
     "dev/audit/rounds/round11/D12/s1/findings",
     "dev/audit/rounds/round11/D12/s1/out",
@@ -11682,6 +11726,7 @@
     "tests/mutation_ledger/killed_by/tariff.py",
     "tests/mutation_ledger/killed_by/thermal_model.py",
     "tests/mutation_ledger/killed_by/topology.py",
+    "tests/mutation_ledger/killed_by/valve_store.py",
     "tests/mutation_ledger/killed_by/wear.py",
     "tests/mutation_ledger/killed_by/whatif.py",
     "tests/mutation_ledger/killed_by/wood_fuel.py",
@@ -11734,6 +11779,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
     "tests/pwlane",
@@ -11752,6 +11798,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
@@ -12240,6 +12287,7 @@
     "custom_components/heatpump_optimizer/tariff.py",
     "custom_components/heatpump_optimizer/thermal_model.py",
     "custom_components/heatpump_optimizer/topology.py",
+    "custom_components/heatpump_optimizer/valve_store.py",
     "custom_components/heatpump_optimizer/wear.py",
     "custom_components/heatpump_optimizer/whatif.py",
     "custom_components/heatpump_optimizer/wood_fuel.py",
@@ -12447,6 +12495,7 @@
     "dev/programme/rosters/wave-r9-groups.json",
     "tests/throwaway_git.py",
     "tools/audit/seat/cloud_dispatch.py",
+    "tools/audit/seat/gh_read.py",
     "tools/audit/seat/proof_watch.py",
     "tools/audit/seat/ref_privacy.py",
     "tools/audit/seat/review_strength.py",
@@ -13054,6 +13103,7 @@
     "tests/mutation_ledger/killed_by/tariff.py",
     "tests/mutation_ledger/killed_by/thermal_model.py",
     "tests/mutation_ledger/killed_by/topology.py",
+    "tests/mutation_ledger/killed_by/valve_store.py",
     "tests/mutation_ledger/killed_by/wear.py",
     "tests/mutation_ledger/killed_by/whatif.py",
     "tests/mutation_ledger/killed_by/wood_fuel.py",
@@ -13105,6 +13155,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
     "tools/audit",
@@ -13295,6 +13346,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -13506,6 +13559,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
@@ -13892,6 +13946,7 @@
     "tests/mutation_ledger/killed_by/tariff.py/.gitattributes",
     "tests/mutation_ledger/killed_by/thermal_model.py/.gitattributes",
     "tests/mutation_ledger/killed_by/topology.py/.gitattributes",
+    "tests/mutation_ledger/killed_by/valve_store.py/.gitattributes",
     "tests/mutation_ledger/killed_by/wear.py/.gitattributes",
     "tests/mutation_ledger/killed_by/whatif.py/.gitattributes",
     "tests/mutation_ledger/killed_by/wood_fuel.py/.gitattributes",
@@ -13944,6 +13999,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/tariff.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/thermal_model.py/.gitattributes",
+    "tests/mutation_ledger/survivor_triage/valve_store.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/whatif.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py/.gitattributes",
     "tests/pwlane/.gitattributes",
@@ -14215,6 +14271,8 @@
     "tools/audit/seat/bottleneck_check.py",
     "tools/audit/seat/bus.sh",
     "tools/audit/seat/carry_fold.py",
+    "tools/audit/seat/churn_guard.py",
+    "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
     "tools/audit/seat/ci_pause.py",
@@ -14498,6 +14556,7 @@
     "tools/audit/seat/beatd_shims",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
+    "tools/audit/seat/fixtures/churn_3907",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_rerun",
     "tools/audit/seat/fixtures/ci_rerun/pr3836",
diff --git a/tools/ci/shards.py b/tools/ci/shards.py
index 82a526528e..84179e4874 100644
--- a/tools/ci/shards.py
+++ b/tools/ci/shards.py
@@ -96,9 +96,11 @@ READERS = {
     "tests/stress.py": "prose",
     "tools/audit/seat/ancestry_calls.sh": "fixture",
     "tools/audit/seat/body_patch.sh": "fixture",
+    "tools/audit/seat/churn_guard_selftest.py": "fixture",
     "tools/audit/seat/ci-watch.sh": "ruleset",
     "tools/audit/seat/ci_critpath.py": "generic",
     "tools/audit/seat/cloud_relay.sh": "fixture",
+    "tools/audit/seat/fixtures/churn_3907/world.json": "fixture",
     "tools/audit/seat/fixtures/ci_critpath/jobs_39619839750.json": "fixture",
     "tools/audit/seat/fixtures/ci_critpath/jobs_39625218966.json": "fixture",
     "tools/audit/seat/fixtures/ci_rerun/pr3836/jobs-44944866503.json": "fixture",
diff --git a/tools/ci/sweep.py b/tools/ci/sweep.py
index 7a13fbb3ce..99258ffde5 100644
--- a/tools/ci/sweep.py
+++ b/tools/ci/sweep.py
@@ -77,7 +77,8 @@ gate had started, #3584's review cases B and C) makes none. With nothing green (
 dispatches, unless a code unit whose grader no pin restores (`code_red`: gate.REQUIRED["no-pr"] less
 `pinned_graders`) is already red at the head in its newest-started job: a fresh run would grade that code a
 second time, and the stale red is left for the next push to replace (#3885: none of the 16 STALE-PIN
-dispatches of 2026-11-22/23 ended green). A body unit's red still dispatches, because the fresh run re-reads
+dispatches of 2026-11-22/23 ended green). A code unit whose newest-started job is still running leaves it
+too (#3885 L2): that run's completion sweeps and dispatches then, unless its code ended red. A body unit's red still dispatches, because the fresh run re-reads
 the PR; so does a red of a unit whose workflow restores its grader from the event's base sha (`pinned_graders`,
 read from the workflows, never listed here: tests / briefs, governance / policy-docs, env-matrix, wave-script
 and codeql's analyses at the time of writing), because the fresh run grades it with origin/<base>'s copy
@@ -110,6 +111,7 @@ import time
 
 ATTEMPT_CAP = 45          # GitHub fails a run's 51st attempt; the sweep never takes one to 45
 POLL_FLOOR, POLL_WAIT = 60, 600
+RUNNING = " still running"  # code_red's mark on a unit whose newest job has not completed (#3885 L2)
 NOT_COMPLETED = ("queued", "waiting", "pending", "requested", "in_progress")  # N5-4
 CI_PATH = ".github/workflows/ci.yml"
 WORKFLOWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, ".github", "workflows")
@@ -308,8 +310,9 @@ class Sweep:
             return False
         red = self.code_red(runs)
         if red:
-            self.out(f"STALE-PIN {pin}: run {run['id']} left: {', '.join(red)} failed at this head, a red no "
-                     "program re-judges (a fresh run grades the same code again, #3885); a push re-grades it")
+            why = ", ".join(n if n.endswith(RUNNING) else n + " failed" for n in red)
+            self.out(f"STALE-PIN {pin}: run {run['id']} left: {why} at this head, a red no program re-judges or a "
+                     "run whose completion sweeps (a fresh run grades the same code again, #3885); a push re-grades it")
             return True
         base, ref = self.pull["base"]["ref"], self.pull["head"]["ref"]
         st, _, _ = self.post(f"repos/{self.repo}/actions/workflows/ci.yml/dispatches",
@@ -331,10 +334,16 @@ class Sweep:
 
     def code_red(self, runs, workflows=WORKFLOWS):
         """The code units (gate.REQUIRED["no-pr"], less `pinned_graders`: graded by the PR head's own code,
-        never by the pin's programs) whose newest-started completed job at the head, across every run's latest
-        attempt, concluded failure. A fresh dispatch would grade that code again: on 2026-11-22/23 none of the
-        16 STALE-PIN dispatches ended green (#3885). A body unit re-reads the PR, and a pinned grader is read
-        afresh, so their reds are left to the dispatch. Unreadable workflows: none, so the dispatch stands."""
+        never by the pin's programs) whose newest-started job at the head, across every run's latest attempt,
+        concluded failure, or is still running (named with RUNNING: its run's completion sweeps, gate-sweep.yml
+        skipping no conclusion, and decides then; #3885 L2). A job that has not started has started_at
+        null, which sorts after every real stamp (gate.fresh's '~'): '' sorts before every stamp, so an
+        older success or cancellation would win and this return would never see NOT_COMPLETED. A fresh
+        dispatch would grade that code again: on 2026-11-22/23 none of the 16 STALE-PIN dispatches ended
+        green (#3885). A cancelled job is no verdict and
+        nothing else re-grades it at a stale pin, so it is left to the dispatch. A body unit re-reads the PR, and
+        a pinned grader is read afresh, so their reds are left to the dispatch. Unreadable workflows: none, so
+        the dispatch stands."""
         from gate import REQUIRED        # the gate's own list, never restated here
         import shards                    # a `tests / fast (3.14, K/N)` shard is the fast unit's job
         pinned = pinned_graders(workflows)
@@ -344,12 +353,15 @@ class Sweep:
         for r in runs:
             for j in self.jobs_of(r["id"]):
                 n = j.get("name") or ""
-                if ((n in REQUIRED["no-pr"] or shards.is_fast(n)) and not n.startswith(pinned)
-                        and j.get("status", "completed") == "completed"):
-                    k = (j.get("started_at") or "", r["id"])
+                if (n in REQUIRED["no-pr"] or shards.is_fast(n)) and not n.startswith(pinned):
+                    started, status = j.get("started_at"), j.get("status", "completed")
+                    # null start and not completed: '~' beats every real stamp. A completed job with
+                    # no stamp stays '' so it cannot hide an older failure.
+                    k = ("~" if not started and status in NOT_COMPLETED else (started or ""), r["id"])
                     if j["name"] not in newest or k > newest[j["name"]][0]:
-                        newest[j["name"]] = (k, j.get("conclusion"))
-        return sorted(n for n, (_, c) in newest.items() if c == "failure")
+                        newest[j["name"]] = (k, status, j.get("conclusion"))
+        return sorted(n if st == "completed" else n + RUNNING for n, (_, st, c) in newest.items()
+                      if c == "failure" or st in NOT_COMPLETED)
 
     def covered_deferral(self, run, gate, runs):
         """gate.busy() named a run when this red gate started (it deferred), and a green gate at the
diff --git a/tools/ci/sweep_selftest.py b/tools/ci/sweep_selftest.py
index c8d8ee0421..223c7fa916 100644
--- a/tools/ci/sweep_selftest.py
+++ b/tools/ci/sweep_selftest.py
@@ -580,6 +580,87 @@ def run_checks():
     w.sweep()
     ok("stale pin, #3885: a code unit red beside a newer attempt still running is left, nothing dispatched",
        w.posts == [])
+    # #3885 L2: a code unit still running at the head (no red yet) leaves the stale red too; its run's completion
+    # sweeps (gate-sweep.yml skips no conclusion) and dispatches then, unless that code ended red.
+    for st in ("in_progress", "queued"):
+        busy = run(4, "1", started="4")
+        busy["units"] = [{"name": "tests / fast (3.14, 1/3)", "status": st, "conclusion": None, "started_at": "3",
+                          "completed_at": None}]
+        w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), busy, v=2)
+        rc, out = w.sweep()
+        ok(f"stale pin, #3885 L2: a code unit {st} at the head with no red is left to its run's completion: "
+           "nothing dispatched or re-run, the unit named running",
+           rc == 0 and w.posts == [] and "left: tests / fast (3.14, 1/3) still running at this head" in out
+           and "dispatches=0" in out)
+    done = run(4, "1", started="4")
+    done["units"] = [{"name": "tests / fast (3.14, 1/3)", "conclusion": "success", "started_at": "3",
+                      "completed_at": "4"}]
+    w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), done, v=2)
+    rc, out = w.sweep()
+    ok("stale pin, #3885 L2 null: the same unit completed green (its run's completion sweep) takes one dispatch",
+       w.posts == [dispatch] and "still running" not in out)
+    busy = run(4, "1", started="4")
+    busy["units"] = [{"name": "tests / mutation", "status": "in_progress", "conclusion": None, "started_at": "3",
+                      "completed_at": None}, {"name": "pr-contract / pr-contract", "status": "in_progress",
+                                              "conclusion": None, "started_at": "3", "completed_at": None}]
+    w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), busy, v=2)
+    rc, out = w.sweep()
+    ok("stale pin, #3885 L2: a running code unit is named, a running body unit is not (the fresh run re-reads the PR)",
+       w.posts == [] and "left: tests / mutation still running" in out and "pr-contract" not in out.split("left:")[1])
+    busy["units"] = busy["units"][1:]
+    w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), busy, v=2)
+    w.sweep()
+    ok("stale pin, #3885 L2 null: only a body unit running at the head still takes one dispatch",
+       w.posts == [dispatch])
+    # A job that has not started lists started_at null (gate.py's queued shape). The stamped
+    # queued row above uses "3", which already sorts after an older completion; null does not.
+    for prior in ("success", "cancelled"):
+        for st in ("queued", "waiting", "pending", "requested", "in_progress"):
+            old = run(3, "1", started="4")
+            old["units"] = [{"name": "tests / fast (3.14)", "status": "completed", "conclusion": prior,
+                             "started_at": "2", "completed_at": "3"}]
+            nxt = run(4, "1", started="4")
+            nxt["units"] = [{"name": "tests / fast (3.14)", "status": st, "conclusion": None,
+                             "started_at": None, "completed_at": None}]
+            w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]),
+                       old, nxt, v=2)
+            rc, out = w.sweep()
+            ok(f"stale pin, #3885 L2: a code unit {st} with no start time beats an older {prior}: "
+               "nothing dispatched, the unit named running",
+               rc == 0 and w.posts == [] and "left: tests / fast (3.14) still running at this head" in out
+               and "dispatches=0" in out)
+    old = run(3, "1", started="4")
+    old["units"] = [{"name": "tests / fast (3.14)", "status": "completed", "conclusion": "failure",
+                     "started_at": "2", "completed_at": "3"}]
+    blank = run(4, "2", started="4")
+    blank["units"] = [{"name": "tests / fast (3.14)", "status": "completed", "conclusion": "success",
+                       "started_at": None, "completed_at": "4"}]
+    w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), old, blank, v=2)
+    rc, out = w.sweep()
+    ok("stale pin, #3885 L2 null: a completed success with no start stamp does not displace an older "
+       "failure (the sentinel is only a job that has not completed)",
+       rc == 0 and w.posts == [] and "left: tests / fast (3.14) failed at this head" in out
+       and "still running" not in out)
+    body = run(4, "2", started="4")
+    body["units"] = [{"name": "pr-contract / pr-contract", "status": "queued", "conclusion": None,
+                      "started_at": None, "completed_at": None}]
+    green = run(3, "1", started="4")
+    green["units"] = [{"name": "tests / fast (3.14)", "status": "completed", "conclusion": "success",
+                       "started_at": "2", "completed_at": "3"}]
+    w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), green, body, v=2)
+    w.sweep()
+    ok("stale pin, #3885 L2 null: a not-started body unit beside an older code success still takes one dispatch",
+       w.posts == [dispatch])
+    early = run(3, "1", started="4")
+    early["units"] = [{"name": "tests / fast (3.14)", "status": "in_progress", "conclusion": None,
+                       "started_at": "1", "completed_at": None}]
+    later = run(4, "1", started="4")
+    later["units"] = [{"name": "tests / fast (3.14)", "status": "completed", "conclusion": "success",
+                       "started_at": "5", "completed_at": "6"}]
+    w = pinned(run(1, "1", started="5", units=["6"]), run(2, "1", started="5", units=["6"]), early, later, v=2)
+    w.sweep()
+    ok("stale pin, #3885 L2 null: a code unit that already started loses to a later success (a real start "
+       "orders; the missing-start sentinel is not a running job's)", w.posts == [dispatch])
     lower = code_red(concl="success")
     lower["units"][0]["started_at"] = "3"
     higher = run(4, "1", started="4")

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
