# Review packet #3872
head: eba5eddf946d129826d6920d6763b069d0a0b26d
base: aa8f3a2fe3a8ed079d76092d01637b71b170fd73

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142757432866 success
arch-score / arch-score id=142756731623 success
arm id=142755901957 skipped
budget-raise-gate / budget-raise-gate id=142756731713 failure
cancel-superseded id=142755833756 success
codeql / Analyze (actions) id=142756731538 success
codeql / Analyze (javascript-typescript) id=142756731516 success
codeql / Analyze (python) id=142756731522 success
governance / env-matrix id=142756731939 in_progress
governance / instrument-self-tests id=142756731873 in_progress
governance / policy-docs id=142756731726 in_progress
governance / record id=142756736036 skipped
governance / wave-script id=142756731845 success
hassfest / hassfest id=142756732050 success
kernel-points id=142756733591 skipped
prelude id=142755833339 success
tests / arch-instrument id=142757521004 in_progress
tests / briefs id=142756731675 success
tests / browser id=142757520973 in_progress
tests / closure-scope id=142756731882 success
tests / closures id=142757520866 in_progress
tests / coverage id=142757520941 in_progress
tests / fast (3.14, 1/4) id=142757521142 in_progress
tests / fast (3.14, 2/4) id=142757520975 in_progress
tests / fast (3.14, 3/4) id=142757521085 in_progress
tests / fast (3.14, 4/4) id=142757521039 in_progress
tests / mutation id=142756731424 in_progress
tests / nightly-ha (2025.2.0) id=142757520876 in_progress
tests / nightly-ha (stable) id=142757520853 in_progress
tests / nightly-status id=142756731839 success
tests / replay id=142757520930 in_progress
tests / typing id=142757521073 success
validate / validate-hacs id=142756731690 success

## Refusals
structure: tests/structure.py refuses the head merged with main: head does not merge cleanly with origin/main: ['100644 d0ffc4d7174a4d301a4859603be8958c5329c971 1\tdev/audit/config/scopes.json', '100644 02f12b8db2f555e730bc3dc53b68cd920319a298 2\tdev/audit/config/scopes.json']
introduced-red: unreadable: head governance / instrument-self-tests job 142756731873: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
NOTE body item 32f67433: dismissed(R11-OWNER-FAULT-HOLD):design `57d5d278` rules these three sites out of scope, and this group keeps that ruling until a design seat or the owner moves it
NOTE body item 224a0c9a: dismissed:built here at 75bb29c2a2
NOTE body item a73360e8: dismissed:built here (bd884fb019)
NOTE body item ea32b423: dismissed:restates carry 0, built here
NOTE body item 519c70f7: dismissed:restates carry 1
CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f2d001c5ba ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/env_drift.py --all
             `tests/env_drift.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/block_duty.py
             `tests/block_duty.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/cycle_lane.py
             `tests/cycle_lane.py` is in the tree at this head
  ok         tests/deployment_shape.py
             `tests/deployment_shape.py` is in the tree at this head
  unverified git archive
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/optimality.py
             `tests/optimality.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff origin/main f8fe1f7376
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py
             `dev/audit/rounds/round4/D6/claims.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=7a9d34db47 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh body.md
             `tools/pr/prepr.sh` is in the tree at this head
  unverified git merge-tree --write-tree origin/main HEAD
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 59376231bf HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=59376231bf ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/closure.py select --diff 59376231bf
             `tests/closure.py` is in the tree at this head
  unverified git status --short
             `git status` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/comment_ratchet.py
             `tests/comment_ratchet.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py --base origin/main
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         python3 tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r11-roster check --body BODY.md --pr-group R11-OWNER-FAULT-HOLD
             `tools/audit/carry_audit.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         python3 dev/audit/rounds/round4/D6/claims.py
             `dev/audit/rounds/round4/D6/claims.py` is in the tree at this head
  ok         python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=91773476edb3 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD
             `dev/audit/harnesses/r11_owner_fault_hold_mutants.py` is in the tree at this head

FIGURES: 39 resolved, 3 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_action.BOOLOP.9e9a864a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_action.BOOLOP.9e9a864a.json
new file mode 100644
index 0000000000..1917820518
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._apply_action.BOOLOP.9e9a864a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._apply_action BOOLOP 9e9a864a",
+  "killed_by": "tests/features.py",
+  "old": "        await off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`await off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale or not fault_hold.held(self.entry))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=31."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.BOOLOP.4c130b67.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.BOOLOP.4c130b67.json
new file mode 100644
index 0000000000..3e1217c8ab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.BOOLOP.4c130b67.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command BOOLOP 4c130b67",
+  "killed_by": "tests/features.py",
+  "old": "        if boundary and heat_curve.already_sent(self._ecl110_last_payload, self._ecl110_current_displace, displace_int, heat_pump_on):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if boundary or heat_curve.already_sent(self._ecl110_last_payload, self._ecl110_current_displace, displace_int, heat_pump_on):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=24."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json
deleted file mode 100644
index 42cb23ac95..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.322d6c72.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command GUARD_OFF 322d6c72",
-  "killed_by": "tests/features.py",
-  "old": "        if boundary and float(displace_int) == self._ecl110_current_displace and last_on == bool(heat_pump_on):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.4c130b67.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.4c130b67.json
new file mode 100644
index 0000000000..6da695493b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.GUARD_OFF.4c130b67.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command GUARD_OFF 4c130b67",
+  "killed_by": "tests/structure.py",
+  "old": "        if boundary and heat_curve.already_sent(self._ecl110_last_payload, self._ecl110_current_displace, displace_int, heat_pump_on):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/_missed.GUARD_OFF.f28578a3.json b/tests/mutation_ledger/killed_by/duty_ledger.py/_missed.GUARD_OFF.f28578a3.json
index 017b4d79d1..62df02cc82 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/_missed.GUARD_OFF.f28578a3.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/_missed.GUARD_OFF.f28578a3.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:_missed GUARD_OFF f28578a3",
   "killed_by": "tests/block_duty.py",
   "old": "    if planned == \"dhw\" and actual == \"idle\" and _not_startable(row):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.CMP_BOUND.452b7046.json b/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.CMP_BOUND.452b7046.json
