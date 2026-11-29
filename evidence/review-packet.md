# Review packet #3897
head: 83fcaa719837d631b73ec2349a3a158186dcf7d7
base: 1059c04a8b693920217315c9ca6d52fd6fc25990

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141202068792 success
arch-score id=141219869254 skipped
arch-score / arch-score id=141219831686 success
arm id=141201319421 skipped
budget-raise-gate / budget-raise-gate id=141219875594 success
cancel-superseded id=141219851204 success
codeql id=141219878790 skipped
codeql / Analyze (actions) id=141201629219 success
codeql / Analyze (javascript-typescript) id=141201629269 success
codeql / Analyze (python) id=141201629270 success
gate id=141219844331 success
governance id=141219867800 skipped
governance / env-matrix id=141201629379 success
governance / instrument-self-tests id=141201629355 success
governance / policy-docs id=141201629304 success
governance / record id=141201630931 skipped
governance / wave-script id=141201629393 success
hassfest id=141219880280 skipped
hassfest / hassfest id=141201629241 success
kernel-points id=141219865717 skipped
pr-contract id=141219844911 skipped
pr-contract / pr-contract id=141218359408 success
prelude id=141219864688 success
sweep-self id=141220562093 skipped
tests id=141219845319 skipped
tests / arch-instrument id=141202628896 success
tests / briefs id=141201629289 success
tests / browser id=141202628904 success
tests / ci-ratchet id=141218359867 skipped
tests / claims-autofix id=141207293500 skipped
tests / closure-scope id=141201629274 success
tests / closures id=141202628897 success
tests / closures-autofix id=141218360095 skipped
tests / coverage id=141202628895 success
tests / coverage-ratchet id=141213955757 success
tests / fast (3.14, 1/4) id=141202629006 success
tests / fast (3.14, 2/4) id=141202628942 success
tests / fast (3.14, 3/4) id=141202628949 success
tests / fast (3.14, 4/4) id=141202628997 success
tests / graders-head-copy id=141213955729 success
tests / lane-proofs id=141213955747 success
tests / mutation id=141201629277 success
tests / mutation-autofix id=141216466211 skipped
tests / mutation-pins id=141216466378 skipped
tests / nightly-ha id=141202629846 skipped
tests / nightly-status id=141201629267 failure
tests / replay id=141202628909 success
tests / typing id=141202628892 success
validate id=141219857201 skipped
validate / validate-hacs id=141201629198 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item cc5ef03f: dismissed:built here, held at both ends
NOTE body item 327d2222: dismissed:built here
NOTE body item 314718cc: dismissed:built here
NOTE body item beb73f93: dismissed:owed to R11-ARCH-fabric-learner by the orchestrator's ruling (inbox NOTE 5), for the relay to land; carry_audit's group token cannot spell that id (see Friction)
NOTE body item f80a6bfd: dismissed:closes as measured under the orchestrator's ruling, all seven writes documented
NOTE body item cc1b0f79: dismissed:fixed here
NOTE body item b9513ed2: dismissed:pending orchestrator ruling on this group's own design (carry_audit's group token cannot spell R11-SEAM-actuation-writes)
NOTE body item 7fac3ada: R11-ARBITER-PLANT: R11-ARBITER-PLANT resolved on origin/handoff/audit-r11-roster
NOTE body item 838d43f3: dismissed:carry_audit's grammar is the orchestrator's; Carry 3 above names its destination for the relay
CARRY-AUDIT: 9 finding item(s): 9 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/rounds/round11/D16/s1/cells.py --no-gates
             `dev/audit/rounds/round11/D16/s1/cells.py` is in the tree at this head
  ok         python3 dev/audit/rounds/round11/D12/s3/repairs_surfaces.py
             `dev/audit/rounds/round11/D12/s3/repairs_surfaces.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/timing.py
             `dev/audit/harnesses/r11_actuation_ported.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/disinfect.py
             `dev/audit/harnesses/r11_actuation_ported.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/effect.py
             `dev/audit/harnesses/r11_actuation_ported.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_full_draw_lift.py
             `dev/audit/harnesses/r11_full_draw_lift.py` is in the tree at this head
  ok         dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/probe_full_draw.py
             `dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/probe_full_draw.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_actuation_lost_writes.py
             `dev/audit/harnesses/r11_actuation_lost_writes.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/sweep/N-stale-step-actuation/harness/probe_peak_guard.py
             `dev/audit/harnesses/r11_actuation_ported.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s3/m6_restore.py
             `dev/audit/harnesses/r11_actuation_ported.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 3153a635b4
             `tests/closure.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=d3d66c4040 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=91773476ed ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head

FIGURES: 19 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/killed_by/arbiter_record.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..b902d9cb1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:<module> GUARD_OFF e1433e05",
+  "killed_by": "tests/structure.py",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.BOOLOP.57fdd409.json b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.BOOLOP.57fdd409.json
new file mode 100644
index 0000000000..9e84d3fb10
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.BOOLOP.57fdd409.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:_restored_slots BOOLOP 57fdd409",
+  "killed_by": "tests/features.py",
+  "old": "    return {k: v for k, v in raw.items() if k in slots and writable(k, v)} if isinstance(raw, dict) else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return {k: v for k, v in raw.items() if k in slots or writable(k, v)} if isinstance(raw, dict) else {}`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.RETURN_DEL.57fdd409.json b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.RETURN_DEL.57fdd409.json
new file mode 100644
index 0000000000..12416ab1f0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.RETURN_DEL.57fdd409.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:_restored_slots RETURN_DEL 57fdd409",
+  "killed_by": "tests/features.py",
+  "old": "    return {k: v for k, v in raw.items() if k in slots and writable(k, v)} if isinstance(raw, dict) else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.BOOLOP.5716628d.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.BOOLOP.5716628d.json
new file mode 100644
index 0000000000..fb8d1cb72c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.BOOLOP.5716628d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record BOOLOP 5716628d",
+  "killed_by": "tests/features.py",
+  "old": "        if at is not None and writable(slot, value):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if at is not None or writable(slot, value):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.5716628d.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.5716628d.json
new file mode 100644
index 0000000000..8a37f05e37
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.5716628d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF 5716628d",
+  "killed_by": "tests/features.py",
+  "old": "        if at is not None and writable(slot, value):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ba78b0f1.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ba78b0f1.json
new file mode 100644
index 0000000000..6cb66cb42e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ba78b0f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF ba78b0f1",
+  "killed_by": "tests/features.py",
+  "old": "    if raw.get(\"manual\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ce8acfd6.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ce8acfd6.json
new file mode 100644
index 0000000000..fd62eee677
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ce8acfd6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF ce8acfd6",
+  "killed_by": "tests/features.py",
+  "old": "    if held.loaded:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.f7c55656.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.f7c55656.json
new file mode 100644
index 0000000000..f469a8dd90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.f7c55656.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF f7c55656",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if raw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/log_steps.RETURN_DEL.abf5020b.json b/tests/mutation_ledger/killed_by/arbiter_record.py/log_steps.RETURN_DEL.abf5020b.json
new file mode 100644
index 0000000000..4b3f3a9e34
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/log_steps.RETURN_DEL.abf5020b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:log_steps RETURN_DEL abf5020b",
+  "killed_by": "tests/features.py",
+  "old": "    return 24 * 60 // PLAN_STEP_MINUTES",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.GUARD_OFF.8d0816ed.json b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.GUARD_OFF.8d0816ed.json
new file mode 100644
index 0000000000..c90ecf67a6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.GUARD_OFF.8d0816ed.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:state_for GUARD_OFF 8d0816ed",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    if held is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.RETURN_DEL.7cb5653d.json b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.RETURN_DEL.7cb5653d.json
new file mode 100644
index 0000000000..4d9a40bab8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.RETURN_DEL.7cb5653d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:state_for RETURN_DEL 7cb5653d",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    return held",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json
new file mode 100644
index 0000000000..066fd0efe7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable BOOLOP aa88c6c9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return isinstance(value, int) and not isinstance(value, bool)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return isinstance(value, int) or not isinstance(value, bool)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.ecf4f320.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.ecf4f320.json
new file mode 100644
index 0000000000..444b601ff5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.ecf4f320.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable BOOLOP ecf4f320",
+  "killed_by": "tests/features.py",
+  "old": "        return isinstance(value, str) and value in OWN_MODES",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return isinstance(value, str) or value in OWN_MODES`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.103e5a06.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.103e5a06.json
new file mode 100644
index 0000000000..28c51da378
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.103e5a06.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable GUARD_OFF 103e5a06",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if slot in NIGHT_KEYS:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.7f522a98.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.7f522a98.json
new file mode 100644
index 0000000000..3572cb472c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.7f522a98.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable GUARD_OFF 7f522a98",
+  "killed_by": "tests/features.py",
+  "old": "    if slot == \"mode\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.9139b712.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.9139b712.json
new file mode 100644
index 0000000000..60af163aca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.9139b712.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable GUARD_OFF 9139b712",
+  "killed_by": "tests/features.py",
+  "old": "    if slot == \"silent\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.ad3c1489.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.ad3c1489.json
new file mode 100644
index 0000000000..7210a44e32
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.ad3c1489.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable RETURN_DEL ad3c1489",
+  "killed_by": "tests/features.py",
+  "old": "    return slot in SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.279d6308.json b/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.279d6308.json
deleted file mode 100644
index e4416e74d9..0000000000
--- a/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.279d6308.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/circulation.py:command GUARD_OFF 279d6308",
-  "killed_by": "tests/features.py",
-  "old": "    if not entity_id or record.get(entity_id) == on:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.2db0c25c.json b/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.2db0c25c.json
new file mode 100644
index 0000000000..1aa37014d4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.2db0c25c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/circulation.py:command GUARD_OFF 2db0c25c",
+  "killed_by": "tests/structure.py",
+  "old": "    if not entity_id or record.get(entity_id) == on or not delivers_to(hass.states.get(entity_id)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.96ae3b78.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.96ae3b78.json
deleted file mode 100644
index 5d007ab021..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.96ae3b78.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_peak_guard_transition GUARD_OFF 96ae3b78",
-  "killed_by": "tests/features.py",
-  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF:  # off writes nothing",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:  # off writes nothing`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.b40f8e5b.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.b40f8e5b.json
deleted file mode 100644
index 6fee70da02..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.b40f8e5b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_peak_guard_transition GUARD_OFF b40f8e5b",
-  "killed_by": "tests/features.py",
-  "old": "        if self._peak_guard.suppressing:",
-  "reason": "Recorded by `mutation_table.py --drain` against aca6ea4567034a05e64edcfd8355d42a8079427d: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_step_tail.RETURN_DEL.3d99eb32.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_step_tail.RETURN_DEL.3d99eb32.json
new file mode 100644
index 0000000000..ba4a97db60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_step_tail.RETURN_DEL.3d99eb32.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_step_tail RETURN_DEL 3d99eb32",
+  "killed_by": "tests/features.py",
+  "old": "        return bool(pending)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_update_data.GUARD_OFF.3fde5d0f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_update_data.GUARD_OFF.3fde5d0f.json
new file mode 100644
index 0000000000..e6b5413322
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_update_data.GUARD_OFF.3fde5d0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_update_data GUARD_OFF 3fde5d0f",
+  "killed_by": "tests/features.py",
+  "old": "            if not self._entry_released:  # a cycle that raised before its step tail still follows (#3897)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # a cycle that raised before its step tail still follows (#3897)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
new file mode 100644
index 0000000000..e227f32cde
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency CLAMP_DROP 7573e9fc",
+  "killed_by": "tests/features.py",
+  "old": "        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`target = on_entity_grid(self.hass, entity_id, float((target)))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.7d8da489~3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.7d8da489~3.json
new file mode 100644
index 0000000000..e28ea5a940
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.7d8da489~3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency RETURN_DEL 7d8da489#3",
+  "killed_by": "tests/features.py",
+  "old": "            return False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.96c9f042.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.96c9f042.json
new file mode 100644
index 0000000000..32ca1ec0e6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.96c9f042.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency RETURN_DEL 96c9f042",
+  "killed_by": "tests/features.py",
+  "old": "        return False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.GUARD_OFF.0bf30dbd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.2becdcdd.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.GUARD_OFF.0bf30dbd.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.2becdcdd.json
index 99332cf198..22a20ea579 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.GUARD_OFF.0bf30dbd.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.2becdcdd.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency GUARD_OFF 0bf30dbd",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cut_action GUARD_OFF 2becdcdd",
   "killed_by": "tests/features.py",
-  "old": "        if not entity_id or self._freq_mode() != FREQ_MODE_CONTROL or self._mode == MODE_OFF or _plan_let_go(self):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+  "old": "        if by is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.f00a5d88.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.f00a5d88.json
new file mode 100644
index 0000000000..334fd5e235
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.f00a5d88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cut_action GUARD_OFF f00a5d88",
+  "killed_by": "tests/features.py",
+  "old": "        if plan is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.96ae3b78.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
similarity index 51%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.96ae3b78.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
index 294ab8fa1a..1c02fbe55a 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.96ae3b78.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_current_action GUARD_OFF 96ae3b78",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_current_action GUARD_OFF 5a4585ae",
   "killed_by": "tests/features.py",
-  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF:  # off writes nothing",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:  # off writes nothing`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF or _plan_let_go(self):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json
new file mode 100644
index 0000000000..42cb23ac95
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command GUARD_OFF 322d6c72",
+  "killed_by": "tests/features.py",
+  "old": "        if boundary and float(displace_int) == self._ecl110_current_displace and last_on == bool(heat_pump_on):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.GUARD_OFF.797dbaa7.json b/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.GUARD_OFF.797dbaa7.json
deleted file mode 100644
index c97b079ab4..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.GUARD_OFF.797dbaa7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_best_effort_cycle_step GUARD_OFF 797dbaa7",
-  "killed_by": "tests/features.py",
-  "old": "        if inspect.isawaitable(out):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 12b0df6807d6071ae728f8a25aa0368532b8eec4: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.RETURN_DEL.83f9d2ce.json b/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.RETURN_DEL.83f9d2ce.json
new file mode 100644
index 0000000000..a3e2e09cbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.RETURN_DEL.83f9d2ce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_best_effort_cycle_step RETURN_DEL 83f9d2ce",
+  "killed_by": "tests/features.py",
+  "old": "        return await out if inspect.isawaitable(out) else out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=42."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/delivers_to.BOOLOP.c368046f.json b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.BOOLOP.c368046f.json
new file mode 100644
index 0000000000..917c7b5960
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.BOOLOP.c368046f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:delivers_to BOOLOP c368046f",
+  "killed_by": "tests/features.py",
+  "old": "    return state is not None and str(getattr(state, \"state\", \"\")) != \"unavailable\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return state is not None or str(getattr(state, \"state\", \"\")) != \"unavailable\"`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/delivers_to.RETURN_DEL.c368046f.json b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.RETURN_DEL.c368046f.json
new file mode 100644
index 0000000000..dcc27dec91
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.RETURN_DEL.c368046f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:delivers_to RETURN_DEL c368046f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return state is not None and str(getattr(state, \"state\", \"\")) != \"unavailable\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json
new file mode 100644
index 0000000000..7f8ed2c10c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid CLAMP_DROP 9676e2c8",
+  "killed_by": "tests/features.py",
+  "old": "        out = min(out, _on_step(high, step, \"down\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out = (out)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.a4664ded.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.a4664ded.json
new file mode 100644
index 0000000000..49ba3522ca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.a4664ded.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid CLAMP_DROP a4664ded",
+  "killed_by": "tests/features.py",
+  "old": "        out = max(out, _on_step(low, step, \"up\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out = (out)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.abb390ec.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.abb390ec.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.abb390ec.json
rename to tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.abb390ec.json
index f653744524..41492fa06e 100644
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.abb390ec.json
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.abb390ec.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint GUARD_OFF abb390ec",
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid GUARD_OFF abb390ec",
   "killed_by": "tests/features.py",
   "old": "    if high is not None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.c7a96f23.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.c7a96f23.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.c7a96f23.json
rename to tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.c7a96f23.json
index d296c774cb..b354df0442 100644
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.c7a96f23.json
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.c7a96f23.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint GUARD_OFF c7a96f23",
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid GUARD_OFF c7a96f23",
   "killed_by": "tests/features.py",
   "old": "    if low is not None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..066e22a976
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid RETURN_DEL a8227ccf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.9f90c865.json b/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.9f90c865.json
deleted file mode 100644
index bfa82e9911..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.9f90c865.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint CLAMP_DROP 9f90c865",
-  "killed_by": "tests/features.py",
-  "old": "        sent = max(sent, _on_step(low, step, \"up\"))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`sent = (sent)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.f39bfddb.json b/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.f39bfddb.json
deleted file mode 100644
index b31cba1926..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.f39bfddb.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint CLAMP_DROP f39bfddb",
-  "killed_by": "tests/features.py",
-  "old": "        sent = min(sent, _on_step(high, step, \"down\"))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`sent = (sent)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/FollowerCycle.async_follow_missed.GUARD_OFF.f2c8f527.json b/tests/mutation_ledger/killed_by/legionella.py/FollowerCycle.async_follow_missed.GUARD_OFF.f2c8f527.json
new file mode 100644
index 0000000000..50cc3fe861
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/FollowerCycle.async_follow_missed.GUARD_OFF.f2c8f527.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:FollowerCycle.async_follow_missed GUARD_OFF f2c8f527",
+  "killed_by": "tests/features.py",
+  "old": "            if not self.followed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_boost_live.BOOLOP.0c03b8fb.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boost_live.BOOLOP.0c03b8fb.json
new file mode 100644
index 0000000000..c151a8a7f7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boost_live.BOOLOP.0c03b8fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_boost_live BOOLOP 0c03b8fb",
+  "killed_by": "tests/features.py",
+  "old": "        coord is not None and boost.held_for(coord).active(boost.CHANNEL_SPACE, now))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`coord is not None or boost.held_for(coord).active(boost.CHANNEL_SPACE, now))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=15."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.BOOLOP.5766c2d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.BOOLOP.5766c2d1.json
new file mode 100644
index 0000000000..6e295683f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.BOOLOP.5766c2d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_boosted BOOLOP 5766c2d1",
+  "killed_by": "tests/features.py",
+  "old": "    return _flow_unit(inp.config) and _boost_live(coord, inp, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return _flow_unit(inp.config) or _boost_live(coord, inp, now)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.RETURN_DEL.5766c2d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.RETURN_DEL.5766c2d1.json
new file mode 100644
index 0000000000..89b173e069
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.RETURN_DEL.5766c2d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_boosted RETURN_DEL 5766c2d1",
+  "killed_by": "tests/features.py",
+  "old": "    return _flow_unit(inp.config) and _boost_live(coord, inp, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.CMP_BOUND.7f5bc4e7.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.CMP_BOUND.e7a1f3d9.json
similarity index 60%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.CMP_BOUND.7f5bc4e7.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.CMP_BOUND.e7a1f3d9.json
index 6445011ee2..b64a7fe606 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.CMP_BOUND.7f5bc4e7.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.CMP_BOUND.e7a1f3d9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply CMP_BOUND 7f5bc4e7",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_covering_step CMP_BOUND e7a1f3d9",
   "killed_by": "tests/features.py",
-  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return None if i is None or i > len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else i",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return None if i is None or i > len(inp.plan.power_schedule or ()) else i`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.RETURN_DEL.e7a1f3d9.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.RETURN_DEL.e7a1f3d9.json
new file mode 100644
index 0000000000..bbd2857be4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.RETURN_DEL.e7a1f3d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_covering_step RETURN_DEL e7a1f3d9",
+  "killed_by": "tests/features.py",
+  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else i",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=31."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.CLAMP_DROP.4aa032d3.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.CLAMP_DROP.4aa032d3.json
new file mode 100644
index 0000000000..7871d12ba5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.CLAMP_DROP.4aa032d3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_dhw_gate_c CLAMP_DROP 4aa032d3",
+  "killed_by": "tests/features.py",
+  "old": "    return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return DHW_GATE_C if tank is None else (DHW_GATE_C)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.RETURN_DEL.4aa032d3.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.RETURN_DEL.4aa032d3.json
new file mode 100644
index 0000000000..2225b52e5e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.RETURN_DEL.4aa032d3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_dhw_gate_c RETURN_DEL 4aa032d3",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.77521988.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.77521988.json
new file mode 100644
index 0000000000..3f9df2e577
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.77521988.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback BOOLOP 77521988",
+  "killed_by": "tests/features.py",
+  "old": "    if power is None or (stopped and not _kept(rec, now)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if power is None or (stopped or not _kept(rec, now)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=20."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.dfecd53d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.dfecd53d.json
new file mode 100644
index 0000000000..9392741464
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.dfecd53d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback BOOLOP dfecd53d",
+  "killed_by": "tests/features.py",
+  "old": "    stopped = power is not None and power < _ran_kw(inp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`stopped = power is not None or power < _ran_kw(inp)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.2381393a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.2381393a.json
deleted file mode 100644
index e37f877108..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.2381393a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CMP_BOUND 2381393a",
-  "killed_by": "tests/features.py",
-  "old": "    if power is None or power < _ran_kw(inp):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if power is None or power <= _ran_kw(inp):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.dfecd53d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.dfecd53d.json
new file mode 100644
index 0000000000..90a49ab432
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.dfecd53d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CMP_BOUND dfecd53d",
+  "killed_by": "tests/features.py",
+  "old": "    stopped = power is not None and power < _ran_kw(inp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`stopped = power is not None and power <= _ran_kw(inp)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.77521988.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.77521988.json
new file mode 100644
index 0000000000..32b5ee2fa7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.77521988.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback GUARD_OFF 77521988",
+  "killed_by": "tests/structure.py",
+  "old": "    if power is None or (stopped and not _kept(rec, now)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_floor_lift_k.RETURN_DEL.19985a24.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_floor_lift_k.RETURN_DEL.19985a24.json
new file mode 100644
index 0000000000..704f7c2c97
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_floor_lift_k.RETURN_DEL.19985a24.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_floor_lift_k RETURN_DEL 19985a24",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return start_flow_min_lift_k(inp.config, getattr(inp.state, \"space_start_hysteresis_k\", None))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.223cd060.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.223cd060.json
new file mode 100644
index 0000000000..698f7506e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.223cd060.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c BOOLOP 223cd060",
+  "killed_by": "tests/features.py",
+  "old": "    headroom = inlet is not None and ceiling_c - inlet >= lift",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`headroom = inlet is not None or ceiling_c - inlet >= lift`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.dc8c9c71.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.dc8c9c71.json
deleted file mode 100644
index 189934d808..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.dc8c9c71.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c BOOLOP dc8c9c71",
-  "killed_by": "tests/features.py",
-  "old": "    headroom = inlet is not None and ceiling_c - inlet >= FLOW_MIN_LIFT_K",
-  "reason": "Recorded by applying the mutant on feat/water-setpoint-lift-ceiling (review fixes): BOOLOP (`or`) took tests/features.py from rc=0 failed=0 of 4990 to rc=1 with an uncaught TypeError (failing_count reads the traceback as one): an unread return reaches `ceiling_c - None` in `_wrr_command`."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.223cd060.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.223cd060.json
new file mode 100644
index 0000000000..5e2b6ac1ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.223cd060.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c CMP_BOUND 223cd060",
+  "killed_by": "tests/features.py",
+  "old": "    headroom = inlet is not None and ceiling_c - inlet >= lift",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`headroom = inlet is not None and ceiling_c - inlet > lift`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.dc8c9c71.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.dc8c9c71.json
deleted file mode 100644
index 5f9ee44ac9..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.dc8c9c71.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c CMP_BOUND dc8c9c71",
-  "killed_by": "tests/features.py",
-  "old": "    headroom = inlet is not None and ceiling_c - inlet >= FLOW_MIN_LIFT_K",
-  "reason": "Recorded by applying the mutant on feat/water-setpoint-lift-ceiling (review fixes): CMP_BOUND (`>`) took tests/features.py from rc=0 failed=0 of 4990 to rc=1 failed=2: a return exactly the rated lift below the ceiling loses its headroom, in the D1 command and draw_range fold checks."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.0fe71ab6.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.0fe71ab6.json
deleted file mode 100644
index 06ee3e1b5b..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.0fe71ab6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c RETURN_DEL 0fe71ab6",
-  "killed_by": "tests/features.py",
-  "old": "    return ceiling_c if headroom else ceiling_c + FLOW_MIN_LIFT_K",
-  "reason": "Recorded by applying the mutant on feat/water-setpoint-lift-ceiling (review fixes): RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 of 4990 to rc=1 failed=2: a return target's held command carries no ceiling, in the headroom and with-headroom command checks."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.f405c94a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.f405c94a.json
new file mode 100644
index 0000000000..c857dca106
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.f405c94a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c RETURN_DEL f405c94a",
+  "killed_by": "tests/features.py",
+  "old": "    return ceiling_c if headroom else ceiling_c + lift",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_kept.CMP_BOUND.1c2bf532.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_kept.CMP_BOUND.1c2bf532.json
new file mode 100644
index 0000000000..c60f35d93d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_kept.CMP_BOUND.1c2bf532.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_kept CMP_BOUND 1c2bf532",
+  "killed_by": "tests/features.py",
+  "old": "        utc_elapsed_seconds(now, rec.stopped) <= FEEDBACK_WINDOW.total_seconds()))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`utc_elapsed_seconds(now, rec.stopped) < FEEDBACK_WINDOW.total_seconds()))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.87ee865a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.87ee865a.json
new file mode 100644
index 0000000000..618747d8f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.87ee865a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_lead_mode GUARD_OFF 87ee865a",
+  "killed_by": "tests/features.py",
+  "old": "        if observed is not None and recorded is not None and _differs(\"mode\", observed, recorded[0]):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.BOOLOP.d039b97d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.BOOLOP.d039b97d.json
deleted file mode 100644
index 53e13acd50..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.BOOLOP.d039b97d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load BOOLOP d039b97d",
-  "killed_by": "tests/features.py",
-  "old": "        if at is not None and _writable(slot, value):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: BOOLOP (`if at is not None or _writable(slot, value):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ba78b0f1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ba78b0f1.json
deleted file mode 100644
index 75c85c0c96..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ba78b0f1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF ba78b0f1",
-  "killed_by": "tests/features.py",
-  "old": "    if raw.get(\"manual\"):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 67a0cb9816565113447bb54415989090706435b4: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ce8acfd6.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ce8acfd6.json
deleted file mode 100644
index 1a91b7a147..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ce8acfd6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF ce8acfd6",
-  "killed_by": "tests/features.py",
-  "old": "    if held.loaded:",
-  "reason": "pump-duty arbiter revision; `if held.loaded:` -> `if False:` fails 1 of the arbiter checks in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.d039b97d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.d039b97d.json
deleted file mode 100644
index 36fefd8e04..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.d039b97d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF d039b97d",
-  "killed_by": "tests/structure.py",
-  "old": "        if at is not None and _writable(slot, value):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.f7c55656.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.f7c55656.json
deleted file mode 100644
index 041843c44e..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.f7c55656.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF f7c55656",
-  "killed_by": "tests/features.py",
-  "old": "    if raw is None:",
-  "reason": "pump-duty arbiter revision; `if not isinstance(raw, dict):` -> `if False:` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24. Re-keyed by R9-EG-A2 (#1874): the dict test moved into store.load_mapping, which returns None for anything else, so the guard is now `if raw is None:`. `-> if False:` driven through tests/features.py on an export of the branch, 2026-10-03, crashes the pump-duty arbiter section (AttributeError: 'NoneType' object has no attribute 'get' in _load); the unmutated export fails only the environment's R9-F2.1 P3 check."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.c58cb373.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.GUARD_OFF.c58cb373.json
similarity index 86%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.c58cb373.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.GUARD_OFF.c58cb373.json
index be535eb985..cba266f5c5 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.c58cb373.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.GUARD_OFF.c58cb373.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF c58cb373",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_plan_speaks GUARD_OFF c58cb373",
   "killed_by": "tests/features.py",
   "old": "    if inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.plan_stale or inp.plan is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.RETURN_DEL.21fec972.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.RETURN_DEL.21fec972.json
new file mode 100644
index 0000000000..737cda922a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.RETURN_DEL.21fec972.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_plan_speaks RETURN_DEL 21fec972",
+  "killed_by": "tests/features.py",
+  "old": "    return (inp.action or {}).get(\"mode\") != \"system_identification\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=33."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/note_supply.GUARD_OFF.53ae3ffd.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88624195.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/note_supply.GUARD_OFF.53ae3ffd.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88624195.json
index ecb653f327..77d63363f0 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/note_supply.GUARD_OFF.53ae3ffd.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88624195.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:note_supply GUARD_OFF 53ae3ffd",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_release_row GUARD_OFF 88624195",
   "killed_by": "tests/features.py",
-  "old": "    if not EntryConfig.from_mapping(inp.config).heat_pump_switch_entity:",
+  "old": "        if not await _write(coord, inp, slot, before, now, release=True):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.BOOLOP.af44adfd.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.BOOLOP.af44adfd.json
new file mode 100644
index 0000000000..5bf7393e72
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.BOOLOP.af44adfd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled BOOLOP af44adfd",
+  "killed_by": "tests/features.py",
+  "old": "    if power is None and rec.running:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if power is None or rec.running:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CLAMP_DROP.8bc64e43.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CLAMP_DROP.8bc64e43.json
similarity index 82%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CLAMP_DROP.8bc64e43.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CLAMP_DROP.8bc64e43.json
index aa498a5552..5e139eead8 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CLAMP_DROP.8bc64e43.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CLAMP_DROP.8bc64e43.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CLAMP_DROP 8bc64e43",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled CLAMP_DROP 8bc64e43",
   "killed_by": "tests/features.py",
   "old": "    minutes = max(0.0, utc_elapsed_seconds(now, rec.seen)) / 60.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`minutes = (0.0) / 60.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`minutes = (0.0) / 60.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.270f16ff.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CMP_BOUND.270f16ff.json
similarity index 92%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.270f16ff.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CMP_BOUND.270f16ff.json
index 7cd785edc5..85126a745d 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.270f16ff.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CMP_BOUND.270f16ff.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CMP_BOUND 270f16ff",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled CMP_BOUND 270f16ff",
   "killed_by": "tests/features.py",
   "old": "    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`while utc_elapsed_seconds(now, rec.samples[0][0]) >= FEEDBACK_WINDOW.total_seconds():`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.2381393a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.GUARD_OFF.af44adfd.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.2381393a.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.GUARD_OFF.af44adfd.json
index a38ea32280..dc269196ef 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.2381393a.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.GUARD_OFF.af44adfd.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback GUARD_OFF 2381393a",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled GUARD_OFF af44adfd",
   "killed_by": "tests/features.py",
-  "old": "    if power is None or power < _ran_kw(inp):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "    if power is None and rec.running:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.RETURN_DEL.3410ce8b.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.RETURN_DEL.3410ce8b.json
new file mode 100644
index 0000000000..e93de3f070
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.RETURN_DEL.3410ce8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled RETURN_DEL 3410ce8b",
+  "killed_by": "tests/features.py",
+  "old": "    return minutes",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.59f94136.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.59f94136.json
new file mode 100644
index 0000000000..1c03d8fdad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.59f94136.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_space_target RETURN_DEL 59f94136",
+  "killed_by": "tests/features.py",
+  "old": "    return _bounded(inp, \"space_setpoint\", room if lifted is None else lifted)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.bb56a002.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.bb56a002.json
deleted file mode 100644
index f30f99d885..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.bb56a002.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_space_target RETURN_DEL bb56a002",
-  "killed_by": "tests/features.py",
-  "old": "    return _bounded(inp, \"space_setpoint\", room)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 694120d5aa296b65c7d7be097f8684e7bc3b5f61: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.a58d6275.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.a58d6275.json
new file mode 100644
index 0000000000..a8ecb15f4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.a58d6275.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes BOOLOP a58d6275",
+  "killed_by": "tests/features.py",
+  "old": "    held.step_cut, held.step_pending = step, bool(run is not None and await run(**tail))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`held.step_cut, held.step_pending = step, bool(run is not None or await run(**tail))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fd75e932.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fd75e932.json
new file mode 100644
index 0000000000..4ef50b199d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fd75e932.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes BOOLOP fd75e932",
+  "killed_by": "tests/features.py",
+  "old": "    run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`run = wiring.tail if not inp.entry_released or step_gate(inp, now) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fe31d9c5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fe31d9c5.json
new file mode 100644
index 0000000000..9683892b2e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fe31d9c5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes BOOLOP fe31d9c5",
+  "killed_by": "tests/features.py",
+  "old": "    if run is not None and held.step_cut != step:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if run is not None or held.step_cut != step:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.GUARD_OFF.fe31d9c5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.GUARD_OFF.fe31d9c5.json
new file mode 100644
index 0000000000..281e620ea8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.GUARD_OFF.fe31d9c5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes GUARD_OFF fe31d9c5",
+  "killed_by": "tests/features.py",
+  "old": "    if run is not None and held.step_cut != step:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.RETURN_DEL.321c7ddc.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.RETURN_DEL.321c7ddc.json
new file mode 100644
index 0000000000..e318c05896
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.RETURN_DEL.321c7ddc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes RETURN_DEL 321c7ddc",
+  "killed_by": "tests/features.py",
+  "old": "    return run is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_store.RETURN_DEL.6fa2ccfb.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_store.RETURN_DEL.6fa2ccfb.json
new file mode 100644
index 0000000000..0d5fe1a33d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_store.RETURN_DEL.6fa2ccfb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_store RETURN_DEL 6fa2ccfb",
+  "killed_by": "tests/structure.py",
+  "old": "    return store_of(coord.hass, coord.entry.entry_id)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.BOOLOP.2b7310d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.BOOLOP.2b7310d1.json
similarity index 92%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.BOOLOP.2b7310d1.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.BOOLOP.2b7310d1.json
index 1a46b0bc70..422cbb4c48 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.BOOLOP.2b7310d1.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.BOOLOP.2b7310d1.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick BOOLOP 2b7310d1",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half BOOLOP 2b7310d1",
   "killed_by": "tests/features.py",
   "old": "    if held.supply is None or (held.supply[0] == step and not retry):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if held.supply is None or (held.supply[0] == step or not retry):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=26."
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.2b7310d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.2b7310d1.json
similarity index 90%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.2b7310d1.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.2b7310d1.json
index 00c7913f4e..6d9130fb91 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.2b7310d1.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.2b7310d1.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 2b7310d1",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF 2b7310d1",
   "killed_by": "tests/features.py",
   "old": "    if held.supply is None or (held.supply[0] == step and not retry):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.3f057884.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.3f057884.json
similarity index 85%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.3f057884.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.3f057884.json
index 5438243cc2..b5e5550445 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.3f057884.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.3f057884.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 3f057884",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF 3f057884",
   "killed_by": "tests/features.py",
   "old": "    if on is None and held.supply_held and not inp.entry_released:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f8d725b0.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f8d725b0.json
similarity index 83%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f8d725b0.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f8d725b0.json
index d8dca774e5..0cd11977c5 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f8d725b0.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f8d725b0.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF f8d725b0",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF f8d725b0",
   "killed_by": "tests/features.py",
   "old": "    if on != last or retry:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=22."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=23."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.44ed6e87.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f90e3098.json
similarity index 73%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.44ed6e87.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f90e3098.json
index 998da3ed17..56781c8b5e 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.44ed6e87.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f90e3098.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback GUARD_OFF 44ed6e87",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF f90e3098",
   "killed_by": "tests/features.py",
-  "old": "    if rec is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if on is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.aa88c6c9.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.aa88c6c9.json
deleted file mode 100644
index 913b16f445..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.aa88c6c9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable BOOLOP aa88c6c9",
-  "killed_by": "tests/guard_pins.py",
-  "old": "        return isinstance(value, int) and not isinstance(value, bool)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6001b09a557259f37319b400d219cf83e02c563f: BOOLOP (`return isinstance(value, int) or not isinstance(value, bool)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.d7db7d9f.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.d7db7d9f.json
deleted file mode 100644
index 0d3d59bd90..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.d7db7d9f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable BOOLOP d7db7d9f",
-  "killed_by": "tests/features.py",
-  "old": "        return isinstance(value, str) and value in _OWN_MODES",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: BOOLOP (`return isinstance(value, str) or value in _OWN_MODES`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.7f522a98.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.7f522a98.json
deleted file mode 100644
index d80ab57000..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.7f522a98.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable GUARD_OFF 7f522a98",
-  "killed_by": "tests/features.py",
-  "old": "    if slot == \"mode\":",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.9139b712.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.9139b712.json
deleted file mode 100644
index e1d139c4e9..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.9139b712.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable GUARD_OFF 9139b712",
-  "killed_by": "tests/features.py",
-  "old": "    if slot == \"silent\":",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6001b09a557259f37319b400d219cf83e02c563f: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.d59cfc51.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.d59cfc51.json
deleted file mode 100644
index 2e5e7fcce1..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.d59cfc51.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable GUARD_OFF d59cfc51",
-  "killed_by": "tests/guard_pins.py",
-  "old": "    if slot in _NIGHT_KEYS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6001b09a557259f37319b400d219cf83e02c563f: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.RETURN_DEL.856e785c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.RETURN_DEL.856e785c.json
deleted file mode 100644
index b0a8a20b98..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.RETURN_DEL.856e785c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable RETURN_DEL 856e785c",
-  "killed_by": "tests/features.py",
-  "old": "    return slot in _SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_write_night_schedule.GUARD_OFF.be5060bf.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_write_night_schedule.GUARD_OFF.be5060bf.json
new file mode 100644
index 0000000000..5f741c40c7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_write_night_schedule.GUARD_OFF.be5060bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_write_night_schedule GUARD_OFF be5060bf",
+  "killed_by": "tests/features.py",
+  "old": "        if slot not in held.written and slot not in held.night_before and (before := _observed(inp, slot)) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/log_steps.RETURN_DEL.abf5020b.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/log_steps.RETURN_DEL.abf5020b.json
deleted file mode 100644
index 8f0f30cf67..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/log_steps.RETURN_DEL.abf5020b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:log_steps RETURN_DEL abf5020b",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    return 24 * 60 // PLAN_STEP_MINUTES",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.GUARD_OFF.8d0816ed.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.GUARD_OFF.8d0816ed.json
deleted file mode 100644
index 73a038687e..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.GUARD_OFF.8d0816ed.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:state_for GUARD_OFF 8d0816ed",
-  "killed_by": "tests/features.py",
-  "old": "    if held is None:",
-  "reason": "pump-duty arbiter revision; `if held is None:` -> `if False:` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.RETURN_DEL.7cb5653d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.RETURN_DEL.7cb5653d.json
deleted file mode 100644
index a06f4e8c59..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.RETURN_DEL.7cb5653d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:state_for RETURN_DEL 7cb5653d",
-  "killed_by": "tests/features.py",
-  "old": "    return held",
-  "reason": "pump-duty arbiter revision; `return held` -> `pass` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.BOOLOP.8a646e92.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.BOOLOP.8a646e92.json
new file mode 100644
index 0000000000..54246df9eb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.BOOLOP.8a646e92.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_gate BOOLOP 8a646e92",
+  "killed_by": "tests/features.py",
+  "old": "    return _plan_speaks(inp) and _covering_step(inp, now) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return _plan_speaks(inp) or _covering_step(inp, now) is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.RETURN_DEL.8a646e92.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.RETURN_DEL.8a646e92.json
new file mode 100644
index 0000000000..2d5a315d48
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.RETURN_DEL.8a646e92.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_gate RETURN_DEL 8a646e92",
+  "killed_by": "tests/features.py",
+  "old": "    return _plan_speaks(inp) and _covering_step(inp, now) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.86e9a257.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.86e9a257.json
new file mode 100644
index 0000000000..c9826d1cc8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.86e9a257.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF 86e9a257",
+  "killed_by": "tests/features.py",
+  "old": "    if not _plan_speaks(inp):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.7f5bc4e7.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.7f5bc4e7.json
deleted file mode 100644
index c75de70574..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.7f5bc4e7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply RETURN_DEL 7f5bc4e7",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.d1d3b4db.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.d1d3b4db.json
new file mode 100644
index 0000000000..7d9c673b96
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.d1d3b4db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply RETURN_DEL d1d3b4db",
+  "killed_by": "tests/structure.py",
+  "old": "    return None if i is None else plan_step_runs(inp.plan, i)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.5676561d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.5676561d.json
new file mode 100644
index 0000000000..15663825c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.5676561d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 5676561d",
+  "killed_by": "tests/features.py",
+  "old": "    if EntryConfig.from_mapping(wiring.inputs().config).heat_pump_switch_entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=26."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.44d997bd.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.7f77af3d.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.44d997bd.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.7f77af3d.json
index 723006ee5c..c3893a9097 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.44d997bd.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.7f77af3d.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF 44d997bd",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 7f77af3d",
   "killed_by": "tests/features.py",
-  "old": "    if (inp.action or {}).get(\"mode\") == \"system_identification\":",
+  "old": "    if held.tail_lock.locked():",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.9429fae2.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.9429fae2.json
new file mode 100644
index 0000000000..dcfa56763d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.9429fae2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 9429fae2",
+  "killed_by": "tests/features.py",
+  "old": "    if held.step_cut != step or held.step_pending:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f90e3098.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f90e3098.json
deleted file mode 100644
index ff770e19fd..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f90e3098.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF f90e3098",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    if on is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/survivor_triage/pump_arbiter.py/@module.CONST.816df3d3.json b/tests/mutation_ledger/survivor_triage/arbiter_record.py/@module.CONST.816df3d3.json
similarity index 77%
rename from tests/mutation_ledger/survivor_triage/pump_arbiter.py/@module.CONST.816df3d3.json
rename to tests/mutation_ledger/survivor_triage/arbiter_record.py/@module.CONST.816df3d3.json
index 9fedd4943c..73ad3e20b7 100644
--- a/tests/mutation_ledger/survivor_triage/pump_arbiter.py/@module.CONST.816df3d3.json
+++ b/tests/mutation_ledger/survivor_triage/arbiter_record.py/@module.CONST.816df3d3.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:<module> CONST 816df3d3",
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:<module> CONST 816df3d3",
   "old": "_STORE_VERSION = 1",
   "reason": "void under this driver and in production today: the store version is only compared against a stored payload's own version on load, and no migration exists for either value, so 1 -> 2 changes the key HA's Store stamps and nothing the arbiter reads.",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json b/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json
index f930554a82..fa00102463 100644
--- a/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json
+++ b/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/duty_switch.py:<module> CONST 43e0a892",
   "old": "STORE_VERSION = 1",
-  "reason": "equivalent in production today: the version is only what Home Assistant's Store stamps on the file and compares with a stored payload's own on load; no migration exists for either value and DutySwitchLearner.from_record never reads it, so 1 -> 2 changes nothing the learner loads, books or publishes. The arbiter's own _STORE_VERSION carries the same verdict (pump_arbiter.py:<module> CONST 816df3d3).",
+  "reason": "equivalent in production today: the version is only what Home Assistant's Store stamps on the file and compares with a stored payload's own on load; no migration exists for either value and DutySwitchLearner.from_record never reads it, so 1 -> 2 changes nothing the learner loads, books or publishes. The arbiter's own _STORE_VERSION carries the same verdict (arbiter_record.py:<module> CONST 816df3d3).",
   "verdict": "equivalent"
 }
diff --git a/tests/mutation_ledger/survivor_triage/pump_arbiter.py/_sampled.GUARD_OFF.3685ccd6.json b/tests/mutation_ledger/survivor_triage/pump_arbiter.py/_sampled.GUARD_OFF.3685ccd6.json
new file mode 100644
index 0000000000..5acd2b3917
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/pump_arbiter.py/_sampled.GUARD_OFF.3685ccd6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled GUARD_OFF 3685ccd6",
+  "old": "    elif power is not None:",
+  "reason": "Equivalent (GUARD_OFF, `elif power is not None:` -> `elif False:`): the arm clears `rec.stopped` when a pass resumes, and the mutant leaves the last stop's stamp there instead. `rec.stopped` is written only in `_sampled` and read only by `_kept`, as `rec.running or rec.stopped is not None and ...` (no other reader in the package, and `FeedbackRun` is not serialised), so it is read only while `rec.running` is False. `_sampled` sets `rec.running = power is not None` on every pass, so `running` turns False only on a pass with `power` None; when the previous pass ran, that pass's first arm (`power is None and rec.running`) writes `rec.stopped = now` first, overwriting any stale stamp; when it did not, both variants leave `stopped` untouched. So on every input sequence `_kept` reads the same `stopped` in both variants, and the stale stamp exists only while `running` short-circuits it. Survived CI's pin shards over every recorded driver at 98b4926e (mutation-autofix: skip-nothing-killed), and the r11-repair-red-batch fixer's in-place drive of the seam-actuation block of tests/features.py: SURVIVED rc=0 with 0 failing checks, against 7 of the 7 other added sites of #3897 killed by a failing check in the same drive.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/arbiter_record.py b/custom_components/heatpump_optimizer/arbiter_record.py
new file mode 100644
index 0000000000..2920d55fdf
--- /dev/null
+++ b/custom_components/heatpump_optimizer/arbiter_record.py
@@ -0,0 +1,211 @@
+"""The pump arbiter's held record, per coordinator, and its store.
+
+What the arbiter wrote (:class:`ArbiterState`), the power-feedback loop's
+live run (:class:`FeedbackRun`), and the one persisted mapping a restart
+reloads (:func:`persist_record`, :func:`load_record`). The record's readers and writers are
+``pump_arbiter``'s; this module holds no decision and writes no entity.
+"""
+
+from __future__ import annotations
+
+import asyncio
+import logging
+from collections import deque
+from collections.abc import Callable
+from dataclasses import dataclass, field
+from datetime import datetime
+from typing import TYPE_CHECKING, Any
+from weakref import WeakKeyDictionary
+
+from homeassistant.util import dt as dt_util
+
+from . import draw_range, flow_anchor, issues, pump_mode
+from .const import DOMAIN
+from .drift import stored_instant
+from .plan_step import PLAN_STEP_MINUTES
+from .store import QuarantiningStore, load_mapping
+
+if TYPE_CHECKING:
+    from .pump_arbiter import SupplyWiring
+
+_LOGGER = logging.getLogger(__name__)
+
+#: The v6.6.12 stand-down repair, cleared wherever a record from then loads.
+ISSUE_MANUAL = "pump_manual_change"
+_STORE_VERSION = 1
+
+
+def log_steps() -> int:
+    """One day of plan steps, the decision log's length (width owned by plan_step)."""
+    return 24 * 60 // PLAN_STEP_MINUTES
+
+
+@dataclass
+class FeedbackRun:
+    """One compressor run under the power-feedback loop; never persisted.
+
+    A restart re-enters the start-hold, which writes today's target. The
+    target ``w_c`` is kept unrounded, so a move smaller than the entity's
+    step accumulates instead of rounding away.
+    """
+
+    start: datetime
+    w_c: float
+    seen: datetime
+    #: (when, measured kW) over :data:`FEEDBACK_WINDOW`.
+    samples: deque[tuple[datetime, float]] = field(default_factory=deque)
+    running: bool = False
+    #: The last value the loop sent that differs from today's target, and
+    #: the record it replaced: the bracket ``hold`` reads a clamp cut in.
+    sent_c: float | None = None
+    prev_c: float | None = None
+    #: Where the controller cut a loop write: the target never passes it.
+    cut_lo_c: float | None = None
+    cut_hi_c: float | None = None
+    #: When the compressor stopped under this run (:func:`_kept`).
+    stopped: datetime | None = None
+
+
+@dataclass
+class ArbiterState:
+    """Per-coordinator record: what was written, and what did not hold."""
+
+    #: slot -> (value written, when); the ownership record, persisted.
+    written: dict[str, tuple[Any, datetime]] = field(default_factory=dict)
+    #: slot -> the last write a loop move dropped from ``written`` to resend
+    #: (:func:`_note_sent`), read while that record is missing, until a
+    #: restore or release ends it; persisted with it. A loop run's reset
+    #: keeps it. A write lands only once the off restore is armed, which
+    #: :func:`_arm_space` no longer refuses, so no write needs to end it.
+    dropped: dict[str, Any] = field(default_factory=dict)
+    #: slot -> differing readings in a row; slot -> when a value the pump
+    #: did not hold is sent again.
+    misses: dict[str, int] = field(default_factory=dict)
+    retry: dict[str, datetime] = field(default_factory=dict)
+    step: dict[str, Any] | None = None
+    log: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=log_steps()))
+    dhw_since: datetime | None = None
+    last_duty: str | None = None
+    loaded: bool = False
+    unsubs: list[Any] = field(default_factory=list)
+    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
+    #: (step start, the supply the plan commanded for that step): written by
+    #: the cycle's switch write and moved by :func:`supply_tick` (#2492).
+    supply: tuple[datetime, bool] | None = None
+    #: The step tick's listener and wiring; dropped only at unload, never by duty mode.
+    supply_unsub: Callable[[], None] | None = None
+    wiring: "SupplyWiring | None" = None
+    #: The space set-point's reading when the arbiter last armed a write to
+    #: it; ``None`` unknown (a restart, or the power switch read off since).
+    #: A later reading that is neither this nor the write is a person's edit.
+    space_before: float | None = None
+    #: The power-feedback loop's live run, and the inlet-to-target gap at
+    #: which a loop-lowered target stopped the compressor (:func:`_feedback`).
+    feedback: FeedbackRun | None = None
+    stop_gap_k: float | None = None
+    #: A supply write ``supply_hold`` held back; the step tick retries it.
+    supply_held: bool = False
+    #: Until when (UTC) the learners freeze after ``supply_hold`` held a write.
+    held_until: datetime | None = None
+    #: ``supply_hold.ISSUE_COOLING`` is raised for this cooling episode.
+    cooling_asked: bool = False
+    #: The last Control pass on a flow set-point (:func:`_pass_record`); never persisted.
+    last_pass: draw_range.PassRecord | None = None
+    #: The duty last served, and the swap it read (:func:`flow_anchor.note`); never persisted.
+    served: flow_anchor.Served | None = None
+    #: The step the action was last cut or refused for, and whether a rate
+    #: limit refused its target (:func:`_step_writes`).
+    step_cut: datetime | None = None
+    step_pending: bool = False
+    #: Held around one re-cut and its tail, by cycle and tick alike.
+    tail_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
+    #: GCHV night register -> its reading before the first write; persisted.
+    night_before: dict[str, int] = field(default_factory=dict)
+STATES: WeakKeyDictionary[Any, ArbiterState] = WeakKeyDictionary()
+OWN_MODES = frozenset((pump_mode.MODE_HEAT, pump_mode.MODE_DHW, pump_mode.MODE_HEAT_DHW))
+SLOTS = ("mode", "dhw_setpoint", "space_setpoint", "silent")
+
+
+#: GCHV night-mode registers 518/519 as hour then minute per register (#1913).
+NIGHT_KEYS = {
+    "night_start_hour": "start_hour",
+    "night_start_minute": "start_minute",
+    "night_end_hour": "end_hour",
+    "night_end_minute": "end_minute",
+}
+
+
+def state_for(coord: Any) -> ArbiterState:
+    held = STATES.get(coord)
+    if held is None:
+        held = ArbiterState()
+        STATES[coord] = held
+    return held
+
+
+def store_of(hass: Any, entry_id: str) -> QuarantiningStore[dict[str, Any]]:
+    """The record's store for one config entry."""
+    return QuarantiningStore(
+        hass,
+        _STORE_VERSION,
+        f"{DOMAIN}_{entry_id}_pump_duty",
+        naive_zone=dt_util.DEFAULT_TIME_ZONE,  # load's zone
+    )
+
+
+async def persist_record(held: ArbiterState, store: QuarantiningStore[dict[str, Any]]) -> None:
+    """Save ``held``'s persisted slots to ``store``; a failure is logged, never raised."""
+    payload = {
+        "written": {k: [v, at.isoformat()] for k, (v, at) in held.written.items()},
+        "dropped": dict(held.dropped),
+        "night_before": dict(held.night_before),
+    }
+    try:
+        await store.async_save(payload)
+    except Exception as err:  # noqa: BLE001
+        _LOGGER.debug("Could not persist the pump duty record: %s", err)
+
+
+async def load_record(
+    held: ArbiterState, open_store: Callable[[], QuarantiningStore[dict[str, Any]]], hass: Any,
+) -> None:
+    """Restore the ownership record once, so a restart keeps what it wrote;
+    ``open_store`` is called only on that first load."""
+    if held.loaded:
+        return
+    held.loaded = True
+    raw = await load_mapping(open_store(), "the pump duty record")
+    if raw is None:
+        return
+    if raw.get("manual"):
+        issues.clear_issue(hass, ISSUE_MANUAL)
+    written = raw.get("written")
+    for slot, pair in written.items() if isinstance(written, dict) else ():
+        try:
+            value, at = pair[0], stored_instant(pair[1], dt_util.DEFAULT_TIME_ZONE)
+        except (TypeError, KeyError, IndexError):
+            continue
+        if at is not None and writable(slot, value):
+            held.written[slot] = (value, at)
+    held.dropped = _restored_slots(raw.get("dropped"), (*SLOTS, *NIGHT_KEYS))
+    held.night_before = _restored_slots(raw.get("night_before"), NIGHT_KEYS)
+
+
+def _restored_slots(raw: Any, slots: Any) -> dict[str, Any]:
+    """A stored slot map, each entry one the arbiter could have written to a slot of ``slots``."""
+    return {k: v for k, v in raw.items() if k in slots and writable(k, v)} if isinstance(raw, dict) else {}
+
+
+def writable(slot: str, value: Any) -> bool:
+    """Whether ``value`` is one the arbiter could have written to ``slot``.
+
+    A restored record is compared and rewritten on every pass, so one of any
+    other shape raised there on every cycle (D1-s3-03).
+    """
+    if slot == "mode":
+        return isinstance(value, str) and value in OWN_MODES
+    if slot == "silent":
+        return value is True or value is False
+    if slot in NIGHT_KEYS:
+        return isinstance(value, int) and not isinstance(value, bool)
+    return slot in SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)
diff --git a/custom_components/heatpump_optimizer/circulation.py b/custom_components/heatpump_optimizer/circulation.py
index d9bce07216..fa456b1dc7 100644
--- a/custom_components/heatpump_optimizer/circulation.py
+++ b/custom_components/heatpump_optimizer/circulation.py
@@ -22,6 +22,7 @@ from homeassistant.core import HomeAssistant
 
 from . import off_restore
 from .entry_config import EntryConfig