index 1227a261db..f317aa5943 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.CMP_BOUND.452b7046.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.CMP_BOUND.452b7046.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:_not_startable CMP_BOUND 452b7046",
   "killed_by": "tests/block_duty.py",
   "old": "    return start is not None and tank is not None and float(tank) >= start",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return start is not None and tank is not None and float(tank) > start`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return start is not None and tank is not None and float(tank) > start`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.RETURN_DEL.452b7046.json b/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.RETURN_DEL.452b7046.json
index 5dcf7ebe8b..0a64fb991f 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.RETURN_DEL.452b7046.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/_not_startable.RETURN_DEL.452b7046.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:_not_startable RETURN_DEL 452b7046",
   "killed_by": "tests/block_duty.py",
   "old": "    return start is not None and tank is not None and float(tank) >= start",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/observe.BOOLOP.a38120fc.json b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.BOOLOP.a38120fc.json
new file mode 100644
index 0000000000..6e5989dc0b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.BOOLOP.a38120fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:observe BOOLOP a38120fc",
+  "killed_by": "tests/features.py",
+  "old": "    if ran is not None and now - start >= RUN_SETTLE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if ran is not None or now - start >= RUN_SETTLE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/observe.CMP_BOUND.a38120fc.json b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.CMP_BOUND.a38120fc.json
new file mode 100644
index 0000000000..af35c053b8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.CMP_BOUND.a38120fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:observe CMP_BOUND a38120fc",
+  "killed_by": "tests/features.py",
+  "old": "    if ran is not None and now - start >= RUN_SETTLE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if ran is not None and now - start > RUN_SETTLE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.3c85dd51.json b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.3c85dd51.json
similarity index 50%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.3c85dd51.json
rename to tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.3c85dd51.json
index 9fe3e74eb5..ec11b3b32d 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.3c85dd51.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.3c85dd51.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe GUARD_OFF 3c85dd51",
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:observe GUARD_OFF 3c85dd51",
   "killed_by": "tests/features.py",
   "old": "    if row is None or row[\"start\"] != start:",
-  "reason": "pump-duty arbiter revision; `if row is None or row[\"start\"] != start:` -> `if False:` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
+  "reason": "pump-duty arbiter revision; `if row is None or row[\"start\"] != start:` -> `if False:` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.57f875bd.json b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.57f875bd.json
similarity index 50%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.57f875bd.json
rename to tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.57f875bd.json
index ae3eb694aa..74b2dc9bff 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.57f875bd.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.57f875bd.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe GUARD_OFF 57f875bd",
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:observe GUARD_OFF 57f875bd",
   "killed_by": "tests/features.py",
   "old": "        if row is not None:",
-  "reason": "pump-duty arbiter revision; `if row is not None:` -> `if False:` fails 3 of the arbiter checks in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
+  "reason": "pump-duty arbiter revision; `if row is not None:` -> `if False:` fails 3 of the arbiter checks in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.cd6a62d4.json b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.a38120fc.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.cd6a62d4.json
rename to tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.a38120fc.json
index 0816fbf75e..1b28bcdf62 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.cd6a62d4.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.a38120fc.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict GUARD_OFF cd6a62d4",
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:observe GUARD_OFF a38120fc",
   "killed_by": "tests/features.py",
-  "old": "    if row.get(\"frost\"):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    if ran is not None and now - start >= RUN_SETTLE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.f2ad4d4c.json b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.f2ad4d4c.json
similarity index 54%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.f2ad4d4c.json
rename to tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.f2ad4d4c.json
index 0c55cc7615..1296d847da 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.f2ad4d4c.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/observe.GUARD_OFF.f2ad4d4c.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe GUARD_OFF f2ad4d4c",
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:observe GUARD_OFF f2ad4d4c",
   "killed_by": "tests/features.py",
   "old": "    elif row[\"plan\"] is not inp.plan:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 806aa2ce89aeb6c00cf756195f31026ab798f3ca: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed` against 806aa2ce89aeb6c00cf756195f31026ab798f3ca: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.2bdf9629.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.2bdf9629.json
index 2c46caa81c..f1f257d9dd 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.2bdf9629.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.2bdf9629.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict BOOLOP 2bdf9629",
   "killed_by": "tests/features.py",
   "old": "    elif actual == planned or (planned == \"both\" and actual != \"idle\"):",
-  "reason": "pump-duty arbiter revision; `elif actual == planned or (planned == \"both\" and actual != \"idle\"):` -> `elif actual == planned or (planned == \"both\" or actual != \"idle\"):` fails 1 of the arbiter checks in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
+  "reason": "pump-duty arbiter revision; `elif actual == planned or (planned == \"both\" and actual != \"idle\"):` -> `elif actual == planned or (planned == \"both\" or actual != \"idle\"):` fails 1 of the arbiter checks in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.af494230.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.af494230.json
index b22b442fcb..6794122051 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.af494230.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.BOOLOP.af494230.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict BOOLOP af494230",
   "killed_by": "tests/features.py",
   "old": "    rose = None not in (tank, row[\"tank\"]) and float(tank) - float(row[\"tank\"]) >= TANK_RISE_C",
-  "reason": "pump-duty arbiter revision; `rose = None not in (tank, row[\"tank\"]) and float(tank) - float(row[\"tank\"]) >= TANK_RISE_C` -> `rose = None not in (tank, row[\"tank\"]) or float(tank) - float(row[\"tank\"]) >= TANK_RISE_C` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24."
+  "reason": "pump-duty arbiter revision; `rose = None not in (tank, row[\"tank\"]) and float(tank) - float(row[\"tank\"]) >= TANK_RISE_C` -> `rose = None not in (tank, row[\"tank\"]) or float(tank) - float(row[\"tank\"]) >= TANK_RISE_C` crashes the arbiter section in tests/features.py's pump-duty arbiter section, against a green baseline. Measured by driving that section, 2026-09-24. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.CMP_BOUND.af494230.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.CMP_BOUND.af494230.json
index 4b2b07e75b..17cf4238da 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.CMP_BOUND.af494230.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.CMP_BOUND.af494230.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict CMP_BOUND af494230",
   "killed_by": "tests/features.py",
   "old": "    rose = None not in (tank, row[\"tank\"]) and float(tank) - float(row[\"tank\"]) >= TANK_RISE_C",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`rose = None not in (tank, row[\"tank\"]) and float(tank) - float(row[\"tank\"]) > TANK_RISE_C`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`rose = None not in (tank, row[\"tank\"]) and float(tank) - float(row[\"tank\"]) > TANK_RISE_C`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.2bdf9629.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.2bdf9629.json
index 0fd3bcfca8..d845cc58a6 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.2bdf9629.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.2bdf9629.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict GUARD_OFF 2bdf9629",
   "killed_by": "tests/features.py",
   "old": "    elif actual == planned or (planned == \"both\" and actual != \"idle\"):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Moved verbatim from pump_arbiter.py to duty_ledger.py by R11-OWNER-FAULT-HOLD; the same driver reaches it through pump_arbiter._observe."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.775351a8.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.775351a8.json
new file mode 100644
index 0000000000..e724788251
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.775351a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict GUARD_OFF 775351a8",
+  "killed_by": "tests/features.py",
+  "old": "    elif row.get(\"frost\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.af4ac328.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.af4ac328.json
index 2b930fe42d..67c67cd1e6 100644
--- a/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.af4ac328.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.af4ac328.json
@@ -2,5 +2,5 @@
   "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict GUARD_OFF af4ac328",
   "killed_by": "tests/features.py",
   "old": "    elif planned is None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-keyed by R11-OWNER-FROST-HOLD: the frost-hold verdict now comes first, so `if planned is None:` became `elif planned is None:`."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-keyed by R11-OWNER-FROST-HOLD: the frost-hold verdict now comes first, so `if planned is None:` became `elif planned is None:`; the merge with R11-OWNER-FAULT-HOLD puts the device-fault verdict ahead of both."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.f7f7cbce.json b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.ca33e38f.json
similarity index 53%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.f7f7cbce.json
rename to tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.ca33e38f.json
index a5c0d609f0..2ebf4fbdde 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.f7f7cbce.json
+++ b/tests/mutation_ledger/killed_by/duty_ledger.py/step_verdict.GUARD_OFF.ca33e38f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_arbitrate GUARD_OFF f7f7cbce",
+  "anchor": "custom_components/heatpump_optimizer/duty_ledger.py:step_verdict GUARD_OFF ca33e38f",
   "killed_by": "tests/block_duty.py",