+from .inputs import delivers_to
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -54,7 +55,7 @@ async def command(hass: HomeAssistant, entry: Any, config: Any, pump: str, on: b
     """
     entity_id = _ENTITY_OF[pump](EntryConfig.from_mapping(config))
     record = commanded(entry)
-    if not entity_id or record.get(entity_id) == on:
+    if not entity_id or record.get(entity_id) == on or not delivers_to(hass.states.get(entity_id)):
         return
     try:
         if not on and not await off_restore.async_arm(hass, entry, config, pump):
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 41aa71b030..260b4b4f97 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -200,7 +200,9 @@ from .inputs import (
     InputReading,
     InputReturnWatch,
     age_of,
+    delivers_to,
     normalize_price_per_kwh,
+    on_entity_grid,
     parse_bool,
     read_rooms,
     read_start_hysteresis,
@@ -649,8 +651,9 @@ def _track_states(
     return async_track_state_change_event(hass, entity_ids, callback(lambda event: action(event)))
 
 
-async def _best_effort_cycle_step(step: Callable[[], Any], message: str) -> None:
-    """Run one best-effort cycle step, logging -- never raising -- its fault.
+async def _best_effort_cycle_step(step: Callable[[], Any], message: str) -> Any:
+    """Run one best-effort cycle step, logging -- never raising -- its fault;
+    the step's result, ``None`` where it raised.
 
     #1644 (D1-s2-51/D1-s2-91): a learner, arbiter or accuracy step on the
     cycle path owns its own failure; one raising used to fail the whole
@@ -666,8 +669,7 @@ async def _best_effort_cycle_step(step: Callable[[], Any], message: str) -> None
     """
     try:
         out = step()
-        if inspect.isawaitable(out):
-            await out
+        return await out if inspect.isawaitable(out) else out
     except Exception as err:  # noqa: BLE001
         cause = f"{type(err).__name__}: {err}"
         if (message, cause) not in _FENCED_CAUSES:
@@ -6131,16 +6133,18 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             _raise_update_failed("update_failed", f"Error updating data: {err}", err, error=str(err))
         finally:
             self._refresh_task = None
+            if not self._entry_released:  # a cycle that raised before its step tail still follows (#3897)
+                await _best_effort_cycle_step(functools.partial(self._legionella.follower.async_follow_missed, pump_arbiter.state_for(self).tail_lock), "Disinfection follower skipped: %s")
             if solve_gate.take_trailing(solve_gate.gate_for(self)) and not self._entry_released:
                 self._spawn(self.async_refresh(), eager_start=False)  # direct, once this returns: a debouncer running it holds its lock till then
 
     async def _actuate_plan(self) -> None:
-        """The cycle's writes: overlay on the plan base, action, then frequency (T7 #61) and pumps."""
-        boost.apply(self, boost.BoostOverlay(max_power=float(self._thermal_model.params.max_electrical_power),
-                                             max_temp=float(_ctx_of(self)._opt_config.max_temp), ecl_max=float(self._ecl110_displace_max)))
+        """The cycle's and the duty toggle's writes: overlay on the plan base, action, then the step tail."""
+        self._overlay_boost()
         await self._apply_action()
-        await _best_effort_cycle_step(self._command_frequency, "Frequency command skipped: %s")
-        await _best_effort_cycle_step(self._async_drive_pumps, "Pump scheduling skipped: %s")
+        # After _apply_action, so a failed write never blocks the primary actuation.
+        async with pump_arbiter.state_for(self).tail_lock:
+            await self._async_step_tail()
 
     async def async_apply_held(self) -> None:
         """A timed duty switch's toggle: actuate and publish the plan in hand (N-solve-recompute)."""
@@ -6460,9 +6464,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             # the trajectory was built from, not to "after the solve".
             self._file_lead_predictions(result, solve_now)
 
-            boost.adopt_plan(
-                self, solve_optimizer.get_current_action(result, dt_util.now())
-            )
+            self._cut_action(solve_optimizer)
 
             # A step-response experiment overrides the plan for its duration.
             await self._run_system_identification(prices)
@@ -6487,11 +6489,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                 "Quiet comfort learning skipped: %s",
             )
 
-            # smart_write: command the valve's controller to the target the
-            # plan was just built against. After the solve rather than before,
-            # so a failed write can never delay or break planning.
-            await self._command_valve_target()
-
             _LOGGER.info(
                 "Optimization complete: savings=%.1f%%, cost=%.2f, status=%s, "
                 "dhw_enabled=%s, starts=%d, peak=%.1f kW",
@@ -7610,8 +7607,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         displace_value: float,
         heat_pump_on: bool,
         reason: str = "optimizer",
+        boundary: bool = False,
     ) -> None:
-        """Publish ECL110 displace command via direct `/set` topic and optional legacy JSON topic."""
+        """Publish ECL110 displace command via direct `/set` topic and optional legacy JSON topic; at a step ``boundary`` only a change."""
         # #2 (gated): the standing learned curve bias joins after every
         # guard has had its say and before the configured displace clamp —
         # exactly where a user correcting an over-hot installer curve by
@@ -7622,6 +7620,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)
         )
         displace_int = int(round(displace))
+        last_on = self._ecl110_last_payload.get("command", {}).get("heat_pump_on")
+        if boundary and float(displace_int) == self._ecl110_current_displace and last_on == bool(heat_pump_on):
+            return
 
         legacy_payload = heat_curve.ecl110_legacy_payload(
             reason, heat_pump_on, displace_int, self._current_action
@@ -7635,15 +7636,41 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             mode_off=self._mode == MODE_OFF,
         )
 
-    async def async_publish_current_action(self, reason: str = "optimizer", heat_pump_on: bool | None = None) -> None:
-        """Publish the current action's MQTT command; ``heat_pump_on``, given, is the cycle's switch write."""
-        if not (action := self._current_action) or self._mode == MODE_OFF:  # off writes nothing
+    async def async_publish_current_action(self, reason: str = "optimizer", *, boundary: bool = False) -> None:
+        """Publish the current action's MQTT command: the cycle's supply, the displace less
+        the peak guard's nudge while it suppresses; at a step ``boundary`` only a change."""
+        if not (action := self._current_action) or self._mode == MODE_OFF or _plan_let_go(self):
             return
-        await self.async_publish_ecl110_command(
-            displace_value=float(action.get("displace_value", 0.0)),
-            heat_pump_on=bool(action.get("heat_pump_on", False)) if heat_pump_on is None else heat_pump_on,
-            reason=reason,
-        )
+        nudge = PEAK_GUARD_DISPLACE_NUDGE_C if self._peak_guard.suppressing else 0.0
+        await self.async_publish_ecl110_command(displace_value=float(action.get("displace_value", 0.0)) - nudge,
+                                                heat_pump_on=self._cycle_on(), reason=reason, boundary=boundary)
+
+    def _cycle_on(self) -> bool:
+        return pump_arbiter.cycle_supply(self.arbiter_inputs(), boost.held_for(self), bool((self._current_action or {}).get("heat_pump_on", False)))
+
+    def _cut_action(self, by: HeatPumpOptimizer | None = None) -> None:
+        """The one cut of the live plan, stamping the step; a re-cut (no ``by``) re-lays a boost."""
+        plan, now = self._optimization_result, dt_util.now()
+        if plan is not None:
+            boost.adopt_plan(self, (by or HeatPumpOptimizer(self._thermal_model, _ctx_of(self)._opt_config)).get_current_action(plan, now))
+        pump_arbiter.stamp_step(pump_arbiter.state_for(self), now)
+        if by is None:
+            self._overlay_boost()
+
+    def _overlay_boost(self) -> None:
+        boost.apply(self, boost.BoostOverlay(float(self._thermal_model.params.max_electrical_power),
+                                             float(_ctx_of(self)._opt_config.max_temp), float(self._ecl110_displace_max)))
+
+    async def _async_step_tail(self, boundary: bool = False, reason: str = "scheduled_update") -> bool:
+        """The step-derived writers the cycle and the step tick run, each best-effort; True
+        where the frequency's rate limit refused a changed target (the tick retries it)."""
+        await _best_effort_cycle_step(self._legionella.follower.async_follow, "Disinfection follower skipped: %s")
+        await _best_effort_cycle_step(
+            functools.partial(self.async_publish_current_action, reason, boundary=boundary), "ECL110 publish skipped: %s")
+        pending = await _best_effort_cycle_step(self._command_frequency, "Frequency command skipped: %s")
+        await _best_effort_cycle_step(self._command_valve_target, "Valve command skipped: %s")
+        await _best_effort_cycle_step(self._async_drive_pumps, "Pump scheduling skipped: %s")
+        return bool(pending)
 
     async def _command_valve_target(self) -> None:
         """Write the valve target to its controller, in ``smart_write`` mode.
@@ -7681,7 +7708,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             outdoor = ctx._current_state.outdoor_temperature
             target = self._thermal_model.flow_target_for_indoor(target, outdoor)
         valve = self._valve_target
-        if not await valve.command(
+        if not delivers_to(self.hass.states.get(entity_id)) or not await valve.command(
             target, lambda: off_restore.async_arm(self.hass, self.entry, ctx._config, number_restore.VALVE_RESTORE),
             lambda target_c: _valve_write_problem(self.hass, entity_id, target_c),
         ):
@@ -7735,12 +7762,12 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                           self._plan_age_minutes() or 0.0, self._solve_failures)
             return
 
-        on = pump_arbiter.cycle_supply(self.arbiter_inputs(), boost.held_for(self), bool(self._current_action.get("heat_pump_on", False)))
+        on = self._cycle_on()
         await self._write_supply(on)
-        # Between cycles the step tick writes each step's change (#2492).
-        pump_arbiter.note_supply(pump_arbiter.state_for(self), pump_arbiter.SupplyWiring(self.arbiter_inputs, boost.held_for(self), self._write_supply), on)
-        # The ECL110 displace command
-        await self.async_publish_current_action(reason="scheduled_update", heat_pump_on=on)
+        # Between cycles the step tick re-derives each step's writes (#2492, D16-s2-01).
+        pump_arbiter.note_supply(pump_arbiter.state_for(self), pump_arbiter.SupplyWiring(
+            self.arbiter_inputs, boost.held_for(self), self._write_supply,
+            self._cut_action, functools.partial(self._async_step_tail, True)), on)
 
     async def _write_supply(self, on: bool) -> None:
         """The cycle's and the step tick's one supply gate: cut-off, mode, minimums."""
@@ -8767,28 +8794,15 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     async def _async_peak_guard_transition(self) -> None:
         """Actuate one suppression transition — and only transitions.
 
-        Engaging nudges the ECL displace down for the rest of the window;
-        releasing re-publishes the plan's own action. The DHW hold itself
+        The publish carries the nudge while the guard suppresses, at the step
+        covering now (``pump_arbiter.step_transition``). The DHW hold itself
         rides ``ThermalState.peak_guard_active`` through the same
         discretionary-suppression gate external heat uses, at the next
         solve — no solve happens here.
         """
-        if not (action := self._current_action) or self._mode == MODE_OFF:  # off writes nothing
-            self.async_update_listeners()
-            return
-        if self._peak_guard.suppressing:
-            await self.async_publish_ecl110_command(
-                displace_value=float(
-                    action.get("displace_value", 0.0)
-                )
-                - PEAK_GUARD_DISPLACE_NUDGE_C,
-                heat_pump_on=bool(
-                    action.get("heat_pump_on", False)
-                ),
-                reason="peak_guard",
-            )
-        else:
-            await self.async_publish_current_action(reason="peak_guard_release")
+        reason = "peak_guard" if self._peak_guard.suppressing else "peak_guard_release"
+        await pump_arbiter.step_transition(
+            pump_arbiter.state_for(self), functools.partial(self.async_publish_current_action, reason=reason), reason)
         self.async_update_listeners()
 
     def _fuse_kw(self) -> float | None:
@@ -10756,7 +10770,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         self._freq_map.observe(
             reported, float(self._measured_power), hz_min, hz_max
         )
-    async def _command_frequency(self) -> None:
+    async def _command_frequency(self) -> bool:
         """The control stage's single write path — every rail in one place.
 
         Rate-limited to one write per five minutes, clamped to the
@@ -10765,36 +10779,37 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         map with no evidence writes NOTHING: None is never a frequency.
         """
         entity_id = getattr(self, "_ctx", self)._config.compressor_freq_entity
-        if not entity_id or self._freq_mode() != FREQ_MODE_CONTROL or self._mode == MODE_OFF or _plan_let_go(self):
-            return
+        if not entity_id or self._freq_mode() != FREQ_MODE_CONTROL or self._mode == MODE_OFF or _plan_let_go(self) \
+                or not delivers_to(self.hass.states.get(entity_id)):  # a skipped write is never recorded (D16-s1-05)
+            return False
         _reported, hz_min, hz_max, _source = self._freq_entity_reading()
         target = self._freq_map.recommend(
             self._commanded_power() or 0.0, hz_min, hz_max
         )
         if target is None:
-            return
-        target = float(np.clip(target, hz_min, hz_max))
+            return False
+        # On the entity's step and range before the dedup: the record is the value sent (D16-s1-01).
+        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))
         now = dt_util.now()
         if (
             self._freq_last_write is not None
             and utc_elapsed_seconds(now, self._freq_last_write)
             < FREQ_WRITE_MIN_INTERVAL_S
         ):
-            return
+            return target != self._freq_watchdog.commanded  # True: refused and unheld, the step tick retries it
         try:
             if not await self._freq_watchdog.command(
                 target, lambda: off_restore.async_arm(self.hass, self.entry, _ctx_of(self)._config, number_restore.FREQUENCY_RESTORE),
                 lambda hz: self.hass.services.async_call(
-                    "number", "set_value", {"entity_id": entity_id, "value": round(hz, 1)}, blocking=True),
+                    "number", "set_value", {"entity_id": entity_id, "value": hz}, blocking=True),
             ):
-                return
+                return False
         except Exception as err:  # noqa: BLE001 - never break the cycle
             _LOGGER.error("Error commanding compressor frequency: %s", err)
-            return
+            return False
         self._freq_last_write = now
-        _LOGGER.info(
-            "Commanded compressor frequency %.1f Hz via %s", target, entity_id
-        )
+        _LOGGER.info("Commanded compressor frequency %.1f Hz via %s", target, entity_id)
+        return False
 
     def _freq_view(self) -> FreqControl:
         """#61's publication: the map, the stage, and what control WOULD do.
diff --git a/custom_components/heatpump_optimizer/inputs.py b/custom_components/heatpump_optimizer/inputs.py
index 04c55392b7..af2f39124a 100644
--- a/custom_components/heatpump_optimizer/inputs.py
+++ b/custom_components/heatpump_optimizer/inputs.py
@@ -616,6 +616,36 @@ def _on_step(value: float, step: float, rounding: str) -> float:
     return round(turns * step, 6)
 
 
+def delivers_to(state: Any) -> bool:
+    """Whether Home Assistant delivers a service call to the entity: it has a
+    state and that state is not ``unavailable``.
+
+    Home Assistant's entity services skip an entity that is not available, so
+    a write sent there changes nothing and is never recorded as made. An
+    ``unknown`` entity is still available and takes the call (D16-s1-05).
+    """
+    return state is not None and str(getattr(state, "state", "")) != "unavailable"
+
+
+def on_entity_grid(hass: Any, entity_id: str, value: float) -> float:
+    """``value``, in the entity's own unit, on its step inside its own range.
+
+    The nearest multiple of the entity's step (``setpoint_step``), its stated
+    minimum rounded up onto the step and its maximum down, so the result is
+    a value the entity accepts; crossed ends give the maximum. No unit
+    conversion: the caller's value and the entity's attributes
+    (:func:`_own_range`) are both in the entity's own unit.
+    """
+    step = setpoint_step(hass, entity_id)
+    out = _on_step(float(value), step, "nearest")
+    low, high = _own_range(entity_id, hass.states.get(entity_id))
+    if low is not None:
+        out = max(out, _on_step(low, step, "up"))
+    if high is not None:
+        out = min(out, _on_step(high, step, "down"))
+    return out
+
+
 def _setpoint_unit_of(hass: Any, entity_id: str) -> Any:
     reading = setpoint_and_unit(hass, entity_id)
     return (
@@ -726,23 +756,17 @@ async def write_setpoint(hass: Any, entity_id: str, value: float) -> bool:
     is on the entity's step (``setpoint_step``, whole degrees where it states
     none), a whole one as an integer, which a pump that takes no decimals
     accepts. It is inside the range the entity states when written
-    (:func:`_own_range`): the maximum rounded down onto the step, the minimum
-    up, whichever caller asked. A caller's own bound (``SetpointGrid.bounded``)
-    is the meaning of its value; this one is what the entity accepts. Crossed
-    ends send the maximum. ``False``, and nothing
-    called, for a domain with no set-point service.
+    (:func:`on_entity_grid`, the one clamp, reading :func:`_own_range`): the
+    maximum rounded down onto the step, the minimum up, whichever caller asked.
+    A caller's own bound (``SetpointGrid.bounded``) is the meaning of its
+    value; this one is what the entity accepts. Crossed ends send the maximum.
+    ``False``, and nothing called, for a domain with no set-point service.
     """
     domain = entity_id.split(".", 1)[0]
     service = SETPOINT_SERVICES.get(domain)
     if service is None:
         return False
-    step = setpoint_step(hass, entity_id)
-    sent = _on_step(float(value), step, "nearest")
-    low, high = _own_range(entity_id, hass.states.get(entity_id))
-    if low is not None:
-        sent = max(sent, _on_step(low, step, "up"))
-    if high is not None:
-        sent = min(sent, _on_step(high, step, "down"))
+    sent = on_entity_grid(hass, entity_id, value)
     await hass.services.async_call(
         domain, service[0],
         {"entity_id": entity_id, service[1]: int(sent) if sent.is_integer() else sent},
diff --git a/custom_components/heatpump_optimizer/legionella.py b/custom_components/heatpump_optimizer/legionella.py
index 48c5ea3d7d..4095ce977e 100644
--- a/custom_components/heatpump_optimizer/legionella.py
+++ b/custom_components/heatpump_optimizer/legionella.py
@@ -14,10 +14,11 @@ table the pull request publishes; the residual diff per method is the proof.
 """
 from __future__ import annotations
 
+import asyncio
 import logging
 from dataclasses import replace
 from datetime import datetime
-from typing import Any, Callable
+from typing import Any, Awaitable, Callable
 
 from homeassistant.core import HomeAssistant
 from homeassistant.helpers import issue_registry as ir
@@ -127,6 +128,42 @@ class OffStepNotice:
         )
 
 
+class FollowerCycle:
+    """When the disinfection follower runs: once per cycle, on that cycle's tank reading.
+
+    The step tail runs it after adoption (:meth:`async_follow`), and so does
+    the step tick. A cycle that raised before its tail -- a price, weather or
+    solve fault -- runs it from its ``finally`` (:meth:`async_follow_missed`)
+    unless something followed since the observe. So the boost bound, the OFF
+    when disinfection is disabled and the idle OFF retry do not wait for a
+    cycle that succeeds, which a stale plan's tick never replaces (#3897).
+    What a follow decides is :meth:`LegionellaGuard.async_track_cycle`'s.
+    """
+
+    def __init__(self, follow: Callable[[float | None], Awaitable[None]]) -> None:
+        self._follow = follow
+        #: The last observed tank reading, the one the follower runs on.
+        self.tank_c: float | None = None
+        #: Whether the follower ran since the last observe.
+        self.followed = False
+
+    def observe(self, tank_c: float | None) -> None:
+        """A new cycle's reading, which nothing has followed yet."""
+        self.tank_c = tank_c
+        self.followed = False
+
+    async def async_follow(self) -> None:
+        """The follower on the last reading: the step tail's writer."""
+        self.followed = True
+        await self._follow(self.tank_c)
+
+    async def async_follow_missed(self, lock: asyncio.Lock) -> None:
+        """Under the step tail's ``lock``, the follower for a cycle that raised before its tail."""
+        async with lock:
+            if not self.followed:
+                await self.async_follow()
+
+
 class LegionellaGuard:
     """The disinfection cycle's state, its ceilings and its repair notices."""
 