-  "old": "    if mode != DUTY_CONTROL or _pump_off(inp, held):",
+  "old": "    if row.get(\"faulted\"):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/early_cutoff.py/on_room_event.GUARD_OFF.6501682d.json b/tests/mutation_ledger/killed_by/early_cutoff.py/on_room_event.GUARD_OFF.6501682d.json
new file mode 100644
index 0000000000..d89afd5662
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/early_cutoff.py/on_room_event.GUARD_OFF.6501682d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/early_cutoff.py:on_room_event GUARD_OFF 6501682d",
+  "killed_by": "tests/structure.py",
+  "old": "    if fault_hold.consult(wiring.entry, inp, now):  # a faulted pump is not switched off",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # a faulted pump is not switched off`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_clear.BOOLOP.e5dfa31c.json b/tests/mutation_ledger/killed_by/fault_hold.py/_clear.BOOLOP.e5dfa31c.json
new file mode 100644
index 0000000000..05af71b255
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_clear.BOOLOP.e5dfa31c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_clear BOOLOP e5dfa31c",
+  "killed_by": "tests/features.py",
+  "old": "    if not any(other.holding and other.hass is hass for other in list(_STATES.values())):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not any(other.holding or other.hass is hass for other in list(_STATES.values())):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_clear.GUARD_OFF.e5dfa31c.json b/tests/mutation_ledger/killed_by/fault_hold.py/_clear.GUARD_OFF.e5dfa31c.json
new file mode 100644
index 0000000000..8c4d609b7f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_clear.GUARD_OFF.e5dfa31c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_clear GUARD_OFF e5dfa31c",
+  "killed_by": "tests/features.py",
+  "old": "    if not any(other.holding and other.hass is hass for other in list(_STATES.values())):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_move.BOOLOP.51d9802d.json b/tests/mutation_ledger/killed_by/fault_hold.py/_move.BOOLOP.51d9802d.json
new file mode 100644
index 0000000000..295d093a33
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_move.BOOLOP.51d9802d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_move BOOLOP 51d9802d",
+  "killed_by": "tests/features.py",
+  "old": "    elif latch.holding and not on:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`elif latch.holding or not on:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_move.BOOLOP.97208b64.json b/tests/mutation_ledger/killed_by/fault_hold.py/_move.BOOLOP.97208b64.json
new file mode 100644
index 0000000000..5cd52fec60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_move.BOOLOP.97208b64.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_move BOOLOP 97208b64",
+  "killed_by": "tests/features.py",
+  "old": "    if on and not latch.holding:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if on or not latch.holding:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_move.GUARD_OFF.51d9802d.json b/tests/mutation_ledger/killed_by/fault_hold.py/_move.GUARD_OFF.51d9802d.json
new file mode 100644
index 0000000000..d48f5d9e87
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_move.GUARD_OFF.51d9802d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_move GUARD_OFF 51d9802d",
+  "killed_by": "tests/features.py",
+  "old": "    elif latch.holding and not on:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_move.GUARD_OFF.97208b64.json b/tests/mutation_ledger/killed_by/fault_hold.py/_move.GUARD_OFF.97208b64.json
new file mode 100644
index 0000000000..a6441f7bd9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_move.GUARD_OFF.97208b64.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_move GUARD_OFF 97208b64",
+  "killed_by": "tests/features.py",
+  "old": "    if on and not latch.holding:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/_move.RETURN_DEL.d2b1cb1d.json b/tests/mutation_ledger/killed_by/fault_hold.py/_move.RETURN_DEL.d2b1cb1d.json
new file mode 100644
index 0000000000..1098adb42d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/_move.RETURN_DEL.d2b1cb1d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:_move RETURN_DEL d2b1cb1d",
+  "killed_by": "tests/features.py",
+  "old": "    return on",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=24."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/consult.RETURN_DEL.3a02bb96.json b/tests/mutation_ledger/killed_by/fault_hold.py/consult.RETURN_DEL.3a02bb96.json
new file mode 100644
index 0000000000..5e91f0cd2d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/consult.RETURN_DEL.3a02bb96.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:consult RETURN_DEL 3a02bb96",
+  "killed_by": "tests/features.py",
+  "old": "    return holding(entry, inp.hass, inp.config, off=inp.mode == MODE_OFF, released=inp.entry_released, now=now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=20."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/gate.GUARD_OFF.fb639107.json b/tests/mutation_ledger/killed_by/fault_hold.py/gate.GUARD_OFF.fb639107.json
new file mode 100644
index 0000000000..f5fcb2560b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/gate.GUARD_OFF.fb639107.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:gate GUARD_OFF fb639107",
+  "killed_by": "tests/features.py",
+  "old": "    if value is not False or not consult(entry, inp):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=77."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/held.BOOLOP.2e25e783.json b/tests/mutation_ledger/killed_by/fault_hold.py/held.BOOLOP.2e25e783.json
new file mode 100644
index 0000000000..3c883cd481
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/held.BOOLOP.2e25e783.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:held BOOLOP 2e25e783",
+  "killed_by": "tests/features.py",
+  "old": "    return latch is not None and latch.holding",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return latch is not None or latch.holding`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/held.RETURN_DEL.2e25e783.json b/tests/mutation_ledger/killed_by/fault_hold.py/held.RETURN_DEL.2e25e783.json
new file mode 100644
index 0000000000..5ff1300f5d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/held.RETURN_DEL.2e25e783.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:held RETURN_DEL 2e25e783",
+  "killed_by": "tests/features.py",
+  "old": "    return latch is not None and latch.holding",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.BOOLOP.411a9678.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.BOOLOP.411a9678.json
new file mode 100644
index 0000000000..1923a532e6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.BOOLOP.411a9678.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding BOOLOP 411a9678",
+  "killed_by": "tests/features.py",
+  "old": "    return _move(latch, hass, latch.since is not None and now - latch.since >= FAULT_HOLD_AFTER)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return _move(latch, hass, latch.since is not None or now - latch.since >= FAULT_HOLD_AFTER)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.BOOLOP.f2e3b5f4.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.BOOLOP.f2e3b5f4.json
new file mode 100644
index 0000000000..4890d441b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.BOOLOP.f2e3b5f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding BOOLOP f2e3b5f4",
+  "killed_by": "tests/features.py",
+  "old": "    if reading.flag is False and reading.ok:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if reading.flag is False or reading.ok:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=34."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.CLAMP_DROP.ea67468b.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.CLAMP_DROP.ea67468b.json
new file mode 100644
index 0000000000..b1ce1f8487
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.CLAMP_DROP.ea67468b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding CLAMP_DROP ea67468b",
+  "killed_by": "tests/features.py",
+  "old": "        latch.since = min(dt_util.as_utc(changed), now) if changed is not None else now",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`latch.since = (dt_util.as_utc(changed)) if changed is not None else now`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.CMP_BOUND.411a9678.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.CMP_BOUND.411a9678.json
new file mode 100644
index 0000000000..c2204bd049
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.CMP_BOUND.411a9678.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding CMP_BOUND 411a9678",
+  "killed_by": "tests/features.py",
+  "old": "    return _move(latch, hass, latch.since is not None and now - latch.since >= FAULT_HOLD_AFTER)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return _move(latch, hass, latch.since is not None and now - latch.since > FAULT_HOLD_AFTER)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.0bd5a755.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.0bd5a755.json
new file mode 100644
index 0000000000..08aa3d51dc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.0bd5a755.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding GUARD_OFF 0bd5a755",
+  "killed_by": "tests/features.py",
+  "old": "    if released:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.8317e5f0.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.8317e5f0.json
new file mode 100644
index 0000000000..0f207792c8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.8317e5f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding GUARD_OFF 8317e5f0",
+  "killed_by": "tests/features.py",
+  "old": "    if off or not cfg.fault_hold or not cfg.heat_pump_fault_entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.e33caa55.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.e33caa55.json
new file mode 100644
index 0000000000..28543119a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.e33caa55.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding GUARD_OFF e33caa55",
+  "killed_by": "tests/features.py",
+  "old": "    elif reading.flag and reading.ok and latch.since is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=34."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.f2e3b5f4.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.f2e3b5f4.json
new file mode 100644
index 0000000000..5625829c8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.GUARD_OFF.f2e3b5f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding GUARD_OFF f2e3b5f4",
+  "killed_by": "tests/features.py",
+  "old": "    if reading.flag is False and reading.ok:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.RETURN_DEL.411a9678.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.RETURN_DEL.411a9678.json
new file mode 100644
index 0000000000..c4411b2fa4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.RETURN_DEL.411a9678.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding RETURN_DEL 411a9678",
+  "killed_by": "tests/features.py",
+  "old": "    return _move(latch, hass, latch.since is not None and now - latch.since >= FAULT_HOLD_AFTER)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=35."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/holding.RETURN_DEL.6c549d41.json b/tests/mutation_ledger/killed_by/fault_hold.py/holding.RETURN_DEL.6c549d41.json
new file mode 100644
index 0000000000..cd3fd38a6c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/holding.RETURN_DEL.6c549d41.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:holding RETURN_DEL 6c549d41",
+  "killed_by": "tests/features.py",
+  "old": "        return _move(latch, hass, False)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/release.BOOLOP.88f5261f.json b/tests/mutation_ledger/killed_by/fault_hold.py/release.BOOLOP.88f5261f.json
new file mode 100644
index 0000000000..d3d0aa213b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/release.BOOLOP.88f5261f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:release BOOLOP 88f5261f",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    was = latch is not None and latch.holding",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`was = latch is not None or latch.holding`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/release.GUARD_OFF.f01954aa.json b/tests/mutation_ledger/killed_by/fault_hold.py/release.GUARD_OFF.f01954aa.json
new file mode 100644
index 0000000000..c8699dcc0c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/release.GUARD_OFF.f01954aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:release GUARD_OFF f01954aa",
+  "killed_by": "tests/features.py",
+  "old": "    if was:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/release.RETURN_DEL.25a124b5.json b/tests/mutation_ledger/killed_by/fault_hold.py/release.RETURN_DEL.25a124b5.json
new file mode 100644
index 0000000000..158cb6689d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/release.RETURN_DEL.25a124b5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:release RETURN_DEL 25a124b5",
+  "killed_by": "tests/features.py",
+  "old": "    return was",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/fault_hold.py/unload_holds.RETURN_DEL.d858ff0c.json b/tests/mutation_ledger/killed_by/fault_hold.py/unload_holds.RETURN_DEL.d858ff0c.json
new file mode 100644
index 0000000000..a0ba58aae6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fault_hold.py/unload_holds.RETURN_DEL.d858ff0c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:unload_holds RETURN_DEL d858ff0c",
+  "killed_by": "tests/features.py",
+  "old": "    return held(entry) or entry in _RELEASED_HOLDING",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_curve.py/already_sent.BOOLOP.41770ef7.json b/tests/mutation_ledger/killed_by/heat_curve.py/already_sent.BOOLOP.41770ef7.json
new file mode 100644
index 0000000000..0ee5b9bb1b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_curve.py/already_sent.BOOLOP.41770ef7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_curve.py:already_sent BOOLOP 41770ef7",
+  "killed_by": "tests/features.py",
+  "old": "    return float(displace_int) == reported == command.get(\"displace\") and command.get(\"heat_pump_on\") == bool(heat_pump_on)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return float(displace_int) == reported == command.get(\"displace\") or command.get(\"heat_pump_on\") == bool(heat_pump_on)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_curve.py/already_sent.RETURN_DEL.41770ef7.json b/tests/mutation_ledger/killed_by/heat_curve.py/already_sent.RETURN_DEL.41770ef7.json
new file mode 100644
index 0000000000..799b282f3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_curve.py/already_sent.RETURN_DEL.41770ef7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_curve.py:already_sent RETURN_DEL 41770ef7",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return float(displace_int) == reported == command.get(\"displace\") and command.get(\"heat_pump_on\") == bool(heat_pump_on)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_curve.py/publish.GUARD_OFF.e55abc27.json b/tests/mutation_ledger/killed_by/heat_curve.py/publish.GUARD_OFF.e55abc27.json
new file mode 100644
index 0000000000..89eed353ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_curve.py/publish.GUARD_OFF.e55abc27.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_curve.py:publish GUARD_OFF e55abc27",
+  "killed_by": "tests/structure.py",
+  "old": "    if fault_hold.holding(entry, hass, config, off=mode_off, released=released):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_curve.py/publish.RETURN_DEL.80a0007e.json b/tests/mutation_ledger/killed_by/heat_curve.py/publish.RETURN_DEL.80a0007e.json
new file mode 100644
index 0000000000..1658578554
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_curve.py/publish.RETURN_DEL.80a0007e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_curve.py:publish RETURN_DEL 80a0007e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.8444642c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.8444642c.json
new file mode 100644
index 0000000000..a362be50cd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.8444642c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_arbitrate GUARD_OFF 8444642c",
+  "killed_by": "tests/structure.py",
+  "old": "    if mode != DUTY_CONTROL or _pump_off(inp, held) or _fault_stands(inp.hass, held, faulted):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88e2f26e.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_fault_stands.GUARD_OFF.6379a114.json
similarity index 77%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88e2f26e.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_fault_stands.GUARD_OFF.6379a114.json
index 00db37f89b..1d0542261c 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.88e2f26e.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_fault_stands.GUARD_OFF.6379a114.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_release_row GUARD_OFF 88e2f26e",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_fault_stands GUARD_OFF 6379a114",
   "killed_by": "tests/features.py",
-  "old": "    if coord is None:",
+  "old": "    if faulted:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_fault_stands.RETURN_DEL.20ad27fb.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_fault_stands.RETURN_DEL.20ad27fb.json
new file mode 100644
index 0000000000..6496088a39
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_fault_stands.RETURN_DEL.20ad27fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_fault_stands RETURN_DEL 20ad27fb",
+  "killed_by": "tests/features.py",
+  "old": "    return faulted",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.ba67817a.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.bede1f64.json
similarity index 72%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.ba67817a.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.bede1f64.json
index 5085e99d55..7502577eb3 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.ba67817a.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_lead_mode.GUARD_OFF.bede1f64.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_lead_mode GUARD_OFF ba67817a",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_lead_mode GUARD_OFF bede1f64",
   "killed_by": "tests/features.py",
-  "old": "        if inp.entry_released or inp.mode == MODE_OFF or not _pump_off(inp, held):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        if inp.entry_released or inp.mode == MODE_OFF or not _pump_off(inp, held) or fault_hold.held(coord.entry):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.BOOLOP.577b31a4.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.BOOLOP.577b31a4.json
deleted file mode 100644
index 8dd017cd61..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.BOOLOP.577b31a4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe BOOLOP 577b31a4",
-  "killed_by": "tests/guard_pins.py",
-  "old": "    if power is not None and now - start >= RUN_SETTLE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if power is not None or now - start >= RUN_SETTLE:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.21bfad13.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.21bfad13.json
deleted file mode 100644
index 93a77441fd..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.21bfad13.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe CMP_BOUND 21bfad13",
-  "killed_by": "tests/features.py",
-  "old": "        row[\"ran\"] = row[\"ran\"] or float(power) >= ran_kw(inp)",
-  "reason": "R9-EG-B6 (#1739) renamed the line's reads to the ArbiterInputs snapshot. Re-measured on a git-archive export at be777f2f: driving tests/features.py fails 3 of 3701 feature checks (`a draw exactly at the meter's threshold is a run; one hair below is not` among them), against the driver's baseline reds on the export (the #363 recorded_at check a git-archive copy cannot stamp, and the machine-sensitive R9-F2.1 P3 check, which fails identically at the merge base on this Mac) are named and excluded. Re-keyed by R11-OWNER-FROST-HOLD: `_ran_kw` was made public as `ran_kw` (frost_hold reads it)."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.577b31a4.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.577b31a4.json
deleted file mode 100644
index 99e229cf71..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.577b31a4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe CMP_BOUND 577b31a4",
-  "killed_by": "tests/features.py",
-  "old": "    if power is not None and now - start >= RUN_SETTLE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if power is not None and now - start > RUN_SETTLE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.9642b3cc.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.9642b3cc.json
new file mode 100644
index 0000000000..5d4068685d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.CMP_BOUND.9642b3cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe CMP_BOUND 9642b3cc",
+  "killed_by": "tests/features.py",
+  "old": "    duty_ledger.observe(held, inp, duty, now, ran=None if power is None else float(power) >= ran_kw(inp),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`duty_ledger.observe(held, inp, duty, now, ran=None if power is None else float(power) > _ran_kw(inp),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-keyed by the merge with R11-OWNER-FROST-HOLD: `_ran_kw` was made public as `ran_kw`."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.BOOLOP.2a46488d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.BOOLOP.2a46488d.json
new file mode 100644
index 0000000000..9685978b94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.BOOLOP.2a46488d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_release_row BOOLOP 2a46488d",
+  "killed_by": "tests/features.py",
+  "old": "    if coord is None or (reason == \"unload\" and fault_hold.unload_holds(coord.entry)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if coord is None or (reason == \"unload\" or fault_hold.unload_holds(coord.entry)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.577b31a4.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.2a46488d.json
similarity index 64%
rename from tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.577b31a4.json
rename to tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.2a46488d.json
index f4ea4c0ade..70875b1dd5 100644
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_observe.GUARD_OFF.577b31a4.json
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_release_row.GUARD_OFF.2a46488d.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_observe GUARD_OFF 577b31a4",
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_release_row GUARD_OFF 2a46488d",
   "killed_by": "tests/structure.py",
-  "old": "    if power is not None and now - start >= RUN_SETTLE:",
+  "old": "    if coord is None or (reason == \"unload\" and fault_hold.unload_holds(coord.entry)):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/survivor_triage/fault_hold.py/gate.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/survivor_triage/fault_hold.py/gate.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..51e5d998f5
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/fault_hold.py/gate.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fault_hold.py:gate RETURN_DEL da9e8e97",
+  "old": "    return None",
+  "reason": "Equivalent (RETURN_DEL) in `gate`: the mutated line is the function's last statement, `return None`; replaced by `pass` the function falls off its end and returns None all the same. The held-OFF arm above it is pinned by tests/features.py, \"the cycle's OFF under the hold is left, and the step tick writes it once the alarm clears\".",
+  "verdict": "equivalent"
+}


## Review scope: delta (later round over the reviewed head d2f8c28c37f127c4a70d812945ddbefa4ef18364)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at d2f8c28c37f127c4a70d812945ddbefa4ef18364
Fix review: blocked d2f8c28c37f127c4a70d812945ddbefa4ef18364 metric-gamed: dev/audit/config/scopes.json D5 ledger.max_units 4500 -> 4513 is not earned at this head: s7 reads 4484 and fits 4500, and the one seat over the cap is s8 at 4502, which a re-cut fits under 4500

bus-nonce: 3c695725df06b78763c9765942dff4e2

## Block

`7a33d92149` raises D5's `ledger.max_units` in `dev/audit/config/scopes.json` from 4500 to 4513. Its commit message and the body's `## Red checks` justify the raise from seat `s7`: s7 holds only `tests/features.py`, it cannot be re-cut further, and it measured 4513 units at `fe81fc49`, so the cap was set to exactly that with no padding. At this head that justification is false, because the last main merge (`d2f8c28c37`, over origin/main `aa8f3a2fe3`) shrank `tests/features.py`. The figures are measured with worktrees at both ends.

- `text_ledger.py --dim D5 units tests/features.py | wc -l`: 4449 at the merge base `aa8f3a2fe3`, 4484 at the head (`ev/d5_units_features.txt`). s7 is under 4500 at the head.
- `check_scopes.py --repo .` at the head (cap 4513): rc=0, `ok D5 ... s7:1f/0loc/4484u, s8:51f/0loc/4502u` (`ev/check_scopes_head.txt`).
- Null control, the same head with the cap reverted to 4500: rc=1, `FAIL D5`. The seat over the cap is **s8** (4502), not s7 (`ev/check_scopes_revert.txt`).
- At the merge base: rc=0, s8 at 4496 (`ev/check_scopes_base.txt`). This PR's own growth puts s8 over the cap: `tests/doc_claims.py` 244 -> 247 and `tests/features_plan.py` 119 -> 122 (`ev/s8_units.txt`).
- The missed payment (fix-review.md step 14) is the one the cap's own `_rule` prescribes: "a seat that grows past it is re-cut here, never sampled" (tvofi 2026-11-13). s8 holds 51 files over three globs, so unlike s7 it can be re-cut. One example, measured: the cap stays at 4500 and the `tests/features_*` glob moves from s8 to s10. `check_scopes.py --repo .` then reads rc=0, `s7 4484u, s8 4321u, s10 2300u` (`ev/recut.diff`, `ev/check_scopes_recut.txt`). Which seat should take the glob, given each seat's theme, is the fixer's choice; the example only shows that a re-cut fits.