@@ -163,6 +200,7 @@ class LegionellaGuard:
         #: The (owned switches, latch) pair as last written to the store.
         self._switch_saved: tuple[tuple[str, ...], bool] = ((), False)
         self.last_cycle: datetime | None = None
+        self.follower = FollowerCycle(lambda tank_c: self.async_track_cycle(tank_c))
         self.store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
             hass,
             LEGIONELLA_STORE_VERSION,
@@ -544,12 +582,12 @@ class LegionellaGuard:
         await self.disinfect.release_blind()
 
     async def async_observe(self, dhw_temp: float | None, reader: Any) -> float | None:
-        """One cycle: the observer on a reading, the cycle follower regardless; ``hours_since``."""
+        """One cycle: the observer on a reading, kept for the step tail's follower; ``hours_since``."""
         if dhw_temp is not None:
             await self.async_track(dhw_temp)
         self.disinfect.observe(reader)
         self.off_step.check(self._params(), self._config)
-        await self.async_track_cycle(dhw_temp)
+        self.follower.observe(dhw_temp)
         self.check_ceiling()
         self.check_overdue()
         return self.hours_since()
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index b64b0d8a8d..656986ccc4 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -141,22 +141,20 @@ the planned duty against what the pump did, read from what the integration
 already reads -- the measured electrical draw (running or not), the mode
 select (DHW only) and the tank temperature, closed into one verdict per
 step by :mod:`duty_ledger`. The last
-:func:`log_steps` steps and their counts are in the diagnostics; the ledger
+:func:`~.arbiter_record.log_steps` steps and their counts are in the diagnostics; the ledger
 is not persisted. It is what decides whether control is worth turning on:
 ``delivered`` over the other verdicts is how often the pump already does
 what the plan wanted.
 """
 from __future__ import annotations
 
-import asyncio
 import logging
 import math
-from collections import Counter, deque
+from collections import Counter
 from collections.abc import Awaitable, Callable, Mapping
-from dataclasses import dataclass, field, replace
+from dataclasses import dataclass, replace
 from datetime import datetime, timedelta
 from typing import Any, NamedTuple, cast
-from weakref import WeakKeyDictionary
 
 from homeassistant.core import callback
 from homeassistant.helpers import issue_registry as ir
@@ -166,7 +164,7 @@ from homeassistant.helpers.event import (
 )
 from homeassistant.util import dt as dt_util
 
-from . import boost, draw_range, duty_ledger, duty_switch, flow_anchor, flow_limit, issues, off_restore, pump_mode, quiet_windows
+from . import arbiter_record, boost, draw_range, duty_ledger, duty_switch, flow_anchor, flow_limit, issues, off_restore, pump_mode, quiet_windows
 from .const import (
     CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
     CONF_HEAT_PUMP_DEFROST_ENTITY,
@@ -185,27 +183,35 @@ from .const import (
     PUMP_DUTY_MODES,
     SPACE_SETPOINT_WATER_UNITS,
 )
+from .arbiter_record import (
+    NIGHT_KEYS as _NIGHT_KEYS,
+    OWN_MODES as _OWN_MODES,
+    SLOTS as _SLOTS,
+    STATES as _STATES,
+    ArbiterState as ArbiterState,
+    FeedbackRun,
+    state_for as state_for,
+    store_of,
+)
+
 from .entry_config import EntryConfig
 from .freq_control import defrost_interval
 from .modbus_prefill import night_mode_write_ids, package_prefix
 from .const import finite_float
 from .inputs import (
-    InputReader, SetpointGrid, read_setpoint, setpoint_grid, setpoint_range_c,
+    InputReader, SetpointGrid, delivers_to, read_setpoint, setpoint_grid, setpoint_range_c,
     write_setpoint_c,
 )
 from .log_latch import log_held
 from .payload import REASON_LEGIONELLA, CurrentAction
 from .plan_step import PLAN_STEP_MINUTES, plan_step_index, plan_step_start
 from .drift import utc_elapsed_seconds, utc_shift
-from .drift import stored_instant
-from .store import QuarantiningStore, load_mapping
 from .sysid import KIND_PROBE
 from .thermal_model import (
     configured_flow_heat_c,
     dhw_start_below_c,
     dhw_step_target_c,
     start_flow_min_lift_k,
-    FLOW_MIN_LIFT_K,
     flow_setpoint_driven,
     flow_setpoint_for_level,
     modulation_floor_flow_c,
@@ -247,17 +253,9 @@ FLOW_HOLD_C = 35.0
 #: and may change on its own.
 RETURN_SUPPLY_OFFSET_K = 5.0
 SETPOINT_TOLERANCE = 0.3
-#: The v6.6.12 stand-down repair, cleared wherever a record from then loads.
-ISSUE_MANUAL = "pump_manual_change"
 ISSUE_IGNORED = "pump_write_ignored"
 #: How long an ignored write waits before it is sent again.
 RETRY_MINUTES = 5.0
-_STORE_VERSION = 1
-
-
-def log_steps() -> int:
-    """One day of plan steps, the decision log's length (width owned by plan_step)."""
-    return 24 * 60 // PLAN_STEP_MINUTES
 
 
 _TICK = timedelta(minutes=1)
@@ -329,78 +327,6 @@ class PumpCommand:
     silent: bool | None = None
 
 
-@dataclass
-class FeedbackRun:
-    """One compressor run under the power-feedback loop; never persisted.
-
-    A restart re-enters the start-hold, which writes today's target. The
-    target ``w_c`` is kept unrounded, so a move smaller than the entity's
-    step accumulates instead of rounding away.
-    """
-
-    start: datetime
-    w_c: float
-    seen: datetime
-    #: (when, measured kW) over :data:`FEEDBACK_WINDOW`.
-    samples: deque[tuple[datetime, float]] = field(default_factory=deque)
-    running: bool = False
-    #: The last value the loop sent that differs from today's target, and
-    #: the record it replaced: the bracket ``hold`` reads a clamp cut in.
-    sent_c: float | None = None
-    prev_c: float | None = None
-    #: Where the controller cut a loop write: the target never passes it.
-    cut_lo_c: float | None = None
-    cut_hi_c: float | None = None
-
-
-@dataclass
-class ArbiterState:
-    """Per-coordinator record: what was written, and what did not hold."""
-
-    #: slot -> (value written, when); the ownership record, persisted.
-    written: dict[str, tuple[Any, datetime]] = field(default_factory=dict)
-    #: slot -> the last write a loop move dropped from ``written`` to resend
-    #: (:func:`_note_sent`), read while that record is missing, until a
-    #: restore or release ends it; persisted with it. A loop run's reset
-    #: keeps it. A write lands only once the off restore is armed, which
-    #: :func:`_arm_space` no longer refuses, so no write needs to end it.
-    dropped: dict[str, Any] = field(default_factory=dict)
-    #: slot -> differing readings in a row; slot -> when a value the pump
-    #: did not hold is sent again.
-    misses: dict[str, int] = field(default_factory=dict)
-    retry: dict[str, datetime] = field(default_factory=dict)
-    step: dict[str, Any] | None = None
-    log: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=log_steps()))
-    dhw_since: datetime | None = None
-    last_duty: str | None = None
-    loaded: bool = False
-    unsubs: list[Any] = field(default_factory=list)
-    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
-    #: (step start, the supply the plan commanded for that step): written by
-    #: the cycle's switch write and moved by :func:`supply_tick` (#2492).
-    supply: tuple[datetime, bool] | None = None
-    #: The step tick's listener; dropped only at unload, never by duty mode.
-    supply_unsub: Callable[[], None] | None = None
-    #: The space set-point's reading when the arbiter last armed a write to
-    #: it; ``None`` unknown (a restart, or the power switch read off since).
-    #: A later reading that is neither this nor the write is a person's edit.
-    space_before: float | None = None
-    #: The power-feedback loop's live run, and the inlet-to-target gap at
-    #: which a loop-lowered target stopped the compressor (:func:`_feedback`).
-    feedback: FeedbackRun | None = None
-    stop_gap_k: float | None = None
-    #: A supply write ``supply_hold`` held back; the step tick retries it.
-    supply_held: bool = False
-    #: Until when (UTC) the learners freeze after ``supply_hold`` held a write.
-    held_until: datetime | None = None
-    #: ``supply_hold.ISSUE_COOLING`` is raised for this cooling episode.
-    cooling_asked: bool = False
-    #: The last Control pass on a flow set-point (:func:`_pass_record`); never persisted.
-    last_pass: draw_range.PassRecord | None = None
-    #: The duty last served, and the swap it read (:func:`flow_anchor.note`); never persisted.
-    served: flow_anchor.Served | None = None
-
-
 @dataclass(frozen=True)
 class ArbiterInputs:
     """One pass's read-only inputs from the coordinator (#1739).
@@ -435,16 +361,6 @@ class ArbiterInputs:
     draw: Any = None
 
 
-_STATES: WeakKeyDictionary[Any, ArbiterState] = WeakKeyDictionary()
-_OWN_MODES = frozenset((pump_mode.MODE_HEAT, pump_mode.MODE_DHW, pump_mode.MODE_HEAT_DHW))
-_SLOTS = ("mode", "dhw_setpoint", "space_setpoint", "silent")
-#: GCHV night-mode registers 518/519 as hour then minute per register (#1913).
-_NIGHT_KEYS = {
-    "night_start_hour": "start_hour",
-    "night_start_minute": "start_minute",
-    "night_end_hour": "end_hour",
-    "night_end_minute": "end_minute",
-}
 _NIGHT_SLOTS = tuple(_NIGHT_KEYS)
 #: The mode slot's writable domains; its third, ``sensor``, is read-only.
 _MODE_DOMAINS = frozenset(("select", "input_select"))
@@ -515,14 +431,6 @@ def _heat_ceiling_c(config: Any) -> float:
     return ceiling if ceiling > FLOW_GATE_C else FLOW_HEAT_C
 
 
-def state_for(coord: Any) -> ArbiterState:
-    held = _STATES.get(coord)
-    if held is None:
-        held = ArbiterState()
-        _STATES[coord] = held
-    return held
-
-
 def duty_mode(config: Any) -> str:
     return EntryConfig.from_mapping(config).pump_duty_mode
 
@@ -637,7 +545,8 @@ def _space_target(
 ) -> float | None:
     """The plan's own space set-point for ``duty``; see :func:`_flow_target`.
 
-    ``boosted``: a space boost or the global boost mode is live (:func:`_level_kw`).
+    ``boosted`` (:func:`_boost_live`): a water set-point maps the boost to a
+    level, an indoor one writes the action's set-point (D16-s1-03).
     """
     entity = _entities(inp.config)["space_setpoint"]
     if _flow_unit(inp.config):
@@ -660,7 +569,8 @@ def _space_target(
         entity, low,
     ):
         return None
-    return _bounded(inp, "space_setpoint", room)
+    lifted = finite_float((inp.action or {}).get("setpoint")) if boosted else None
+    return _bounded(inp, "space_setpoint", room if lifted is None else lifted)
 
 
 def _step_kw(result: Any, now: datetime) -> float | None:
@@ -851,8 +761,8 @@ def _full_draw_c(inp: ArbiterInputs, ceiling_c: float) -> float:
     above the water, so the pump may draw its top. A return target's
     controller is assumed to run harder the further the target sits above
     the measured return, so the ceiling commands the top only while the
-    return-side inlet (:func:`_flow_inlet_c`) reads at least
-    ``thermal_model.FLOW_MIN_LIFT_K`` below it. With less headroom, or no
+    return-side inlet (:func:`_flow_inlet_c`) reads at least the floor's
+    lift (:func:`_floor_lift_k`) below it. With less headroom, or no
     such reading, no writable set-point is known to command the top, and the
     answer is one lift above the ceiling: no write reaches it, so
     ``draw_range`` folds none of those draws as ceiling evidence, as a
@@ -861,9 +771,14 @@ def _full_draw_c(inp: ArbiterInputs, ceiling_c: float) -> float:
     """
     if not _return_unit(inp.config):
         return ceiling_c
-    inlet = _flow_inlet_c(inp)
-    headroom = inlet is not None and ceiling_c - inlet >= FLOW_MIN_LIFT_K
-    return ceiling_c if headroom else ceiling_c + FLOW_MIN_LIFT_K
+    inlet, lift = _flow_inlet_c(inp), _floor_lift_k(inp)
+    headroom = inlet is not None and ceiling_c - inlet >= lift
+    return ceiling_c if headroom else ceiling_c + lift
+
+
+def _floor_lift_k(inp: ArbiterInputs) -> float:
+    """The floor write's lift, which the full-draw set-point reads too (class P3)."""
+    return start_flow_min_lift_k(inp.config, getattr(inp.state, "space_start_hysteresis_k", None))
 
 
 def _or_hold(floor_c: float | None, config: Any) -> float:
@@ -978,7 +893,7 @@ def _map_inputs(
     anchor = live if settle is None else settle.anchor_c(
         live, _flow_inlet_c(inp, flow_anchor.SPACE_SIDE_KEYS), now, FEEDBACK_START_HOLD, timedelta(minutes=LEASE_MINUTES))
     floor_c = min(_or_hold(modulation_floor_flow_c(
-        c, _gate_c(inp), start_flow_min_lift_k(inp.config, getattr(inp.state, "space_start_hysteresis_k", None)),
+        c, _gate_c(inp), _floor_lift_k(inp),
     ), inp.config) for c in (live, anchor))
     return MapInputs(_level_kw(inp, now, boost_c is not None), p_min, p_max, heat_c, floor_c, boost_c is not None)
 
@@ -1015,8 +930,8 @@ def _feedback(held: ArbiterState, inp: ArbiterInputs, now: datetime, base: float
     the deadband instead of re-anchored to the rising inlet, and stays
     within :func:`_feedback_bounds`. A run's first
     :data:`FEEDBACK_START_HOLD` writes ``base``, so its first write is
-    today's. Any other pass, a stopped compressor or a missing inlet resets
-    the run.
+    today's. A stop on a qualifying pass keeps the run (:func:`_kept`); any
+    other pass, a longer stop or a missing inlet resets it.
     """
     inlet = _flow_inlet_c(inp) if on else None
     if base is None or inlet is None:
@@ -1026,18 +941,14 @@ def _feedback(held: ArbiterState, inp: ArbiterInputs, now: datetime, base: float
     rec = held.feedback
     if rec is not None and utc_elapsed_seconds(now, rec.seen) > FEEDBACK_WINDOW.total_seconds():
         rec = None  # passes that skipped the loop: a cooling or switched-off pump
-    if power is None or power < _ran_kw(inp):
+    stopped = power is not None and power < _ran_kw(inp)
+    if power is None or (stopped and not _kept(rec, now)):
         if rec is not None and rec.running:
             _note_stop(held, rec, inlet, base)
         held.feedback = FeedbackRun(now, base, now)
         return base
-    if rec is None:
-        rec = held.feedback = FeedbackRun(now, base, now)
-    rec.samples.append((now, power))
-    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():
-        rec.samples.popleft()
-    minutes = max(0.0, utc_elapsed_seconds(now, rec.seen)) / 60.0
-    rec.running, rec.seen = True, now
+    rec = held.feedback = rec or FeedbackRun(now, base, now)
+    minutes = _sampled(held, rec, now, None if stopped else power, inlet, base)
     if utc_elapsed_seconds(now, rec.start) < FEEDBACK_START_HOLD.total_seconds():
         rec.w_c, rec.sent_c = base, None
         return base
@@ -1048,6 +959,28 @@ def _feedback(held: ArbiterState, inp: ArbiterInputs, now: datetime, base: float
     return out
 
 
+def _sampled(held: ArbiterState, rec: FeedbackRun, now: datetime, power: float | None, inlet: float, base: float) -> float:
+    """Fold one pass into ``rec``'s window, a stopped one (``power`` None) as zero
+    draw, noting the stop once; the minutes since the last pass."""
+    if power is None and rec.running:
+        _note_stop(held, rec, inlet, base)
+        rec.stopped = now
+    elif power is not None:
+        rec.stopped = None
+    rec.samples.append((now, power or 0.0))
+    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():
+        rec.samples.popleft()
+    minutes = max(0.0, utc_elapsed_seconds(now, rec.seen)) / 60.0
+    rec.running, rec.seen = power is not None, now
+    return minutes
+
+
+def _kept(rec: FeedbackRun | None, now: datetime) -> bool:
+    """A stop keeps ``rec`` and its target for one window (D16-s2-04)."""
+    return rec is not None and (rec.running or rec.stopped is not None and (
+        utc_elapsed_seconds(now, rec.stopped) <= FEEDBACK_WINDOW.total_seconds()))
+
+
 def _nudged(rec: FeedbackRun, inp: ArbiterInputs, now: datetime, minutes: float) -> float:
     """``rec.w_c`` moved against the draw error, or held inside the deadband.
 
@@ -1274,25 +1207,26 @@ def desired(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) ->
     silent = _silent_target(coord, inp, now)
     duty = _disinfecting(inp, duty)
     mode = _mode_for(inp, duty)
-    space = _space_target(inp, result, now, duty, boosted=_boosted(coord, inp, now),  # indoor: maybe no coordinator
+    space = _space_target(inp, result, now, duty, boosted=_boost_live(coord, inp, now),  # indoor: maybe no coordinator
                           settle=_settle(state_for(coord) if _flow_unit(inp.config) else None, inp))
     if _flow_unit(inp.config):
         space = _feedback(state_for(coord), inp, now, space, _feedback_on(inp, duty, now, boost.held_for(coord)))
     if duty == "space" and mode != pump_mode.MODE_HEAT:
-        return PumpCommand(mode, _bounded(inp, "dhw_setpoint", DHW_GATE_C, rounding="down"), space, silent)
+        return PumpCommand(mode, _bounded(inp, "dhw_setpoint", _dhw_gate_c(inp), rounding="down"), space, silent)
     if duty == "dhw" and mode != pump_mode.MODE_DHW and not _flow_unit(inp.config):
         return PumpCommand(mode, dhw, None if space is None else _bounded(inp, "space_setpoint", 5.0, rounding="down"), silent)
     return PumpCommand(mode, dhw, space, silent)
 
 
-def _boosted(coord: Any, inp: ArbiterInputs, now: datetime) -> bool:
-    """A space boost or the global boost mode is live on a water set-point.
+def _boost_live(coord: Any, inp: ArbiterInputs, now: datetime) -> bool:
+    """A space boost (``coord`` may be ``None``) or the global boost mode is live."""
+    return inp.mode == MODE_BOOST or (
+        coord is not None and boost.held_for(coord).active(boost.CHANNEL_SPACE, now))
 
-    Read for a water set-point only: an indoor one maps no level, and a
-    caller may hand no coordinator for it.
-    """
-    return _flow_unit(inp.config) and (
-        inp.mode == MODE_BOOST or boost.held_for(coord).active(boost.CHANNEL_SPACE, now))
+
+def _boosted(coord: Any, inp: ArbiterInputs, now: datetime) -> bool:
+    """:func:`_boost_live` on a water set-point."""
+    return _flow_unit(inp.config) and _boost_live(coord, inp, now)
 
 
 def pass_origin(inp: ArbiterInputs, duty: str | None, boost_on: bool, run: FeedbackRun | None, now: datetime) -> str:
@@ -1637,7 +1571,7 @@ async def _write(
     entity = _slot_entity(inp.config, slot)
     state = inp.hass.states.get(entity) if entity else None
     recorded = held.written.get(slot)
-    if value is None or entity is None or state is None or (
+    if value is None or entity is None or not delivers_to(state) or (
         recorded and not _differs(slot, recorded[0], value)
     ):
         return True
@@ -1817,6 +1751,8 @@ async def _write_night_schedule(coord: Any, inp: ArbiterInputs, now: datetime) -
         "night_end_minute": end_m,
     }
     for slot in _NIGHT_SLOTS:
+        if slot not in held.written and slot not in held.night_before and (before := _observed(inp, slot)) is not None:
+            held.night_before[slot] = before  # the register's own value (D16-s3-01)
         await _write(coord, inp, slot, values[slot], now)
 
 
@@ -1850,6 +1786,15 @@ def _observe(held: ArbiterState, inp: ArbiterInputs, duty: str | None, now: date
     row["dhw_mode"] = row["dhw_mode"] or mode == pump_mode.MODE_DHW
 
 
+def _dhw_gate_c(inp: ArbiterInputs) -> float:
+    """The tank set-point a space step with no Heating option writes, °C: no
+    hotter than the tank plus its read start hysteresis, so a cold tank is not
+    asked to charge (D16-s1-02); :data:`DHW_GATE_C` with no tank reading."""
+    tank = finite_float(getattr(inp.state, "dhw_temperature", None))
+    hysteresis = finite_float(getattr(inp.state, "dhw_start_hysteresis_k", None)) or 0.0
+    return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)
+
+
 def _dhw_start_below_c(inp: ArbiterInputs) -> float | None:
     """The tank temperature below which the pump starts this step's charge, °C.
 
@@ -1925,6 +1870,7 @@ async def _lead_mode(coord: Any, on: bool) -> None:
     set-points the pump reports while off are its own, and the pass after
     the switch-on compares and writes them as before. A failed write is
     logged by :func:`_write` and holds nothing: the switch follows at once.
+    A mode the select reads unlike the record is written again.
     """
     now, held = dt_util.now(), state_for(coord)
     if not on or duty_mode(coord.arbiter_inputs().config) != DUTY_CONTROL:
@@ -1935,6 +1881,10 @@ async def _lead_mode(coord: Any, on: bool) -> None:
         if inp.entry_released or inp.mode == MODE_OFF or not _pump_off(inp, held):
             return
         duty = _step_duty(coord, held, inp, now)
+        # A select moved while off drops the record; an unreadable one keeps it (D16-s2-03).
+        observed, recorded = _observed(inp, "mode"), held.written.get("mode")
+        if observed is not None and recorded is not None and _differs("mode", observed, recorded[0]):
+            del held.written["mode"]
         await _write(coord, inp, "mode", _mode_for(inp, _served(coord, inp, duty, now)), now)
 
 
@@ -2023,14 +1973,35 @@ def step_supply(inp: ArbiterInputs, boosts: Any, now: datetime) -> bool | None:
     coordinator's ``boost.BoostState``) is on, as ``boost.overlay`` makes the
     action the cycle writes.
     """
-    if inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.plan_stale or inp.plan is None:
-        return None
-    if (inp.action or {}).get("mode") == "system_identification":
+    if not _plan_speaks(inp):
         return None
     if boosts.active(boost.CHANNEL_SPACE, now) or boosts.active(boost.CHANNEL_DHW, now):
         return True
+    i = _covering_step(inp, now)
+    return None if i is None else plan_step_runs(inp.plan, i)
+
+
+def _covering_step(inp: ArbiterInputs, now: datetime) -> int | None:
+    """The plan step covering ``now``, or ``None`` outside the plan or past its power schedule."""
     i = plan_step_index(inp.plan, now)
-    return None if i is None or i >= len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)
+    return None if i is None or i >= len(inp.plan.power_schedule or ()) else i
+
+
+def step_gate(inp: ArbiterInputs, now: datetime) -> bool:
+    """The one gate of the step tick's halves: :func:`_plan_speaks` on a step :func:`_covering_step` reads."""
+    return _plan_speaks(inp) and _covering_step(inp, now) is not None
+
+
+def _plan_speaks(inp: ArbiterInputs) -> bool:
+    """Auto or Economy on a fresh plan, no experiment's override."""
+    if inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.plan_stale or inp.plan is None:
+        return False
+    return (inp.action or {}).get("mode") != "system_identification"
+
+
+def stamp_step(held: ArbiterState, now: datetime) -> None:
+    """The one cut stamps the step covering ``now``."""
+    held.step_cut = plan_step_start(now)
 
 
 def cycle_supply(inp: ArbiterInputs, boosts: Any, on: bool, now: datetime | None = None) -> bool:
@@ -2059,10 +2030,17 @@ class SupplyWiring:
     inputs: Callable[[], ArbiterInputs]
     boosts: Any
     write: Callable[[bool], Awaitable[None]]
+    #: Cut the action again for the step covering now, its boost overlay
+    #: re-applied; called only where :func:`step_gate` holds.
+    recut: Callable[[], None] = lambda: None
+    #: The step-derived writers' one tail; returns whether a writer's rate
+    #: limit refused a target that differs from its record.
+    tail: Callable[..., Awaitable[bool]] | None = None
 
 
 def note_supply(held: ArbiterState, wiring: SupplyWiring, on: bool, now: datetime | None = None) -> None:
-    """Record the cycle's supply command for its step; arm the step tick once.
+    """Record the cycle's supply command for its step; arm the step tick once,
+    on every install: its step half needs no supply switch.
 
     ``wiring.write`` is the coordinator's gated switch write, the cycle's
     own, so the tick passes the same cut-off hold and blocked-mode skip.
@@ -2070,9 +2048,7 @@ def note_supply(held: ArbiterState, wiring: SupplyWiring, on: bool, now: datetim
     held.supply = (plan_step_start(now or dt_util.now()), on)
     if held.supply_unsub is not None:
         return
-    inp = wiring.inputs()
-    if not EntryConfig.from_mapping(inp.config).heat_pump_switch_entity:
-        return
+    inp, held.wiring = wiring.inputs(), wiring
 
     async def _tick(_now: Any = None) -> None:
         await supply_tick(held, wiring)
@@ -2081,7 +2057,9 @@ def note_supply(held: ArbiterState, wiring: SupplyWiring, on: bool, now: datetim
 
 
 async def supply_tick(held: ArbiterState, wiring: SupplyWiring, now: datetime | None = None) -> None:
-    """At a step boundary, write the supply where the plan's command changes.
+    """At a step boundary, the step half (:func:`_step_writes`, every install, a
+    new step or a pending target), then the supply half (a switch configured).
+    A tick that finds a tail holding the lock returns, so ticks never queue.
 
     The cycle writes once per interval: without this a step change reached
     the pump up to one interval late, and a step's duty verdict hung on the
@@ -2090,7 +2068,18 @@ async def supply_tick(held: ArbiterState, wiring: SupplyWiring, now: datetime |
     cut-off holds until the next cycle, as ``early_cutoff`` documents.
     """
     now = now or dt_util.now()
+    if held.tail_lock.locked():
+        return  # the cycle's tail runs: the next minute decides again
     step = plan_step_start(now)
+    if held.step_cut != step or held.step_pending:
+        async with held.tail_lock:
+            await _step_writes(held, wiring, now)
+    if EntryConfig.from_mapping(wiring.inputs().config).heat_pump_switch_entity:
+        await _supply_half(held, wiring, step, now)
+
+
+async def _supply_half(held: ArbiterState, wiring: SupplyWiring, step: datetime, now: datetime) -> None:
+    """Write the supply where the plan's command for ``step`` changes, or retry a held write."""
     retry = held.supply_held or held.cooling_asked
     if held.supply is None or (held.supply[0] == step and not retry):
         return
@@ -2106,6 +2095,32 @@ async def supply_tick(held: ArbiterState, wiring: SupplyWiring, now: datetime |
         await wiring.write(on)
 
 
+async def _step_writes(held: ArbiterState, wiring: SupplyWiring, now: datetime, **tail: Any) -> bool:
+    """Under ``tail_lock``: where :func:`step_gate` holds, re-cut a new step's
+    action and run the tail; stamp the step either way. False where the gate
+    (a mode, a stale plan, an experiment, a released entry) refused: Off and a
+    stale plan are the release's (D16-s2-01, D16-s2-02)."""
+    step, inp = plan_step_start(now), wiring.inputs()
+    run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None
+    if run is not None and held.step_cut != step:
+        wiring.recut()
+    held.step_cut, held.step_pending = step, bool(run is not None and await run(**tail))
+    return run is not None
+
+
+async def step_transition(
+    held: ArbiterState, publish: Callable[[], Awaitable[None]], reason: str, now: datetime | None = None,
+) -> None:
+    """A transition between ticks (the peak guard's): at a step the tick has not
+    reached, its re-cut and tail under ``reason`` (class N-stale-step-actuation);
+    else ``publish``."""
+    now = now or dt_util.now()
+    async with held.tail_lock:
+        if held.wiring is None or held.step_cut == plan_step_start(now) \
+                or not await _step_writes(held, held.wiring, now, reason=reason):
+            await publish()
+
+
 def _action_supply(inp: ArbiterInputs) -> bool | None:
     """The action's supply where the cycle would write it in a plan mode, or ``None``.
 
@@ -2170,7 +2185,8 @@ def baseline_row(coord: Any, inp: ArbiterInputs, now: datetime) -> PumpCommand:
 
 
 async def _release_row(_hass: Any, entry: Any, _config: Any, reason: str) -> bool:
-    """The off restore of :data:`ROW`: write the baseline row; True once every slot took it.
+    """The off restore of :data:`ROW`: write the baseline row, then each GCHV
+    night register's own value (``night_before``); True once every slot took it.
 
     While the power switch reads off the pump takes no write
     (:func:`_pump_off`), so the row stays owed and the next cycle tries
@@ -2186,6 +2202,10 @@ async def _release_row(_hass: Any, entry: Any, _config: Any, reason: str) -> boo
         return False
     if not await _command(coord, inp, baseline_row(coord, inp, now), now, release=True):
         return False
+    for slot, before in list(held.night_before.items()):
+        if not await _write(coord, inp, slot, before, now, release=True):
+            return False
+        del held.night_before[slot]
     for record in (held.written, held.misses, held.retry):
         for slot in [s for s in record if s != "space_setpoint"]:
             del record[slot]
@@ -2225,64 +2245,19 @@ def _listen(coord: Any) -> None:
     duty_switch.attach(duty_switch.record_for(coord))
 
 
-def _store(coord: Any) -> QuarantiningStore[dict[str, Any]]:
-    return QuarantiningStore(
-        coord.hass,
-        _STORE_VERSION,
-        f"{DOMAIN}_{coord.entry.entry_id}_pump_duty",
-        naive_zone=dt_util.DEFAULT_TIME_ZONE,  # _load's zone
-    )
+
+def _store(coord: Any) -> Any:
+    """The coordinator's record store (:func:`~.arbiter_record.store_of`)."""
+    return store_of(coord.hass, coord.entry.entry_id)
 
 
 async def _persist(coord: Any) -> None:
-    held = state_for(coord)
-    payload = {
-        "written": {k: [v, at.isoformat()] for k, (v, at) in held.written.items()},
-        "dropped": dict(held.dropped),
-    }
-    try:
-        await _store(coord).async_save(payload)
-    except Exception as err:  # noqa: BLE001
-        _LOGGER.debug("Could not persist the pump duty record: %s", err)
+    await arbiter_record.persist_record(state_for(coord), _store(coord))
 
 
 async def _load(coord: Any) -> None:
-    """Restore the ownership record once, so a restart keeps what it wrote."""
-    held = state_for(coord)
-    if held.loaded:
-        return
-    held.loaded = True
-    raw = await load_mapping(_store(coord), "the pump duty record")
-    if raw is None:
-        return
-    if raw.get("manual"):
-        issues.clear_issue(coord.hass, ISSUE_MANUAL)
-    written = raw.get("written")
-    for slot, pair in written.items() if isinstance(written, dict) else ():
-        try:
-            value, at = pair[0], stored_instant(pair[1], dt_util.DEFAULT_TIME_ZONE)
-        except (TypeError, KeyError, IndexError):
-            continue
-        if at is not None and _writable(slot, value):
-            held.written[slot] = (value, at)
-    dropped = raw.get("dropped")
-    held.dropped = {k: v for k, v in dropped.items() if _writable(k, v)} if isinstance(dropped, dict) else {}
-
-
-def _writable(slot: str, value: Any) -> bool:
-    """Whether ``value`` is one the arbiter could have written to ``slot``.
-
-    A restored record is compared and rewritten on every pass, so one of any
-    other shape raised there on every cycle (D1-s3-03).
-    """
-    if slot == "mode":
-        return isinstance(value, str) and value in _OWN_MODES
-    if slot == "silent":
-        return value is True or value is False
-    if slot in _NIGHT_KEYS:
-        return isinstance(value, int) and not isinstance(value, bool)
-    return slot in _SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)
-
+    """Restore the coordinator's record once (:func:`~.arbiter_record.load_record`)."""
+    await arbiter_record.load_record(state_for(coord), lambda: _store(coord), coord.hass)
 
 boost.bind_cold_lease(block_cold_lease)
 
diff --git a/custom_components/heatpump_optimizer/setpoint_check.py b/custom_components/heatpump_optimizer/setpoint_check.py
index 108b478f43..6987b420ee 100644
--- a/custom_components/heatpump_optimizer/setpoint_check.py
+++ b/custom_components/heatpump_optimizer/setpoint_check.py
@@ -15,7 +15,6 @@ from .entry_config import EntryConfig
 from .issues import clear_issue, set_issue
 from .inputs import (
     read_temperature_delta_k,
-    quantise_setpoint_c,
     read_setpoint,
     setpoint_and_unit,
     setpoint_grid,
@@ -166,7 +165,10 @@ def _dhw(hass: Any, config: dict[str, Any], params: Any, gated: Any = None) -> N
     # (``dhw_hard_max_temp``, rounded down), the ceiling the arbiter bounds
     # its own write by: a Fix above it would be written back below the floor
     # at the arbiter's next step and the notice stand for good.
-    on_step_c = quantise_setpoint_c(hass, entity_id, floor, rounding="up", hi_c=params.dhw_hard_max_temp)
+    # The entity's own grid bounds it too, the one the arbiter writes by, so a
+    # tank capped under the floor is asked for its maximum (D12-s3-02).
+    grid = setpoint_grid(hass, entity_id)
+    on_step_c = floor if grid is None else grid.bounded(floor, rounding="up", hi=params.dhw_hard_max_temp)
     # A reading that is the pump-duty arbiter's own write is a step decision,
     # not a set-point below the disinfection floor: the arbiter writes the
     # cycle's temperature itself on a cycle step (``pump_arbiter.dhw_gated``).
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 46fbd27dff..b89adfcb43 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -550,7 +550,7 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
     "pump_duty": {
         "written/mode/0": _TEXT, "written/dhw_setpoint/0": _R, "written/space_setpoint/0": _R,
         # The silent switch (#1911) and the GCHV night-mode registers (#1913)
-        # are held slots on the same record (``pump_arbiter._writable``).
+        # are held slots on the same record (``arbiter_record.writable``).
         "written/silent/0": _FLAG,
         # A loop move's dropped space write (``pump_arbiter._note_sent``).
         "dropped/space_setpoint": _R,
@@ -560,6 +560,10 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
             "mode", "dhw_setpoint", "space_setpoint", "silent",
             "night_start_hour", "night_start_minute", "night_end_hour", "night_end_minute",
         )},
+        # Each night register's reading before the first write, the off
+        # restore's baseline for it (D16-s3-01).
+        **{f"night_before/night_{e}_hour": Domain("int", 0, 23) for e in ("start", "end")},
+        **{f"night_before/night_{e}_minute": Domain("int", 0, 59) for e in ("start", "end")},
     },
     # duty_switch.py: per direction the decayed counts, latch, off times and tallies.
     "duty_switch": {
diff --git a/dev/audit/harnesses/r11_actuation_lost_writes.py b/dev/audit/harnesses/r11_actuation_lost_writes.py
new file mode 100644
index 0000000000..4bab6a1d20
--- /dev/null
+++ b/dev/audit/harnesses/r11_actuation_lost_writes.py
@@ -0,0 +1,140 @@
+#!/usr/bin/env python3
+"""Lost writes: a command booked as made while Home Assistant skipped it (class P11).
+
+WHY IT EXISTS. Round 11's P11 probe (`dev/audit/rounds/round11/sweep/P11/D14/sweep-P11/p11_probes.py`)
+drives each step-derived writer at an unavailable target, then at the same target available again,
+and counts a command the writer booked as made that never reached the entity and was not sent again.
+Its pump arm names `_async_set_pump`, which R11-SEAM-actuation-release moved to
+`circulation.command`, and its valve arm sets `_valve_commanded_target`, which that group replaced by
+`mixing_valve.ValveTarget`; so at main the probe raises before its valve arm. This is the port, each
+arm driving the writer main has, with the same double and the same null.
+
+    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r11_actuation_lost_writes.py [--double fake]
+
+`--double ha` (default) skips a call to an unavailable entity, as Home Assistant's entity service call
+does (`homeassistant/helpers/service.py` `entity_service_call`); `--double fake` lands every call, as
+`tests/harness.py`'s `FakeServices` did, the null: no command can be lost, so every arm reads 0.
+Each arm prints `RESULT <arm>_lost_command=<0|1>`; the exit status is the sum.
+"""
+from __future__ import annotations
+
+import argparse
+import asyncio
+from datetime import timedelta
+from types import SimpleNamespace
+
+from homeassistant.util import dt as dt_util
+
+from custom_components.heatpump_optimizer import circulation, mixing_valve
+from custom_components.heatpump_optimizer import coordinator as co_mod
+from custom_components.heatpump_optimizer.freq_control import FrequencyWatchdog
+
+
+class States:
+    def __init__(self):
+        self.s = {}
+
+    def get(self, eid):
+        v = self.s.get(eid)
+        return None if v is None else SimpleNamespace(state=v, attributes={})
+
+
+class Services:
+    """Home Assistant's entity-service skip (``ha``) or a double that lands every call."""
+
+    def __init__(self, states, ha=True):
+        self.states, self.ha, self.landed = states, ha, []
+
+    async def async_call(self, domain, service, data, blocking=False, **_):
+        st = self.states.get(data.get("entity_id"))
+        if self.ha and st is not None and st.state == "unavailable":
+            return None
+        self.landed.append((domain, service, dict(data)))
+        return None
+
+
+def _hass(ha):
+    states = States()
+    return SimpleNamespace(states=states, services=Services(states, ha))
+
+
+class _Entry:
+    """A weak-referenceable config entry: ``circulation`` keys its record on it."""
+
+
+async def arm_set_pump(ha):
+    hass, entry, eid = _hass(ha), _Entry(), "switch.vvc_pump"
+    config = {"vvc_pump_entity": eid}
+    hass.states.s[eid] = "unavailable"
+    await circulation.command(hass, entry, config, circulation.DHW, True, "probe cycle 1")
+    hass.states.s[eid] = "off"
+    await circulation.command(hass, entry, config, circulation.DHW, True, "probe cycle 2")
+    return 0 if any(s == "turn_on" for _d, s, _x in hass.services.landed) else 1
+
+
+def _bare(cls, ha):
+    c = cls.__new__(cls)
+    c.hass, c.entry, c._mode = _hass(ha), _Entry(), "auto"
+    c._plan_is_stale = lambda: False
+    return c
+
+
+async def _armed(*_a, **_k):
+    return True
+
+
+async def arm_frequency(ha):
+    c, eid = _bare(co_mod.HeatPumpOptimizerCoordinator, ha), "number.compressor_hz"
+    c._ctx = SimpleNamespace(_config=SimpleNamespace(compressor_freq_entity=eid))
+    c._freq_mode = lambda: co_mod.FREQ_MODE_CONTROL
+    c._freq_entity_reading = lambda: (None, 20.0, 90.0, "probe")
+    c._freq_map = SimpleNamespace(recommend=lambda *_: 55.0)
+    c._commanded_power = lambda: 3.0
+    c._freq_last_write, c._freq_watchdog = None, FrequencyWatchdog()
+    t0, orig_now, orig_arm = dt_util.now(), dt_util.now, co_mod.off_restore.async_arm
+    c.hass.states.s[eid] = "unavailable"
+    try:
+        co_mod.off_restore.async_arm = _armed
+        dt_util.now = lambda *_a, **_k: t0
+        await c._command_frequency()
+        c.hass.states.s[eid] = "40.0"
+        dt_util.now = lambda *_a, **_k: t0 + timedelta(minutes=30)
+        await c._command_frequency()
+    finally:
+        dt_util.now, co_mod.off_restore.async_arm = orig_now, orig_arm
+    return 0 if any(d[2].get("value") == 55.0 for d in c.hass.services.landed) else 1
+
+
+async def arm_valve(ha):
+    c, eid = _bare(co_mod.HeatPumpOptimizerCoordinator, ha), "number.valve_target"
+    params = SimpleNamespace(mixing_valve_mode=mixing_valve.MODE_SMART_WRITE, mixing_valve_target=21.0,
+                             comfort_ceiling=22.0, two_zone_enabled=False)
+    cfg = SimpleNamespace(mixing_valve_write_entity=eid, mixing_valve_write_target_kind="indoor")
+    c._ctx = SimpleNamespace(_thermal_params=params, _config=cfg)
+    c._current_action, c._valve_target = None, mixing_valve.ValveTarget(0.1)
+    orig_arm = co_mod.off_restore.async_arm
+    c.hass.states.s[eid] = "unavailable"
+    try:
+        co_mod.off_restore.async_arm = _armed
+        await c._command_valve_target()
+        c.hass.states.s[eid] = "20.0"
+        await c._command_valve_target()
+    finally:
+        co_mod.off_restore.async_arm = orig_arm
+    return 0 if any(d[2].get("entity_id") == eid for d in c.hass.services.landed) else 1
+
+
+def main():
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--double", choices=["ha", "fake"], default="ha")
+    a = ap.parse_args()
+    lost = 0
+    for name, arm in (("set_pump", arm_set_pump), ("frequency", arm_frequency), ("valve", arm_valve)):
+        n = asyncio.run(arm(a.double == "ha"))
+        lost += n
+        print(f"RESULT {name}_lost_command={n} (double={a.double})")
+    raise SystemExit(lost)
+
+
+if __name__ == "__main__":
+    main()
diff --git a/dev/audit/harnesses/r11_actuation_ported.py b/dev/audit/harnesses/r11_actuation_ported.py
new file mode 100644
index 0000000000..05fa88aa42
--- /dev/null
+++ b/dev/audit/harnesses/r11_actuation_ported.py
@@ -0,0 +1,134 @@
+#!/usr/bin/env python3
+"""Run a round-11 D16-s2 or D16-s3 m6 finder script, ported to the step tail where the tree has one.
+
+WHY IT EXISTS. `dev/audit/rounds/round11/D16/s2/rig.py` re-implements the cycle's write tail and the
+one-minute tick by name: the cycle calls `_apply_action`, `_command_frequency` and `_async_drive_pumps`,
+the solve's valve write follows the adoption, and the tick builds a `SupplyWiring` of three fields.
+R11-SEAM-actuation-writes folds those into one tail (`_async_step_tail`, run under the arbiter's
+`tail_lock` by the cycle and by the tick), moves the publish out of `_apply_action` into it, cuts the
+action through `_cut_action` and keeps the tick's wiring on `ArbiterState.wiring`. On that tree the
+rig as written skips the publish and the tick's step half, so its stale shares read the rig, not the
+tree. This launcher loads the finder's rig and, only where the coordinator has `_async_step_tail`,
+replaces its adoption, cycle tail and tick with production's own calls; at a tree without it (the base)
+the rig runs unchanged, so one command measures both ends. The finder's scripts are not edited:
+they `import rig`, which resolves to the module placed in `sys.modules` here.
+
+`dev/audit/rounds/round11/D16/s3/m6_restore.py` drives the cycle the same way (its module-level `cycle`
+calls `_apply_action` and each writer by name, then the follower); for it, `cycle` is replaced by
+production's order where the tree has the step tail: the follower's switch read, `_apply_action`, then
+`_async_step_tail` under the lock, which carries the publish, the follower and the writers.
+
+    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r11_actuation_ported.py <script.py> [args...]
+
+e.g. `... r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/timing.py`. Prints `PORTED rig: step tail`
+or `PORTED rig: unchanged (no step tail)` first, then the script's own output. `--no-switch` (before the
+script) drops `heat_pump_switch_entity` from the rig's configuration: the install with no supply switch,
+on which the step half must still run and the switch is never written.
+"""
+from __future__ import annotations
+
+import os
+import runpy
+import sys
+
+RIG_DIR = os.path.join("dev", "audit", "rounds", "round11", "D16", "s2")
+
+
+def _port(rig):
+    from homeassistant.util import dt as dt_util
+
+    from heatpump_optimizer import coordinator as co_mod, pump_arbiter
+    from heatpump_optimizer.optimizer import HeatPumpOptimizer
+    from heatpump_optimizer.thermal_model import ThermalModel
+
+    if not hasattr(co_mod.HeatPumpOptimizerCoordinator, "_async_step_tail"):
+        return "unchanged (no step tail)"
+
+    def adopt(self, result):
+        c = self.coord
+        c._optimization_result = result
+        c._last_optimization = dt_util.now()
+        c._cut_action(HeatPumpOptimizer(ThermalModel(c._ctx._thermal_params), c._ctx._opt_config))
+
+    async def _cycle_writes(self):
+        c = self.coord
+        c._overlay_boost()
+        await c._apply_action()
+        async with pump_arbiter.state_for(c).tail_lock:
+            await c._async_step_tail()
+
+    def cycle(self, result=None, write_delay_s=0):
+        self.run(self.coord._update_current_state())
+        if result is not None:
+            self.adopt(result)
+        if write_delay_s:
+            self.at(self.now + rig.timedelta(seconds=write_delay_s))
+        self.run(self._cycle_writes())
+
+    def tick(self):
+        c = self.coord
+        self.run(pump_arbiter.apply(c, dt_util.now()))
+        held = pump_arbiter.state_for(c)
+        if held.supply is not None:  # armed by the cycle's note_supply, as production arms it
+            self.run(pump_arbiter.supply_tick(held, held.wiring, dt_util.now()))
+
+    rig.Sim.adopt, rig.Sim._cycle_writes, rig.Sim.cycle, rig.Sim.tick = adopt, _cycle_writes, cycle, tick
+    return "step tail"
+
+
+def _no_switch(rig):
+    config = rig.config
+
+    def without(**extra):
+        cfg = config(**extra)
+        cfg.pop("heat_pump_switch_entity", None)
+        return cfg
+
+    rig.config = without
+
+
+def _m6(script, args):
+    """Load m6_restore.py as a module, port its ``cycle`` where the tree has a step tail, run its main."""
+    import importlib.util
+
+    spec = importlib.util.spec_from_file_location("m6_restore", script)
+    m6 = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(m6)
+    from heatpump_optimizer import coordinator as co_mod, pump_arbiter
+
+    if not hasattr(co_mod.HeatPumpOptimizerCoordinator, "_async_step_tail"):
+        print("PORTED m6: unchanged (no step tail)", flush=True)
+    else:
+        async def cycle(c, minute, post=False):
+            m6.dt_util.freeze(m6.T0 + m6.timedelta(minutes=minute))
+            c._last_optimization = m6.T0 + m6.timedelta(minutes=minute)
+            if post:
+                c._legionella.disinfect.observe(m6.InputReader(c.hass, dict(c.entry.data)))
+            await c._apply_action()
+            async with pump_arbiter.state_for(c).tail_lock:
+                await c._async_step_tail()
+
+        m6.cycle = cycle
+        print("PORTED m6: step tail", flush=True)
+    sys.argv = [script, *args]
+    m6.main()
+
+
+def main():
+    argv = sys.argv[1:]
+    if os.path.basename(argv[0]) == "m6_restore.py":
+        return _m6(argv[0], argv[1:])
+    no_switch = argv[:1] == ["--no-switch"]
+    script, args = argv[no_switch], argv[no_switch + 1:]
+    sys.path.insert(0, os.path.abspath(RIG_DIR))
+    import rig  # noqa: E402  the finder's rig, which imports the package itself
+
+    if no_switch:
+        _no_switch(rig)
+    print(f"PORTED rig: {_port(rig)}{' (no switch)' if no_switch else ''}", flush=True)
+    sys.argv = [script, *args]
+    runpy.run_path(script, run_name="__main__")
+
+
+if __name__ == "__main__":
+    main()
diff --git a/dev/audit/harnesses/r11_full_draw_lift.py b/dev/audit/harnesses/r11_full_draw_lift.py
new file mode 100644
index 0000000000..fb7710cbcb
--- /dev/null
+++ b/dev/audit/harnesses/r11_full_draw_lift.py
@@ -0,0 +1,61 @@
+"""Port of round 11's P3 sweep probe (dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/probe_full_draw.py),
+its inputs given the ``state`` field ``ArbiterInputs`` carries, which ``_full_draw_c`` now reads through
+``_floor_lift_k``; nothing else differs.
+
+  PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r11_full_draw_lift.py [--null | --fixed]
+
+P3 probe: pump_arbiter._full_draw_c keys its headroom on the rated lift
+(thermal_model.FLOW_MIN_LIFT_K, 5 K) while the floor write keys on the
+configured one (start_flow_min_lift_k). On a return target, a set-point the
+arbiter writes for the plan's FLOOR level is then the one FlowCommand.ceiling_c
+tells draw_range commands the pump's MAXIMUM draw.
+
+Grid: configured lift 0.5-15 K (the options range), ceiling 45 C, gate 20 C,
+inlet 25-44 C; planned level = p_min of a 1.0-4.0 kW band. A cell contradicts
+when the floor set-point sits above the ceiling (so the floor-level write is
+the ceiling) and _full_draw_c(ceiling) still calls that ceiling the full draw.
+Exit 1 when any cell off the default lift contradicts.
+  --null     configured lift fixed at the rated 5 K (expected 0)
+  --fixed    counterfactual: _full_draw_c keyed on start_flow_min_lift_k (expected 0)
+"""
+from __future__ import annotations
+
+import sys
+from types import SimpleNamespace
+
+from custom_components.heatpump_optimizer import pump_arbiter as pa
+from custom_components.heatpump_optimizer import thermal_model as tm
+
+CEIL, GATE, PMIN, PMAX = 45.0, 20.0, 1.0, 4.0
+FIXED = False
+
+
+def contradicts(lift: float, inlet: float) -> bool:
+    cfg = {"flow_min_lift_k": lift}
+    floor_c = tm.modulation_floor_flow_c(inlet, GATE, tm.start_flow_min_lift_k(cfg))
+    write = tm.flow_setpoint_for_level(PMIN + 1e-9, PMIN, PMAX, CEIL, floor_c)
+    pa._return_unit = lambda _c: True
+    pa._flow_inlet_c = lambda _i: inlet
+    if FIXED:
+        pa.FLOW_MIN_LIFT_K = tm.start_flow_min_lift_k(cfg)
+    full = pa._full_draw_c(SimpleNamespace(config=cfg, state=None), CEIL)
+    return write >= full - 1e-9 and floor_c > CEIL + 1e-9
+
+
+def main(argv: list[str]) -> int:
+    global FIXED
+    FIXED = "--fixed" in argv
+    lifts = [5.0] if "--null" in argv else [x / 2 for x in range(1, 31)]
+    inlets = [25.0 + x / 2 for x in range(0, 39)]
+    hits = [(l, i) for l in lifts for i in inlets if contradicts(l, i)]
+    off_default = [(l, i) for l, i in hits if l != tm.FLOW_MIN_LIFT_K]
+    print(f"cells={len(lifts) * len(inlets)} contradictions={len(hits)} off_default_lift={len(off_default)}")
+    if hits:
+        print("lifts_contradicting=" + ",".join(f"{l:g}" for l in sorted({l for l, _ in hits})))
+        l, i = max(hits)
+        print(f"example lift={l:g} K inlet={i:g} C: floor-level write {CEIL:g} C is read as the full-draw set-point")
+    return 1 if off_default else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 1e8411b362..a8eced4991 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -310,7 +310,7 @@
   "source": "docs/architecture.md:The Home Assistant boundary",
   "claim": "the named modules are the complete set of module-level importers",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "named=['__init__.py', 'accuracy.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[]",
+  "result": "named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[]",
   "verdict": "true",
   "truth": "unnamed module-level importers: "
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index d54677e975..aa0ae821c5 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -38,7 +38,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C32 | `docs/architecture.md` | fewer than half of the modules import the `homeassistant` package at module level | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | sentence present=True, the module-level importers are fewer than half the package=True | **true** |  |
 | C33 | `docs/architecture.md` | the module map is the package's module list | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | missing=[], phantom=[] | **true** | 0 modules are absent from the map:  |
 | C34 | `docs/architecture.md:The Home Assistant boundary` | the boundary sentence names each module once, and only modules on disk | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named twice=[], not on disk=[] | **true** |  |
-| C35 | `docs/architecture.md:The Home Assistant boundary` | the named modules are the complete set of module-level importers | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named=['__init__.py', 'accuracy.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[] | **true** | unnamed module-level importers:  |
+| C35 | `docs/architecture.md:The Home Assistant boundary` | the named modules are the complete set of module-level importers | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'frontend.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[] | **true** | unnamed module-level importers:  |
 | C36 | `docs/architecture.md:The Home Assistant boundary` | everything outside the named set is free of homeassistant, so each module can be driven with no Home Assistant running | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 0 modules outside the named set import homeassistant at module level | **true** | modules outside the named set import homeassistant at module level and cannot be imported without it:  |
 | C37 | `docs/architecture.md:module map` | __init__.py -- the 15 services | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
 | C38 | `docs/architecture.md:module map` | services.yaml -- The 15 service definitions | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
diff --git a/dev/programme/delivery/3897.md b/dev/programme/delivery/3897.md
new file mode 100644
index 0000000000..9211482349
--- /dev/null
+++ b/dev/programme/delivery/3897.md
@@ -0,0 +1 @@
+- [#3897](https://github.com/tvofi/heatpump_optimizer/pull/3897) — **open**, R11-SEAM-actuation-writes: one step tick, grid- and delivery-checked actuator writes (R11-SEAM-actuation-writes)
diff --git a/docs/architecture.md b/docs/architecture.md
index c9441c3531..69105ba558 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -204,6 +204,8 @@ custom_components/heatpump_optimizer/
 │                         #   integration asks
 ├── pump_arbiter.py       # Opt-in: writes the pump's mode and set-points per
 │                         #   plan step, and stands down on a manual change
+├── arbiter_record.py     # The arbiter's held record per coordinator and
+│                         #   its store: what it wrote, reloaded on restart
 ├── flow_anchor.py        # The space flow floor's inlet: the sensors it reads,
 │                         #   and the space loop's own water for a settle span
 │                         #   after a hot-water -> space swap
@@ -307,7 +309,7 @@ custom_components/heatpump_optimizer/
 These modules import `homeassistant` at module level: `__init__`,
 `config_flow`, `coordinator`, `open_meteo`, `frontend`, the six entity
 platforms `sensor`, `binary_sensor`, `button`, `climate`, `switch`, `datetime`,
-and the supporting modules `accuracy`, `away`, `boost`, `circulation`, `currency`, `debugger`, `defrost`,
+and the supporting modules `accuracy`, `arbiter_record`, `away`, `boost`, `circulation`, `currency`, `debugger`, `defrost`,
 `dhw_learning`, `diagnostics`, `duty_switch`, `early_cutoff`, `entity`, `heat_curve`, `issues`, `legionella`, `notifier`, `number_restore`, `off_restore`, `pump_arbiter`, `repairs`, `room_record`, `running_signal`, `services`,
 `store`, `supply_hold`. One module outside that set touches it at all: `inputs`
 reaches for `homeassistant.util.dt` inside a function, as the fallback when no
diff --git a/tests/block_duty.py b/tests/block_duty.py
index 48e5f08010..95eb8a72c9 100644
--- a/tests/block_duty.py
+++ b/tests/block_duty.py
@@ -1228,6 +1228,14 @@ def hysteresis_checks() -> None:
     stray, bad_calls, sites = [], [], 0
     for path in sorted(root.glob("*.py")):
         tree = ast.parse(path.read_text(encoding="utf-8"))
+        # A module's own one-line reader of the lift (pump_arbiter._floor_lift_k, read by the floor write and
+        # the full-draw set-point alike, class P3) is the owner's call one level down: its body is only
+        # ``return start_flow_min_lift_k(...)``.
+        owners = {"start_flow_min_lift_k"} | {
+            f.name for f in tree.body if isinstance(f, ast.FunctionDef)
+            and [type(x) for x in f.body if not isinstance(x, ast.Expr)] == [ast.Return]
+            and isinstance(f.body[-1].value, ast.Call)
+            and getattr(f.body[-1].value.func, "id", None) == "start_flow_min_lift_k"}
         for node in ast.walk(tree):
             names = {getattr(node, "id", None), getattr(node, "attr", None)}
             if isinstance(node, (ast.Import, ast.ImportFrom)):
@@ -1244,7 +1252,7 @@ def hysteresis_checks() -> None:
                 (k.value for k in node.keywords if k.arg == "lift_k"), None)
             callee = None if not isinstance(third, ast.Call) else (
                 getattr(third.func, "id", None) or getattr(third.func, "attr", None))
-            if callee != "start_flow_min_lift_k":
+            if callee not in owners:
                 bad_calls.append((path.name, node.lineno))
     check("precondition: the census finds a call of modulation_floor_flow_c outside thermal_model",
           lambda: sites >= 1)
diff --git a/tests/case_closures.json b/tests/case_closures.json
index b80b16093f..2b6a7d70f0 100644
--- a/tests/case_closures.json
+++ b/tests/case_closures.json
@@ -1,5 +1,5 @@
 {"version": 1,
- "recorded_at": "f184477ba8280d0b18b2937533ee3e0c3b3d2905",
+ "recorded_at": "03bb4a5ade3491eec191e7bdad883dfd6ab12d2c",
  "files": [
   "blueprints/automation/notifications.yaml",
   "custom_components/heatpump_optimizer/__init__.py",
@@ -599,7 +599,14 @@
   "tools/replay/debug_replay.py",
   "tools/replay/export.py",
   "tools/replay/synthesize.py",
-  "tools/site/package-lock.json"
+  "tools/site/package-lock.json",
+  "custom_components/heatpump_optimizer/arbiter_record.py",
+  "custom_components/heatpump_optimizer/comfort_floor.py",
+  "custom_components/heatpump_optimizer/dhw_start.py",
+  "custom_components/heatpump_optimizer/flow_anchor.py",
+  "custom_components/heatpump_optimizer/flow_limit.py",
+  "custom_components/heatpump_optimizer/learning_freeze.py",
+  "tests/features_plan.py"
  ],
  "scripts": {
   "tests/entities.py": {
@@ -926,6 +933,13 @@
     "Room history and the identifiability report": {"files": [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 79, 80, 81, 82, 83, 84, 85, 86, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 111, 112, 114, 121, 127, 128, 132, 134, 135, 136, 138, 140, 141, 142, 143, 144, 145, 146, 147, 149, 151, 152, 153, 155, 156], "hash": "46d856d5b083dc65f60599963f041bfdc3937c35", "needs": ["#1067 W1067-G3 \u2014 a direct plant prices its flow-curve lift", "#1067 W1067-G5 \u2014 the disinfection switch, observe first", "#1067 W1067-G7b-1 \u2014 pre-filling options from a heat-pump device", "#1067 W1067-G7b-3 \u2014 the fuzzy fallback and its labelled corpus", "#1230 \u2014 _apply_dhw_min_run replays the whole horizon per weak slot", "#1329: the sysid arm/adopt gate opens on the plants the tree ships", "#1755 \u2014 the worker-fallback streak and cause are per entry, not per hass", "#1913 SW-4 \u2014 GCHV Modbus silent transport via night-mode 518/519", "#2255 \u2014 one cost source and a coverage-scaled open month", "#236/#237/#240 \u2014 the coordinator's lifecycle seam", "#3616 R11-OUTSIDE-ROOMS-P1: a room list read, summarised, kept out of input health", "#3616 R11-OUTSIDE-ROOMS-P2: a room short of its target lifts the solve's comfort floor", "#3616: a floor-return reading far above the room does not seed the slab", "#369/#370/#1738 \u2014 the duplication window can fire, and --record refuses a laundered regression", "#511 \u2014 the solve worker under Home Assistant's module naming", "#524 \u2014 an unpicklable solve RESULT must raise, never become the plan", "#525 \u2014 nothing blocking runs on Home Assistant's event loop", "#783 \u2014 in-process fallback is capped, not permanent", "3L-G5 \u2014 DHW set-point consistency (#408)", "A factory reset returns settings, learners or both to their defaults", "A zone-sensor swap and the reset action void the heat-loss learners", "Active system identification (item 18)", "Actuation routing: every accepted domain reaches its consumer (#1526)", "Capacity tariff (item 8)", "DHW refill coil in the wood tank (v3.15.1)", "Economy mode (audit item 4)", "Input staleness watchdog (item 12)", "Lower floor temperature sensor (item 30)", "N-service-clamp/P1 \u2014 the manual plan's expiry clamps to its window and a store sample count loads bounded (D1-s2-54, D1-s2-03)", "One bounded Newton step behind both heat-loss learners (#193 S7)", "P1/P2 \u2014 a stored instant loads aware, or not at all (D1-s1-01, D1-s3-01, D1-s1-02, D1-s3-05)", "P1/P2 \u2014 the pump-duty arbiter's record, unload and mode route, and the frequency map (D1-s3-02, D1-s3-03, D12-s2-02, D1-s3-06)", "P1/P2/N-min-gap \u2014 the defrost, price-shape and peak stores and the feed parsers (D1-s4-01, D1-s4-03, D1-s5-02, D1-s5-03, D1-s5-04)", "P5 \u2014 sysid stands down on the learner freeze, and names every refusal (#1523, #1525)", "R10 N-staleness: the age limit keyed on how a source reports (D14-s3-02)", "R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store", "R10-DEMAND-OVERBOOK: the unsensed slab advances by metered heat (#2499)", "R10-DRAW-MAP-EVIDENCE part A: map rows and the learner exclusion", "R10-DUTY-SWITCH-PLANNER-PRICE: the planner prices a duty switch that stops the compressor (pull request 3420, Bankaifan)", "R10-GENERIC-HEAT-CURVE \u2014 the displace through a number entity, kind offset", "R10-GENERIC-HEAT-CURVE-PERSISTENT \u2014 kind persistent: a stored curve parameter", "R10-HEAT-METER: a delivered-heat counter, split by the mode dwell (#2261)", "R10-HOTFIX-COP-UNMEASURED: a COP sample is measured only from metered heat over metered power", "R10-PROD-RESIDUE-PINS: one plan step width in the arbiter; shutdown re-arms the hass latches", "R10-PUMP-MODEL -- DHW lift, the duty floor channel, the step-start fold", "R11-OUTSIDE-HONEST-STARTS-RUNS: the start count and committed runs", "R11-SEAM-actuation-release: one restore owner for every written entity (ADR-004, D16 ruling 2026-11-15)", "R8-D2-s2-01 \u2014 the capacity bill from each tariff's stated rule (#1512)", "R8-P3 \u2014 one COP law, one humidity, at every planning seam (#1520, #1530)", "R8-P8 round 3: mutation survivors on lines this diff's files carry", "R9 F1.5 \u2014 the worker's spawn and its stop (D1-s2-55, D1-s2-05)", "R9 N-future-instant: a persisted instant ahead of the clock (FI-sw1, FI-sw2, FI-sw3, FI-sw4, FI-rca1)", "R9 P11: the stub clock is aware by default and the stub Store honours version (D1-s1-52, #1740)", "R9 P2: presence answers, not key presence (D12-s3-01, D14-s2-01)", "R9 P2: the cycle's own outcome -- covering quarter, fenced steps, failed solves, an honest press (D2-s3-01, D1-s2-51, D1-s2-91, D1-s4-02, D10-s1-02)", "R9 P6: the unprobed plant state advances from the plan (D12-s1-01)", "R9 P8: money units follow the price feed; bounds scale (D14-s2-02, D12-s3-81)", "R9 vi-b: the evaluation memo's own arms (UX-6)", "Regressions", "Runtime parameter updates", "Store loaders discard corrupt payloads (#238)", "T2 \u2014 peak & power (#7 #5 #3 #22)", "T3 \u2014 hot water (#32 #18 #20 #24 #47 #9 #28 #6)", "T4a \u2014 insurance and detectors (#42 #26 #11 #12)", "T4b \u2014 weather inputs and learners (#21 #30 #17 #36 #53 #2)", "T5 \u2014 comfort floors (#16 #54)", "T7 \u2014 inverter frequency (#61)", "The batched objective prices the cost half per batch (#948)", "The batched trajectory is the scalar trajectory, bit for bit", "Two-hour boost overlays", "Two-zone loss split learning (item 31)", "Unit-correct write target for flow set-point entities (#398)", "Unknown price horizon (item 7)", "Unload lifecycle and Tibber failure semantics (D10-06/07/09)", "W5-G7 t1: the coordinator's core lifecycle and error paths (#195)", "W5-G7 t2: the learning seam's guards and store arms (#195)", "W5-G7 t5: the lifecycle methods (#195)", "W5-G8 b: advisories and the worker bootstrap (#195)", "apply_topology accepts every place the setup page draws (#546)", "duty-switch restart learning, part A (design duty-switch-restart-learning)", "early cut-off \u2014 a warm room stops a space-heating pump inside the interval", "exception translations (D10-17, #217)", "pump-duty arbiter \u2014 mode and set-points per plan step, held while the optimizer is active", "service operational failures raise (D10-04, #294)", "smart_write: the optimizer commands the valve (item 29)", "stuck prices skip the service solve (#239)", "supply switch at step boundaries (#2492, R10-SAV-ACTUATION)", "supply switch: minimum run and pause, restart", "supply switch: the cycle writes the step it lands in", "sysid refuses a shrunk drift that landed in UA (R3-D2-03 / #778)", "sysid two-state fit survives a drifting room sensor (R6 D7-03)", "sysid under sensor noise (D2-01) and a reachable gate (D7-02)", "v4.0.2 \u2014 entry lifecycle, the solve boundary, store writes", "v5.1.1 \u2014 reloads that change nothing, and setups that do not solve", "v5.1.10 \u2014 a commanded cycle is credited only when something saw it", "v5.1.10 \u2014 free disinfection cannot latch the timer either", "v5.1.10 \u2014 the disinfection timer cannot latch", "v5.1.3 \u2014 an unusable sensor freezes the learners, not just a quiet one", "v5.3.0 review 2 \u2014 the block never actuates", "v5.3.0 review 2 \u2014 the health watch judges like against like", "v5.3.0 review 2 \u2014 the smaller repairs", "v5.3.0 review \u2014 presence is not trust (the defrost derate)", "v5.3.0 \u2014 offline, fault and cooling freeze the real learners", "\u00b0F set-points: one unit rule for every set-point write (D12-s3-01, L1, L2)"], "seconds": 0.23},
     "R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix": {"files": [1, 2, 3, 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 80, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 103, 105, 106, 107, 108, 111, 112, 114, 121, 128, 134, 135, 138, 149, 151, 152, 155, 156], "hash": "6c8ce18d30e776679bd1e81b5d668ee5a4f3afed", "needs": ["#1067 W1067-G3 \u2014 a direct plant prices its flow-curve lift", "#1067 W1067-G5 \u2014 the disinfection switch, observe first", "#1067 W1067-G7b-1 \u2014 pre-filling options from a heat-pump device", "#1067 W1067-G7b-3 \u2014 the fuzzy fallback and its labelled corpus", "#1755 \u2014 the worker-fallback streak and cause are per entry, not per hass", "#1913 SW-4 \u2014 GCHV Modbus silent transport via night-mode 518/519", "#2255 \u2014 one cost source and a coverage-scaled open month", "#236/#237/#240 \u2014 the coordinator's lifecycle seam", "#3616 R11-OUTSIDE-ROOMS-P1: a room list read, summarised, kept out of input health", "#3616 R11-OUTSIDE-ROOMS-P2: a room short of its target lifts the solve's comfort floor", "#3616: a floor-return reading far above the room does not seed the slab", "#369/#370/#1738 \u2014 the duplication window can fire, and --record refuses a laundered regression", "#511 \u2014 the solve worker under Home Assistant's module naming", "#524 \u2014 an unpicklable solve RESULT must raise, never become the plan", "#525 \u2014 nothing blocking runs on Home Assistant's event loop", "#783 \u2014 in-process fallback is capped, not permanent", "3L-G5 \u2014 DHW set-point consistency (#408)", "A factory reset returns settings, learners or both to their defaults", "A zone-sensor swap and the reset action void the heat-loss learners", "Actuation routing: every accepted domain reaches its consumer (#1526)", "DHW refill coil in the wood tank (v3.15.1)", "Economy mode (audit item 4)", "Input staleness watchdog (item 12)", "N-service-clamp/P1 \u2014 the manual plan's expiry clamps to its window and a store sample count loads bounded (D1-s2-54, D1-s2-03)", "One bounded Newton step behind both heat-loss learners (#193 S7)", "P1/P2 \u2014 a stored instant loads aware, or not at all (D1-s1-01, D1-s3-01, D1-s1-02, D1-s3-05)", "P1/P2 \u2014 the pump-duty arbiter's record, unload and mode route, and the frequency map (D1-s3-02, D1-s3-03, D12-s2-02, D1-s3-06)", "P5 \u2014 sysid stands down on the learner freeze, and names every refusal (#1523, #1525)", "R10 N-staleness: the age limit keyed on how a source reports (D14-s3-02)", "R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store", "R10-DEMAND-OVERBOOK: the unsensed slab advances by metered heat (#2499)", "R10-DRAW-MAP-EVIDENCE part A: map rows and the learner exclusion", "R10-GENERIC-HEAT-CURVE \u2014 the displace through a number entity, kind offset", "R10-GENERIC-HEAT-CURVE-PERSISTENT \u2014 kind persistent: a stored curve parameter", "R10-HEAT-METER: a delivered-heat counter, split by the mode dwell (#2261)", "R10-HOTFIX-COP-UNMEASURED: a COP sample is measured only from metered heat over metered power", "R10-PROD-RESIDUE-PINS: one plan step width in the arbiter; shutdown re-arms the hass latches", "R10-PUMP-MODEL -- DHW lift, the duty floor channel, the step-start fold", "R11-SEAM-actuation-release: one restore owner for every written entity (ADR-004, D16 ruling 2026-11-15)", "R8-P3 \u2014 one COP law, one humidity, at every planning seam (#1520, #1530)", "R8-P8 round 3: mutation survivors on lines this diff's files carry", "R9 F1.5 \u2014 the worker's spawn and its stop (D1-s2-55, D1-s2-05)", "R9 N-future-instant: a persisted instant ahead of the clock (FI-sw1, FI-sw2, FI-sw3, FI-sw4, FI-rca1)", "R9 P11: the stub clock is aware by default and the stub Store honours version (D1-s1-52, #1740)", "R9 P2: presence answers, not key presence (D12-s3-01, D14-s2-01)", "R9 P2: the cycle's own outcome -- covering quarter, fenced steps, failed solves, an honest press (D2-s3-01, D1-s2-51, D1-s2-91, D1-s4-02, D10-s1-02)", "R9 P6: the unprobed plant state advances from the plan (D12-s1-01)", "R9 P8: money units follow the price feed; bounds scale (D14-s2-02, D12-s3-81)", "Room history and the identifiability report", "Store loaders discard corrupt payloads (#238)", "T2 \u2014 peak & power (#7 #5 #3 #22)", "T3 \u2014 hot water (#32 #18 #20 #24 #47 #9 #28 #6)", "T4a \u2014 insurance and detectors (#42 #26 #11 #12)", "T4b \u2014 weather inputs and learners (#21 #30 #17 #36 #53 #2)", "T7 \u2014 inverter frequency (#61)", "Two-hour boost overlays", "Two-zone loss split learning (item 31)", "Unit-correct write target for flow set-point entities (#398)", "Unknown price horizon (item 7)", "Unload lifecycle and Tibber failure semantics (D10-06/07/09)", "W5-G7 t1: the coordinator's core lifecycle and error paths (#195)", "W5-G7 t2: the learning seam's guards and store arms (#195)", "W5-G7 t5: the lifecycle methods (#195)", "W5-G8 b: advisories and the worker bootstrap (#195)", "apply_topology accepts every place the setup page draws (#546)", "duty-switch restart learning, part A (design duty-switch-restart-learning)", "early cut-off \u2014 a warm room stops a space-heating pump inside the interval", "exception translations (D10-17, #217)", "pump-duty arbiter \u2014 mode and set-points per plan step, held while the optimizer is active", "service operational failures raise (D10-04, #294)", "smart_write: the optimizer commands the valve (item 29)", "stuck prices skip the service solve (#239)", "supply switch at step boundaries (#2492, R10-SAV-ACTUATION)", "supply switch: minimum run and pause, restart", "supply switch: the cycle writes the step it lands in", "sysid two-state fit survives a drifting room sensor (R6 D7-03)", "v4.0.2 \u2014 entry lifecycle, the solve boundary, store writes", "v5.1.1 \u2014 reloads that change nothing, and setups that do not solve", "v5.1.10 \u2014 a commanded cycle is credited only when something saw it", "v5.1.10 \u2014 free disinfection cannot latch the timer either", "v5.1.10 \u2014 the disinfection timer cannot latch", "v5.1.3 \u2014 an unusable sensor freezes the learners, not just a quiet one", "v5.3.0 review 2 \u2014 the block never actuates", "v5.3.0 review 2 \u2014 the health watch judges like against like", "v5.3.0 review 2 \u2014 the smaller repairs", "v5.3.0 \u2014 offline, fault and cooling freeze the real learners", "\u00b0F set-points: one unit rule for every set-point write (D12-s3-01, L1, L2)"], "seconds": 0.01}
    }
+  },
+  "tests/features_plan.py": {
+   "blob": "117accbf743199dc022103120eb264b90133fc5b", "header_hash": "463928deadd2957e49471e0788f1d07c654bf4a1",
+   "header": [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 80, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 122, 123, 128, 134, 135, 136, 138, 139, 140, 141, 142, 143, 145, 146, 147, 149, 151, 152, 153, 154, 155, 599, 600, 601, 602, 603, 604, 605],
+   "spans": {
+    "R11 seam actuation writes \u2014 the added write rails, each driven at its own branch": {"files": [2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 128, 134, 135, 136, 138, 140, 142, 143, 146, 147, 149, 151, 152, 155, 599, 600, 602, 603, 604, 605], "hash": "2004cc0b3b9c1490164184bb8acb76764572c651", "needs": [], "seconds": 0.1}
+   }
   }
  }
 }
diff --git a/tests/case_select.py b/tests/case_select.py
index 9467c92307..09cb691c85 100644
--- a/tests/case_select.py
+++ b/tests/case_select.py
@@ -52,7 +52,7 @@ from pathlib import Path
 ROOT = Path(__file__).resolve().parent.parent
 TABLE = ROOT / "tests" / "case_closures.json"
 VERSION = 1
-SCRIPTS = ("tests/features.py", "tests/entities.py")
+SCRIPTS = ("tests/features.py", "tests/entities.py", "tests/features_plan.py")
 _TOOL_ID = 4  # a sys.monitoring tool slot no debugger, profiler or coverage tool claims
 
 # In-place methods that change their receiver (design 25fa1f76, section 3).
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index ef895f036c..c84b6826d7 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-SEAM-actuation-writes, #3897): tests/features.py is frozen (R11-OWNER-FEATURES-SPLIT, dev/audit/harnesses/features_freeze.py), so the PR's new span 'R11 seam actuation writes' moves to the new seam script tests/features_plan.py (its --seam home), which the closures instrument and the coverage fast stage each run once (+2 per row, the freeze docstring's price of a seam script); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "96d8a05b21594b9df107588a80b46a9d245c0e17",
- "script_runs_full_case_pr": 68,
- "script_runs_per_push": 56
+ "script_runs_full_case_pr": 70,
+ "script_runs_per_push": 58
 }
diff --git a/tests/closures.json b/tests/closures.json
index fa9e1ef83f..07952680b2 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -172,6 +172,7 @@
   "tests/arch_score_head.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -370,6 +371,7 @@
   "tests/block_duty.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -507,6 +509,7 @@
   "tests/boost_drift_replay.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -626,6 +629,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -759,6 +763,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -888,6 +893,7 @@
   "tests/config_flow_steps.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -1044,6 +1050,7 @@
   "tests/cycle_lane.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -1161,6 +1168,7 @@
   "tests/debug_collect.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -1289,6 +1297,7 @@
   "tests/deployment_shape.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -1450,6 +1459,7 @@
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -1641,6 +1651,7 @@
    "tests/entities.py",
    "tests/env_drift.py",
    "tests/features.py",
+   "tests/features_plan.py",
    "tests/finite_boundary.py",
    "tests/frontend.py",
    "tests/gate_lock.py",
@@ -1845,6 +1856,7 @@
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -2073,6 +2085,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_frozen_budgets.json",
+   "tests/features_plan.py",
    "tests/finite_boundary.py",
    "tests/frontend.py",
    "tests/gate_lock.py",
@@ -2405,6 +2418,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -2626,6 +2640,7 @@
    "blueprints/automation/notifications.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -2794,9 +2809,123 @@
    "tools/devices/gen_device_fixtures.py",
    "tools/devices/measure_prefill_corpus.py"
   ],
+  "tests/features_plan.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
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
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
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
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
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
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_plan.py",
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
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/typing.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py"
+  ],
   "tests/finite_boundary.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -2949,6 +3078,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -3171,6 +3301,7 @@
   "tests/guard_pins.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -3349,6 +3480,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -3766,6 +3898,7 @@
   "tests/manual_plan.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -3963,6 +4096,7 @@
   "tests/plan_view.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -4083,6 +4217,7 @@
   "tests/solar_alignment.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -4249,6 +4384,7 @@
   "tests/structure.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -4361,6 +4497,7 @@
   "tests/typing_ruler.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -4517,6 +4654,7 @@
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
@@ -5037,6 +5175,8 @@
    "dev/audit/harnesses/r10_verdict_item_barrier.py",
    "dev/audit/harnesses/r10_water_setpoint_feedback.py",
    "dev/audit/harnesses/r10_weekday_range_twins.py",
+   "dev/audit/harnesses/r11_actuation_lost_writes.py",
+   "dev/audit/harnesses/r11_actuation_ported.py",
    "dev/audit/harnesses/r11_advisor_measures.py",
    "dev/audit/harnesses/r11_card_pipe_hit.mjs",
    "dev/audit/harnesses/r11_comments_production_reconcile.py",
@@ -5048,6 +5188,7 @@
    "dev/audit/harnesses/r11_fast_shards_mutants.py",
    "dev/audit/harnesses/r11_fast_shards_random.sh",
    "dev/audit/harnesses/r11_fast_shards_readers.py",
+   "dev/audit/harnesses/r11_full_draw_lift.py",
    "dev/audit/harnesses/r11_honest_starts_runs.py",
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
@@ -6398,7 +6539,7 @@
   },
   "tests/cycle_lane.py": {
    "rc": 0,
-   "seconds": 317.8
+   "seconds": 91.4
   },
   "tests/debug_collect.py": {
    "rc": 0,
@@ -6422,7 +6563,7 @@
   },
   "tests/entities.py": {
    "rc": 0,
-   "seconds": 1067.1
+   "seconds": 2776.6
   },
   "tests/env_drift.py": {
    "rc": 0,
@@ -6432,6 +6573,10 @@
    "rc": 0,
    "seconds": 2235.0
   },
+  "tests/features_plan.py": {
+   "rc": 0,
+   "seconds": 1.3
+  },
   "tests/finite_boundary.py": {
    "rc": 0,
    "seconds": 96.8
@@ -6442,7 +6587,7 @@
   },
   "tests/golden.py": {
    "rc": 0,
-   "seconds": 0.5
+   "seconds": 1.1
   },
   "tests/guard_pins.py": {
    "rc": 0,
@@ -6478,7 +6623,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.7
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -6486,7 +6631,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 434.9
+   "seconds": 1793.2
   },
   "tests/structure.py": {
    "rc": 0,
@@ -6494,7 +6639,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 37.7
+   "seconds": 0.7
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/dst_checks.py b/tests/dst_checks.py
index e8030ab357..4ef6642c28 100644
--- a/tests/dst_checks.py
+++ b/tests/dst_checks.py
@@ -850,6 +850,7 @@ R.check(
 # every comfort rail out of the decision, so the command follows the plan.
 async def _pump_command(night):
     coord = _age_coord({const.CONF_SPACE_PUMP_ENTITY: "switch.space"})
+    coord.hass.states.set("switch.space", "on")  # delivers_to: a stateless entity gets no write
     schedule = [1.0 if 4 <= i < 8 else 0.0 for i in range(96)]
     try:
         dt_util.freeze(night[0])
diff --git a/tests/entities.py b/tests/entities.py
index 38e04fd12b..3d91c71575 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -44109,7 +44109,7 @@ _R11_LOGGER_HANDOVERS = {
     # Prose docstrings that name a logger, each by the hash of its exact text,
     # so a reworded or replaced one is read again: none is a program any
     # evaluator runs (R11 #3729 round 6).
-    ("coordinator.py", "text sha256:1bae1cedbbbd1464"): 1,  # "Run one best-effort cycle step, logging ..."
+    ("coordinator.py", "text sha256:405e32c5bdc779ea"): 1,  # "Run one best-effort cycle step, logging ..."
     ("learner_progress.py", "text sha256:559299c54c5ae71d"): 1,  # "At DEBUG: why ``what`` took no sample ..."
     ("log_latch.py", "text sha256:82178ac44c5d08e8"): 1,  # "Whether condition ``key`` holds, logging ..."
 }
diff --git a/tests/features.py b/tests/features.py
index 780cf1e66b..0e440e8b33 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -19980,10 +19980,9 @@ R.check(
 _published = []
 async def _rec_ecl(**kw):
     _published.append(kw)
-async def _rec_plan(reason="optimizer", heat_pump_on=None):
-    _published.append({"reason": reason})
+# One publish definition (async_publish_current_action) carries the nudge
+# while the guard suppresses; the ECL110 call is the recorded edge.
 _c.async_publish_ecl110_command = _rec_ecl
-_c.async_publish_current_action = _rec_plan
 _c._current_action = {"displace_value": 5.0, "heat_pump_on": True}
 _asyncio.run(_c._async_peak_guard_transition())
 R.check(
@@ -20001,7 +20000,8 @@ _c._peak_guard.suppressing = False
 _asyncio.run(_c._async_peak_guard_transition())
 R.check(
     "releasing re-publishes the plan's own action",
-    _published[-1] == {"reason": "peak_guard_release"},
+    _published[-1].get("reason") == "peak_guard_release"
+    and abs(_published[-1].get("displace_value") - 5.0) < 1e-9,
     f"published {_published[-1]}",
 )
 
@@ -21114,6 +21114,8 @@ _c6._thermal_params.dhw_schedule_enabled = True
 from heatpump_optimizer.dhw_schedule import parse_windows as _parse_w
 
 _c6._thermal_params.dhw_windows = _parse_w("06:00-08:30")
+# The pump entity exists: a write to one with no state is never sent (D16-s1-05, inputs.delivers_to).
+_c6.hass.states.set("switch.vvc", "off")
 _asyncio.run(_c6._async_drive_pumps())
 _first_calls = len(_c6.hass.services.calls)
 _asyncio.run(_c6._async_drive_pumps())
@@ -21138,6 +21140,7 @@ from heatpump_optimizer import circulation as _circ  # noqa: E402
 _c6b = _t2_coord(vvc_pump_entity="switch.vvc")
 _c6b._thermal_params.dhw_enabled = False
 _circ.commanded(_c6b.entry)["switch.vvc"] = False  # last schedule-driven command
+_c6b.hass.states.set("switch.vvc", "off")  # a write to a stateless entity is never sent
 _asyncio.run(_c6b._async_drive_pumps())
 R.check(
     "hot water disabled leaves the loop pump ON, never stuck off",
@@ -21215,6 +21218,8 @@ def _stale_plan_coord(stale: bool):
     )
     if coord._plan_is_stale() is not stale:
         raise AssertionError("probe: the staleness precondition did not hold")
+    for _e in ("switch.vvc", "switch.space_pump"):
+        coord.hass.states.set(_e, "off")  # delivers_to: a stateless entity gets no write
     _asyncio.run(coord._async_drive_pumps())
     return coord
 
@@ -21295,7 +21300,7 @@ import inspect as _d102_inspect  # noqa: E402
 from heatpump_optimizer import coordinator as _d102_mod  # noqa: E402
 
 _D102_VERBS = {"turn_on", "turn_off", "set_value", "set_temperature"}
-_D102_DIRECT = {"async_publish_current_action", "command"}
+_D102_DIRECT = {"async_publish_current_action", "command", "_write_supply"}  # _write_supply: the supply write `_apply_action` sends
 _D102_FUNCS = (_d102_ast.FunctionDef, _d102_ast.AsyncFunctionDef)
 
 
@@ -21372,10 +21377,12 @@ def _cycle_actuation_paths() -> list[tuple[str, bool]]:
         return [n for n in names if n in methods]
 
     # The cycle and the duty toggle (N-solve-recompute) share their write tail
-    # (``_actuate_plan``): a seam either root reaches directly, or through one
-    # method that writes nothing itself, is a seam the cycle reaches.
+    # (``_actuate_plan``). Its step tail (``_async_step_tail``, which the step
+    # tick also runs) holds the frequency, valve and pump writers. A seam a root
+    # reaches directly, or through one method that writes nothing itself, is a
+    # seam the cycle reaches.
     reached = []
-    for root in ("_async_update_data", "async_apply_held"):
+    for root in ("_async_update_data", "async_apply_held", "_async_step_tail"):
         for name in self_refs(methods[root]):
             hop = [name] if writes(methods[name]) else self_refs(methods[name])
             reached += [n for n in hop if writes(methods[n])]
@@ -21397,7 +21404,7 @@ R.check(
             ("_apply_action", True),
             ("_async_drive_pumps", True),
             ("_command_frequency", True),
-            ("_command_valve_target", True),  # through async_run_optimization, one hop
+            ("_command_valve_target", True),  # in the step tail, which the cycle runs
         ]
     ),
     f"the enumeration rule returned {_d102_paths}",
@@ -29096,20 +29103,27 @@ R.check(
 _g_pub: list[str] = []
 
 
-async def _g_rec(reason="optimizer", heat_pump_on=None):
+async def _g_rec(*, reason="optimizer", **_kw):
     _g_pub.append(reason)
 
 
-_g_coord.async_publish_current_action = _g_rec
+async def _g_cycle(coord):
+    """The cycle's actuation as production runs it: the apply, then the step tail (which publishes)."""
+    await coord._apply_action()
+    await coord._async_step_tail()
+
+
+# The stale gate now sits in async_publish_current_action itself: stub the MQTT send below it.
+_g_coord.async_publish_ecl110_command = _g_rec
 _g_coord._current_action = {"heat_pump_on": True, "displace_value": 2.0}
-_asyncio.run(_g_coord._apply_action())
+_asyncio.run(_g_cycle(_g_coord))
 R.check(
     "a stale plan's schedule step is not applied",
     not _g_pub,
     f"published {_g_pub}",
 )
 _g_coord._last_optimization = _g_dt.now()
-_asyncio.run(_g_coord._apply_action())
+_asyncio.run(_g_cycle(_g_coord))
 R.check(
     "a fresh plan actuates exactly as before",
     _g_pub == ["scheduled_update"],
@@ -29117,7 +29131,7 @@ R.check(
 )
 _g_coord._last_optimization = _g_dt.now() - timedelta(days=1)
 _g_coord._mode = "boost"
-_asyncio.run(_g_coord._apply_action())
+_asyncio.run(_g_cycle(_g_coord))
 R.check(
     "fixed-rule modes carry no horizon and ignore staleness",
     _g_pub == ["scheduled_update", "scheduled_update"],
@@ -44853,7 +44867,7 @@ from heatpump_optimizer.const import MODE_COMFORT as _gm_comfort  # noqa: E402
 
 
 def _gm_cycle(late):
-    """(the switch writes, the legacy payload's heat_pump_on) of one _apply_action."""
+    """(the switch writes, the legacy payload's heat_pump_on) of one _apply_action and its step tail."""
     coord = _ghc_coord(entity=None, entry_id=f"ghc_mqtt_cycle_{late}", ecl110_command_topic="ecl/cmd")
     coord._mode = _gm_comfort
     coord._current_action = {"mode": "comfort", "heat_pump_on": False, "displace_value": 2.0}
@@ -44868,6 +44882,7 @@ def _gm_cycle(late):
         _gm_arb.cycle_supply = lambda _inp, _boosts, on, now=None: not on
     try:
         _asyncio.run(coord._apply_action())
+        _asyncio.run(coord._async_step_tail())  # the publish is the step tail's, run right after the apply
     finally:
         _gm_arb.cycle_supply = real
     return switch, [_gm_json.loads(p)["command"]["heat_pump_on"] for _, p in _ghc_mqtt(coord)]
@@ -54991,13 +55006,9 @@ async def _t3_gt_ecl(**kwargs):
     _t3_gt_idle._t3_published.append(("ecl110", kwargs))
 
 
-async def _t3_gt_action(**kwargs):
-    _t3_gt_idle._t3_published.append(("current_action", kwargs))
-
-
 _t3_gt_idle.async_update_listeners = _t3_gt_count
 _t3_gt_idle.async_publish_ecl110_command = _t3_gt_ecl
-_t3_gt_idle.async_publish_current_action = _t3_gt_action
+# async_publish_current_action itself refuses an empty action now: leave it real, stub the send below it.
 _t3_drive(_t3_gt_idle, "_async_peak_guard_transition")
 R.check(
     "a transition before the first plan refreshes listeners and publishes nothing",
@@ -57153,6 +57164,9 @@ class _T5Plan:
 def _t5_pumps(*, plan=None, action=None, fail=False, **config):
     """Run one pump tick at a fixed instant."""
     c = _t5_coord(**config)
+    for _e in (config.get("vvc_pump_entity"), config.get("space_circulation_pump_entity")):
+        if _e:
+            c.hass.states.set(_e, "off")  # delivers_to: a stateless entity gets no write
     if plan is not None:
         c._optimization_result = plan
     if action is not None:
@@ -57193,6 +57207,7 @@ R.check(
 )
 
 _t5_pump_twice = _t5_coord(vvc_pump_entity="switch.vvc")
+_t5_pump_twice.hass.states.set("switch.vvc", "off")  # delivers_to: a stateless entity gets no write
 dt_util.freeze(_T5_NOW)
 try:
     _t5_drive(_t5_pump_twice, "_async_drive_pumps")
@@ -63312,7 +63327,12 @@ def _g5_restart(old, **over):
 def _g5_tick(coord, reason):
     """One observation cycle through the coordinator's own update path."""
     coord._current_action = {"dhw_reason": reason}
-    _asyncio.run(coord._update_current_state())
+    async def _cycle():
+        await coord._update_current_state()
+        # The follower runs in the step tail since observe stopped driving it.
+        await coord._legionella.follower.async_follow()
+
+    _asyncio.run(_cycle())
 
 
 def _g5_writes(coord):
@@ -63419,6 +63439,86 @@ R.check(
     f"writes={_g5_writes(_g5_c)}",
 )
 
+# #3897 review block: the follower runs in the step tail, so a cycle that raises
+# before its tail ran none. That is the Tibber outage latch's UpdateFailed, or any
+# fetch or solve fault the generic handler turns into one. While no cycle
+# succeeded, the boost bound and the disabled-disinfection switch-off went
+# unenforced. The cycle's own path is driven, the price fetch made to raise.
+from heatpump_optimizer.const import MODE_COMFORT as _MODE_COMFORT  # noqa: E402
+
+
+def _g5_cycle(coord, reason, fail=True):
+    """One ``_async_update_data``; ``fail`` raises from the price fetch, else
+    the fetches, the solve and the primary write are no-ops so the tail runs."""
+    coord._current_action = {"dhw_reason": reason}
+    coord._mode = _MODE_COMFORT
+
+    async def _raise():
+        raise _r9f13_update_failed("no published price covers now")
+
+    async def _none(*_a, **_k):
+        return None
+
+    coord._fetch_tibber_prices = _raise if fail else _none
+    for name in ("_fetch_weather_forecast", "_fetch_solar_forecast", "_async_learn_price_shape", "_apply_action"):
+        setattr(coord, name, _none)
+    coord._fixed_mode_action = lambda: {"dhw_reason": reason}
+    try:
+        _asyncio.run(coord._async_update_data())
+    except _r9f13_update_failed:
+        return "raised"
+    return "ok"
+
+
+_g5_c = _g5_control()
+_g5_tick(_g5_c, _LG_REASON)
+_g5_c._legionella.boost_started = dt_util.now() - timedelta(hours=_G5_MAX_H + 0.1)
+_g5_out = _g5_cycle(_g5_c, _LG_REASON)
+R.check(
+    "a cycle whose price fetch raises past the boost bound still turns the switch OFF",
+    _g5_out == "raised" and _g5_writes(_g5_c) == [_ON, _OFF] and _g5_state(_g5_c) == "off",
+    f"outcome={_g5_out} writes={_g5_writes(_g5_c)} state={_g5_state(_g5_c)}",
+)
+_g5_c = _g5_control()
+_g5_tick(_g5_c, _LG_REASON)
+_g5_c._thermal_params.dhw_legionella_enabled = False
+_g5_out = _g5_cycle(_g5_c, _LG_REASON)
+R.check(
+    "…and disabling disinfection during a boost turns it OFF on a cycle that raises",
+    _g5_out == "raised" and _g5_writes(_g5_c) == [_ON, _OFF],
+    f"outcome={_g5_out} writes={_g5_writes(_g5_c)}",
+)
+# Null control: inside the bound the follower on a raising cycle keeps the
+# commanded boost on and writes nothing, so the OFF above is the bound's.
+_g5_c = _g5_control()
+_g5_tick(_g5_c, _LG_REASON)
+_g5_out = _g5_cycle(_g5_c, _LG_REASON)
+R.check(
+    "…while inside the bound a raising cycle leaves the commanded boost ON, unwritten",
+    _g5_out == "raised" and _g5_writes(_g5_c) == [_ON] and _g5_state(_g5_c) == "on",
+    f"outcome={_g5_out} writes={_g5_writes(_g5_c)}",
+)
+# Once per cycle: a cycle that reaches its tail follows there and not again.
+_g5_c = _g5_control()
+_g5_runs = []
+_g5_follow = _g5_c._legionella.async_track_cycle
+
+
+async def _g5_counted(tank):
+    _g5_runs.append(tank)
+    await _g5_follow(tank)
+
+
+_g5_c._legionella.async_track_cycle = _g5_counted
+_g5_ok = _g5_cycle(_g5_c, _LG_REASON, fail=False)
+_g5_ok_runs = len(_g5_runs)
+_g5_failed = _g5_cycle(_g5_c, _LG_REASON)
+R.check(
+    "a cycle that reaches its step tail runs the follower once, and a raising one once",
+    (_g5_ok, _g5_ok_runs, _g5_failed, len(_g5_runs)) == ("ok", 1, "raised", 2),
+    f"ok_cycle={_g5_ok} runs_after_ok={_g5_ok_runs} failed={_g5_failed} runs={len(_g5_runs)}",
+)
+
 # The mode block is read live, on the same cycle: a pump whose mode entity says
 # heating-only gets no ON although no solve has run since the mode changed.
 _g5_c = _g5_control()
@@ -66943,6 +67043,7 @@ async def _r11ar_cycle(c, minute, post=False):
     _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
     c._last_optimization = _R11AR_T0 + timedelta(minutes=minute)  # a fresh plan
     await c._apply_action()
+    await c.async_publish_current_action(reason="scheduled_update")  # the step tail's publish (it left _apply_action)
     await c._command_frequency()
     await c._command_valve_target()
     await c._async_drive_pumps()
@@ -66988,11 +67089,23 @@ async def _r11ar_drive(c, null=False, duties="dd--dd--", disinfect=False, idle=T
     return written
 
 
+def _r11ar_window(start_h, end_h):
+    """A circulation window from T0+start_h to T0+end_h on the wall clock of the stub's zone (HASTUB_TZ).
+    Windows are local text and T0 a fixed instant: a literal window misses the clock in another zone, and the
+    nightly runs this under Asia/Kolkata."""
+    from homeassistant.util import dt as zone
+
+    def at(h):
+        return zone.as_local(_R11AR_T0 + timedelta(hours=h)).strftime("%H:%M")
+    return f"{at(start_h)}-{at(end_h)}"
+
+
 async def _r11ar_plant(null=False, modbus=False, disinfect=False, duty="control", idle=True):
-    """(hass, entry, coord, written) after the write phase."""
+    """(hass, entry, coord, written) after the write phase; the null arm's window covers the write phase's
+    clock, the other arm's starts two hours after it."""
     base = {**_R11AR_BASE, "select.pump_mode": "Heat + DHW"} if modbus else _R11AR_BASE
     hass = _r11ar_hass(base, _R11AR_MODBUS if modbus else _R11AR_TUYA)
-    entry = _r11ar_Entry(data=_r11ar_config(duty=duty, windows="05:00-09:00" if null else "08:00-09:00"),
+    entry = _r11ar_Entry(data=_r11ar_config(duty=duty, windows=_r11ar_window(0, 3) if null else _r11ar_window(2, 3)),
                          entry_id=f"r11ar_{next(_R11AR_IDS)}")
     c = _r11ar_coord(hass, entry)
     written = await _r11ar_drive(c, null, duties="ssssssss" if modbus else "dd--dd--", disinfect=disinfect, idle=idle)
@@ -67651,6 +67764,215 @@ R.check(
 )
 
 
+# ---- R11-SEAM-actuation-writes C (carries 0, 1, 2): the held record after a release, the night registers, full draw, the valve command ----
+from heatpump_optimizer import pump_arbiter as _r11awc_pa  # noqa: E402
+from heatpump_optimizer import const as _r11awc_const  # noqa: E402
+from heatpump_optimizer import thermal_model as _r11awc_tm  # noqa: E402
+from types import SimpleNamespace as _r11awc_NS  # noqa: E402
+
+
+async def _r11awc_release_scn(off):
+    """Carry 0: the owners' records right after Off, and the writes of the first cycle after On."""
+    hass, entry, c, _written = await _r11ar_plant(idle=False)
+    action = {"heat_pump_on": True, "displace_value": 2.0, "valve_target": 20.0}
+    _r11ar_settle(hass)
+    pre = _r11awc_pa.state_for(c).written.keys() - {"space_setpoint"}
+    after = None
+    if off:
+        await c.async_set_mode(_R11AR_OFF, refresh=False)
+        await _r11ar_cycle(c, 16)
+        _r11ar_settle(hass)
+        after = {
+            "valve": c._valve_target.commanded_c, "freq": c._freq_watchdog.commanded,
+            "circ": dict(_r11ar_circ.commanded(entry)),
+            "arbiter": sorted(set(_r11awc_pa.state_for(c).written) - {"space_setpoint"}),
+        }
+        await c.async_set_mode(_R11AR_AUTO, refresh=False)
+    c._mode, c._current_action = _R11AR_AUTO, dict(action)
+    c._freq_last_write = None
+    await _r11ar_cycle(c, 31)
+    return sorted(pre), after, _r11ar_settle(hass)
+
+
+_r11awc_rel = _r11ar_try(_r11ar_aio.run, _r11awc_release_scn(True))
+_r11awc_rel0 = _r11ar_try(_r11ar_aio.run, _r11awc_release_scn(False))
+R.check(
+    "design invariant 2 (carry 0), valve: the record is empty after Off and the first write after On is sent",
+    _r11ar_ok(_r11awc_rel, lambda r: r[1]["valve"] is None and _r11ar_vals(r[2], "number.valve") == [20]),
+    f"{_r11awc_rel!r}",
+)
+R.check(
+    "design invariant 2 (carry 0), frequency: the watchdog's record is empty after Off and the first write after On is sent",
+    _r11ar_ok(_r11awc_rel, lambda r: r[1]["freq"] is None and _r11ar_vals(r[2], "number.freq") == [45]),
+    f"{_r11awc_rel!r}",
+)
+R.check(
+    "design invariant 2 (carry 0), circulation pump: the record has no entry after Off and the first write after On is sent",
+    _r11ar_ok(_r11awc_rel, lambda r: "switch.vvc" not in r[1]["circ"]
+              and [s for _do, s, d in r[2] if _r11ar_key(d) == "switch.vvc"] == ["turn_off"]),
+    f"{_r11awc_rel!r}",
+)
+R.check(
+    "design invariant 2 (carry 0), arbiter: non-space slots are held before Off and none after it",
+    _r11ar_ok(_r11awc_rel, lambda r: r[0] != [] and r[1]["arbiter"] == []),
+    f"{_r11awc_rel!r}",
+)
+R.check(
+    "design invariant 2 (carry 0) null control: no Off between two cycles of unchanged commands sends no second "
+    "frequency, valve or circulation write",
+    _r11ar_ok(_r11awc_rel0, lambda r: r[2] is not None and not any(
+        _r11ar_key(d) in ("number.freq", "number.valve", "switch.vvc") for _do, _s, d in r[2])),
+    f"{_r11awc_rel0!r}",
+)
+
+# ---- carry 1 (D16-s3-01): the night registers' readings before the first write ----
+_R11AWC_FLAG = "binary_sensor.hp_night_mode_frequency_reduction_active"
+_R11AWC_SH, _R11AWC_SM = "number.hp_night_mode_start_hour", "number.hp_night_mode_start_minute"
+_R11AWC_EH, _R11AWC_EM = "number.hp_night_mode_end_hour", "number.hp_night_mode_end_minute"
+_R11AWC_NUMBERS = (_R11AWC_SH, _R11AWC_SM, _R11AWC_EH, _R11AWC_EM)
+_R11AWC_NIGHT = {_R11AWC_SH: "21", _R11AWC_SM: "0", _R11AWC_EH: "5", _R11AWC_EM: "0"}
+
+
+async def _r11awc_night_scn(readings):
+    hass = _r11ar_hass()
+    for eid, v in readings.items():
+        hass.states.set(eid, FakeState(v, attributes={"min": 0, "max": 59 if eid.endswith("minute") else 23}))
+    hass.states.set(_R11AWC_FLAG, FakeState("off"))
+    cfg = {**_r11ar_config(), _r11awc_const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: _R11AWC_FLAG, _r11awc_const.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00", _r11awc_const.CONF_SILENT_MODE_FRACTION: 0.7}
+    entry = _r11ar_Entry(data=cfg, entry_id=f"r11awc_{next(_R11AR_IDS)}")
+    c = _r11ar_coord(hass, entry)
+    await _r11ar_drive(c, False, idle=False)
+    held = _r11awc_pa.state_for(c)
+    before = dict(getattr(held, "night_before", {}))
+    written = _r11ar_read(hass, _R11AWC_NUMBERS)
+    await c.async_set_mode(_R11AR_OFF, refresh=False)
+    calls = _r11ar_settle(hass)
+    await _r11ar_cycle(c, 32, post=True)
+    calls += _r11ar_settle(hass)
+    return before, written, _r11ar_read(hass, _R11AWC_NUMBERS), {e: _r11ar_n(calls, e) for e in _R11AWC_NUMBERS}, dict(getattr(held, "night_before", {}))
+
+
+_r11awc_night = _r11ar_try(_r11ar_aio.run, _r11awc_night_scn(_R11AWC_NIGHT))
+_r11awc_want = {_R11AWC_SH: "21", _R11AWC_SM: "0", _R11AWC_EH: "5", _R11AWC_EM: "0"}
+R.check(
+    "D16-s3-01: the night registers' readings are captured before the first write, and the off restore writes "
+    "each changed register back to its reading",
+    _r11ar_ok(_r11awc_night, lambda r: r[0] == {"night_start_hour": 21, "night_start_minute": 0,
+                                                 "night_end_hour": 5, "night_end_minute": 0}
+              and r[1][_R11AWC_SH] != "21" and r[2] == _r11awc_want and r[3][_R11AWC_SH] == 1
+              and r[3][_R11AWC_EH] == 1 and r[4] == {}),
+    f"{_r11awc_night!r}",
+)
+R.check(
+    "D16-s3-01 null control: a register whose reading already equals the written value is not written again "
+    "(the minute registers, read 0 and written 0)",
+    _r11ar_ok(_r11awc_night, lambda r: r[3][_R11AWC_SM] == 0 and r[3][_R11AWC_EM] == 0
+              and r[1][_R11AWC_SM] == "0" and r[1][_R11AWC_EM] == "0"),
+    f"{_r11awc_night!r}",
+)
+
+
+# ---- carry 2(1), class P3: the full-draw set-point on a return unit is never the floor-level write ----
+_R11AWC_CEIL, _R11AWC_GATE, _R11AWC_PMIN, _R11AWC_PMAX = 45.0, 20.0, 1.0, 4.0
+
+
+def _r11awc_full_draw(lifts, return_unit):
+    """(cells, contradictions): a floor-level write at or above the full-draw set-point while the floor sits above the ceiling."""
+    saved = _r11awc_pa._return_unit, _r11awc_pa._flow_inlet_c
+    hits, cells = [], 0
+    try:
+        for lift in lifts:
+            cfg = {"flow_min_lift_k": lift}
+            for i in range(0, 39):
+                inlet = 25.0 + i / 2
+                floor_c = _r11awc_tm.modulation_floor_flow_c(inlet, _R11AWC_GATE, _r11awc_tm.start_flow_min_lift_k(cfg))
+                write = _r11awc_tm.flow_setpoint_for_level(
+                    _R11AWC_PMIN + 1e-9, _R11AWC_PMIN, _R11AWC_PMAX, _R11AWC_CEIL, floor_c)
+                _r11awc_pa._return_unit = lambda _c: return_unit
+                _r11awc_pa._flow_inlet_c = lambda _i, inlet=inlet: inlet
+                full = _r11awc_pa._full_draw_c(_r11awc_NS(config=cfg, state=None), _R11AWC_CEIL)
+                cells += 1
+                if write >= full - 1e-9 and floor_c > _R11AWC_CEIL + 1e-9:
+                    hits.append((lift, inlet, write, full))
+    finally:
+        _r11awc_pa._return_unit, _r11awc_pa._flow_inlet_c = saved
+    return cells, hits
+
+
+_R11AWC_LIFTS = [5.5 + 0.5 * k for k in range(20)]  # 5.5 .. 15 K
+_r11awc_fd = _r11ar_try(_r11awc_full_draw, _R11AWC_LIFTS, True)
+_r11awc_fd_rated = _r11ar_try(_r11awc_full_draw, [5.0], True)
+_r11awc_fd_flow = _r11ar_try(lambda: [
+    _r11awc_pa._full_draw_c(_r11awc_NS(config={"flow_min_lift_k": k, "space_setpoint_unit": "flow"}, state=None),
+                            _R11AWC_CEIL) for k in _R11AWC_LIFTS])
+R.check(
+    "P3 (carry 2): on a return-unit set-point at configured lifts 5.5 to 15 K the full-draw set-point is never the "
+    "floor-level write, and the floor's lift is the one the full draw reads",
+    _r11ar_ok(_r11awc_fd, lambda r: r[0] == 780 and r[1] == [])
+    and _r11awc_pa._floor_lift_k(_r11awc_NS(config={"flow_min_lift_k": 9.0}, state=None))
+    == _r11awc_tm.start_flow_min_lift_k({"flow_min_lift_k": 9.0}),
+    f"{(_r11awc_fd[0], _r11awc_fd[1][:3]) if isinstance(_r11awc_fd, tuple) else _r11awc_fd!r}",
+)
+R.check(
+    "P3 (carry 2) null control: a flow-unit target's full draw is the ceiling at every lift, and a return unit at "
+    "the rated 5 K lift has no floor write at the full draw",
+    _r11ar_ok(_r11awc_fd_flow, lambda r: r == [_R11AWC_CEIL] * len(_R11AWC_LIFTS))
+    and _r11ar_ok(_r11awc_fd_rated, lambda r: r[0] == 39 and r[1] == []),
+    f"{_r11awc_fd_flow!r} {_r11awc_fd_rated!r}",
+)
+
+
+# ---- carry 2(2), class P11: a command is not lost to an entity that is unavailable when it is sent ----
+async def _r11awc_lost_scn(ha):
+    """The cycle's frequency, valve and circulation writes at entities reading unavailable, then at the same
+    commands with the entities available again. The double is the stub's own ``FakeServices.async_call``; ``ha``
+    makes it skip a call whose target reads unavailable, as Home Assistant's entity service call does."""
+    hass = _r11ar_hass()
+    entry = _r11ar_Entry(data=_r11ar_config(), entry_id=f"r11awc_{next(_R11AR_IDS)}")
+    c = _r11ar_coord(hass, entry)
+    real, landed = hass.services.async_call, []
+
+    async def double(domain, service, data=None, **kw):
+        if ha and (st := hass.states.get((data or {}).get("entity_id"))) is not None and st.state == "unavailable":
+            return None
+        landed.append((domain, service, data))
+        return await real(domain, service, data, **kw)
+    hass.services.async_call = double
+    c._mode = _R11AR_AUTO
+    c._optimization_result = _r11ar_plan("dd--dd--")
+    c._current_action = {"heat_pump_on": True, "displace_value": 2.0, "valve_target": 20.0}
+    for eid in ("number.freq", "number.valve", "switch.vvc"):
+        hass.states.get(eid).state = "unavailable"
+    await _r11ar_cycle(c, 1)
+    for eid in ("number.freq", "number.valve", "switch.vvc"):
+        hass.states.get(eid).state = _R11AR_BASE[eid]
+    c._freq_last_write = None
+    await _r11ar_cycle(c, 31)
+    return landed
+
+
+def _r11awc_lost(landed):
+    return {"freq": _r11ar_vals(landed, "number.freq") == [45],
+            "valve": _r11ar_vals(landed, "number.valve") == [20],
+            "pump": [s for _do, s, d in landed if _r11ar_key(d) == "switch.vvc"] == ["turn_off"]}
+
+
+_r11awc_ha = _r11ar_try(_r11ar_aio.run, _r11awc_lost_scn(True))
+_r11awc_fake = _r11ar_try(_r11ar_aio.run, _r11awc_lost_scn(False))
+for _r11awc_arm in ("freq", "valve", "pump"):
+    R.check(
+        f"P11 (carry 2), {_r11awc_arm}: a command first sent at an unavailable entity is delivered once the "
+        "entity is available again",
+        _r11ar_ok(_r11awc_ha, lambda r, a=_r11awc_arm: _r11awc_lost(r)[a]),
+        f"{_r11awc_ha!r}",
+    )
+    R.check(
+        f"P11 (carry 2) null control, {_r11awc_arm}: a double that lands every call loses no command",
+        _r11ar_ok(_r11awc_fake, lambda r, a=_r11awc_arm: _r11awc_lost(r)[a]),
+        f"{_r11awc_fake!r}",
+    )
+
+
 # ---- design note 3, a later key: a write racing the unload after the supply's restore landed ----
 async def _r11ar_late_race_scn(race):
     hass, entry, c, _written = await _r11ar_plant()
@@ -68043,6 +68365,195 @@ R.check(
 )
 
 
+# ---- R11-SEAM-actuation-writes A (D16-s1, D12-s3-02, D16-s2-03): grid, range, delivery, lead mode, gate, indoor boost ----
+from heatpump_optimizer import boost as _r11awa_boost  # noqa: E402
+from heatpump_optimizer import repairs as _r11awa_repairs  # noqa: E402
+from heatpump_optimizer import setpoint_check as _r11awa_sc  # noqa: E402
+
+
+def _r11awa_coord(states=None, config=None, duties="dd--dd--", plan=True):
+    """A coordinator on the round's plant: ``states`` update the entities, ``config`` the entry."""
+    hass = _r11ar_hass()
+    for ent, st in (states or {}).items():
+        hass.states.set(ent, st if hasattr(st, "attributes") else FakeState(st))
+    entry = _r11ar_Entry(data={**_r11ar_config(), **(config or {})}, entry_id=f"r11awa_{next(_R11AR_IDS)}")
+    c = _r11ar_coord(hass, entry)
+    c._mode = _R11AR_AUTO
+    if plan:
+        c._optimization_result = _r11ar_plan(duties)
+    return c
+
+
+async def _r11awa_freq(step, target=45.4, lo=20, hi=90):
+    c = _r11awa_coord({"number.freq": FakeState("70", attributes={"min": lo, "max": hi, "step": step})})
+    c._freq_map.recommend = lambda *_a, **_k: target
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=1))
+    c._last_optimization = _R11AR_T0 + timedelta(minutes=1)
+    c._current_action = {"heat_pump_on": True, "displace_value": 0.0, "valve_target": 22.0}
+    await c._command_frequency()
+    return [d["value"] for _do, s, d in c.hass.services.calls if d.get("entity_id") == "number.freq"]
+
+
+_r11awa_f_off = _r11ar_try(_r11ar_aio.run, _r11awa_freq(1))
+_r11awa_f_half = _r11ar_try(_r11ar_aio.run, _r11awa_freq(0.5, target=45.5))
+_r11awa_f_edge = _r11ar_try(_r11ar_aio.run, _r11awa_freq(1, target=95.0))
+R.check(
+    "D16-s1-01: a frequency target 45.4 Hz off a 1 Hz entity's step is written on the grid (45), "
+    "and one above the entity's maximum at the maximum",
+    _r11ar_ok(_r11awa_f_off, lambda r: r == [45]) and _r11ar_ok(_r11awa_f_edge, lambda r: r == [90]),
+    f"{_r11awa_f_off!r} / {_r11awa_f_edge!r}",
+)
+R.check(
+    "D16-s1-01 null control: a 45.5 Hz target on a 0.5 Hz entity is written unchanged",
+    _r11ar_ok(_r11awa_f_half, lambda r: r == [45.5]),
+    f"{_r11awa_f_half!r}",
+)
+
+
+# ---- D12-s3-02: the Fix stays inside the entity's own range ----
+def _r11awa_fix(lo, hi):
+    """(issue target, the value the confirmed Fix writes) on a tank set-point entity ranged [lo, hi]."""
+    c = _r11awa_coord({"number.dhw_set": FakeState("41", attributes={
+        "unit_of_measurement": "\u00b0C", "min": lo, "max": hi, "step": 1})}, plan=False)
+    c._thermal_params.dhw_legionella_enabled = True
+    c._thermal_params.dhw_legionella_temp = 60.0
+    c._thermal_params.dhw_min_temp = 45.0
+    c.hass.issues = []
+    _r11awa_sc.evaluate(c)
+    issue = next(i for i in c.hass.issues if i[1] == _r11awa_sc.ISSUE_DHW)
+    flow = _r11ar_aio.run(_r11awa_repairs.async_create_fix_flow(c.hass, _r11awa_sc.ISSUE_DHW, issue[2].get("data")))
+    flow.hass, flow.issue_id, flow.data = c.hass, _r11awa_sc.ISSUE_DHW, issue[2].get("data")
+    c.hass.services.calls.clear()
+    _r11ar_aio.run(flow.async_step_confirm({}))
+    return [d["value"] for _do, _s, d in c.hass.services.calls if d.get("entity_id") == "number.dhw_set"]
+
+
+_r11awa_capped = _r11ar_try(_r11awa_fix, 30, 55)
+_r11awa_holds = _r11ar_try(_r11awa_fix, 40, 65)
+R.check(
+    "D12-s3-02: the Fix on a tank set-point entity capped at 55 writes 55, never the floor 60 above its maximum",
+    _r11ar_ok(_r11awa_capped, lambda r: r == [55]),
+    f"{_r11awa_capped!r}",
+)
+R.check(
+    "D12-s3-02 null control: an entity whose range [40, 65] holds the floor is written 60 unchanged",
+    _r11ar_ok(_r11awa_holds, lambda r: r == [60]),
+    f"{_r11awa_holds!r}",
+)
+
+
+# ---- D16-s1-05: no record of a write Home Assistant skips ----
+async def _r11awa_unavail(state):
+    c = _r11awa_coord({"select.pump_mode": FakeState(state, attributes={"options": list(_R11AR_TUYA)})})
+    await _r11ar_cycle(c, 1)
+    calls = _r11ar_settle(c.hass)
+    return sorted(_r11ar_pa.state_for(c).written), _r11ar_n(calls, "select.pump_mode")
+
+
+_r11awa_un = _r11ar_try(_r11ar_aio.run, _r11awa_unavail("unavailable"))
+_r11awa_av = _r11ar_try(_r11ar_aio.run, _r11awa_unavail("Heating + DHW"))
+R.check(
+    "D16-s1-05: an arbiter write to a mode select reading unavailable leaves no record and sends no service call",
+    _r11ar_ok(_r11awa_un, lambda r: "mode" not in r[0] and r[1] == 0),
+    f"{_r11awa_un!r}",
+)
+R.check(
+    "D16-s1-05 null control: the same select available records the mode write and sends it",
+    _r11ar_ok(_r11awa_av, lambda r: "mode" in r[0] and r[1] == 1),
+    f"{_r11awa_av!r}",
+)
+
+
+# ---- D16-s2-03: a mode moved by a person while the switch reads off is led again ----
+async def _r11awa_lead(moved):
+    c = _r11awa_coord()
+    await _r11ar_cycle(c, 1)
+    _r11ar_settle(c.hass)
+    led = c.hass.states.get("select.pump_mode").state
+    if moved:
+        c.hass.states.get("select.pump_mode").state = "Heating"
+    c.hass.states.get("switch.hp").state = "off"
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=2))
+    await _r11ar_pa._lead_mode(c, True)
+    calls = _r11ar_settle(c.hass)
+    return led, [d["option"] for _do, s, d in calls if s == "select_option" and d.get("entity_id") == "select.pump_mode"]
+
+
+_r11awa_ld = _r11ar_try(_r11ar_aio.run, _r11awa_lead(True))
+_r11awa_ld0 = _r11ar_try(_r11ar_aio.run, _r11awa_lead(False))
+R.check(
+    "D16-s2-03: a mode select a person moved while the switch reads off is written back to the step's mode on switch-on",
+    _r11ar_ok(_r11awa_ld, lambda r: r[0] != "Heating" and r[1] == [r[0]]),
+    f"{_r11awa_ld!r}",
+)
+R.check(
+    "D16-s2-03 null control: an unmoved select writes nothing on switch-on",
+    _r11ar_ok(_r11awa_ld0, lambda r: r[1] == []),
+    f"{_r11awa_ld0!r}",
+)
+
+
+# ---- D16-s1-02: a space step with no Heating option does not ask a cold tank to charge ----
+async def _r11awa_gate(tank):
+    c = _r11awa_coord(
+        {"select.pump_mode": FakeState("Heat + DHW", attributes={"options": list(_R11AR_MODBUS)}),
+         "number.dhw_set": FakeState("50", attributes={"min": 10, "max": 63, "step": 1})},
+        duties="ssssssss")
+    c._current_state.dhw_temperature = tank
+    c._current_state.dhw_start_hysteresis_k = 5.0
+    await _r11ar_cycle(c, 1)
+    _r11ar_settle(c.hass)
+    return float(c.hass.states.get("number.dhw_set").state)
+
+
+_r11awa_cold = _r11ar_try(_r11ar_aio.run, _r11awa_gate(20.0))
+_r11awa_warm = _r11ar_try(_r11ar_aio.run, _r11awa_gate(48.0))
+R.check(
+    "D16-s1-02: a space step with no Heating option writes the tank set-point at tank 20 + hysteresis 5 = 25, "
+    "below the gate value",
+    _r11ar_ok(_r11awa_cold, lambda v: v == 25.0 < _r11ar_pa.DHW_GATE_C),
+    f"{_r11awa_cold!r} gate {_r11ar_pa.DHW_GATE_C}",
+)
+R.check(
+    "D16-s1-02 null control: at tank 48 the same row writes DHW_GATE_C as at base",
+    _r11ar_ok(_r11awa_warm, lambda v: v == _r11ar_pa.DHW_GATE_C),
+    f"{_r11awa_warm!r}",
+)
+
+
+# ---- D16-s1-03: a live space boost on an indoor set-point writes the boosted action's set-point ----
+async def _r11awa_indoor(boosted):
+    c = _r11awa_coord(
+        {"number.water_set": FakeState("20.5", attributes={"min": 5, "max": 30, "step": 0.5})},
+        {"space_setpoint_unit": "indoor"}, duties="ssssssss")
+    now = _R11AR_T0 + timedelta(minutes=1)
+    _r11ar_dt.freeze(now)
+    c._last_optimization = now
+    _r11awa_boost.adopt_plan(c, {"heat_pump_on": True, "displace_value": 0.0, "valve_target": 22.0, "setpoint": 21.0})
+    if boosted:
+        _r11awa_boost.held_for(c).set(_r11awa_boost.CHANNEL_SPACE, True, now)
+    _r11awa_boost.apply(c, _r11awa_boost.BoostOverlay(
+        float(c._thermal_model.params.max_electrical_power), float(c._opt_config.max_temp), float(c._ecl110_displace_max)))
+    await c._apply_action()
+    _r11ar_settle(c.hass)
+    return float(c.hass.states.get("number.water_set").state), c._current_action.get("setpoint")
+
+
+_r11awa_bo = _r11ar_try(_r11ar_aio.run, _r11awa_indoor(True))
+_r11awa_nb = _r11ar_try(_r11ar_aio.run, _r11awa_indoor(False))
+R.check(
+    "D16-s1-03: under a live space boost an indoor set-point is written the boosted action's set-point, "
+    "not the plan's room value 21",
+    _r11ar_ok(_r11awa_bo, lambda r: r[0] == r[1] != 21.0),
+    f"{_r11awa_bo!r}",
+)
+R.check(
+    "D16-s1-03 null control: with no boost the indoor set-point is written the plan's room value 21",
+    _r11ar_ok(_r11awa_nb, lambda r: r[0] == 21.0),
+    f"{_r11awa_nb!r}",
+)
+
+
 # ---- B14 (D7-s1-05): the two day-count notices share one raiser ----
 def _r11ar_guard(probe=False):
     """A coordinator whose guard is overdue: hot water and the cycle on, 20 days since the last one, a 7-day interval."""
@@ -68568,7 +69079,7 @@ _pa_run(_pa_rs2, 2)
 R.check(
     "a write the pump ignored before a restart is retried after it, not read as a manual change",
     _pa_rs2.set_modes == []
-    and not [i for i in getattr(_pa_rs2.hass, "issues", []) if i[1] == _pa.ISSUE_MANUAL],
+    and not [i for i in getattr(_pa_rs2.hass, "issues", []) if i[1] == _pa.arbiter_record.ISSUE_MANUAL],
     f"{_pa_rs2.set_modes=}",
 )
 _pa_rm = _PaCoord(_PA_TUYA)
@@ -68962,7 +69473,7 @@ R.check(
     f"{_pa.state_for(_pa_sd).written=} {_pa.state_for(_pa_sd_again).written=}",
 )
 _pa_stored = _PaCoord(_PA_TUYA)
-_p8_issues.create_issue(_pa_stored.hass, "heatpump_optimizer", _pa.ISSUE_MANUAL)
+_p8_issues.create_issue(_pa_stored.hass, "heatpump_optimizer", _pa.arbiter_record.ISSUE_MANUAL)
 _pa_aio.run(_pa._store(_pa_stored).async_save({
     "manual": "select.pump_mode: Heating (set by the optimizer: DHW)",
     "written": {},
@@ -68972,7 +69483,7 @@ _pa_aio.run(_pa.release(_pa_stored))
 R.check(
     "a v6.6.12 stand-down on record clears its repair on load, and unloading writes nothing",
     _pa_stored.writes() == []
-    and not [i for i in getattr(_pa_stored.hass, "issues", []) if i[1] == _pa.ISSUE_MANUAL],
+    and not [i for i in getattr(_pa_stored.hass, "issues", []) if i[1] == _pa.arbiter_record.ISSUE_MANUAL],
     f"{_pa_stored.writes()} {getattr(_pa_stored.hass, 'issues', [])}",
 )
 _pa_sw = _PaCoord(_PA_TUYA)
@@ -70977,7 +71488,7 @@ async def _p6_switch(eid):
 from heatpump_optimizer import circulation as _circ  # noqa: E402
 async def _p6_pump(eid):
     key = eid.split(".p6_", 1)[1]  # the census names each entity after the slot it fills
-    coord = _p6_coord({}, **{key: eid})
+    coord = _p6_coord({eid: FakeState("off")}, **{key: eid})  # a write goes only to an entity with a state
     pump = _circ.SPACE if key == hp_const.CONF_SPACE_PUMP_ENTITY else _circ.DHW
     await _circ.command(coord.hass, coord.entry, coord._config, pump, True, "p6")
     await _circ.command(coord.hass, coord.entry, coord._config, pump, False, "p6")
@@ -71138,7 +71649,7 @@ async def _p6_off_ecl(eid):
 
 
 async def _p6_off_pumps(eid):
-    coord = _p6_coord({}, **{hp_const.CONF_VVC_PUMP_ENTITY: eid})
+    coord = _p6_coord({eid: FakeState("off")}, **{hp_const.CONF_VVC_PUMP_ENTITY: eid})
     await coord._async_drive_pumps()
     return coord.hass.services.calls
 
@@ -80173,6 +80684,478 @@ R.check(
 )
 
 
+# ---- R11-SEAM-actuation-writes B (D16-s2-01, D16-s2-02, D16-s2-04): the step tick re-derives each step's writes ----
+# The minute tick (pump_arbiter.supply_tick, armed by the cycle's note_supply) re-cuts the action at a plan-step
+# boundary and runs the step tail (disinfection follower, publish, frequency, valve, pumps) under the arbiter's
+# tail_lock; the supply switch is its second half. Driven on the r11ar plant: the production cycle (cut,
+# _apply_action, the tail under the lock), then the production tick, every assertion read from the calls the
+# device took. A symbol the base lacks fails its check by name (_r11ar_try), never the script.
+from heatpump_optimizer.optimizer import HeatPumpOptimizer as _r11awb_Opt  # noqa: E402
+
+# The r11ar plant this block reuses, named once so a block run alone resolves them (the guards below swallow a NameError).
+_R11AWB_PLANT = (_r11ar_aio, _r11ar_pa, _r11ar_dt, _r11ar_Entry, _r11ar_Reader, _r11ar_replace, _r11ar_plan, _r11ar_hass,
+                 _r11ar_config, _r11ar_coord, _r11ar_settle, _r11ar_key, _r11ar_try, _r11ar_ok, boost_mod, _R11AR_IDS, _R11AR_T0, _R11AR_AUTO,
+                 _r11ar_states, _R11AR_BASE, _R11AR_TUYA, _r11ar_json, _r11ar_Result, _r11ar_golden, _R11arCoord)
+_R11AWB_DISPLACE = [2.0, 6.0, 6.0, 6.0]  # the plan's own displace per step; ECL110 publishes it
+
+
+def _r11awb_plan(on=True):
+    """Four hot-water-free space steps from T0 whose displace differs between step 0 and step 1."""
+    base = _r11ar_plan("ssss")
+    return _r11ar_replace(base, displace_schedule=list(_R11AWB_DISPLACE), heat_pump_on_schedule=[on] * 4,
+                          valve_target_schedule=[20.0, 18.0, 18.0, 18.0])
+
+
+async def _r11awb_cycle(c, minute, plan):
+    """The production cycle at T0+minute: adopt and cut, apply, the step tail under the lock. Where the tree
+    has no step tail (the base) the same cycle runs in that tree's own order, so the nulls hold there."""
+    now = _R11AR_T0 + timedelta(minutes=minute)
+    _r11ar_dt.freeze(now)
+    c._optimization_result, c._last_optimization = plan, now
+    opt = _r11awb_Opt(c._thermal_model, c._ctx._opt_config)
+    if hasattr(c, "_async_step_tail"):
+        c._cut_action(opt)
+        await c._apply_action()
+        async with _r11ar_pa.state_for(c).tail_lock:
+            await c._async_step_tail()
+        return
+    await c._legionella.async_track_cycle(None)  # the base's follower ran before the solve's adoption
+    boost_mod.adopt_plan(c, opt.get_current_action(plan, now))
+    await c._apply_action()
+    await c._command_frequency()
+    await c._command_valve_target()
+    await c._async_drive_pumps()
+
+
+async def _r11awb_tick(c, minute):
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
+    held = _r11ar_pa.state_for(c)
+    wiring = getattr(held, "wiring", None) or _r11ar_pa.SupplyWiring(c.arbiter_inputs, boost_mod.held_for(c), c._write_supply)
+    if held.supply is not None or hasattr(held, "wiring"):  # the base arms its tick only with a supply switch
+        await _r11ar_pa.supply_tick(held, wiring)
+
+
+def _r11awb_coord(switch=True, hz=None):
+    hass = _r11ar_hass()
+    cfg = _r11ar_config()
+    if not switch:
+        cfg.pop("heat_pump_switch_entity")
+    entry = _r11ar_Entry(data=cfg, entry_id=f"r11awb_{next(_R11AR_IDS)}")
+    c = _r11ar_coord(hass, entry)
+    c._mode = _R11AR_AUTO
+    # input: a frequency map whose answer follows the step (40 Hz in step 0, 60 Hz after)
+    c._freq_map.recommend = lambda *_a, **_k: 40.0 if _r11ar_dt.now() < _R11AR_T0 + timedelta(minutes=15) else 60.0
+    return hass, c
+
+
+def _r11awb_vals(calls):
+    """What the device took: the last value per written thing, and the number of switch calls."""
+    last = {}
+    for _d, svc, data in calls:
+        k = _r11ar_key(data)
+        if k is not None:
+            last[k] = (data or {}).get("value", (data or {}).get("payload"))
+    return last, sum(1 for d, _s, _x in calls if d == "switch")
+
+
+async def _r11awb_boundary(switch):
+    """Cycle at minute 1 (step 0), tick inside step 0 (null), tick at minute 16 (step 1): the calls of each."""
+    hass, c = _r11awb_coord(switch)
+    plan = _r11awb_plan()
+    c._optimization_result = plan
+    await _r11awb_cycle(c, 1, plan)
+    _r11ar_settle(hass)
+    await _r11awb_tick(c, 5)
+    quiet = _r11ar_settle(hass)
+    await _r11awb_tick(c, 16)
+    return c, hass, quiet, _r11ar_settle(hass)
+
+
+for _r11awb_sw in (True, False):
+    _r11awb_r = _r11ar_try(lambda s=_r11awb_sw: _r11ar_aio.run(_r11awb_boundary(s)))
+    _r11awb_tag = "with switch.hp" if _r11awb_sw else "with no supply switch"
+    _r11awb_got = _r11ar_try(lambda r=_r11awb_r: _r11awb_vals(r[3]))
+    R.check(
+        f"D16-s2-01: a tick at the step boundary re-cuts and writes the new step's frequency, ECL110 displace "
+        f"and valve target ({_r11awb_tag})",
+        _r11ar_ok(_r11awb_got, lambda g: g[0].get("number.freq") == 60.0
+                  and g[0].get("mqtt:ecl110/displace/set") is not None
+                  and "6" in str(g[0]["mqtt:ecl110/displace/set"])
+                  and g[0].get("number.valve") == 18.0),
+        f"{_r11awb_got}",
+    )
+    _r11awb_q = _r11ar_try(lambda r=_r11awb_r: r[2])
+    R.check(
+        f"D16-s2-01 null control: a tick inside the unchanged step writes nothing ({_r11awb_tag})",
+        _r11ar_ok(_r11awb_q, lambda q: q == []),
+        f"{_r11awb_q}",
+    )
+    if not _r11awb_sw:
+        R.check(
+            "D16-s2-01 null control: with no supply switch configured no switch service call is made and "
+            "supply_held stays False",
+            _r11ar_ok(_r11awb_got, lambda g: g[1] == 0) and _r11ar_ok(_r11awb_r, lambda r: not _r11ar_pa.state_for(r[0]).supply_held),
+            f"{_r11awb_got}",
+        )
+
+
+# Note 9: a frequency write the rate limit refused at the boundary is sent by a later tick in the same step.
+async def _r11awb_retry(refuse):
+    hass, c = _r11awb_coord(True)
+    plan = _r11awb_plan()
+    await _r11awb_cycle(c, 1 if not refuse else 12, plan)  # the cycle's own write stamps the rate limit
+    _r11ar_settle(hass)
+    await _r11awb_tick(c, 15)  # the boundary: inside FREQ_WRITE_MIN_INTERVAL_S of minute 12 when refusing
+    at_boundary = _r11awb_vals(_r11ar_settle(hass))[0].get("number.freq")
+    later = []
+    for m in (16, 17, 19):
+        await _r11awb_tick(c, m)
+        later.append(_r11awb_vals(_r11ar_settle(hass))[0].get("number.freq"))
+    return at_boundary, later
+
+
+_r11awb_ref = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_retry(True)))
+_r11awb_free = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_retry(False)))
+R.check(
+    "D16-s2-01 (note 9): a frequency write refused by its rate limit at the boundary is sent by a later "
+    "minute's tick in the same step: the first tick past FREQ_WRITE_MIN_INTERVAL_S (minute 17), once",
+    _r11ar_ok(_r11awb_ref, lambda r: r[0] is None and r[1] == [None, 60.0, None]),
+    f"{_r11awb_ref}",
+)
+R.check(
+    "D16-s2-01 null control: no refusal at the boundary -> no later write",
+    _r11ar_ok(_r11awb_free, lambda r: r[1] == [None, None, None]),
+    f"{_r11awb_free}",
+)
+
+
+# Invariant 7: a tick fired while the tail holds the lock writes nothing; the next minute's tick does.
+async def _r11awb_locked(held_lock):
+    hass, c = _r11awb_coord(True)
+    plan = _r11awb_plan()
+    await _r11awb_cycle(c, 1, plan)
+    _r11ar_settle(hass)
+    held = _r11ar_pa.state_for(c)
+    if held_lock:
+        await held.tail_lock.acquire()
+    try:
+        # Bounded: a tick that queued behind the held lock would wait for it forever.
+        await _r11ar_aio.wait_for(_r11awb_tick(c, 16), 30)
+        first = _r11awb_vals(_r11ar_settle(hass))[0]
+    finally:
+        if held_lock:
+            held.tail_lock.release()
+    await _r11awb_tick(c, 17)
+    return first, _r11awb_vals(_r11ar_settle(hass))[0]
+
+
+_r11awb_l = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_locked(True)))
+_r11awb_f = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_locked(False)))
+R.check(
+    "D16-s2-01 (invariant 7): a tick fired while tail_lock is held writes nothing; the next minute's tick writes "
+    "the step",
+    _r11ar_ok(_r11awb_l, lambda r: r[0] == {} and r[1].get("number.freq") == 60.0),
+    f"{_r11awb_l}",
+)
+R.check(
+    "D16-s2-01 null control: lock free -> the first tick writes the step",
+    _r11ar_ok(_r11awb_f, lambda r: r[0].get("number.freq") == 60.0),
+    f"{_r11awb_f}",
+)
+
+
+# Note 4 and carry 2's stale-step class sweep: the peak guard's transition publishes the step covering now.
+async def _r11awb_guard(minute):
+    hass, c = _r11awb_coord(True)
+    plan = _r11awb_plan()
+    await _r11awb_cycle(c, 1, plan)  # the action is cut for step 0 (displace 2)
+    _r11ar_settle(hass)
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
+    out = []
+    for state in (True, False):  # engage, then release
+        c._peak_guard.suppressing = state
+        await c._async_peak_guard_transition()
+        pubs = [d for _do, s, d in _r11ar_settle(hass) if s == "publish" and d.get("topic") == "ecl110/displace/set"]
+        out.append(str(pubs[-1]["payload"]) if pubs else None)
+    return out
+
+
+_r11awb_g = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_guard(16)))
+_r11awb_g0 = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_guard(5)))
+R.check(
+    "Stale-step sweep (D16-s2-01): the peak guard's release publishes the displacement of the step "
+    "covering now (6), not the stale cut action's (2); its engage publishes that step's value less the same nudge",
+    _r11ar_ok(_r11awb_g, lambda g: g[1] == "6" and not isinstance(_r11awb_g0, BaseException)
+              and int(g[0]) == 6 - (int(_r11awb_g0[1]) - int(_r11awb_g0[0]))),
+    f"{_r11awb_g} (null {_r11awb_g0})",
+)
+R.check(
+    "Stale-step sweep null control: a guard transition inside the step the action was cut for publishes "
+    "that action's value (2) on release",
+    _r11ar_ok(_r11awb_g0, lambda g: g[1] == "2" and int(g[0]) < 2),
+    f"{_r11awb_g0}",
+)
+
+
+# D16-s2-02: the disinfection follower runs in the tail after adoption, so the switch is on inside the window.
+async def _r11awb_disinfect(window):
+    hass, c = _r11awb_coord(True)
+    plan = _r11awb_plan()
+    if window:
+        plan = _r11ar_replace(plan, dhw_reasons=[None, "legionella", "legionella", "legionella"])
+    c._legionella.disinfect.observe(_r11ar_Reader(hass, dict(c.entry.data)))
+    await _r11awb_cycle(c, 16, plan)  # one cycle, cut inside the booked window's first step
+    _r11ar_settle(hass)
+    return hass.states.get("switch.dis").state
+
+
+_r11awb_dw = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_disinfect(True)))
+_r11awb_dn = _r11ar_try(lambda: _r11ar_aio.run(_r11awb_disinfect(False)))
+R.check(
+    "D16-s2-02: the disinfection switch turns on on the cycle that adopts a plan booking the window (the "
+    "follower runs in the tail after adoption)",
+    _r11ar_ok(_r11awb_dw, lambda s: s == "on"),
+    f"{_r11awb_dw}",
+)
+R.check(
+    "D16-s2-02 null control: no window booked -> the switch is not turned on",
+    _r11ar_ok(_r11awb_dn, lambda s: s == "off"),
+    f"{_r11awb_dn}",
+)
+
+# D16-s2-04: a stop on a qualifying pass keeps the feedback run for one FEEDBACK_WINDOW; a non-qualifying pass resets.
+_R11AWB_RET = "sensor.r11awb_return"
+
+
+def _r11awb_fb(power, on=True, passes=((60, True),)):
+    """A running run last seen a minute ago, then one pass per ``(seconds later, ...)`` at ``power`` kW:
+    ``(run, run kept, held.feedback)`` after the last."""
+    hass = _r11ar_hass()
+    hass.states.set(_R11AWB_RET, FakeState("27.0", unit="°C"))
+    cfg = {**_r11ar_config(), "heat_pump_return_temp_entity": _R11AWB_RET}
+    c = _r11ar_coord(hass, _r11ar_Entry(data=cfg, entry_id=f"r11awb_{next(_R11AR_IDS)}"))
+    c._mode = _R11AR_AUTO
+    t = _R11AR_T0 + timedelta(minutes=30)
+    _r11ar_dt.freeze(t)
+    c._optimization_result = _r11ar_plan("ssssssss")
+    held = _r11ar_pa.state_for(c)
+    rec = held.feedback = _r11ar_pa.FeedbackRun(t - timedelta(minutes=10), 26.4, t - timedelta(seconds=60))
+    rec.running = True
+    rec.samples.append((t - timedelta(seconds=60), 1.5))
+    out = None
+    for secs, _ in passes:
+        now = t + timedelta(seconds=secs - 60)
+        _r11ar_dt.freeze(now)
+        inp = _r11ar_replace(c.arbiter_inputs(), measured_power_kw=power)
+        out = _r11ar_pa._feedback(held, inp, now, 26.4, on)
+    return rec, held.feedback, out
+
+
+_r11awb_w = _r11ar_pa.FEEDBACK_WINDOW.total_seconds()
+# one stop pass; a stop at exactly one window after the first (still kept); one pass past the window
+_r11awb_a = _r11ar_try(lambda: _r11awb_fb(0.0, passes=((60, 0),)))
+_r11awb_b = _r11ar_try(lambda: _r11awb_fb(0.0, passes=((60, 0), (60 + _r11awb_w, 0))))
+_r11awb_c = _r11ar_try(lambda: _r11awb_fb(0.0, passes=((60, 0), (60 + _r11awb_w, 0), (60 + _r11awb_w + 60, 0))))
+R.check(
+    "D16-s2-04: a compressor stop on a qualifying pass keeps the run (not reset) and sets its stopped instant",
+    _r11ar_ok(_r11awb_a, lambda r: r[1] is r[0] and r[0].stopped is not None and not r[0].running),
+    f"{_r11awb_a}",
+)
+R.check(
+    "D16-s2-04: the run is kept for at most one FEEDBACK_WINDOW of stop (kept at the window, reset a pass later)",
+    _r11ar_ok(_r11awb_b, lambda r: r[1] is r[0]) and _r11ar_ok(_r11awb_c, lambda r: r[1] is not r[0]),
+    f"at window {_r11awb_b}; past it {_r11awb_c}",
+)
+_r11awb_n1 = _r11ar_try(lambda: _r11awb_fb(0.0, on=False))
+_r11awb_n2 = _r11ar_try(lambda: _r11awb_fb(None))
+R.check(
+    "D16-s2-04 null control: a non-qualifying pass, or a missing meter reading, resets the run as before",
+    _r11ar_ok(_r11awb_n1, lambda r: r[1] is None and r[2] == 26.4)
+    and _r11ar_ok(_r11awb_n2, lambda r: r[1] is not r[0] and r[2] == 26.4),
+    f"off pass {_r11awb_n1}; no reading {_r11awb_n2}",
+)
+
+
+# ---- R11-SEAM-actuation-writes G (design notes 5, 7, 10) ----
+# Note 5: the disinfection notice stands or clears with the confirmed cycle within one cycle, whatever order the
+# follower and check_overdue run in. Note 7: the map folds a sent value into the bucket of the value on the entity's
+# grid. Note 10: a tick queued across a solve changes nothing in a step, writes the newer step's action across a
+# boundary, and the gate refuses it over an experiment's override. A symbol the base lacks fails its check by name.
+_R11AWG_PLANT = (_R11AWB_PLANT, _R11AWB_DISPLACE, _r11awb_coord, _r11awb_plan, _r11awb_cycle, _r11awb_tick, _r11awb_vals, _r11awb_Opt, _r11ar_aio, _r11ar_dt,
+                 _r11ar_pa, _r11ar_try, _r11ar_ok, _r11ar_settle, _r11ar_replace, _r11ar_Reader, _r11ar_states, boost_mod,
+                 _R11AR_T0, FakeState)
+
+
+def _r11awg_overdue(c):
+    return [i for i in getattr(c.hass, "issues", []) if i[1] == "dhw_legionella_overdue"]
+
+
+# Note 5. One cycle = the observer on the tank reading (as the cycle's observe), then the tail's follower.
+async def _r11awg_notice(tank_c, window):
+    hass, c = _r11awb_coord(True)
+    hass.states.set("sensor.tank", FakeState(str(tank_c), unit="°C"))
+    g = c._legionella
+    g._config = {**dict(c.entry.data), "dhw_temp_entity": "sensor.tank"}  # the notice watches an install with a probe
+    c._thermal_params.dhw_enabled = c._thermal_params.dhw_legionella_enabled = True
+    c._thermal_params.dhw_legionella_interval_days = 7.0
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=16))
+    g.last_cycle = _r11ar_dt.now() - timedelta(days=20)
+    g.check_overdue()
+    raised = g.overdue_notice
+    plan = _r11awb_plan()
+    if window:
+        plan = _r11ar_replace(plan, dhw_reasons=[None, "legionella", "legionella", "legionella"])
+    await g.async_observe(tank_c, _r11ar_Reader(hass, dict(c.entry.data)))
+    await _r11awb_cycle(c, 16, plan)
+    return raised, g.overdue_notice, g.last_cycle, g.attempt
+
+
+_r11awg_n1 = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_notice(61.0, True)))
+_r11awg_n0 = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_notice(40.0, False)))
+R.check(
+    "D16-s2-02 (note 5): a boost the plan books and the tank completes (observer credit, follower after it in the "
+    "same cycle) clears the overdue notice within that cycle, last_cycle moved to now",
+    _r11ar_ok(_r11awg_n1, lambda r: r[0] is not None and r[1] is None and r[2] == _R11AR_T0 + timedelta(minutes=16)),
+    f"{_r11awg_n1}",
+)
+R.check(
+    "D16-s2-02 (note 5) null control: no cycle confirmed (cold tank, no window, no attempt) -> the overdue notice stays",
+    _r11ar_ok(_r11awg_n0, lambda r: r[0] is not None and r[1] == r[0] and r[3] is None),
+    f"{_r11awg_n0}",
+)
+
+
+# Note 7. The grid's step (10 Hz) on a 20..90 Hz entity: the decile mid 44.5 sits in bucket 3 but is sent as 40.
+async def _r11awg_bucket(target):
+    hass, c = _r11awb_coord(True)
+    hass.states.set("number.freq", FakeState("70", attributes={"min": 20, "max": 90, "step": 10}))
+    c._freq_map.recommend = lambda *_a, **_k: target
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=1))
+    await c._command_frequency()
+    sent = [d["value"] for _do, s, d in _r11ar_settle(hass) if d.get("entity_id") == "number.freq"]
+    reported, hz_min, hz_max, _src = c._freq_entity_reading()
+    c._freq_map.observe(reported, 2.0, hz_min, hz_max)  # the fold path folds the entity's own reading
+    return sent, reported, sorted(c._freq_map.buckets), int((sent[-1] - hz_min) / ((hz_max - hz_min) / 10.0))
+
+
+_r11awg_b = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_bucket(44.5)))
+_r11awg_g = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_bucket(40.0)))
+R.check(
+    "D16-s1-01 (note 7): a target off the entity's 10 Hz grid is sent on it (44.5 -> 40) and the map's evidence "
+    "bucket is that of the value sent (decile 2), not of the unrounded target (decile 3)",
+    _r11ar_ok(_r11awg_b, lambda r: r[0] == [40.0] and r[1] == 40.0 and r[2] == [r[3]] == [2]),
+    f"{_r11awg_b}",
+)
+R.check(
+    "D16-s1-01 (note 7) null control: a target already on the grid (40) lands in its own bucket (decile 2)",
+    _r11ar_ok(_r11awg_g, lambda r: r[0] == [40.0] and r[2] == [r[3]] == [2]),
+    f"{_r11awg_g}",
+)
+
+
+# Note 10. A solve's cut, the tick, then the cycle's write half, at the clocks given.
+def _r11awg_cut(c, plan, minute):
+    now = _R11AR_T0 + timedelta(minutes=minute)
+    _r11ar_dt.freeze(now)
+    c._optimization_result, c._last_optimization = plan, now
+    opt = _r11awb_Opt(c._thermal_model, c._ctx._opt_config)
+    if hasattr(c, "_cut_action"):
+        c._cut_action(opt)
+    else:
+        boost_mod.adopt_plan(c, opt.get_current_action(plan, now))
+
+
+async def _r11awg_write(c, minute):
+    _r11ar_dt.freeze(_R11AR_T0 + timedelta(minutes=minute))
+    await c._apply_action()
+    if hasattr(c, "_async_step_tail"):
+        async with _r11ar_pa.state_for(c).tail_lock:
+            await c._async_step_tail()
+    else:
+        await c._command_frequency()
+        await c._command_valve_target()
+        await c._async_drive_pumps()
+
+
+async def _r11awg_queued(tick_at, cut_at, write_at, override=False):
+    """Armed by a cycle at minute 1 on plan P0; a new plan P1 (displace 9 from step 1) is cut at ``cut_at``;
+    ``tick_at`` (or None) fires a tick before the cycle's write half at ``write_at``. The calls after the arming."""
+    hass, c = _r11awb_coord(True)
+    await _r11awb_cycle(c, 1, _r11awb_plan())
+    _r11ar_settle(hass)
+    p1 = _r11ar_replace(_r11awb_plan(), displace_schedule=[2.0, 9.0, 9.0, 9.0])
+    _r11awg_cut(c, p1, cut_at)
+    if override:  # what _run_system_identification lays over the cut action (it rides adopt_plan)
+        boost_mod.adopt_plan(c, {**c._current_action, "mode": "system_identification", "displace_value": 7.0,
+                                 "power": 1.0, "heat_pump_on": True})
+    if tick_at is not None:
+        await _r11awb_tick(c, tick_at)
+    mid = _r11ar_settle(hass)
+    await _r11awg_write(c, write_at)
+    after = _r11ar_settle(hass)
+    final = dict(c._current_action)
+    boost_mod.held_for(c).until[boost_mod.CHANNEL_SPACE] = _R11AR_T0 + timedelta(hours=2)
+    overlay = getattr(c, "_overlay_boost", lambda: None)  # the base has no re-cut, so no overlay seam
+    overlay()
+    once = dict(c._current_action)
+    overlay()
+    return mid, after, final, once, dict(c._current_action)
+
+
+# (a) the tick inside the step the solve cut for changes nothing: the same calls as the run without it.
+_r11awg_ta = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_queued(16, 16, 16)))
+_r11awg_tn = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_queued(None, 16, 16)))
+R.check(
+    "D16-s2-01 (note 10a): a tick fired after the solve's cut and before _apply_action in the same step writes "
+    "nothing and leaves the cycle's own calls what they are without it",
+    _r11ar_ok(_r11awg_ta, lambda r: r[0] == [] and r[1] == _r11awg_tn[1] and _r11awb_vals(r[1])[0].get("number.freq") == 60.0),
+    f"{_r11awg_ta} vs {_r11awg_tn}",
+)
+R.check(
+    "D16-s2-01 (note 10a) null control: the cycle without a tick writes the step's own values (60 Hz, displace 9)",
+    _r11ar_ok(_r11awg_tn, lambda r: _r11awb_vals(r[1])[0].get("number.freq") == 60.0
+              and "9" in str(_r11awb_vals(r[1])[0].get("mqtt:ecl110/displace/set"))),
+    f"{_r11awg_tn}",
+)
+
+# (b) the solve cut P1 inside step 0, the clock is in step 1 when the tick and the write half run.
+_r11awg_tb = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_queued(16, 14, 16)))
+_r11awg_tbn = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_queued(None, 14, 16)))
+R.check(
+    "D16-s2-01 (note 10b): across a boundary the action the cycle writes is the newer step's, cut from the new plan "
+    "(displace 9, 60 Hz); a boost overlay re-laid on it changes nothing (idempotent), though a live boost does overlay",
+    _r11ar_ok(_r11awg_tb, lambda r: r[2].get("displace_value") == 9.0
+              and "9" in str(_r11awb_vals(r[0] + r[1])[0].get("mqtt:ecl110/displace/set"))
+              and _r11awb_vals(r[0] + r[1])[0].get("number.freq") == 60.0 and r[3] == r[4] and r[3] != r[2]),
+    f"{_r11awg_tb}",
+)
+R.check(
+    "D16-s2-01 (note 10b) null control: with no tick queued the cycle writes the action cut at the solve (step 0's "
+    "displace 2); the tick is what carries the newer step",
+    _r11ar_ok(_r11awg_tbn, lambda r: r[2].get("displace_value") == 2.0
+              and "2" in str(_r11awb_vals(r[1])[0].get("mqtt:ecl110/displace/set"))),
+    f"{_r11awg_tbn}",
+)
+
+# (c) an experiment's override over the cut action: the gate refuses the re-cut, the experiment's action stays.
+_r11awg_tc = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_queued(16, 14, 16, override=True)))
+_r11awg_tcn = _r11ar_try(lambda: _r11ar_aio.run(_r11awg_queued(16, 14, 16, override=False)))
+R.check(
+    "D16-s2-01 (note 10c): a tick after the experiment's override is refused by the gate (no re-cut, no tail): the "
+    "experiment's action stays and nothing but it is published",
+    _r11ar_ok(_r11awg_tc, lambda r: r[0] == [] and r[2].get("mode") == "system_identification"
+              and r[2].get("displace_value") == 7.0),
+    f"{_r11awg_tc}",
+)
+R.check(
+    "D16-s2-01 (note 10c) null control: the same tick with no experiment re-cuts and writes the new step "
+    "(60 Hz, displace 9)",
+    _r11ar_ok(_r11awg_tcn, lambda r: _r11awb_vals(r[0])[0].get("number.freq") == 60.0
+              and r[2].get("displace_value") == 9.0),
+    f"{_r11awg_tcn}",
+)
+
+
 # ---- The round-3 design (design/R11-OUTSIDE-SELF-SETTING-PUMP at 0acbbc8b91):
 # a randomized dither of the scale, no fold while the verdict is pending.
 # Figures are the note's and the owner's three decisions, as literals:
@@ -82607,6 +83590,7 @@ def _wrr_command(unit, extra=None, inlet=None, inlet_key=None):
     coord._current_action = {"power": 6.0, "dhw_power": 0.0}
     coord._measured_power = 2.3
     _bst_pa.state_for(coord).written["space_setpoint"] = (40.0, _BST_T0)
+    _wrr_command.lift = _bst_pa._floor_lift_k(coord.arbiter_inputs())  # the floor write's lift, as the full draw reads it
     return _bst_pa._flow_command(coord.arbiter_inputs(), _bst_pa.state_for(coord))
 
 
@@ -82626,15 +83610,18 @@ R.check(
     f"return {_wrr_ret} flow {_wrr_flow} indoor {_wrr_indoor}",
 )
 # D1 (review): a return target at the ceiling commands the pump's top only
-# while the measured return sits at least the rated lift below the ceiling.
-_WRR_FULL_OFF = 38.0 + _SP_LIFT
-_wrr_edge = _wrr_command("return", _WRR_CMD, inlet=38.0 - _SP_LIFT)
-_wrr_tight = _wrr_command("return", _WRR_CMD, inlet=38.0 - _SP_LIFT + 0.5)
+# while the measured return sits at least the floor write's lift (class P3) below the ceiling.
+# Class P3 (carry 2 of R11-SEAM-actuation-writes): the full draw reads the floor write's lift, not the rated one.
+_wrr_command("return", _WRR_CMD, inlet=30.0)
+_WRR_LIFT = _wrr_command.lift
+_WRR_FULL_OFF = 38.0 + _WRR_LIFT
+_wrr_edge = _wrr_command("return", _WRR_CMD, inlet=38.0 - _WRR_LIFT)
+_wrr_tight = _wrr_command("return", _WRR_CMD, inlet=38.0 - _WRR_LIFT + 0.5)
 _wrr_blind = _wrr_command("return", _WRR_CMD)
 _wrr_valve = _wrr_command("return", _WRR_CMD, inlet=30.0, inlet_key=_SP_VALVE)
 _wrr_flow_tight = _wrr_command("flow", _WRR_CMD, inlet=37.0)
 R.check(
-    "a return target's ceiling is a max-draw set-point only with the rated lift of "
+    "a return target's ceiling is a max-draw set-point only with the floor write's lift (class P3) of "
     "headroom over the measured return: at exactly that headroom it is, with less, with "
     "no return-side reading, or with only the valve outlet it is reported one lift above "
     "the ceiling, where no write reaches; a flow target's never moves",
@@ -86365,7 +87352,7 @@ async def _ls_events_inside_learners():
     the house-loss await of one ``_update_current_state``."""
     coord = _ls_guard_coord()
     coord._current_action["displace_value"] = 2.0
-    track, learn = coord._legionella.async_track_cycle, coord._async_learn_house_heat_loss
+    track, learn = coord._legionella.async_observe, coord._async_learn_house_heat_loss  # the cycle's legionella await
 
     async def _track(*args, **kwargs):
         coord._async_handle_ecl110_state_message(
@@ -86376,7 +87363,7 @@ async def _ls_events_inside_learners():
         _ls_engage_guard(coord)
         return await learn(*args, **kwargs)
 
-    coord._legionella.async_track_cycle = _track
+    coord._legionella.async_observe = _track
     coord._async_learn_house_heat_loss = _learn
     await coord._update_current_state()
     expect = coord._thermal_model.update_ecl110_displace_state(
@@ -89558,11 +90545,26 @@ _SA_DUTIES = "s-ss--s-s---ss-s"
 
 def _sa_plan():
     n = len(_SA_DUTIES)
-    return SimpleNamespace(
+    # A real result: the step tick re-cuts the action from the plan, which reads the whole record.
+    return _OptResult(
         timestamps=[_SA_T0 + timedelta(minutes=15 * i) for i in range(n)],
         power_schedule=[1.5 if c == "s" else 0.0 for c in _SA_DUTIES],
         dhw_power_schedule=[0.0] * n,
         optimal_setpoints=[21.0] * n,
+        prices=[1.0] * n,
+        room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0, status="ok",
+    )
+
+
+def _sa_real(timestamps, power_schedule, dhw_power_schedule, optimal_setpoints):
+    """A real result, as ``_sa_plan``: the step tick re-cuts the action from it, which reads the whole record."""
+    n = len(timestamps)
+    return _OptResult(
+        timestamps=timestamps, power_schedule=power_schedule, dhw_power_schedule=dhw_power_schedule,
+        optimal_setpoints=optimal_setpoints, prices=[1.0] * n,
+        room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0, status="ok",
     )
 
 
@@ -89710,7 +90712,7 @@ async def _sa_guarded(guard=None):
         armed_before = held.supply_unsub is not None and not dropped
         if guard == "unload":
             await _sa_pa.release(coord)
-        return writes, armed_before, dropped == ticks and held.supply_unsub is None
+        return writes, armed_before, dropped == ticks and held.supply_unsub is None, held.supply_held
     finally:
         _sa_dt.freeze(None)
         _sa_pa.async_track_time_interval = armed
@@ -89742,8 +90744,12 @@ R.check(
     f"unload {_sa_g['unload']}; kept {_sa_g[None]}",
 )
 R.check(
-    "an install with no supply switch arms no step tick, where one with a switch arms it",
-    _sa_g["no_switch"][:2] == ([], False) and _sa_g[None][1] is True,
+    # Design 28bedac8a6 section 2 "Arming", invariant 6: the tick arms on every install; with no switch it
+    # makes no switch call and the supply is never held.
+    "an install with no supply switch arms the step tick but makes no switch call and holds no supply, "
+    "where one with a switch arms it and writes",
+    _sa_g["no_switch"][0] == [] and _sa_g["no_switch"][1] is True and _sa_g["no_switch"][3] is False
+    and _sa_g[None][1] is True,
     f"no switch {_sa_g['no_switch']}; switch {_sa_g[None]}",
 )
 # The tick writes through the cycle's gate, ``_write_supply``, never around
@@ -89767,7 +90773,7 @@ async def _sa_gate_tick(cut=False, blocked=False):
     coord._mode = "auto"
     t0 = _SA_T0 - timedelta(minutes=15)
     duties = "s-ss"
-    coord._optimization_result = SimpleNamespace(
+    coord._optimization_result = _sa_real(
         timestamps=[t0 + timedelta(minutes=15 * i) for i in range(len(duties))],
         power_schedule=[1.5 if c == "s" else 0.0 for c in duties],
         dhw_power_schedule=[0.0] * len(duties),
@@ -89921,7 +90927,7 @@ async def _mb_run(lead=True, duty="control", mode_entity=True, switch="off", via
         _mb_inputs = coord.arbiter_inputs
         coord.arbiter_inputs = lambda: _mb_replace(_mb_inputs(), disinfecting=True)
     t0 = _SA_T0 - timedelta(minutes=15)
-    coord._optimization_result = SimpleNamespace(
+    coord._optimization_result = _sa_real(
         timestamps=[t0, _SA_T0], power_schedule=[0.0, 1.5 if space else 0.0],
         dhw_power_schedule=[0.0, 0.0 if space else 2.0],
         optimal_setpoints=[21.0, 21.0],
@@ -90118,7 +91124,7 @@ async def _ms_stale(minute):
     coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe"},
                                   entry_id=f"ms{next(_MS_IDS)}"))
     coord._mode = "auto"
-    coord._optimization_result = SimpleNamespace(
+    coord._optimization_result = _sa_real(
         timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)], power_schedule=[1.5, 0.0],
         dhw_power_schedule=[0.0, 0.0], optimal_setpoints=[21.0, 21.0])
     armed = _sa_pa.async_track_time_interval
@@ -90161,7 +91167,7 @@ async def _ms_cycle(minute, *, sched=(1.5, 0.0), cut=True, mode="auto", boosted=
     coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe"},
                                   entry_id=f"ms{next(_MS_IDS)}"))  # a persisted off-restore record is per entry id
     coord._mode = mode
-    coord._optimization_result = SimpleNamespace(
+    coord._optimization_result = _sa_real(
         timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)], power_schedule=list(sched),
         dhw_power_schedule=[0.0, 0.0], optimal_setpoints=[21.0, 21.0])
     armed, real = _sa_pa.async_track_time_interval, _sa_pa.cycle_supply
@@ -90267,10 +91273,14 @@ async def _ms_run(duties, switch, events, until=20, off_at=None, entity="switch.
     hass = FakeHass({} if not entity else {entity: FakeState(switch[0], last_updated=_SA_T0 + timedelta(minutes=switch[1]))})
     coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_switch_entity": entity, "pump_duty_mode": "observe"}))
     coord._mode = "auto"
-    coord._optimization_result = SimpleNamespace(
-        timestamps=[_SA_T0 + timedelta(minutes=15 * i) for i in range(len(duties))],
+    n = len(duties)  # a real result: the step tick re-cuts the action from it, which reads the whole record
+    coord._optimization_result = _OptResult(
+        timestamps=[_SA_T0 + timedelta(minutes=15 * i) for i in range(n)],
         power_schedule=[1.5 if c == "s" else 0.0 for c in duties],
-        dhw_power_schedule=[0.0] * len(duties), optimal_setpoints=[21.0] * len(duties)) if plan else None
+        dhw_power_schedule=[0.0] * n, optimal_setpoints=[21.0] * n, prices=[1.0] * n,
+        room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0, status="ok",
+    ) if plan else None
     writes, frozen = [], None
     try:
         for m in range(until + 1):
@@ -93949,12 +94959,13 @@ def _rp2_share(minutes_in):
 
 
 _rp2_real = (_rp2_share(5.9), _rp2_share(6.1), _pa.ArbiterState().log.maxlen)
-_rp2_saved = _pa.PLAN_STEP_MINUTES
-_pa.PLAN_STEP_MINUTES = 30
+from heatpump_optimizer import arbiter_record as _rp2_ar  # noqa: E402  (the record's log reads its own width)
+_rp2_saved = _pa.PLAN_STEP_MINUTES, _rp2_ar.PLAN_STEP_MINUTES
+_pa.PLAN_STEP_MINUTES = _rp2_ar.PLAN_STEP_MINUTES = 30
 try:
     _rp2_wide = (_rp2_share(11.9), _rp2_share(12.1), _pa.ArbiterState().log.maxlen)
 finally:
-    _pa.PLAN_STEP_MINUTES = _rp2_saved
+    _pa.PLAN_STEP_MINUTES, _rp2_ar.PLAN_STEP_MINUTES = _rp2_saved
 R.check(
     "R10-PROD-RESIDUE-PINS #2365: a 40 % hot-water share splits at minute 12 of a "
     "30-minute step (6 of a 15-minute one) and the log holds a day of steps",
@@ -96414,6 +97425,11 @@ def _fb_end_stale(coord, held):
     _fb_pa._feedback(held, coord.arbiter_inputs(), _FB_NOW, 26.4, True)
 
 
+def _fb_end_stop_late(coord, held):
+    coord.power = 0.0
+    _fb_pa._feedback(held, coord.arbiter_inputs(), _FB_NOW + timedelta(seconds=_FB_WIN_S + 60), 26.4, True)
+
+
 def _fb_end_restart(coord, held):
     _fb_aio.run(_fb_pa._persist(coord))
     _fb_pa._STATES.pop(coord, None)
@@ -96428,19 +97444,29 @@ def _fb_end_stop(coord, held):
 _fb_own_ends = {
     "off pass": _fb_own_after(lambda c, h: _fb_pa._feedback(h, c.arbiter_inputs(), _FB_NOW, 26.4, False)),
     "no base": _fb_own_after(lambda c, h: _fb_pa._feedback(h, c.arbiter_inputs(), _FB_NOW, None, True)),
-    "compressor stop": _fb_own_after(_fb_end_stop),
+    "compressor stop past the window": _fb_own_after(_fb_end_stop_late),
     "stale run": _fb_own_after(_fb_end_stale),
     "restart": _fb_own_after(_fb_end_restart),
 }
 print("CARRY8-RUN-ENDS", _fb_own_ends)
+# D16-s2-04 "Floor loop" (design 28bedac8a6): a stop on a qualifying pass keeps the run and its target for one
+# FEEDBACK_WINDOW, so inside it the run (and the own-write fact in its prev_c) is kept, and past it reset above.
+_fb_stop_kept = _fb_own_after(_fb_end_stop)
 R.check(
     "R10-ARBITER-OFF-RESTORE x R10-WATER-SETPOINT-FEEDBACK (Carry 8, round 2): the "
     "own-write fact survives every end of the loop run while the dropped write is "
-    "held -- an off pass, a missing base, a compressor stop, a stale run, a restart: "
+    "held -- an off pass, a missing base, a compressor stop past the window, a stale run, a restart: "
     "the arm after it sends the write and captures 30.0, not the own 26.0",
     all(after is True and prev is None and baseline == 30.0 for baseline, prev, after in _fb_own_ends.values()),
     f"(baseline, run prev_c after, after) {_fb_own_ends}",
 )
+R.check(
+    "R10-ARBITER-OFF-RESTORE x R10-WATER-SETPOINT-FEEDBACK (Carry 8, round 2): a compressor stop on a "
+    "qualifying pass keeps the run and its own-write record inside one feedback window (prev_c 26.0), "
+    "and the arm after it still sends the write and captures 30.0",
+    _fb_stop_kept == (30.0, 26.0, True),
+    f"(baseline, run prev_c after, after) {_fb_stop_kept}",
+)
 # Where the fact stops mattering or ends: once the person moves the
 # controller (25.0) the arm captures and the write lands, after which the
 # armed key never consults it -- the controller reading 26.0 again with the
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index ae53448367..fe28eddbd1 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 105273,
+ "lines": 106299,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_plan.py b/tests/features_plan.py
new file mode 100644
index 0000000000..117accbf74
--- /dev/null
+++ b/tests/features_plan.py
@@ -0,0 +1,195 @@
+"""Feature checks of the ``plan`` seam: what a plan step commands and the
+cycle's tail that carries it out (R11-OWNER-FEATURES-SPLIT's seam script).
+
+    PYTHONPATH=tests/hastub python tests/features_plan.py
+
+The frozen feature script takes no new section (dev/audit/harnesses/features_freeze.py
+states the freeze and the seam rule); one whose home seam is ``plan`` lands here.
+Each span is a top-level ``R.section`` sharing this script's one namespace.
+"""
+from __future__ import annotations
+
+import sys
+from datetime import datetime, timedelta
+from types import SimpleNamespace
+
+from harness import FakeHass, FakeState, Results, UTC
+
+from heatpump_optimizer import pump_arbiter as _sa_pa
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
+from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES
+
+R = Results("Feature modules: plan")
+
+# The supply-switch rule-three plant, as the frozen script's "supply switch: minimum
+# run and pause, restart" span builds it: one pass's inputs at ``minute`` past
+# _SA_T0, and a boost state with nothing active.
+_SA_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
+
+
+def _sh_inputs(minute, *, dhw=False, cold=False, disinfecting=False, state="off", nodhw=False):
+    hass = FakeHass({"switch.hp": FakeState(state, last_updated=_SA_T0 - timedelta(hours=1))})
+    plan = SimpleNamespace(
+        timestamps=[_SA_T0, _SA_T0 + timedelta(minutes=15)],
+        power_schedule=[0.0 if dhw else 1.5, 0.0], dhw_power_schedule=[1.5 if dhw else 0.0, 0.0])
+    return lambda: _sa_pa.ArbiterInputs(
+        hass=hass, config={"heat_pump_switch_entity": "switch.hp"}, mode="auto", plan=plan,
+        plan_stale=False, entry_released=False,
+        state=SimpleNamespace(dhw_temperature=40.0 if cold == "edge" else 35.0 if cold else 50.0),
+        thermal=None, params=SimpleNamespace(dhw_min_temp=40.0) if nodhw else SimpleNamespace(dhw_enabled=True, dhw_min_temp=40.0),
+        action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=disinfecting)
+
+
+_sh_none = SimpleNamespace(active=lambda _c, _n: False)
+
+
+R.section("R11 seam actuation writes — the added write rails, each driven at its own branch")
+# Each check drives one rail #3897 added and reads the value the rail decides;
+# the arm beside it is its null control (the same drive the rail lets through).
+import asyncio as _rb_asyncio  # noqa: E402
+from datetime import timedelta as _rb_td  # noqa: E402
+from types import SimpleNamespace as _rb_ns  # noqa: E402
+from harness import FakeEntry as _rb_entry, FakeHass as _rb_hass  # noqa: E402
+from heatpump_optimizer import pump_arbiter as _rb_pa  # noqa: E402
+from heatpump_optimizer.const import CONF_ECL110_DISPLACE_SET_TOPIC as _rb_set_key  # noqa: E402
+
+
+def _rb_coord(states=None, **extra):
+    cfg = {"tibber_token": "x", "weather_entity": "weather.home", **extra}
+    return Coord(_rb_hass(dict(states or {})), _rb_entry(data=cfg))
+
+
+def _rb_freq(attrs=True, **extra):
+    """A control-stage coordinator whose map has evidence for 45 Hz at 2 kW."""
+    state = FakeState("45", attributes={"min": 20.0, "max": 120.0} if attrs else {})
+    c = _rb_coord({"number.freq": state}, compressor_freq_entity="number.freq",
+                  freq_control_mode="control", **extra)
+    c._measured_power = 2.0
+    c._current_action = {"power": 1.5, "dhw_power": 0.5}
+    for _ in range(FREQ_MIN_SAMPLES + 1):
+        c._freq_map.observe(45.0, 2.0, 20.0, 120.0)
+    c._freq_last_write = None
+    return c
+
+
+def _rb_sent(c):
+    return [d["value"] for dom, svc, d in c.hass.services.calls if (dom, svc) == ("number", "set_value")]
+
+
+# coordinator._command_frequency: a write the watchdog dedups stamps no rate
+# limit — else the next real change waits five minutes for a write never made.
+_rb_dd = _rb_freq()
+_rb_dd_ret = _rb_asyncio.run(_rb_dd._command_frequency())
+_rb_dd_first = (_rb_sent(_rb_dd), _rb_dd._freq_last_write is not None, _rb_dd_ret)
+_rb_dd._freq_last_write = None
+_rb_asyncio.run(_rb_dd._command_frequency())
+R.check(
+    "a deduplicated frequency write stamps no rate limit; null control, the first write sent, stamped "
+    "and returned False (sent, so nothing pending for the step tick)",
+    _rb_dd_first[:2] == ([45.0], True) and _rb_dd_first[2] is False and _rb_sent(_rb_dd) == [45.0] and _rb_dd._freq_last_write is None,
+    f"first={_rb_dd_first} sent={_rb_sent(_rb_dd)} stamp={_rb_dd._freq_last_write}",
+)
+
+# A send that raises records nothing: no stamp, no command.
+_rb_er = _rb_freq()
+
+
+async def _rb_boom(*_a, **_k):
+    raise RuntimeError("number.set_value failed")
+
+
+_rb_er.hass.services.async_call = _rb_boom
+_rb_asyncio.run(_rb_er._command_frequency())
+R.check(
+    "a frequency send that raises stamps no rate limit and records no command",
+    _rb_er._freq_last_write is None and _rb_er._freq_watchdog.commanded is None,
+    f"stamp={_rb_er._freq_last_write} commanded={_rb_er._freq_watchdog.commanded}",
+)
+
+# The clamp to the stage's range holds whatever the map answers, on an entity
+# stating no range of its own (where the grid snap clamps nothing).
+_rb_cl = {}
+for _rb_ans in (130.0, 60.0):
+    _rb_c = _rb_freq(attrs=False, compressor_freq_min_hz=20.0, compressor_freq_max_hz=100.0)
+    _rb_c._freq_map.recommend = lambda *_a, _v=_rb_ans: _v
+    _rb_asyncio.run(_rb_c._command_frequency())
+    _rb_cl[_rb_ans] = _rb_sent(_rb_c)
+R.check(
+    "a map answer above the configured maximum is written at the maximum; null control, one inside it unchanged",
+    _rb_cl == {130.0: [100.0], 60.0: [60.0]},
+    repr(_rb_cl),
+)
+
+# coordinator.async_publish_ecl110_command: at a step boundary an unchanged
+# displace and supply publish nothing; a changed one, or a non-boundary call, does.
+_rb_ecl = _rb_coord(**{_rb_set_key: "ecl110/displace/set"})
+
+
+def _rb_pubs():
+    return sum(1 for dom, svc, _d in _rb_ecl.hass.services.calls if (dom, svc) == ("mqtt", "publish"))
+
+
+_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True))
+_rb_e0 = _rb_pubs()
+_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True, boundary=True))
+_rb_e1 = _rb_pubs()
+_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(5.0, True))
+_rb_e2 = _rb_pubs()
+_rb_asyncio.run(_rb_ecl.async_publish_ecl110_command(6.0, True, boundary=True))
+_rb_e3 = _rb_pubs()
+R.check(
+    "an unchanged ECL110 command at a step boundary publishes nothing; null controls, a non-boundary "
+    "repeat and a changed boundary value each publish",
+    _rb_e0 > 0 and _rb_e1 == _rb_e0 and _rb_e2 > _rb_e1 and _rb_e3 > _rb_e2,
+    f"{(_rb_e0, _rb_e1, _rb_e2, _rb_e3)}",
+)
+
+# coordinator._cut_action: the re-cut (no optimizer) re-lays the boost overlay;
+# a cut by the cycle's optimizer leaves the overlay to the cycle.
+_rb_cut = _rb_coord()
+_rb_laid = []
+_rb_cut._overlay_boost = lambda: _rb_laid.append("overlay")
+_rb_cut._optimization_result = None
+_rb_cut._cut_action()
+_rb_cut._cut_action(_rb_ns())
+R.check(
+    "a re-cut re-lays the boost overlay, a cut by the optimizer does not",
+    _rb_laid == ["overlay"],
+    repr(_rb_laid),
+)
+
+_rb_t0 = _SA_T0 + _rb_td(minutes=3)
+
+
+# pump_arbiter.step_transition: where the step's tail ran, the transition does
+# not publish again; at a step already cut, it publishes and runs no tail.
+async def _rb_transition(cut):
+    held = _rb_pa.ArbiterState()
+    inp = _sh_inputs(3)()
+    ran, published = [], []
+
+    async def _tail(**kw):
+        ran.append(kw.get("reason"))
+        return False
+
+    async def _publish():
+        published.append(True)
+
+    async def _write(_on):
+        return None
+
+    held.wiring = _rb_pa.SupplyWiring(lambda: inp, _sh_none, _write, tail=_tail)
+    if cut:
+        held.step_cut = _rb_pa.plan_step_start(_rb_t0)
+    await _rb_pa.step_transition(held, _publish, "peak_guard", _rb_t0)
+    return ran, published
+
+
+_rb_tr = {_rb_k: _rb_asyncio.run(_rb_transition(_rb_k)) for _rb_k in (False, True)}
+R.check(
+    "a transition that ran the step's tail does not publish again; null control, at a step already cut it publishes",
+    _rb_tr == {False: (["peak_guard"], []), True: ([], [True])},
+    repr(_rb_tr),
+)
+
+sys.exit(R.close("PLAN FEATURE CHECKS"))
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 2301856426..63c761bb4b 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -37,10 +37,10 @@ from heatpump_optimizer.dhw_planner import DhwPlanner
 from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
 from heatpump_optimizer.price_model import PriceShapeModel
 from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
+from heatpump_optimizer import arbiter_record, topology
 from heatpump_optimizer import grid_fee as grid_fee_mod
 from heatpump_optimizer import price_model as price_model_mod
 from heatpump_optimizer import tariff as tariff_mod
-from heatpump_optimizer import topology
 from heatpump_optimizer.wood_fuel import wood_slots_to_kw
 from homeassistant.util import dt as dt_util
 
@@ -524,8 +524,8 @@ def _gchv_night_mode_pins() -> dict[str, bool]:
     past_grace = hold.night_writes()
     gone = Coord()
     gone.hass.states._states.pop(start_h, None)
-    restored_bool = pump_arbiter._writable("night_start_hour", True)
-    restored_int = pump_arbiter._writable("night_start_hour", 22)
+    restored_bool = arbiter_record.writable("night_start_hour", True)
+    restored_int = arbiter_record.writable("night_start_hour", 22)
     wrap = quiet_windows.next_gchv_window(at_start, "22:00-06:00")
     after = quiet_windows.next_gchv_window(at_end, "22:00-06:00")
     ids_hp = modbus_prefill.night_mode_write_ids("hp")
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/killed_by/arbiter_record.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..b902d9cb1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:<module> GUARD_OFF e1433e05",
+  "killed_by": "tests/structure.py",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.BOOLOP.57fdd409.json b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.BOOLOP.57fdd409.json
new file mode 100644
index 0000000000..9e84d3fb10
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.BOOLOP.57fdd409.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:_restored_slots BOOLOP 57fdd409",
+  "killed_by": "tests/features.py",
+  "old": "    return {k: v for k, v in raw.items() if k in slots and writable(k, v)} if isinstance(raw, dict) else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return {k: v for k, v in raw.items() if k in slots or writable(k, v)} if isinstance(raw, dict) else {}`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.RETURN_DEL.57fdd409.json b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.RETURN_DEL.57fdd409.json
new file mode 100644
index 0000000000..12416ab1f0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/_restored_slots.RETURN_DEL.57fdd409.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:_restored_slots RETURN_DEL 57fdd409",
+  "killed_by": "tests/features.py",
+  "old": "    return {k: v for k, v in raw.items() if k in slots and writable(k, v)} if isinstance(raw, dict) else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.BOOLOP.5716628d.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.BOOLOP.5716628d.json
new file mode 100644
index 0000000000..fb8d1cb72c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.BOOLOP.5716628d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record BOOLOP 5716628d",
+  "killed_by": "tests/features.py",
+  "old": "        if at is not None and writable(slot, value):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if at is not None or writable(slot, value):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.5716628d.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.5716628d.json
new file mode 100644
index 0000000000..8a37f05e37
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.5716628d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF 5716628d",
+  "killed_by": "tests/features.py",
+  "old": "        if at is not None and writable(slot, value):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ba78b0f1.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ba78b0f1.json
new file mode 100644
index 0000000000..6cb66cb42e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ba78b0f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF ba78b0f1",
+  "killed_by": "tests/features.py",
+  "old": "    if raw.get(\"manual\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ce8acfd6.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ce8acfd6.json
new file mode 100644
index 0000000000..fd62eee677
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.ce8acfd6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF ce8acfd6",
+  "killed_by": "tests/features.py",
+  "old": "    if held.loaded:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.f7c55656.json b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.f7c55656.json
new file mode 100644
index 0000000000..f469a8dd90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/load_record.GUARD_OFF.f7c55656.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:load_record GUARD_OFF f7c55656",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if raw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/log_steps.RETURN_DEL.abf5020b.json b/tests/mutation_ledger/killed_by/arbiter_record.py/log_steps.RETURN_DEL.abf5020b.json
new file mode 100644
index 0000000000..4b3f3a9e34
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/log_steps.RETURN_DEL.abf5020b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:log_steps RETURN_DEL abf5020b",
+  "killed_by": "tests/features.py",
+  "old": "    return 24 * 60 // PLAN_STEP_MINUTES",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.GUARD_OFF.8d0816ed.json b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.GUARD_OFF.8d0816ed.json
new file mode 100644
index 0000000000..c90ecf67a6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.GUARD_OFF.8d0816ed.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:state_for GUARD_OFF 8d0816ed",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    if held is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.RETURN_DEL.7cb5653d.json b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.RETURN_DEL.7cb5653d.json
new file mode 100644
index 0000000000..4d9a40bab8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/state_for.RETURN_DEL.7cb5653d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:state_for RETURN_DEL 7cb5653d",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    return held",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json
new file mode 100644
index 0000000000..066fd0efe7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable BOOLOP aa88c6c9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return isinstance(value, int) and not isinstance(value, bool)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return isinstance(value, int) or not isinstance(value, bool)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.ecf4f320.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.ecf4f320.json
new file mode 100644
index 0000000000..444b601ff5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.ecf4f320.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable BOOLOP ecf4f320",
+  "killed_by": "tests/features.py",
+  "old": "        return isinstance(value, str) and value in OWN_MODES",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return isinstance(value, str) or value in OWN_MODES`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.103e5a06.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.103e5a06.json
new file mode 100644
index 0000000000..28c51da378
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.103e5a06.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable GUARD_OFF 103e5a06",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if slot in NIGHT_KEYS:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.7f522a98.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.7f522a98.json
new file mode 100644
index 0000000000..3572cb472c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.7f522a98.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable GUARD_OFF 7f522a98",
+  "killed_by": "tests/features.py",
+  "old": "    if slot == \"mode\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.9139b712.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.9139b712.json
new file mode 100644
index 0000000000..60af163aca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.GUARD_OFF.9139b712.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable GUARD_OFF 9139b712",
+  "killed_by": "tests/features.py",
+  "old": "    if slot == \"silent\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.ad3c1489.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.ad3c1489.json
new file mode 100644
index 0000000000..7210a44e32
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.ad3c1489.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable RETURN_DEL ad3c1489",
+  "killed_by": "tests/features.py",
+  "old": "    return slot in SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.279d6308.json b/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.279d6308.json
deleted file mode 100644
index e4416e74d9..0000000000
--- a/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.279d6308.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/circulation.py:command GUARD_OFF 279d6308",
-  "killed_by": "tests/features.py",
-  "old": "    if not entity_id or record.get(entity_id) == on:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.2db0c25c.json b/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.2db0c25c.json
new file mode 100644
index 0000000000..1aa37014d4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/circulation.py/command.GUARD_OFF.2db0c25c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/circulation.py:command GUARD_OFF 2db0c25c",
+  "killed_by": "tests/structure.py",
+  "old": "    if not entity_id or record.get(entity_id) == on or not delivers_to(hass.states.get(entity_id)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.96ae3b78.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.96ae3b78.json
deleted file mode 100644
index 5d007ab021..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.96ae3b78.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_peak_guard_transition GUARD_OFF 96ae3b78",
-  "killed_by": "tests/features.py",
-  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF:  # off writes nothing",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:  # off writes nothing`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.b40f8e5b.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.b40f8e5b.json
deleted file mode 100644
index 6fee70da02..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_peak_guard_transition.GUARD_OFF.b40f8e5b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_peak_guard_transition GUARD_OFF b40f8e5b",
-  "killed_by": "tests/features.py",
-  "old": "        if self._peak_guard.suppressing:",
-  "reason": "Recorded by `mutation_table.py --drain` against aca6ea4567034a05e64edcfd8355d42a8079427d: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_step_tail.RETURN_DEL.3d99eb32.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_step_tail.RETURN_DEL.3d99eb32.json
new file mode 100644
index 0000000000..ba4a97db60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_step_tail.RETURN_DEL.3d99eb32.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_step_tail RETURN_DEL 3d99eb32",
+  "killed_by": "tests/features.py",
+  "old": "        return bool(pending)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_update_data.GUARD_OFF.3fde5d0f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_update_data.GUARD_OFF.3fde5d0f.json
new file mode 100644
index 0000000000..e6b5413322
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_update_data.GUARD_OFF.3fde5d0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_update_data GUARD_OFF 3fde5d0f",
+  "killed_by": "tests/features.py",
+  "old": "            if not self._entry_released:  # a cycle that raised before its step tail still follows (#3897)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # a cycle that raised before its step tail still follows (#3897)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
new file mode 100644
index 0000000000..e227f32cde
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.CLAMP_DROP.7573e9fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency CLAMP_DROP 7573e9fc",
+  "killed_by": "tests/features.py",
+  "old": "        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`target = on_entity_grid(self.hass, entity_id, float((target)))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.7d8da489~3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.7d8da489~3.json
new file mode 100644
index 0000000000..e28ea5a940
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.7d8da489~3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency RETURN_DEL 7d8da489#3",
+  "killed_by": "tests/features.py",
+  "old": "            return False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.96c9f042.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.96c9f042.json
new file mode 100644
index 0000000000..32ca1ec0e6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.RETURN_DEL.96c9f042.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency RETURN_DEL 96c9f042",
+  "killed_by": "tests/features.py",
+  "old": "        return False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.GUARD_OFF.0bf30dbd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.2becdcdd.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.GUARD_OFF.0bf30dbd.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.2becdcdd.json
index 99332cf198..22a20ea579 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_frequency.GUARD_OFF.0bf30dbd.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.2becdcdd.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_frequency GUARD_OFF 0bf30dbd",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cut_action GUARD_OFF 2becdcdd",
   "killed_by": "tests/features.py",
-  "old": "        if not entity_id or self._freq_mode() != FREQ_MODE_CONTROL or self._mode == MODE_OFF or _plan_let_go(self):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+  "old": "        if by is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.f00a5d88.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.f00a5d88.json
new file mode 100644
index 0000000000..334fd5e235
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._cut_action.GUARD_OFF.f00a5d88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._cut_action GUARD_OFF f00a5d88",
+  "killed_by": "tests/features.py",
+  "old": "        if plan is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.96ae3b78.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
similarity index 51%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.96ae3b78.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
index 294ab8fa1a..1c02fbe55a 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.96ae3b78.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_current_action GUARD_OFF 96ae3b78",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_current_action GUARD_OFF 5a4585ae",
   "killed_by": "tests/features.py",
-  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF:  # off writes nothing",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:  # off writes nothing`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF or _plan_let_go(self):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json
new file mode 100644
index 0000000000..42cb23ac95
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command GUARD_OFF 322d6c72",
+  "killed_by": "tests/features.py",
+  "old": "        if boundary and float(displace_int) == self._ecl110_current_displace and last_on == bool(heat_pump_on):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.GUARD_OFF.797dbaa7.json b/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.GUARD_OFF.797dbaa7.json
deleted file mode 100644
index c97b079ab4..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.GUARD_OFF.797dbaa7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_best_effort_cycle_step GUARD_OFF 797dbaa7",
-  "killed_by": "tests/features.py",
-  "old": "        if inspect.isawaitable(out):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 12b0df6807d6071ae728f8a25aa0368532b8eec4: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.RETURN_DEL.83f9d2ce.json b/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.RETURN_DEL.83f9d2ce.json
new file mode 100644
index 0000000000..a3e2e09cbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_best_effort_cycle_step.RETURN_DEL.83f9d2ce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_best_effort_cycle_step RETURN_DEL 83f9d2ce",
+  "killed_by": "tests/features.py",
+  "old": "        return await out if inspect.isawaitable(out) else out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=42."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/delivers_to.BOOLOP.c368046f.json b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.BOOLOP.c368046f.json
new file mode 100644
index 0000000000..917c7b5960
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.BOOLOP.c368046f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:delivers_to BOOLOP c368046f",
+  "killed_by": "tests/features.py",
+  "old": "    return state is not None and str(getattr(state, \"state\", \"\")) != \"unavailable\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return state is not None or str(getattr(state, \"state\", \"\")) != \"unavailable\"`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/delivers_to.RETURN_DEL.c368046f.json b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.RETURN_DEL.c368046f.json
new file mode 100644
index 0000000000..dcc27dec91
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/delivers_to.RETURN_DEL.c368046f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:delivers_to RETURN_DEL c368046f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return state is not None and str(getattr(state, \"state\", \"\")) != \"unavailable\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json
new file mode 100644
index 0000000000..7f8ed2c10c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.9676e2c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid CLAMP_DROP 9676e2c8",
+  "killed_by": "tests/features.py",
+  "old": "        out = min(out, _on_step(high, step, \"down\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out = (out)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.a4664ded.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.a4664ded.json
new file mode 100644
index 0000000000..49ba3522ca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.CLAMP_DROP.a4664ded.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid CLAMP_DROP a4664ded",
+  "killed_by": "tests/features.py",
+  "old": "        out = max(out, _on_step(low, step, \"up\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out = (out)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.abb390ec.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.abb390ec.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.abb390ec.json
rename to tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.abb390ec.json
index f653744524..41492fa06e 100644
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.abb390ec.json
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.abb390ec.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint GUARD_OFF abb390ec",
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid GUARD_OFF abb390ec",
   "killed_by": "tests/features.py",
   "old": "    if high is not None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.c7a96f23.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.c7a96f23.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.c7a96f23.json
rename to tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.c7a96f23.json
index d296c774cb..b354df0442 100644
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.GUARD_OFF.c7a96f23.json
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.GUARD_OFF.c7a96f23.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint GUARD_OFF c7a96f23",
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid GUARD_OFF c7a96f23",
   "killed_by": "tests/features.py",
   "old": "    if low is not None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..066e22a976
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/on_entity_grid.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:on_entity_grid RETURN_DEL a8227ccf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.9f90c865.json b/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.9f90c865.json
deleted file mode 100644
index bfa82e9911..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.9f90c865.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint CLAMP_DROP 9f90c865",
-  "killed_by": "tests/features.py",
-  "old": "        sent = max(sent, _on_step(low, step, \"up\"))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`sent = (sent)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.f39bfddb.json b/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.f39bfddb.json
deleted file mode 100644
index b31cba1926..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/write_setpoint.CLAMP_DROP.f39bfddb.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:write_setpoint CLAMP_DROP f39bfddb",
-  "killed_by": "tests/features.py",
-  "old": "        sent = min(sent, _on_step(high, step, \"down\"))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`sent = (sent)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/FollowerCycle.async_follow_missed.GUARD_OFF.f2c8f527.json b/tests/mutation_ledger/killed_by/legionella.py/FollowerCycle.async_follow_missed.GUARD_OFF.f2c8f527.json
new file mode 100644
index 0000000000..50cc3fe861
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/FollowerCycle.async_follow_missed.GUARD_OFF.f2c8f527.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:FollowerCycle.async_follow_missed GUARD_OFF f2c8f527",
+  "killed_by": "tests/features.py",
+  "old": "            if not self.followed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_boost_live.BOOLOP.0c03b8fb.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boost_live.BOOLOP.0c03b8fb.json
new file mode 100644
index 0000000000..c151a8a7f7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boost_live.BOOLOP.0c03b8fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_boost_live BOOLOP 0c03b8fb",
+  "killed_by": "tests/features.py",
+  "old": "        coord is not None and boost.held_for(coord).active(boost.CHANNEL_SPACE, now))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`coord is not None or boost.held_for(coord).active(boost.CHANNEL_SPACE, now))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=15."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.BOOLOP.5766c2d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.BOOLOP.5766c2d1.json
new file mode 100644
index 0000000000..6e295683f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.BOOLOP.5766c2d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_boosted BOOLOP 5766c2d1",
+  "killed_by": "tests/features.py",
+  "old": "    return _flow_unit(inp.config) and _boost_live(coord, inp, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return _flow_unit(inp.config) or _boost_live(coord, inp, now)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.RETURN_DEL.5766c2d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.RETURN_DEL.5766c2d1.json
new file mode 100644
index 0000000000..89b173e069
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_boosted.RETURN_DEL.5766c2d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_boosted RETURN_DEL 5766c2d1",
+  "killed_by": "tests/features.py",
+  "old": "    return _flow_unit(inp.config) and _boost_live(coord, inp, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.CMP_BOUND.7f5bc4e7.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.CMP_BOUND.e7a1f3d9.json
similarity index 60%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.CMP_BOUND.7f5bc4e7.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.CMP_BOUND.e7a1f3d9.json
index 6445011ee2..b64a7fe606 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.CMP_BOUND.7f5bc4e7.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.CMP_BOUND.e7a1f3d9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply CMP_BOUND 7f5bc4e7",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_covering_step CMP_BOUND e7a1f3d9",
   "killed_by": "tests/features.py",
-  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return None if i is None or i > len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else i",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return None if i is None or i > len(inp.plan.power_schedule or ()) else i`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.RETURN_DEL.e7a1f3d9.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.RETURN_DEL.e7a1f3d9.json
new file mode 100644
index 0000000000..bbd2857be4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_covering_step.RETURN_DEL.e7a1f3d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_covering_step RETURN_DEL e7a1f3d9",
+  "killed_by": "tests/features.py",
+  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else i",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=31."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.CLAMP_DROP.4aa032d3.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.CLAMP_DROP.4aa032d3.json
new file mode 100644
index 0000000000..7871d12ba5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.CLAMP_DROP.4aa032d3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_dhw_gate_c CLAMP_DROP 4aa032d3",
+  "killed_by": "tests/features.py",
+  "old": "    return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return DHW_GATE_C if tank is None else (DHW_GATE_C)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.RETURN_DEL.4aa032d3.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.RETURN_DEL.4aa032d3.json
new file mode 100644
index 0000000000..2225b52e5e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_dhw_gate_c.RETURN_DEL.4aa032d3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_dhw_gate_c RETURN_DEL 4aa032d3",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return DHW_GATE_C if tank is None else min(DHW_GATE_C, tank + hysteresis)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.77521988.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.77521988.json
new file mode 100644
index 0000000000..3f9df2e577
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.77521988.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback BOOLOP 77521988",
+  "killed_by": "tests/features.py",
+  "old": "    if power is None or (stopped and not _kept(rec, now)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if power is None or (stopped or not _kept(rec, now)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=20."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.dfecd53d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.dfecd53d.json
new file mode 100644
index 0000000000..9392741464
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.BOOLOP.dfecd53d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback BOOLOP dfecd53d",
+  "killed_by": "tests/features.py",
+  "old": "    stopped = power is not None and power < _ran_kw(inp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`stopped = power is not None or power < _ran_kw(inp)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.2381393a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.2381393a.json
deleted file mode 100644
index e37f877108..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.2381393a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CMP_BOUND 2381393a",
-  "killed_by": "tests/features.py",
-  "old": "    if power is None or power < _ran_kw(inp):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if power is None or power <= _ran_kw(inp):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.dfecd53d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.dfecd53d.json
new file mode 100644
index 0000000000..90a49ab432
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.dfecd53d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CMP_BOUND dfecd53d",
+  "killed_by": "tests/features.py",
+  "old": "    stopped = power is not None and power < _ran_kw(inp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`stopped = power is not None and power <= _ran_kw(inp)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.77521988.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.77521988.json
new file mode 100644
index 0000000000..32b5ee2fa7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.77521988.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback GUARD_OFF 77521988",
+  "killed_by": "tests/structure.py",
+  "old": "    if power is None or (stopped and not _kept(rec, now)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_floor_lift_k.RETURN_DEL.19985a24.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_floor_lift_k.RETURN_DEL.19985a24.json
new file mode 100644
index 0000000000..704f7c2c97
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_floor_lift_k.RETURN_DEL.19985a24.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_floor_lift_k RETURN_DEL 19985a24",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return start_flow_min_lift_k(inp.config, getattr(inp.state, \"space_start_hysteresis_k\", None))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.223cd060.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.223cd060.json
new file mode 100644
index 0000000000..698f7506e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.223cd060.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c BOOLOP 223cd060",
+  "killed_by": "tests/features.py",
+  "old": "    headroom = inlet is not None and ceiling_c - inlet >= lift",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`headroom = inlet is not None or ceiling_c - inlet >= lift`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.dc8c9c71.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.dc8c9c71.json
deleted file mode 100644
index 189934d808..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.BOOLOP.dc8c9c71.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c BOOLOP dc8c9c71",
-  "killed_by": "tests/features.py",
-  "old": "    headroom = inlet is not None and ceiling_c - inlet >= FLOW_MIN_LIFT_K",
-  "reason": "Recorded by applying the mutant on feat/water-setpoint-lift-ceiling (review fixes): BOOLOP (`or`) took tests/features.py from rc=0 failed=0 of 4990 to rc=1 with an uncaught TypeError (failing_count reads the traceback as one): an unread return reaches `ceiling_c - None` in `_wrr_command`."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.223cd060.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.223cd060.json
new file mode 100644
index 0000000000..5e2b6ac1ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.223cd060.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c CMP_BOUND 223cd060",
+  "killed_by": "tests/features.py",
+  "old": "    headroom = inlet is not None and ceiling_c - inlet >= lift",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`headroom = inlet is not None and ceiling_c - inlet > lift`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.dc8c9c71.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.dc8c9c71.json
deleted file mode 100644
index 5f9ee44ac9..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.CMP_BOUND.dc8c9c71.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c CMP_BOUND dc8c9c71",
-  "killed_by": "tests/features.py",
-  "old": "    headroom = inlet is not None and ceiling_c - inlet >= FLOW_MIN_LIFT_K",
-  "reason": "Recorded by applying the mutant on feat/water-setpoint-lift-ceiling (review fixes): CMP_BOUND (`>`) took tests/features.py from rc=0 failed=0 of 4990 to rc=1 failed=2: a return exactly the rated lift below the ceiling loses its headroom, in the D1 command and draw_range fold checks."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.0fe71ab6.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.0fe71ab6.json
deleted file mode 100644
index 06ee3e1b5b..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.0fe71ab6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c RETURN_DEL 0fe71ab6",
-  "killed_by": "tests/features.py",
-  "old": "    return ceiling_c if headroom else ceiling_c + FLOW_MIN_LIFT_K",
-  "reason": "Recorded by applying the mutant on feat/water-setpoint-lift-ceiling (review fixes): RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 of 4990 to rc=1 failed=2: a return target's held command carries no ceiling, in the headroom and with-headroom command checks."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.f405c94a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.f405c94a.json
new file mode 100644
index 0000000000..c857dca106
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_full_draw_c.RETURN_DEL.f405c94a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_full_draw_c RETURN_DEL f405c94a",
+  "killed_by": "tests/features.py",
+  "old": "    return ceiling_c if headroom else ceiling_c + lift",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_kept.CMP_BOUND.1c2bf532.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_kept.CMP_BOUND.1c2bf532.json
new file mode 100644
index 0000000000..c60f35d93d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_kept.CMP_BOUND.1c2bf532.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_kept CMP_BOUND 1c2bf532",
+  "killed_by": "tests/features.py",
+  "old": "        utc_elapsed_seconds(now, rec.stopped) <= FEEDBACK_WINDOW.total_seconds()))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`utc_elapsed_seconds(now, rec.stopped) < FEEDBACK_WINDOW.total_seconds()))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.87ee865a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.87ee865a.json
new file mode 100644
index 0000000000..618747d8f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.87ee865a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_lead_mode GUARD_OFF 87ee865a",
+  "killed_by": "tests/features.py",
+  "old": "        if observed is not None and recorded is not None and _differs(\"mode\", observed, recorded[0]):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.BOOLOP.d039b97d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.BOOLOP.d039b97d.json
deleted file mode 100644
index 53e13acd50..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.BOOLOP.d039b97d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load BOOLOP d039b97d",
-  "killed_by": "tests/features.py",
-  "old": "        if at is not None and _writable(slot, value):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: BOOLOP (`if at is not None or _writable(slot, value):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ba78b0f1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ba78b0f1.json
deleted file mode 100644
index 75c85c0c96..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ba78b0f1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF ba78b0f1",
-  "killed_by": "tests/features.py",
-  "old": "    if raw.get(\"manual\"):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 67a0cb9816565113447bb54415989090706435b4: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ce8acfd6.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ce8acfd6.json
deleted file mode 100644
index 1a91b7a147..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.ce8acfd6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF ce8acfd6",
-  "killed_by": "tests/features.py",
-  "old": "    if held.loaded:",
-  "reason": "pump-duty arbiter revision; `if held.loaded:` -> `if False:` fails 1 of the arbiter checks in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.d039b97d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.d039b97d.json
deleted file mode 100644
index 36fefd8e04..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.d039b97d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF d039b97d",
-  "killed_by": "tests/structure.py",
-  "old": "        if at is not None and _writable(slot, value):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.f7c55656.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.f7c55656.json
deleted file mode 100644
index 041843c44e..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_load.GUARD_OFF.f7c55656.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_load GUARD_OFF f7c55656",
-  "killed_by": "tests/features.py",
-  "old": "    if raw is None:",
-  "reason": "pump-duty arbiter revision; `if not isinstance(raw, dict):` -> `if False:` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24. Re-keyed by R9-EG-A2 (#1874): the dict test moved into store.load_mapping, which returns None for anything else, so the guard is now `if raw is None:`. `-> if False:` driven through tests/features.py on an export of the branch, 2026-10-03, crashes the pump-duty arbiter section (AttributeError: 'NoneType' object has no attribute 'get' in _load); the unmutated export fails only the environment's R9-F2.1 P3 check."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.c58cb373.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.GUARD_OFF.c58cb373.json
similarity index 86%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.c58cb373.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.GUARD_OFF.c58cb373.json
index be535eb985..cba266f5c5 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.c58cb373.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.GUARD_OFF.c58cb373.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF c58cb373",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_plan_speaks GUARD_OFF c58cb373",
   "killed_by": "tests/features.py",
   "old": "    if inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.plan_stale or inp.plan is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.RETURN_DEL.21fec972.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.RETURN_DEL.21fec972.json
new file mode 100644
index 0000000000..737cda922a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_plan_speaks.RETURN_DEL.21fec972.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_plan_speaks RETURN_DEL 21fec972",
+  "killed_by": "tests/features.py",
+  "old": "    return (inp.action or {}).get(\"mode\") != \"system_identification\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=33."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/note_supply.GUARD_OFF.53ae3ffd.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88624195.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/note_supply.GUARD_OFF.53ae3ffd.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88624195.json
index ecb653f327..77d63363f0 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/note_supply.GUARD_OFF.53ae3ffd.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88624195.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:note_supply GUARD_OFF 53ae3ffd",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_release_row GUARD_OFF 88624195",
   "killed_by": "tests/features.py",
-  "old": "    if not EntryConfig.from_mapping(inp.config).heat_pump_switch_entity:",
+  "old": "        if not await _write(coord, inp, slot, before, now, release=True):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.BOOLOP.af44adfd.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.BOOLOP.af44adfd.json
new file mode 100644
index 0000000000..5bf7393e72
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.BOOLOP.af44adfd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled BOOLOP af44adfd",
+  "killed_by": "tests/features.py",
+  "old": "    if power is None and rec.running:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if power is None or rec.running:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CLAMP_DROP.8bc64e43.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CLAMP_DROP.8bc64e43.json
similarity index 82%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CLAMP_DROP.8bc64e43.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CLAMP_DROP.8bc64e43.json
index aa498a5552..5e139eead8 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CLAMP_DROP.8bc64e43.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CLAMP_DROP.8bc64e43.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CLAMP_DROP 8bc64e43",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled CLAMP_DROP 8bc64e43",
   "killed_by": "tests/features.py",
   "old": "    minutes = max(0.0, utc_elapsed_seconds(now, rec.seen)) / 60.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`minutes = (0.0) / 60.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`minutes = (0.0) / 60.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.270f16ff.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CMP_BOUND.270f16ff.json
similarity index 92%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.270f16ff.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CMP_BOUND.270f16ff.json
index 7cd785edc5..85126a745d 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.CMP_BOUND.270f16ff.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.CMP_BOUND.270f16ff.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback CMP_BOUND 270f16ff",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled CMP_BOUND 270f16ff",
   "killed_by": "tests/features.py",
   "old": "    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`while utc_elapsed_seconds(now, rec.samples[0][0]) >= FEEDBACK_WINDOW.total_seconds():`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.2381393a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.GUARD_OFF.af44adfd.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.2381393a.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.GUARD_OFF.af44adfd.json
index a38ea32280..dc269196ef 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.2381393a.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.GUARD_OFF.af44adfd.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback GUARD_OFF 2381393a",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled GUARD_OFF af44adfd",
   "killed_by": "tests/features.py",
-  "old": "    if power is None or power < _ran_kw(inp):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "    if power is None and rec.running:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.RETURN_DEL.3410ce8b.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.RETURN_DEL.3410ce8b.json
new file mode 100644
index 0000000000..e93de3f070
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled.RETURN_DEL.3410ce8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled RETURN_DEL 3410ce8b",
+  "killed_by": "tests/features.py",
+  "old": "    return minutes",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.59f94136.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.59f94136.json
new file mode 100644
index 0000000000..1c03d8fdad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.59f94136.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_space_target RETURN_DEL 59f94136",
+  "killed_by": "tests/features.py",
+  "old": "    return _bounded(inp, \"space_setpoint\", room if lifted is None else lifted)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.bb56a002.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.bb56a002.json
deleted file mode 100644
index f30f99d885..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.bb56a002.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_space_target RETURN_DEL bb56a002",
-  "killed_by": "tests/features.py",
-  "old": "    return _bounded(inp, \"space_setpoint\", room)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 694120d5aa296b65c7d7be097f8684e7bc3b5f61: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.a58d6275.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.a58d6275.json
new file mode 100644
index 0000000000..a8ecb15f4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.a58d6275.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes BOOLOP a58d6275",
+  "killed_by": "tests/features.py",
+  "old": "    held.step_cut, held.step_pending = step, bool(run is not None and await run(**tail))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`held.step_cut, held.step_pending = step, bool(run is not None or await run(**tail))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fd75e932.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fd75e932.json
new file mode 100644
index 0000000000..4ef50b199d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fd75e932.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes BOOLOP fd75e932",
+  "killed_by": "tests/features.py",
+  "old": "    run = wiring.tail if not inp.entry_released and step_gate(inp, now) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`run = wiring.tail if not inp.entry_released or step_gate(inp, now) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fe31d9c5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fe31d9c5.json
new file mode 100644
index 0000000000..9683892b2e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.BOOLOP.fe31d9c5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes BOOLOP fe31d9c5",
+  "killed_by": "tests/features.py",
+  "old": "    if run is not None and held.step_cut != step:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if run is not None or held.step_cut != step:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.GUARD_OFF.fe31d9c5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.GUARD_OFF.fe31d9c5.json
new file mode 100644
index 0000000000..281e620ea8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.GUARD_OFF.fe31d9c5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes GUARD_OFF fe31d9c5",
+  "killed_by": "tests/features.py",
+  "old": "    if run is not None and held.step_cut != step:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.RETURN_DEL.321c7ddc.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.RETURN_DEL.321c7ddc.json
new file mode 100644
index 0000000000..e318c05896
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_step_writes.RETURN_DEL.321c7ddc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes RETURN_DEL 321c7ddc",
+  "killed_by": "tests/features.py",
+  "old": "    return run is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_store.RETURN_DEL.6fa2ccfb.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_store.RETURN_DEL.6fa2ccfb.json
new file mode 100644
index 0000000000..0d5fe1a33d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_store.RETURN_DEL.6fa2ccfb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_store RETURN_DEL 6fa2ccfb",
+  "killed_by": "tests/structure.py",
+  "old": "    return store_of(coord.hass, coord.entry.entry_id)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.BOOLOP.2b7310d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.BOOLOP.2b7310d1.json
similarity index 92%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.BOOLOP.2b7310d1.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.BOOLOP.2b7310d1.json
index 1a46b0bc70..422cbb4c48 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.BOOLOP.2b7310d1.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.BOOLOP.2b7310d1.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick BOOLOP 2b7310d1",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half BOOLOP 2b7310d1",
   "killed_by": "tests/features.py",
   "old": "    if held.supply is None or (held.supply[0] == step and not retry):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if held.supply is None or (held.supply[0] == step or not retry):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=26."
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.2b7310d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.2b7310d1.json
similarity index 90%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.2b7310d1.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.2b7310d1.json
index 00c7913f4e..6d9130fb91 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.2b7310d1.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.2b7310d1.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 2b7310d1",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF 2b7310d1",
   "killed_by": "tests/features.py",
   "old": "    if held.supply is None or (held.supply[0] == step and not retry):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.3f057884.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.3f057884.json
similarity index 85%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.3f057884.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.3f057884.json
index 5438243cc2..b5e5550445 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.3f057884.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.3f057884.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 3f057884",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF 3f057884",
   "killed_by": "tests/features.py",
   "old": "    if on is None and held.supply_held and not inp.entry_released:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f8d725b0.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f8d725b0.json
similarity index 83%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f8d725b0.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f8d725b0.json
index d8dca774e5..0cd11977c5 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f8d725b0.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f8d725b0.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF f8d725b0",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF f8d725b0",
   "killed_by": "tests/features.py",
   "old": "    if on != last or retry:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=22."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=23."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.44ed6e87.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f90e3098.json
similarity index 73%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.44ed6e87.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f90e3098.json
index 998da3ed17..56781c8b5e 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_feedback.GUARD_OFF.44ed6e87.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_supply_half.GUARD_OFF.f90e3098.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_feedback GUARD_OFF 44ed6e87",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_supply_half GUARD_OFF f90e3098",
   "killed_by": "tests/features.py",
-  "old": "    if rec is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if on is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.aa88c6c9.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.aa88c6c9.json
deleted file mode 100644
index 913b16f445..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.aa88c6c9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable BOOLOP aa88c6c9",
-  "killed_by": "tests/guard_pins.py",
-  "old": "        return isinstance(value, int) and not isinstance(value, bool)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6001b09a557259f37319b400d219cf83e02c563f: BOOLOP (`return isinstance(value, int) or not isinstance(value, bool)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.d7db7d9f.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.d7db7d9f.json
deleted file mode 100644
index 0d3d59bd90..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.BOOLOP.d7db7d9f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable BOOLOP d7db7d9f",
-  "killed_by": "tests/features.py",
-  "old": "        return isinstance(value, str) and value in _OWN_MODES",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: BOOLOP (`return isinstance(value, str) or value in _OWN_MODES`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.7f522a98.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.7f522a98.json
deleted file mode 100644
index d80ab57000..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.7f522a98.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable GUARD_OFF 7f522a98",
-  "killed_by": "tests/features.py",
-  "old": "    if slot == \"mode\":",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.9139b712.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.9139b712.json
deleted file mode 100644
index e1d139c4e9..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.9139b712.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable GUARD_OFF 9139b712",
-  "killed_by": "tests/features.py",
-  "old": "    if slot == \"silent\":",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6001b09a557259f37319b400d219cf83e02c563f: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.d59cfc51.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.d59cfc51.json
deleted file mode 100644
index 2e5e7fcce1..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.GUARD_OFF.d59cfc51.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable GUARD_OFF d59cfc51",
-  "killed_by": "tests/guard_pins.py",
-  "old": "    if slot in _NIGHT_KEYS:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6001b09a557259f37319b400d219cf83e02c563f: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.RETURN_DEL.856e785c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.RETURN_DEL.856e785c.json
deleted file mode 100644
index b0a8a20b98..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_writable.RETURN_DEL.856e785c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_writable RETURN_DEL 856e785c",
-  "killed_by": "tests/features.py",
-  "old": "    return slot in _SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 7428d87af49bf0f1d827feedc7f1a4a953b179ff: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_write_night_schedule.GUARD_OFF.be5060bf.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_write_night_schedule.GUARD_OFF.be5060bf.json
new file mode 100644
index 0000000000..5f741c40c7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_write_night_schedule.GUARD_OFF.be5060bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_write_night_schedule GUARD_OFF be5060bf",
+  "killed_by": "tests/features.py",
+  "old": "        if slot not in held.written and slot not in held.night_before and (before := _observed(inp, slot)) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/log_steps.RETURN_DEL.abf5020b.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/log_steps.RETURN_DEL.abf5020b.json
deleted file mode 100644
index 8f0f30cf67..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/log_steps.RETURN_DEL.abf5020b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:log_steps RETURN_DEL abf5020b",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    return 24 * 60 // PLAN_STEP_MINUTES",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.GUARD_OFF.8d0816ed.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.GUARD_OFF.8d0816ed.json
deleted file mode 100644
index 73a038687e..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.GUARD_OFF.8d0816ed.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:state_for GUARD_OFF 8d0816ed",
-  "killed_by": "tests/features.py",
-  "old": "    if held is None:",
-  "reason": "pump-duty arbiter revision; `if held is None:` -> `if False:` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.RETURN_DEL.7cb5653d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.RETURN_DEL.7cb5653d.json
deleted file mode 100644
index a06f4e8c59..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/state_for.RETURN_DEL.7cb5653d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:state_for RETURN_DEL 7cb5653d",
-  "killed_by": "tests/features.py",
-  "old": "    return held",
-  "reason": "pump-duty arbiter revision; `return held` -> `pass` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.BOOLOP.8a646e92.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.BOOLOP.8a646e92.json
new file mode 100644
index 0000000000..54246df9eb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.BOOLOP.8a646e92.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_gate BOOLOP 8a646e92",
+  "killed_by": "tests/features.py",
+  "old": "    return _plan_speaks(inp) and _covering_step(inp, now) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return _plan_speaks(inp) or _covering_step(inp, now) is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.RETURN_DEL.8a646e92.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.RETURN_DEL.8a646e92.json
new file mode 100644
index 0000000000..2d5a315d48
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_gate.RETURN_DEL.8a646e92.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_gate RETURN_DEL 8a646e92",
+  "killed_by": "tests/features.py",
+  "old": "    return _plan_speaks(inp) and _covering_step(inp, now) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.86e9a257.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.86e9a257.json
new file mode 100644
index 0000000000..c9826d1cc8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.86e9a257.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF 86e9a257",
+  "killed_by": "tests/features.py",
+  "old": "    if not _plan_speaks(inp):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.7f5bc4e7.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.7f5bc4e7.json
deleted file mode 100644
index c75de70574..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.7f5bc4e7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply RETURN_DEL 7f5bc4e7",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    return None if i is None or i >= len(inp.plan.power_schedule or ()) else plan_step_runs(inp.plan, i)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.d1d3b4db.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.d1d3b4db.json
new file mode 100644
index 0000000000..7d9c673b96
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.RETURN_DEL.d1d3b4db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply RETURN_DEL d1d3b4db",
+  "killed_by": "tests/structure.py",
+  "old": "    return None if i is None else plan_step_runs(inp.plan, i)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.5676561d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.5676561d.json
new file mode 100644
index 0000000000..15663825c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.5676561d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 5676561d",
+  "killed_by": "tests/features.py",
+  "old": "    if EntryConfig.from_mapping(wiring.inputs().config).heat_pump_switch_entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=26."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.44d997bd.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.7f77af3d.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.44d997bd.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.7f77af3d.json
index 723006ee5c..c3893a9097 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.44d997bd.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.7f77af3d.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF 44d997bd",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 7f77af3d",
   "killed_by": "tests/features.py",
-  "old": "    if (inp.action or {}).get(\"mode\") == \"system_identification\":",
+  "old": "    if held.tail_lock.locked():",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.9429fae2.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.9429fae2.json
new file mode 100644
index 0000000000..dcfa56763d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.9429fae2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF 9429fae2",
+  "killed_by": "tests/features.py",
+  "old": "    if held.step_cut != step or held.step_pending:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f90e3098.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f90e3098.json
deleted file mode 100644
index ff770e19fd..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/supply_tick.GUARD_OFF.f90e3098.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:supply_tick GUARD_OFF f90e3098",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    if on is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/survivor_triage/pump_arbiter.py/@module.CONST.816df3d3.json b/tests/mutation_ledger/survivor_triage/arbiter_record.py/@module.CONST.816df3d3.json
similarity index 77%
rename from tests/mutation_ledger/survivor_triage/pump_arbiter.py/@module.CONST.816df3d3.json
rename to tests/mutation_ledger/survivor_triage/arbiter_record.py/@module.CONST.816df3d3.json
index 9fedd4943c..73ad3e20b7 100644
--- a/tests/mutation_ledger/survivor_triage/pump_arbiter.py/@module.CONST.816df3d3.json
+++ b/tests/mutation_ledger/survivor_triage/arbiter_record.py/@module.CONST.816df3d3.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:<module> CONST 816df3d3",
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:<module> CONST 816df3d3",
   "old": "_STORE_VERSION = 1",
   "reason": "void under this driver and in production today: the store version is only compared against a stored payload's own version on load, and no migration exists for either value, so 1 -> 2 changes the key HA's Store stamps and nothing the arbiter reads.",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json b/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json
index f930554a82..fa00102463 100644
--- a/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json
+++ b/tests/mutation_ledger/survivor_triage/duty_switch.py/@module.CONST.43e0a892.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/duty_switch.py:<module> CONST 43e0a892",
   "old": "STORE_VERSION = 1",
-  "reason": "equivalent in production today: the version is only what Home Assistant's Store stamps on the file and compares with a stored payload's own on load; no migration exists for either value and DutySwitchLearner.from_record never reads it, so 1 -> 2 changes nothing the learner loads, books or publishes. The arbiter's own _STORE_VERSION carries the same verdict (pump_arbiter.py:<module> CONST 816df3d3).",
+  "reason": "equivalent in production today: the version is only what Home Assistant's Store stamps on the file and compares with a stored payload's own on load; no migration exists for either value and DutySwitchLearner.from_record never reads it, so 1 -> 2 changes nothing the learner loads, books or publishes. The arbiter's own _STORE_VERSION carries the same verdict (arbiter_record.py:<module> CONST 816df3d3).",
   "verdict": "equivalent"
 }
diff --git a/tests/mutation_ledger/survivor_triage/pump_arbiter.py/_sampled.GUARD_OFF.3685ccd6.json b/tests/mutation_ledger/survivor_triage/pump_arbiter.py/_sampled.GUARD_OFF.3685ccd6.json
new file mode 100644
index 0000000000..5acd2b3917
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/pump_arbiter.py/_sampled.GUARD_OFF.3685ccd6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_sampled GUARD_OFF 3685ccd6",
+  "old": "    elif power is not None:",
+  "reason": "Equivalent (GUARD_OFF, `elif power is not None:` -> `elif False:`): the arm clears `rec.stopped` when a pass resumes, and the mutant leaves the last stop's stamp there instead. `rec.stopped` is written only in `_sampled` and read only by `_kept`, as `rec.running or rec.stopped is not None and ...` (no other reader in the package, and `FeedbackRun` is not serialised), so it is read only while `rec.running` is False. `_sampled` sets `rec.running = power is not None` on every pass, so `running` turns False only on a pass with `power` None; when the previous pass ran, that pass's first arm (`power is None and rec.running`) writes `rec.stopped = now` first, overwriting any stale stamp; when it did not, both variants leave `stopped` untouched. So on every input sequence `_kept` reads the same `stopped` in both variants, and the stale stamp exists only while `running` short-circuits it. Survived CI's pin shards over every recorded driver at 98b4926e (mutation-autofix: skip-nothing-killed), and the r11-repair-red-batch fixer's in-place drive of the seam-actuation block of tests/features.py: SURVIVED rc=0 with 0 failing checks, against 7 of the 7 other added sites of #3897 killed by a failing check in the same drive.",
+  "verdict": "equivalent"
+}
diff --git a/tests/run.sh b/tests/run.sh
index f5c88083a3..cf35253ca9 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -578,6 +578,9 @@ lane_units() {
   # merge aborted every sibling at the first shrink. Cheap, no recording.
   run_always "$PYTHON" tests/closure.py selftest
   run "$PYTHON" tests/features.py
+  # tests/features.py is frozen (dev/audit/harnesses/features_freeze.py): its
+  # seam scripts run beside it, one per seam that holds a span.
+  run "$PYTHON" tests/features_plan.py
   run "$PYTHON" tests/entities.py
   # The block-switch mutants, without features.py's solves (R9-SW-5). A
   # selectable script left out of every lane fails the gate twice: unwired
diff --git a/tests/seam_map.json b/tests/seam_map.json
index ca69a70e02..9d1571d7a7 100644
--- a/tests/seam_map.json
+++ b/tests/seam_map.json
@@ -6,6 +6,10 @@
   "_adopt_away_override": "core",
   "_adopt_system_identification": "core",
   "_apply_action": "core",
+  "_async_step_tail": "core",
+  "_cut_action": "core",
+  "_cycle_on": "core",
+  "_overlay_boost": "core",
   "_book_starts": "grid",
   "_write_supply": "core",
   "_apply_buffer_cooling_rate": "core",
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index fe17e8e769..2d9b7636d3 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17191,
+ "class_excess_loc": 17205,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 11,
  "max_cc": 44,
- "max_class_loc": 7753,
+ "max_class_loc": 7766,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 7,
- "module_excess_loc": 21590,
+ "module_excess_loc": 21580,
  "name_kept_members": 38,
- "recorded_at": "e84856520dc4de8d70b68d67a206c6f2278351ad",
- "seam_cut_total": 413,
+ "recorded_at": "b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba",
+ "seam_cut_total": 412,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