The repair: revert `7a33d92149` (cap back to 4500), re-cut D5's s8 in `scopes.json` so that every seat fits under 4500, and then re-run `check_scopes.py --repo .`, `check_scopes.py --repo . --self-test` and `dev/audit/harnesses/owner_only_channel.py` at the new head. Also correct the body's `## Red checks` line about the cap raise.

## Scope

This is a later round. The last `merge` verdict was at `71e3f1eb58`. The last review, at `a508539974`, was blocked on the D5 `instrument-self-tests` red. `review_carry.py a508539974 d2f8c28c37` prints `FRESH-REVIEW` ("not the automatic merge of its parents"). So this round is the delta (fix-review.md step 12): `88259a7372` (an automatic merge), `fe81fc497c` (the bot's mutant pins), `b87acb77f6` (the ninth merge, with a resolution), `7a33d92149` (the cap raise), `19bb4d9b7b` and `f9ac372298` (merges with no resolution), and `d2f8c28c37` (main merge, resolution in `tests/features_frozen_budgets.json`). The production delta since `a508539974` (`coordinator.py`, `inputs.py`, `plan_step.py`, the card, the manifest) is main's alone: no resolution touches `custom_components/` (`git show --remerge-diff`). So the review was not widened beyond the fault hold's mutant re-run below.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main d2f8c28c37` rc=0. origin/main is `aa8f3a2fe3`, which is the merge base.
- RESULT classify: `merge_train.py classify d2f8c28c37 --pr 3872` exits 4: `APPROVAL-OWED ... 2 budget raise(s), first tests/features_frozen_budgets.json: lines: 106526 -> 107127 (a cap went up) ... tvofi's approval is on cb91f625fd36, not this head` (`ev/classify_final.txt`). The head is judged GREEN. `governance / instrument-self-tests` reads success at this head (`ev/review-packet.md`), so the previous round's block no longer reproduces in CI; the block above is the step-14 judgement of the repair that cleared it.
- RESULT resolutions (`ev/remerge_diffs.txt`):
  - `b87acb77f6`, `docs/architecture.md`: main's `inputs` wording, with `fault_hold` kept in the module list.
  - `b87acb77f6`, `tests/features_plan.py`: T2x stays and is followed by main's `R11-SEAM-inputs-freshness` section, both kept.
  - `d2f8c28c37`, `tests/features_frozen_budgets.json`: `lines` 107127. That equals `wc -l tests/features.py` at the head, which is main's 106526 plus this PR's +601.
  - `features_freeze.py --check` at the head: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - `tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`.
- RESULT version: `VERSION` (10.1.13), `manifest.json`, `RELEASE_NOTES.md` and `tests/golden/card_claimed_drift.txt` are untouched three-dot. `claimed_drift.txt` adds only the `config_flow` claim line, and its `claims-for: 10.1.13` equals `VERSION`.
- RESULT mutants: `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD`, run in a worktree at this head: every one of the 44 mutant texts matches exactly once, `BASELINE 0 failing`, `RESULT mutants=44`, `RESULT survived=0` (`ev/mutants_head.log`). The body's mutation proof carries over main's coordinator.py changes.
- The scopes.json raise is not one of the raises `budget-raise-gate` counts (classify names only the two `features_frozen_budgets.json` raises). Nothing else gates a raise of that cap, so this review is the only place it is judged.
- The body's forward-carry item 32f67433 is dismissed under design `57d5d278`'s ruling. It asks whether the hold should also suspend the valve, the circulators and the disinfection follower now that #3897 runs them every step. It was read and is not re-litigated here; carry_audit at the head reports `5 routed, 0 unrouted, 0 bad destination(s)`.
- The body's `## Head` says `d2f8c28c37` is "not a clean merge" without naming its resolution. The resolution is the `lines` line above; this matters for the paperwork only.

## Delta diff: git diff d2f8c28c37f127c4a70d812945ddbefa4ef18364 eba5eddf946d129826d6920d6763b069d0a0b26d
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index a56285e217..fa76912b98 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -329,7 +329,7 @@
   ],
   "ledger": {
    "step": "M4",
-   "max_units": 4513,
+   "max_units": 4500,
    "_rule": "tvofi 2026-11-13: every comment and docstring of production, the instruments and the test suite, each round D5 runs. A seat holds at most max_units of text_ledger.py's D5 units for M4, so its cell is finishable; a seat that grows past it is re-cut here, never sampled."
   },
   "classify": [
@@ -438,7 +438,7 @@
    "s8": [
     {
      "files": [
-      "tests/{a,b,c,d,fi,fr,g}*",
+      "tests/{a,b,c,d,fi,fr}*",
       "tests/features_*",
       "tools/policy/**"
      ],
@@ -466,7 +466,8 @@
      "files": [
       ".claude/hooks/*.sh",
       ".claude/workflows/*.js",
-      "dev/audit/harnesses/**"
+      "dev/audit/harnesses/**",
+      "tests/g*"
      ],
      "steps": [
       "M1",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
