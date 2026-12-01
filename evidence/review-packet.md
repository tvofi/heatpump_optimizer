# Review packet #3872
head: f88adbe0d2625d19536142aa1365a9d226194f51
base: 45adde4a607abc554c283c807a5484b628fa19fe

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142786747122 success
arch-score / arch-score id=142786029612 success
arm id=142784847239 skipped
budget-raise-gate / budget-raise-gate id=142786029887 failure
cancel-superseded id=142785441234 success
codeql / Analyze (actions) id=142786029153 success
codeql / Analyze (javascript-typescript) id=142786029066 success
codeql / Analyze (python) id=142786028973 success
governance / env-matrix id=142786029042 in_progress
governance / instrument-self-tests id=142786029192 in_progress
governance / policy-docs id=142786029175 in_progress
governance / record id=142786033358 skipped
governance / wave-script id=142786029134 success
hassfest / hassfest id=142786029136 success
kernel-points id=142786030810 skipped
prelude id=142785442080 success
tests / arch-instrument id=142786731720 success
tests / briefs id=142786029371 success
tests / browser id=142786731690 in_progress
tests / closure-scope id=142786029348 success
tests / closures id=142786731891 in_progress
tests / coverage id=142786731661 in_progress
tests / fast (3.14, 1/4) id=142786731912 in_progress
tests / fast (3.14, 2/4) id=142786731967 in_progress
tests / fast (3.14, 3/4) id=142786731914 in_progress
tests / fast (3.14, 4/4) id=142786731932 in_progress
tests / mutation id=142786030035 in_progress
tests / nightly-ha (2025.2.0) id=142786731737 success
tests / nightly-ha (stable) id=142786731786 success
tests / nightly-status id=142786029400 success
tests / replay id=142786731716 in_progress
tests / typing id=142786731784 success
validate / validate-hacs id=142786029724 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 142786029192: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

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


## Review scope: delta (later round over the reviewed head eba5eddf946d129826d6920d6763b069d0a0b26d)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at eba5eddf946d129826d6920d6763b069d0a0b26d
Fix review: blocked eba5eddf946d129826d6920d6763b069d0a0b26d merge-conflict: dev/audit/config/scopes.json conflicts with origin/main 43d7276b5b, which already moved tests/g* and tools/policy/** from D5 s8 to s10

bus-nonce: c2942203718f85824ef0299fa6f28e29

## Block

`git merge-tree --write-tree origin/main eba5eddf94` exits 1 with a content conflict in `dev/audit/config/scopes.json` (stages 1/2/3: `d0ffc4d717`, `02f12b8db2`, `fa76912b98`). This is not a claim file, so no `MERGE-CLAIM:` marker applies; the conflict is a measurement, not GitHub's `dirty` field (fix-review.md step 13). `tests/closures.json` resolved (`LEDGER-MERGE: resolved`); every other path auto-merged.

The cause: since the merge base `aa8f3a2fe3`, main landed `d9a364219b` (tests/g* s8 -> s10) and `a20ca56b80` (tools/policy/** s8 -> s10). The head's own re-cut (`eba5eddf94`, tests/g* s8 -> s10) edits the same lines of the `s8` and `s10` file lists. Main's side is a superset of the head's re-cut, and `max_units` is 4500 on both sides, so the resolution is to take main's `scopes.json`. That takes a merge of main into the branch and a new round.

## Scope

Round over the reviewed head `d2f8c28c37` (packet: `## Review scope: delta`). The delta is one commit, `eba5eddf94`, and it changes only `dev/audit/config/scopes.json`. That is an instrument config delta, so the review is not widened (fix-review.md step 12). The previous verdict's one finding (`metric-gamed`: D5 `ledger.max_units` 4500 -> 4513 not earned) is resolved at this head: the cap is back to 4500, and the seat that was over it (s8) is re-cut as that verdict said it should be.

## Evidence

- RESULT merge-tree: rc=1, CONFLICT (content) in `dev/audit/config/scopes.json` against origin/main `43d7276b5b` (`ev/merge_tree.txt`). Main's commits on that file since the merge base and their diff are in `ev/main_scopes_diff.txt`.
- RESULT prior-finding: at the head, `ledger.max_units` is 4500 (`ev/delta.diff`). `python3 tools/audit/check_scopes.py --repo .` in a worktree at the head gives rc=0 with D5 `s7:4484u`, `s8:4016u`, `s10:2605u`, and every D5 seat is at or under 4500 (`ev/check_scopes_head.txt`). Those match the commit message's figures.
- RESULT review-packet: `review_packet.py render` reports two refusals (`ev/review-packet.md`). `structure`: the head does not merge cleanly with origin/main, which is the same conflict. `introduced-red`: unreadable, because `governance / instrument-self-tests` was still in_progress when the packet was rendered.
- RESULT classify: `merge_train.py classify eba5eddf94 --pr 3872` exits 3, printing `WAIT ... pending: gate red: none` (`ev/classify.txt`). I did not wait for CI: the conflict blocks whatever CI reports, and a new head is owed.
- RESULT roles: the role contract was rendered from origin/main (`role_pack.py render fix-review`), so it is current.
- This is the thirteenth review round on this PR. fix-review.md says a re-cut is owed from the fourth round. That is the orchestrator's call.

## Delta diff: git diff eba5eddf946d129826d6920d6763b069d0a0b26d f88adbe0d2625d19536142aa1365a9d226194f51
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index 9ac0f66f05..144cdaec5e 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,21 @@
+## v10.1.14
+
+**Patch stamp: 5 merges since v10.1.13 (`git log --first-parent --merges --format=%h v10.1.13..HEAD | wc -l`): the debug collection now also records the configured sensors and switches once a minute, Download diagnostics sizes the collected week to what fits beside its other sections, and the rest is test pins and tooling.**
+
+### Action needed
+
+Nothing asks you to act. If debug collection is on, it now also keeps one row a minute of the readings this entry is set up to read, stored under the entry's own setting names, never entity names or ids; turning it off deletes them with the rest.
+
+### #3984 Minute readings in the debug collection, and a diagnostics bundle sized to its cap (R11-SEAM-cycle-reporting part F)
+
+While debug collection runs, the readings of the sensors and switches the entry reads are stored once a minute for the seven days, with on/off and selector states the only text kept. Download diagnostics now cuts the collected week against the inline cap less what its other sections measure, so the file no longer overruns the cap when those sections are large; a week still too large is carried as its summary. The option's description in English, German and Swedish says what is recorded.
+
+### Evidence, tests and tooling
+
+- #3973 R11-ARBITER-PLANT: the arbiter's test plant; no production change.
+- #3978, #3988 pin the system-identification and fabric learner seams' mutation survivors.
+- #3997 absorbs main's measured self-test reads.
+
 ## v10.1.13
 
 **Patch stamp: 14 merges since v10.1.12 (`git log --first-parent --merges --format=%h v10.1.12..HEAD | wc -l`): actuator writes now happen on one step tick and are checked against each entity's grid, range and availability, live inputs are aged and expired where they are read, the current hour is planned at the live outdoor reading, and the rest is evidence harnesses, test pins and tooling.**
diff --git a/VERSION b/VERSION
index 531d4c6a8f..d957ea3a48 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.1.13
+10.1.14
diff --git a/custom_components/heatpump_optimizer/debugger.py b/custom_components/heatpump_optimizer/debugger.py
index 2ab4becb43..fbf607c6c1 100644
--- a/custom_components/heatpump_optimizer/debugger.py
+++ b/custom_components/heatpump_optimizer/debugger.py
@@ -1,7 +1,7 @@
 """The debug collector: a week of what the install saw and did (R9-DBG-1, #1939).
 
 An owner who turns on the learning page's debug-collection option gets an
-``hpo-debug/1`` bundle in Home Assistant's own Download diagnostics: one slim
+``hpo-debug/2`` bundle in Home Assistant's own Download diagnostics: one slim
 row per published payload, one whole payload a day, and this entry's own store
 documents -- what a maintainer needs to see a week the owner says went wrong.
 Like the notifier it listens to the coordinator's updates, so the coordinator
@@ -26,15 +26,29 @@ allowlist and sanitiser ``tools/replay/export.py`` uses (``replay_doc``). A
 person or calendar entity is left out of it, as diagnostics redacts their ids.
 A window too large for the inline cap gives way to the newest shorter one that
 fits (``REPLAY_SPANS``); the manifest says which ran, or why there is none.
+
+The minute trace (R10-DRAW-MAP-EVIDENCE part F) is what the replay half cannot
+carry for a whole week: once a minute, each input the entry maps (person and
+calendar left out) and, where the arbiter publishes one, its pass record, one
+text column per config key per day, an empty cell when unchanged. A number
+leaves at two decimals, the replay half's coordinate precision; text only from
+an on/off or selector entity, and only as ``replay_doc.text_ok`` passes it. It
+rides inside the payload both diagnostics passes walk, so a value they redact
+becomes a cell a reader decodes as a flagged gap. Version 2 adds it, a load and
+close row per collector lifetime, and each cycle row's learner freeze and input
+verdict; the manifest names each section's version and what the inline cap cut
+(``fit_download``).
 """
 from __future__ import annotations
 
 import asyncio
+import dataclasses
 import inspect
 import json
+import math
 import statistics
 import time
-from collections.abc import Callable, Coroutine
+from collections.abc import Callable, Coroutine, Iterator, Mapping
 from datetime import date, datetime, timedelta
 from functools import partial
 from pathlib import Path
@@ -43,12 +57,13 @@ from weakref import WeakKeyDictionary
 
 from homeassistant.components.recorder import get_instance
 from homeassistant.components.recorder import history as recorder_history
-from homeassistant.core import HomeAssistant
+from homeassistant.core import HomeAssistant, callback
 from homeassistant.exceptions import ServiceValidationError
 from homeassistant.helpers import entity_registry as er
+from homeassistant.helpers.event import async_track_time_interval
 from homeassistant.util import dt as dt_util
 
-from . import const, replay_doc
+from . import const, pump_arbiter, replay_doc
 from .accuracy import AccuracyTracker
 from .const import (
     CONF_DEBUG_COLLECT, DEFAULT_DEBUG_COLLECT, DOMAIN, LOCATION_KEYS, PRIVATE_ENTITY_ID,
@@ -65,7 +80,11 @@ from .store import (
 )
 
 DEBUG_STORE_VERSION = 1
-BUNDLE_SCHEMA = "hpo-debug/1"
+BUNDLE_SCHEMA = "hpo-debug/2"
+#: Each section's own shape version, so a reader can refuse one it does not
+#: know while reading the rest: version 2 rows carry the freeze and the verdict.
+SECTION_VERSIONS = {"cycle_rows": 2, "payload_snapshots": 1, "stores": 1, "replay": 1,
+                    "trace": 1, "lifecycle": 1, "diagnostics": 1}
 COLLECT_SPAN = timedelta(days=7)
 SAVE_EVERY = timedelta(hours=1)
 SNAPSHOT_EVERY = timedelta(days=1)
@@ -76,14 +95,31 @@ SELF_TEST_BUDGET = timedelta(minutes=15)
 #: section 3, "8 MB"). Home Assistant writes the download as
 #: ``json.dumps(..., indent=2)`` with the entry's payload under ``data``, so the
 #: bundle is measured that way, at that depth (``download_bytes``), and
-#: ``DOWNLOAD_HEADROOM_BYTES`` stands for the rest of the file: Home Assistant's
-#: own system and custom-component sections and this entry's other keys.
+#: ``DOWNLOAD_HEADROOM_BYTES`` stands for what is not measured: Home Assistant's
+#: own system and custom-component sections, and what redaction adds to the
+#: bundle. This entry's other keys are measured (``rest_bytes``) and taken off
+#: the cap before the bundle is cut to it.
 INLINE_CAP_BYTES = 8 * 1024 * 1024
 DOWNLOAD_HEADROOM_BYTES = 256 * 1024
 #: The replay half's window, newest first: the collection's week, then the
 #: shorter ones tried when it does not fit the inline cap (#2271).
 REPLAY_SPAN = COLLECT_SPAN
 REPLAY_SPANS = (REPLAY_SPAN, timedelta(days=3), timedelta(days=1), timedelta(hours=6))
+TRACE_EVERY = timedelta(minutes=1)
+#: The domains whose text states the trace keeps; every other text is a gap.
+TRACE_TEXT_DOMAINS = frozenset({"select", "input_select", "switch", "input_boolean",
+                                "binary_sensor"})
+#: A cell with no reading: no state, a text the trace may not carry, a non-finite number.
+TRACE_GAP = "~"
+_TRACE_WORDS = frozenset({"unavailable", "unknown"})
+#: A pass record's columns are prefixed so no config key can collide with one.
+#: No trace key holds a dot, so none is spelled like an entity id.
+ARBITER_PREFIX = "arbiter/"
+#: Why a traced week has no arbiter column: the record exists only on a flow
+#: set-point install, from its first pass under Control.
+_ARBITER_ABSENT = "absent: no arbitration pass under Control on a flow set-point install"
+#: A reload storm cannot grow the lifecycle rows past this; the newest are kept.
+LIFECYCLE_ROWS = 500
 _INPUTS = ("indoor_temp", "outdoor_temp", "dhw_temp")
 _HEALTH = ("problem_inputs", "input_ages_minutes", "learners_frozen")
 
@@ -137,6 +173,11 @@ def cycle_row(
         "outdoor_temp": data.get("outdoor_temperature"),
         "dhw_temp": data.get("dhw_temperature"),
         "accuracy_sample": samples[-1].as_dict() if samples else None,
+        # D15 M7: whether the learners were frozen this cycle, why, and the
+        # input watchdog's verdict, as the payload published them.
+        "learners_frozen": data.get("learners_frozen"),
+        "freeze_reason": data.get("learner_freeze_reason"),
+        "input_health": data.get("input_health"),
         # The release that wrote the row (#2209's forward-carry): attribution
         # by the gap a restart leaves needs no inference from it.
         "version": coordinator.integration_version,
@@ -208,6 +249,150 @@ def _parsed(text: str) -> Any:
         return None
 
 
+# -- the minute trace (part F): one column per config key, one block per day --
+def trace_columns(config: Mapping[str, Any]) -> dict[str, str]:
+    """Column key -> entity id for every value of ``config`` spelled as an entity id:
+    its config key, ``key[i]`` inside a list, ``key/sub`` inside a mapping. A person
+    or a calendar is never one (``_public``), so no column reads either."""
+    out: dict[str, str] = {}
+
+    def walk(node: Any, key: str) -> None:
+        if isinstance(node, str) and replay_doc.ENTITY_ID.match(node):
+            out[key] = node
+        elif isinstance(node, Mapping):
+            for sub, value in node.items():
+                walk(value, f"{key}/{sub}" if key else str(sub))
+        elif isinstance(node, list):
+            for index, value in enumerate(node):
+                walk(value, f"{key}[{index}]")
+
+    walk(_public(dict(config)), "")
+    return out
+
+
+def _trace_number(number: float) -> str:
+    """At most two decimals (``replay_doc.MAX_COORDINATE_DECIMALS``), no trailing ``.0``."""
+    if not math.isfinite(number):
+        return TRACE_GAP
+    text = repr(round(number, replay_doc.MAX_COORDINATE_DECIMALS) + 0.0)
+    return text[:-2] if text.endswith(".0") else text
+
+
+def _trace_text(text: str) -> str:
+    """``text`` when it may leave the install as a cell, else a gap: the export's
+    value rule, which also refuses a comma, the cell separator."""
+    ok = text and replay_doc.text_ok(text) and not PRIVATE_ENTITY_ID.search(text)
+    return text if ok else TRACE_GAP
+
+
+def trace_cell(entity_id: str, state: str | None) -> str:
+    """One minute's cell for ``entity_id`` reading ``state`` (``None``: no state)."""
+    if state is None:
+        return TRACE_GAP
+    try:
+        return _trace_number(float(state))
+    except ValueError:
+        pass
+    if state in _TRACE_WORDS:
+        return state
+    return _trace_text(state) if entity_id.partition(".")[0] in TRACE_TEXT_DOMAINS else TRACE_GAP
+
+
+def arbiter_cells(record: Any) -> dict[str, str]:
+    """A pass record (a mapping or a dataclass instance) as prefixed cells; none for
+    anything else, and the manifest then says the arbiter column is absent."""
+    if dataclasses.is_dataclass(record) and not isinstance(record, type):
+        record = dataclasses.asdict(record)
+    if not isinstance(record, Mapping):
+        return {}
+    return {f"{ARBITER_PREFIX}{name}": _arbiter_cell(value) for name, value in record.items()}
+
+
+def _arbiter_cell(value: Any) -> str:
+    """A number (a flag reads 1 or 0) as ``_trace_number``, text as ``_trace_text``."""
+    if isinstance(value, (int, float)):
+        return _trace_number(float(value))
+    return _trace_text(value) if isinstance(value, str) else TRACE_GAP
+
+
+def trace_open(minute: datetime) -> dict[str, Any]:
+    """An empty block starting at ``minute``; each block decodes alone."""
+    return {"start": minute, "at": None, "n": 0, "gap": [], "cols": {}, "last": {}}
+
+
+def trace_add(block: dict[str, Any], minute: datetime, cells: Mapping[str, str]) -> bool:
+    """Append one minute; ``False`` when ``minute`` belongs to the next UTC day.
+
+    A minute already written is skipped. The gap cell is the minutes skipped
+    since the previous sample, empty for none, and ``0`` for the first (a
+    stored text is never empty). A column new to the block is
+    a gap until its first reading; one gone from it reads a gap from then on.
+    """
+    if minute.date() != block["start"].date():
+        return False
+    at = block["at"]
+    if at is not None and minute <= at:
+        return True
+    block["gap"].append("0" if at is None else str(int((minute - at) / TRACE_EVERY) - 1 or ""))
+    cols, last = block["cols"], block["last"]
+    for key in cols.keys() | cells.keys():
+        if key not in cols:
+            cols[key] = [TRACE_GAP] + [""] * (block["n"] - 1) if block["n"] else []
+            last[key] = TRACE_GAP if block["n"] else None
+        cell = cells.get(key, TRACE_GAP)
+        cols[key].append("" if cell == last[key] else cell)
+        last[key] = cell
+    block["at"], block["n"] = minute, block["n"] + 1
+    return True
+
+
+def trace_encode(block: dict[str, Any]) -> dict[str, Any]:
+    """A block as stored and downloaded: one comma-joined string per column."""
+    start = block["start"]
+    return {"start": start.isoformat() if isinstance(start, datetime) else start,
+            "n": block["n"], "gap": ",".join(block["gap"]),
+            "cols": {key: ",".join(cells) for key, cells in sorted(block["cols"].items())}}
+
+
+def _block_span(block: dict[str, Any]) -> tuple[datetime, datetime, int] | None:
+    """The block's first and last sampled minute and its count, from its start, count
+    and gap cells; ``None`` for a start that does not read."""
+    start = stored_instant(block.get("start"))
+    if start is None:
+        return None
+    skipped = sum(int(cell) for cell in block["gap"].split(",") if cell.isdigit())
+    return start, start + TRACE_EVERY * (block["n"] - 1 + skipped), block["n"]
+
+
+def trace_summary(blocks: list[dict[str, Any]]) -> dict[str, Any]:
+    """The manifest's account of the trace: its first minute, the minutes it holds,
+    the minutes between its first and last that it does not, and its columns."""
+    spans = [span for span in map(_block_span, blocks) if span is not None]
+    minutes = sum(n for _f, _l, n in spans)
+    keys = sorted({key for b in blocks for key in b["cols"]})
+    if not spans:
+        return {"first_minute": None, "minutes": 0, "missing_minutes": 0, "columns": [],
+                "arbiter": "absent: no minute was traced"}
+    first, last = min(f for f, _l, _n in spans), max(l for _f, l, _n in spans)
+    arbiter = any(key.startswith(ARBITER_PREFIX) for key in keys)
+    return {
+        "first_minute": first.isoformat(), "minutes": minutes,
+        "missing_minutes": int((last - first) / TRACE_EVERY) + 1 - minutes, "columns": keys,
+        "arbiter": "present" if arbiter else _ARBITER_ABSENT,
+    }
+
+
+def _blocks(raw: dict[str, Any]) -> list[dict[str, Any]]:
+    """The stored trace blocks inside their domain, each bad one dropped alone."""
+    items = raw.get("trace")
+    return [
+        {**item, "start": start.isoformat()} for item in (items if isinstance(items, list) else ())
+        if isinstance(item, dict) and {"start", "n", "gap", "cols"} <= item.keys()
+        and admitted("debug", {"trace": [item]}) and item["n"] > 0
+        and (start := stored_instant(item["start"])) is not None
+    ]
+
+
 # -- the self-tests (pre-study section 4); each reads, none actuates -----------
 def store_report(stores: dict[str, tuple[Any, Any]]) -> dict[str, Any]:
     """Per store document: its fields off their declared domain, and whether the
@@ -369,6 +554,16 @@ def download_bytes(bundle: dict[str, Any]) -> int:
     return len(json.dumps({"data": {"debug": bundle}}, indent=2, default=_wire).encode())
 
 
+def rest_bytes(sections: Mapping[str, Any]) -> int:
+    """The bytes the entry's other keys take in the download, measured as
+    ``download_bytes`` measures the bundle: at their depth under ``data``, less
+    the frame both share, so the two sum to the file before Home Assistant's
+    own sections. ``debug`` is written last, as ``diagnostics`` writes it."""
+    def frame(rest: Mapping[str, Any]) -> int:
+        return len(json.dumps({"data": {**rest, "debug": None}}, indent=2, default=_wire).encode())
+    return frame(sections) - frame({})
+
+
 def capped(bundle: dict[str, Any], store_key: str, cap: int | None = None) -> dict[str, Any]:
     """``bundle`` when its download fits the inline cap; else its manifest and where
     the ring is stored."""
@@ -463,21 +658,81 @@ def replay_document(
     return replay_doc.seal(raw, conf)
 
 
-def fit_replay(bundle: dict[str, Any], build: Callable[[datetime], dict[str, Any]],
-               end: datetime, start: datetime) -> tuple[dict[str, Any] | None, str]:
-    """The longest of ``REPLAY_SPANS`` (none starting before ``start``) whose document
-    keeps ``bundle``'s download inside the inline cap, and what ran (executor)."""
-    for since in dict.fromkeys(max(start, end - span) for span in REPLAY_SPANS):
-        doc = build(since)
-        ran = f"{doc['window']['start']} .. {doc['window']['end']}"
-        whole = {**bundle, "replay": doc, "manifest": {**bundle["manifest"], "replay": ran}}
-        if download_bytes(whole) + DOWNLOAD_HEADROOM_BYTES <= INLINE_CAP_BYTES:
-            return doc, ran
-    return None, "over the inline cap at every window tried"
+_OVER_CAP = "over the inline cap at every window tried"
+
+
+def _fits(bundle: dict[str, Any], limit: int) -> bool:
+    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= limit
+
+
+def _placed(base: dict[str, Any], doc: dict[str, Any] | None, ran: str | None,
+            dropped: list[str]) -> dict[str, Any]:
+    """``base`` carrying ``doc`` as its replay half (none: as it is), and the cuts made."""
+    manifest = {**base["manifest"], "dropped": dropped, **({"replay": ran} if ran else {})}
+    return {**base, **({"replay": doc} if doc is not None else {}), "manifest": manifest}
+
+
+def _ran(doc: dict[str, Any]) -> str:
+    return f"{doc['window']['start']} .. {doc['window']['end']}"
+
+
+def _attempts(bundle: dict[str, Any], docs: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
+    """Every download in the drop order, each cut deeper than the one before."""
+    snaps = bundle["payload_snapshots"]
+    variants: list[tuple[dict[str, Any], list[str]]] = [(bundle, [])]
+    if len(snaps) > 2:
+        variants.append(({**bundle, "payload_snapshots": [snaps[0], snaps[-1]]},
+                         [f"payload_snapshots: kept the first and the newest of {len(snaps)}"]))
+    windows: list[tuple[Any, Any, list[str]]] = [
+        (doc, _ran(doc), [f"replay: window cut to {_ran(doc)}"] if index else [])
+        for index, doc in enumerate(docs)] or [(None, None, [])]
+    for doc, ran, cut in windows:
+        for base, notes in variants:
+            yield _placed(base, doc, ran, [*notes, *cut])
+    yield from _trace_cuts(variants[-1], windows[-1], bool(docs))
+
+
+def _trace_cuts(variant: tuple[dict[str, Any], list[str]], window: tuple[Any, Any, list[str]],
+                replayed: bool) -> Iterator[dict[str, Any]]:
+    """The deepest cut so far, then without its replay half, each with the trace's
+    oldest blocks dropped one by one."""
+    (base, notes), (doc, ran, cut) = variant, window
+    stages = [_placed(base, doc, ran, [*notes, *cut])]
+    if replayed:
+        stages.append(_placed({**base, "replay": None}, None, _OVER_CAP,
+                              [*notes, f"replay: {_OVER_CAP}"]))
+    for index, placed in enumerate(stages):
+        if index:
+            yield placed
+        days = placed.get("trace") or []
+        for gone in range(1, len(days) + 1):
+            yield {**placed, "trace": days[gone:], "manifest": {
+                **placed["manifest"], "dropped": [
+                    *placed["manifest"]["dropped"], f"trace: the oldest {gone} of {len(days)} blocks"]}}
+
+
+def fit_download(bundle: dict[str, Any], build: Callable[[datetime], dict[str, Any]] | None,
+                 end: datetime, start: datetime, limit: int | None = None) -> dict[str, Any]:
+    """``bundle`` with its replay half, cut to ``limit`` (none: the inline cap) in the
+    note's drop order (executor); the manifest's ``dropped`` lists each cut,
+    ``replay`` what ran. ``capped`` judges the result against the same limit.
+
+    Payload snapshots thinned to the first and the newest go before a shorter
+    replay window, each window down ``REPLAY_SPANS`` before the trace's oldest
+    blocks, and those before the replay half itself. The cycle rows, the stores
+    and the manifest are never cut; when even the deepest cut is over the cap,
+    it is returned and ``capped`` makes it the summary.
+    """
+    docs = [] if build is None else [build(since) for since in dict.fromkeys(
+        max(start, end - span) for span in REPLAY_SPANS)]
+    limit = INLINE_CAP_BYTES if limit is None else limit
+    attempts = list(_attempts(bundle, docs))
+    return next((attempt for attempt in attempts if _fits(attempt, limit)), attempts[-1])
 
 
 class DebugCollector:
-    """One entry's ring: its rows, its daily payload snapshots, and whether it is final."""
+    """One entry's ring: its rows, its daily payload snapshots, its minute trace, its
+    lifecycle rows, and whether it is final."""
 
     def __init__(
         self,
@@ -500,6 +755,12 @@ class DebugCollector:
         self._closed = False
         self.self_tests: dict[str, Any] | None = None
         self.self_tests_at: datetime | None = None
+        #: The trace's closed blocks as stored, the open one, and what it reads.
+        self.trace: list[dict[str, Any]] = []
+        self._block: dict[str, Any] | None = None
+        self.columns: dict[str, str] = {}
+        self.lifecycle: list[dict[str, Any]] = []
+        self.version: str | None = None
 
     async def async_load(self) -> None:
         raw = await load_mapping(self._store, "the debug collection") or {}
@@ -509,6 +770,8 @@ class DebugCollector:
         self.final = raw.get("final") is True
         self.rows = _kept(raw, "rows", {"t"})
         self.snapshots = _kept(raw, "snapshots", {"t", "cycle", "data"})
+        self.trace = _blocks(raw)
+        self.lifecycle = _kept(raw, "lifecycle", {"t", "event"})
         tests = raw.get("self_tests")
         self.self_tests = _parsed(tests) if isinstance(tests, str) else None
         self.self_tests_at = stored_instant(raw.get("self_tests_at")) if self.self_tests else None
@@ -519,7 +782,43 @@ class DebugCollector:
         if self.self_tests_at is not None and tests:
             tests["self_tests_at"] = self.self_tests_at.isoformat()
         return {**start, "final": self.final, "rows": list(self.rows),
-                "snapshots": list(self.snapshots), **tests}
+                "snapshots": list(self.snapshots), "trace": self.trace_blocks(),
+                "lifecycle": list(self.lifecycle), **tests}
+
+    def trace_blocks(self) -> list[dict[str, Any]]:
+        """Every block as stored, the open one encoded as it stands."""
+        return self.trace + ([trace_encode(self._block)] if self._block else [])
+
+    def mark(self, event: str, now: datetime) -> None:
+        """A lifecycle row while a collection runs: a load, a close or a start."""
+        if self.started_at is None or self.final:
+            return
+        row = {"t": now.isoformat(), "event": event, "version": self.version}
+        self.lifecycle = [*self.lifecycle, {k: v for k, v in row.items() if v is not None}
+                          ][-LIFECYCLE_ROWS:]
+
+    def begin(self, entry: Any, version: str | None) -> None:
+        """At setup: the release, the columns the entry maps, and the load row."""
+        self.version = version
+        self.columns = trace_columns({**entry.data, **entry.options})
+        self.mark("load", dt_util.utcnow())
+
+    def sample(self, now: datetime, extra: Mapping[str, str]) -> None:
+        """One minute of the trace: each mapped input's cell, and ``extra``'s."""
+        if self._closed or self.final or self.started_at is None:
+            return
+        if now - self.started_at >= COLLECT_SPAN:
+            return
+        minute = now.replace(second=0, microsecond=0)
+        states = self._hass.states
+        cells = {key: trace_cell(eid, getattr(states.get(eid), "state", None))
+                 for key, eid in self.columns.items()}
+        cells.update(extra)
+        if self._block is None or not trace_add(self._block, minute, cells):
+            if self._block is not None:
+                self.trace.append(trace_encode(self._block))
+            self._block = trace_open(minute)
+            trace_add(self._block, minute, cells)
 
     async def async_save(self) -> None:
         await save_held(
@@ -545,6 +844,7 @@ class DebugCollector:
     def record(self, coordinator: Any, data: Any, now: datetime) -> None:
         if self.started_at is None:
             self.started_at = now
+            self.mark("start", now)
         if now - self.started_at >= COLLECT_SPAN:
             self.finalize(coordinator)
             return
@@ -558,6 +858,7 @@ class DebugCollector:
             self._spawn(self.async_save())
 
     async def async_close(self) -> None:
+        self.mark("close", dt_util.utcnow())
         self._closed = True
         await self.async_save()
 
@@ -603,6 +904,7 @@ class DebugCollector:
     def restart(self) -> None:
         self.started_at, self.final, self.rows, self.snapshots = None, False, [], []
         self._saved_at, self.self_tests, self.self_tests_at = None, None, None
+        self.trace, self._block, self.lifecycle = [], None, []
         self._spawn(self.async_save())
 
     def status(self) -> dict[str, Any]:
@@ -613,9 +915,11 @@ class DebugCollector:
         }
 
     async def async_bundle(
-        self, coordinator: Any, diagnostics: Any = None, entry: Any = None
+        self, coordinator: Any, diagnostics: Any = None, entry: Any = None,
+        limit: int | None = None,
     ) -> dict[str, Any]:
-        """The ``hpo-debug/1`` bundle; with ``entry``, its replay half filled."""
+        """The ``hpo-debug/2`` bundle; with ``entry``, its replay half filled and the
+        whole cut to ``limit`` (none: the inline cap) by ``fit_download``."""
         stores = await self._read()
         now = dt_util.utcnow()
         bundle = {
@@ -637,23 +941,38 @@ class DebugCollector:
                 "self_tests_age_hours": (
                     round(age / 3600.0, 1)
                     if (age := stored_age_seconds(self.self_tests_at, now)) is not None else None),
+                "sections": dict(SECTION_VERSIONS),
+                "trace": trace_summary(self.trace_blocks()),
+                "dropped": [],
             },
             "replay": None,
+            "trace": self.trace_blocks(),
+            "lifecycle": list(self.lifecycle),
             "cycle_rows": list(self.rows),
             "payload_snapshots": [{**s, "data": _parsed(s["data"])} for s in self.snapshots],
             "stores": {key: data for key, (_v, data) in stores.items()},
             "diagnostics": diagnostics,
         }
-        if entry is not None:
-            bundle["replay"], bundle["manifest"]["replay"] = await self._async_replay(
-                entry, bundle)
+        if entry is None:
+            return bundle
+        start, end = replay_window(self.started_at, now)
+        build, bundle["manifest"]["replay"] = await self._async_history(entry, start, end)
+        for attempt in (build, None):
+            try:
+                return await self._hass.async_add_executor_job(
+                    fit_download, bundle, attempt, end, start, limit)
+            except replay_doc.Refused as err:
+                bundle["manifest"]["replay"] = str(err)
+            except Exception as err:  # noqa: BLE001 - diagnostics never breaks
+                bundle["manifest"]["replay"] = f"the recorder could not be read: {err!r}"
         return bundle
 
-    async def _async_replay(self, entry: Any, bundle: dict[str, Any]) -> tuple[Any, str]:
-        """The replay half and what the manifest says of it; never raises."""
+    async def _async_history(
+        self, entry: Any, start: datetime, end: datetime
+    ) -> tuple[Callable[[datetime], dict[str, Any]] | None, str | None]:
+        """The replay half's builder over the recorder's history, or why there is none."""
         if "recorder" not in self._hass.config.components:
             return None, "no recorder is set up"
-        start, end = replay_window(self.started_at, dt_util.utcnow())
         registry = registry_rows(er.async_get(self._hass))
         wants = replay_entities({
             "entry_id": entry.entry_id, "version": entry.version,
@@ -668,16 +987,12 @@ class DebugCollector:
                 recorder_history.get_significant_states, self._hass, start, end, entity_ids,
                 include_start_time_state=True, significant_changes_only=False,
             )) if entity_ids else {}
-            build = partial(replay_document, wants, registry, history,
-                            time_zone=self._hass.config.time_zone,
-                            schema=instance.schema_version,
-                            conf=replay_doc.conf_keys(vars(const)))
-            return await self._hass.async_add_executor_job(
-                fit_replay, bundle, lambda since: build((since, end)), end, start)
-        except replay_doc.Refused as err:
-            return None, str(err)
         except Exception as err:  # noqa: BLE001 - diagnostics never breaks
             return None, f"the recorder could not be read: {err!r}"
+        build = partial(replay_document, wants, registry, history,
+                        time_zone=self._hass.config.time_zone, schema=instance.schema_version,
+                        conf=replay_doc.conf_keys(vars(const)))
+        return (lambda since: build((since, end))), None
 
 
 def collector_for(coordinator: Any) -> DebugCollector | None:
@@ -697,9 +1012,18 @@ async def async_setup_debugger(hass: HomeAssistant, entry: Any, coordinator: Any
         ),
     )
     await collector.async_load()
+    collector.begin(entry, coordinator.integration_version)
     _COLLECTORS[coordinator] = collector
     entry.async_on_unload(coordinator.async_add_listener(lambda: collector.observe(coordinator)))
 
+    @callback
+    def _minute(now: datetime) -> None:
+        # The arbiter's newest pass record: none off a flow set-point install, and
+        # before its first pass under Control.
+        collector.sample(now, arbiter_cells(pump_arbiter.state_for(coordinator).last_pass))
+
+    entry.async_on_unload(async_track_time_interval(hass, _minute, TRACE_EVERY))
+
 
 async def async_unload_debugger(coordinator: Any) -> None:
     """Flush the rows written since the last hourly save; record nothing more."""
diff --git a/custom_components/heatpump_optimizer/diagnostics.py b/custom_components/heatpump_optimizer/diagnostics.py
index 045897b0a1..6b1da86863 100644
--- a/custom_components/heatpump_optimizer/diagnostics.py
+++ b/custom_components/heatpump_optimizer/diagnostics.py
@@ -414,24 +414,34 @@ async def async_get_config_entry_diagnostics(
     # the debug bundle's payload snapshots and store documents included. The
     # value pass then finds what they removed under any other key.
     private = frozenset(_private_values([dict(entry.data), dict(entry.options)]))
-    redacted: dict[str, Any] = _without_values(async_redact_data(_without_private_ids(
-        {
-            "exported_at": now.isoformat(),
-            "entry": {
-                "version": entry.version,
-                "options_keys": sorted(entry.options.keys()),
-            },
-            **config_view(entry.data, entry.options),
-            "coordinator": snapshot,
-            # The heat-curve entity arm and its off restore.
-            "heat_curve": heat_curve.diagnostics(entry, coord.effective_config) if coord is not None else None,
-            **_published_sections(coord, now),
-            "domain": DOMAIN,
-            # #1940: capped, so a week too large to inline is its summary.
-            "debug": debugger.capped(
-                await collector.async_bundle(coord, snapshot, entry),
-                f"{DOMAIN}_{entry.entry_id}_debug",
-            ) if collector else None,
-        }
-    ), TO_REDACT), private)
-    return redacted
+
+    def redact(payload: dict[str, Any]) -> dict[str, Any]:
+        redacted: dict[str, Any] = _without_values(
+            async_redact_data(_without_private_ids(payload), TO_REDACT), private)
+        return redacted
+
+    # Every key but the debug bundle, redacted first: the passes are idempotent,
+    # so the last one over the whole file cannot grow what is measured here.
+    sections = redact({
+        "exported_at": now.isoformat(),
+        "entry": {
+            "version": entry.version,
+            "options_keys": sorted(entry.options.keys()),
+        },
+        **config_view(entry.data, entry.options),
+        "coordinator": snapshot,
+        # The heat-curve entity arm and its off restore.
+        "heat_curve": heat_curve.diagnostics(entry, coord.effective_config) if coord is not None else None,
+        **_published_sections(coord, now),
+        "domain": DOMAIN,
+    })
+    if collector is None:
+        return {**sections, "debug": None}
+    # #1940: the bundle is cut, and then judged, against the cap less what the
+    # other sections measure; a week still too large to inline is its summary.
+    limit = debugger.INLINE_CAP_BYTES - debugger.rest_bytes(sections)
+    bundle = debugger.capped(
+        await collector.async_bundle(coord, snapshot, entry, limit),
+        f"{DOMAIN}_{entry.entry_id}_debug", limit,
+    )
+    return redact({**sections, "debug": bundle})
diff --git a/custom_components/heatpump_optimizer/draw_range.py b/custom_components/heatpump_optimizer/draw_range.py
index e18f0a5099..0b8deab2e4 100644
--- a/custom_components/heatpump_optimizer/draw_range.py
+++ b/custom_components/heatpump_optimizer/draw_range.py
@@ -132,6 +132,9 @@ MAP_COLUMNS = (
 )
 #: The two text columns; every other cell is a number or empty (unread).
 _MAP_TEXT = ("origin", "duty")
+#: A stored running sample's columns in ``diagnostics_view``: the first two
+#: always, the commanded pair only where the window's commands are known.
+WINDOW_COLUMNS = ("drawn_kw", "asked_kw", "written_c", "ceiling_c")
 
 
 @dataclass(frozen=True)
@@ -951,6 +954,16 @@ def diagnostics_view(
     view["effective_min_kw"] = None if effective is None else round(effective[0], 3)
     view["effective_max_kw"] = None if effective is None else round(effective[1], 3)
     view["learned_max_kw"] = None if learned is None else round(learned, 3)
+    # The rows a band fit reads, taken from the store record itself so the two
+    # cannot disagree, and absent when empty: one comma-joined string per column,
+    # which the download writes on one line.
+    stored = draw.as_dict()
+    if "map_rows" in stored:
+        view["map_rows"] = stored["map_rows"]
+    if stored["samples"]:
+        view["window_rows"] = {
+            name: ",".join(_cell(cell) for cell in column)
+            for name, column in zip(WINDOW_COLUMNS, zip(*stored["samples"]))}
     return view
 
 
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 575574c942..e44b3369d1 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.1.13"
+  "version": "10.1.14"
 }
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 95c8c8894a..0197ec124c 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -644,6 +644,14 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         "self_tests": _TEXT,
         # #2814: when they ran, so a download can say how old they are.
         "self_tests_at": _AT,
+        # Part F (R10-DRAW-MAP-EVIDENCE): each row's learner freeze and input
+        # verdict; the minute trace's blocks, one text column per config key;
+        # one row per collector load, close and start.
+        "rows/#/learners_frozen": _FLAG, "rows/#/freeze_reason": _TEXT,
+        "rows/#/input_health": _TEXT,
+        "trace/#/start": _AT, "trace/#/n": _COUNT, "trace/#/gap": _TEXT,
+        "trace/#/cols/~": _TEXT, "trace/#/cols/*": _TEXT,
+        "lifecycle/#/t": _AT, "lifecycle/#/event": _TEXT, "lifecycle/#/version": _TEXT,
     },
 }
 
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 349939b3d8..054210d676 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -1209,7 +1209,7 @@
           "comfort_learning_enabled": "Every time you override the temperature, you are saying the plan went too far in one direction. This slowly adjusts the comfort setting from that. The learned value is shown on its own sensor and there is a button to reset it.",
           "system_identification_enabled": "Lets the optimizer run a small deliberate heating step on a mild, cheap night to measure your house directly, instead of waiting weeks to infer it. The change is kept too small to notice and it stops if the temperature drifts.",
           "price_prior_enabled": "Tomorrow's prices arrive around 13:00. Until then this fills the rest of the horizon from your learned daily price shape, and the plan marks which hours are estimated. Switched off, the rest of the horizon repeats the last price, which hides every cheap hour ahead.",
-          "debug_collect_enabled": "Records one small row per optimization cycle and one full snapshot a day for seven days, then stops by itself. Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched). Download diagnostics on this entry then carries the week and the test results, for a bug report. Turning this off deletes what was collected.",
+          "debug_collect_enabled": "Records one small row per optimization cycle, one full snapshot a day, and once a minute the readings of the sensors and switches this entry is set up to read, for seven days, then stops by itself. The minute readings are stored under this entry's own setting names, never entity names or ids, and on/off or selector states are the only text kept. Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched). Download diagnostics on this entry then carries the week and the test results, for a bug report. Turning this off deletes what was collected.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next."
         }
       },
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 6e67a6c622..fe844f042c 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -1209,7 +1209,7 @@
           "comfort_learning_enabled": "Jedes Mal, wenn du die Temperatur übersteuerst, sagst du damit, dass der Plan in eine Richtung zu weit ging. Daraus wird die Komforteinstellung langsam angepasst. Der gelernte Wert wird in einem eigenen Sensor angezeigt, und es gibt eine Schaltfläche zum Zurücksetzen.",
           "system_identification_enabled": "Lässt den Optimierer in einer milden, günstigen Nacht einen kleinen, gezielten Heizschritt ausführen, um dein Haus direkt zu vermessen, statt wochenlang zu warten und es abzuleiten. Die Änderung bleibt so klein, dass man sie nicht bemerkt, und sie wird abgebrochen, wenn die Temperatur abdriftet.",
           "price_prior_enabled": "Die Preise für morgen treffen gegen 13:00 Uhr ein. Bis dahin füllt dies den Rest des Horizonts aus deinem gelernten Tagespreisprofil auf, und der Plan kennzeichnet, welche Stunden geschätzt sind. Ist es ausgeschaltet, wiederholt der Rest des Horizonts den letzten Preis, was jede günstige Stunde im Voraus verdeckt.",
-          "debug_collect_enabled": "Zeichnet pro Optimierungszyklus eine kleine Zeile und einmal täglich einen vollständigen Schnappschuss auf, sieben Tage lang, und endet dann von selbst. Beim Beenden laufen einige rein lesende Selbsttests (höchstens 15 Minuten; es wird nichts geschaltet). Der Download der Diagnosedaten dieses Eintrags enthält danach die Woche und die Testergebnisse, für einen Fehlerbericht. Beim Ausschalten werden die gesammelten Daten gelöscht.",
+          "debug_collect_enabled": "Zeichnet pro Optimierungszyklus eine kleine Zeile, einmal täglich einen vollständigen Schnappschuss und einmal pro Minute die Messwerte der Sensoren und Schalter auf, die dieser Eintrag lesen soll, sieben Tage lang, und endet dann von selbst. Die Minutenwerte werden unter den Einstellungsnamen dieses Eintrags gespeichert, nie unter Entitätsnamen oder -IDs, und als Text werden nur Ein/Aus- und Auswahlzustände behalten. Beim Beenden laufen einige rein lesende Selbsttests (höchstens 15 Minuten; es wird nichts geschaltet). Der Download der Diagnosedaten dieses Eintrags enthält danach die Woche und die Testergebnisse, für einen Fehlerbericht. Beim Ausschalten werden die gesammelten Daten gelöscht.",
           "after_save": "Das Speichern wirkt sofort; hier wählst du, wohin der Dialog als Nächstes führt."
         }
       },
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 349939b3d8..054210d676 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -1209,7 +1209,7 @@
           "comfort_learning_enabled": "Every time you override the temperature, you are saying the plan went too far in one direction. This slowly adjusts the comfort setting from that. The learned value is shown on its own sensor and there is a button to reset it.",
           "system_identification_enabled": "Lets the optimizer run a small deliberate heating step on a mild, cheap night to measure your house directly, instead of waiting weeks to infer it. The change is kept too small to notice and it stops if the temperature drifts.",
           "price_prior_enabled": "Tomorrow's prices arrive around 13:00. Until then this fills the rest of the horizon from your learned daily price shape, and the plan marks which hours are estimated. Switched off, the rest of the horizon repeats the last price, which hides every cheap hour ahead.",
-          "debug_collect_enabled": "Records one small row per optimization cycle and one full snapshot a day for seven days, then stops by itself. Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched). Download diagnostics on this entry then carries the week and the test results, for a bug report. Turning this off deletes what was collected.",
+          "debug_collect_enabled": "Records one small row per optimization cycle, one full snapshot a day, and once a minute the readings of the sensors and switches this entry is set up to read, for seven days, then stops by itself. The minute readings are stored under this entry's own setting names, never entity names or ids, and on/off or selector states are the only text kept. Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched). Download diagnostics on this entry then carries the week and the test results, for a bug report. Turning this off deletes what was collected.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next."
         }
       },
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 0854292c42..cf06580926 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -1209,7 +1209,7 @@
           "comfort_learning_enabled": "Varje gång du justerar temperaturen säger du att planen gick för långt åt ett håll. Detta justerar långsamt komfortinställningen utifrån det. Det inlärda värdet visas på en egen sensor och det finns en knapp för att nollställa.",
           "system_identification_enabled": "Låter optimeraren göra ett litet avsiktligt värmesteg en mild och billig natt för att mäta huset direkt, i stället för att vänta veckor på att härleda det. Steget hålls så litet att det inte märks och avbryts om temperaturen driver.",
           "price_prior_enabled": "Morgondagens priser kommer runt kl. 13. Fram till dess fylls resten av horisonten från din inlärda prisprofil över dygnet, och planen märker ut vilka timmar som är uppskattade. Avstängt upprepar resten av horisonten senaste priset, vilket döljer alla billiga timmar framåt.",
-          "debug_collect_enabled": "Sparar en liten rad per optimeringscykel och en fullständig ögonblicksbild per dygn i sju dygn och slutar sedan av sig själv. När insamlingen avslutas körs några självtester som bara läser (högst 15 minuter; inget styrs). Hämta diagnostik för den här posten innehåller då veckan och testresultaten, för en felrapport. Stänger du av detta raderas det insamlade.",
+          "debug_collect_enabled": "Sparar en liten rad per optimeringscykel, en fullständig ögonblicksbild per dygn och en gång i minuten avläsningarna från de sensorer och brytare som den här posten är inställd att läsa, i sju dygn, och slutar sedan av sig själv. Minutavläsningarna sparas under postens egna inställningsnamn, aldrig entitetsnamn eller id:n, och den enda text som sparas är på/av- och väljarlägen. När insamlingen avslutas körs några självtester som bara läser (högst 15 minuter; inget styrs). Hämta diagnostik för den här posten innehåller då veckan och testresultaten, för en felrapport. Stänger du av detta raderas det insamlade.",
           "after_save": "Sparandet slår igenom direkt; detta val avgör vart dialogen går näst."
         }
       },
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 660ec41c9d..10e135265a 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.1.13";
+const CARD_VERSION = "10.1.14";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index fa76912b98..02f12b8db2 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -439,8 +439,7 @@
     {
      "files": [
       "tests/{a,b,c,d,fi,fr}*",
-      "tests/features_*",
-      "tools/policy/**"
+      "tests/features_*"
      ],
      "steps": [
       "M1",
@@ -467,6 +466,7 @@
       ".claude/hooks/*.sh",
       ".claude/workflows/*.js",
       "dev/audit/harnesses/**",
+      "tools/policy/**",
       "tests/g*"
      ],
      "steps": [
diff --git a/dev/audit/harnesses/d15_restart_gaps.py b/dev/audit/harnesses/d15_restart_gaps.py
index 51401a9c24..0fdd96271f 100644
--- a/dev/audit/harnesses/d15_restart_gaps.py
+++ b/dev/audit/harnesses/d15_restart_gaps.py
@@ -13,6 +13,12 @@ becomes SECONDS: the perturbation. On the synthetic week (30 min cadence)
 restart_gaps reads 0 unplanted, 0 at 3600 (one skipped cycle), 1 at 5400 and
 1 at 12054 (the owner's upgrade gap). Prints each gap's start, so a finder
 dates releases against it with ``git for-each-ref refs/tags``.
+
+An ``hpo-debug/2`` bundle also logs each collector load and close with the
+release that ran it (``lifecycle``, part F of R10-DRAW-MAP-EVIDENCE): each load
+after the first is printed as a ``RESTART`` with the close before it, so a
+restart is read, not inferred from spacing. A version 1 bundle has none and
+prints ``lifecycle=absent``: the spacing rule is then the only evidence.
 """
 from __future__ import annotations
 
@@ -60,8 +66,28 @@ def main() -> int:
     print(f"RESULT restart_gaps={len(gaps)} unit=count")
     for start, s in gaps:
         print(f"GAP from={start.isoformat()} seconds={s:g}")
+    lifecycle(bundle.get("lifecycle"))
     return 0
 
 
+def lifecycle(rows: object) -> None:
+    """Each logged restart: a load after the collection began, with the close before it."""
+    if not isinstance(rows, list):
+        print("RESULT lifecycle=absent unit=flag")
+        return
+    restarts, closed = [], None
+    for row in rows:
+        if row.get("event") == "close":
+            closed = row
+        elif row.get("event") == "load":
+            restarts.append((closed, row))
+            closed = None
+    print(f"RESULT lifecycle_rows={len(rows)} unit=count")
+    print(f"RESULT restarts_logged={len(restarts)} unit=count")
+    for close, load in restarts:
+        print(f"RESTART at={load['t']} version={load.get('version')} "
+              f"closed={close['t'] if close else 'unlogged'}")
+
+
 if __name__ == "__main__":
     sys.exit(main())
diff --git a/dev/audit/harnesses/d15_trace_budget.py b/dev/audit/harnesses/d15_trace_budget.py
new file mode 100644
index 0000000000..fcc563a255
--- /dev/null
+++ b/dev/audit/harnesses/d15_trace_budget.py
@@ -0,0 +1,272 @@
+#!/usr/bin/env python3
+"""R10-DRAW-MAP-EVIDENCE part F: the minute trace's bytes, and the debug store's writes.
+
+``--bundle B`` (a "Download diagnostics" file, or a bare ``dbg_bundle_gen.py``
+bundle) prices a full 168 h download at indent 2, as ``debugger.download_bytes``
+writes it, against the limit the download cuts to: ``INLINE_CAP_BYTES`` less
+``DOWNLOAD_HEADROOM_BYTES`` less the entry's other keys as
+``debugger.rest_bytes`` measures them. The bundle's own sections with
+``cycle_rows`` scaled to 168 h and the snapshots to seven; the trace encoded
+by the collector's own functions (``dbg_bundle_gen.trace_blocks``) from the
+replay half's minutes, its 24 h block repeated for seven days; the arbiter's
+pass record as ``ARBITER_COLUMNS`` copies of the densest input columns (an
+upper bound on ``draw_range.PassRecord``'s fields); and the draw range's rows
+at ``MAP_ROWS`` and ``WINDOW``, built and written by ``draw_range``'s own
+classes, in each of the three places a download holds them: the accuracy
+store's record (``stores``), the coordinator snapshot inside the bundle
+(``diagnostics``) and the same snapshot beside it (``coordinator``, in the
+rest). A bare bundle has no other keys, so its rest is the coordinator
+snapshot alone and the limit printed is an upper bound. Prints byte counts
+only, never a value.
+
+``--writes`` drives a ``DebugCollector`` through a synthetic week (a cycle
+every 30 min, a trace sample every minute over ``--columns`` inputs, each
+changing in ``--change`` of its minutes) and prints the bytes its hourly saves
+write per day, with the debug option on and off; ``--columns 0`` is the ring
+without a trace.
+
+    PYTHONPATH=tests/hastub:tests:custom_components:tools/replay \\
+        python3 -I dev/audit/harnesses/d15_trace_budget.py --bundle B
+    PYTHONPATH=tests/hastub:tests:custom_components:tools/replay \\
+        python3 dev/audit/harnesses/d15_trace_budget.py --writes
+
+``--replay-null B`` (a ``dbg_bundle_gen.py --days 7`` bundle; a one-day bundle has
+no offender, and a null with none to move reads nothing) is the trace's null control:
+the agreement offenders over ``debug_replay.offender_window`` from the replay
+half and from ``debug_replay.trace_document`` must be equal, and the
+perturbation (the hot-water column held at ``PERTURB_DHW_C``) must move them.
+"""
+from __future__ import annotations
+
+import argparse
+import asyncio
+import json
+import random
+import sys
+import types
+from datetime import datetime, timedelta, timezone
+from pathlib import Path
+
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+ROOT = repo_root(__file__)
+for _p in ("tests/hastub", "tests", "custom_components", "tools/replay"):
+    if str(ROOT / _p) not in sys.path:
+        sys.path.insert(0, str(ROOT / _p))
+
+from heatpump_optimizer import debugger  # noqa: E402
+
+from heatpump_optimizer import draw_range  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
+
+ARBITER_COLUMNS = len(draw_range.PassRecord.__dataclass_fields__)
+COLUMNS = 27  # the owner bundle's mapped inputs (design P3)
+PERTURB_DHW_C = "20"
+
+
+def _indent(section: str, value: object) -> int:
+    return len(json.dumps({"data": {"debug": {section: value}}}, indent=2).encode())
+
+
+def full_draw() -> draw_range.DrawRange:
+    """A draw range holding ``MAP_ROWS`` map rows and ``WINDOW`` commanded samples."""
+    rng = random.Random(3106)
+    draw = draw_range.DrawRange()
+    draw.map.rows.extend(
+        (29563210 + 30 * i, 24, 41.5, 25.0, 55.0, 38.2, 1.38, 0.5, 4.0, 55.0,
+         round(rng.uniform(30, 42), 3), 0.6, -2.3, round(rng.uniform(0.5, 4), 3), 0.18,
+         "plan", "space") for i in range(draw_range.MAP_ROWS))
+    for _ in range(draw_range.WINDOW):
+        draw.observe(round(rng.uniform(0.5, 4), 3), round(rng.uniform(0.5, 4), 3), 0.5, 4.0,
+                     (round(rng.uniform(30, 55), 1), 55.0))
+    return draw
+
+
+def view_of(draw: draw_range.DrawRange) -> dict:
+    cap = types.SimpleNamespace(plan_writes_power=lambda: False, can_duty_cycle=lambda: False)
+    params = ThermalParameters(max_electrical_power=4.0, min_electrical_power=0.5)
+    return draw_range.diagnostics_view(draw, params, cap, 0.0)
+
+
+def row_bytes() -> dict[str, int]:
+    """What the full draw range adds over an empty one, in each place it is written."""
+    full, empty = full_draw(), draw_range.DrawRange()
+
+    def stores(draw: draw_range.DrawRange) -> int:
+        return _indent("stores", {"x": {"accuracy": {"draw": draw.as_dict()}}})
+
+    def inside(draw: draw_range.DrawRange) -> int:
+        return _indent("diagnostics", {"draw_range": view_of(draw)})
+
+    def beside(draw: draw_range.DrawRange) -> int:
+        return debugger.rest_bytes({"coordinator": {"draw_range": view_of(draw)}})
+
+    return {"stores": stores(full) - stores(empty), "diagnostics": inside(full) - inside(empty),
+            "coordinator": beside(full) - beside(empty)}
+
+
+def budget(path: Path) -> None:
+    import dbg_bundle_gen
+    import debug_ingest
+    doc = debug_ingest.read_download(path)
+    dbg = debug_ingest.unwrap_download(doc)
+    whole = dbg is not doc
+    others = ({k: v for k, v in doc["data"].items() if k != "debug"} if whole
+              else {"coordinator": dbg.get("diagnostics")})
+    rep = dbg["replay"]
+    span = dbg["manifest"].get("span_hours") or 24.0 * dbg["manifest"]["days"]
+    parts = {k: _indent(k, v) for k, v in dbg.items() if k not in ("replay", "trace", "lifecycle")}
+    parts["cycle_rows"] = round(parts["cycle_rows"] * 168.0 / span)
+    snaps = dbg["payload_snapshots"]
+    full_snaps = round(parts["payload_snapshots"] * 7 / len(snaps))
+    thin_snaps = round(parts["payload_snapshots"] * 2 / len(snaps))
+    start = datetime.fromisoformat(rep["window"]["start"]).astimezone(timezone.utc)
+    day = {**rep, "window": {"start": start.isoformat(),
+                             "end": (start + timedelta(days=1)).isoformat()}}
+    blocks = dbg_bundle_gen.trace_blocks(day)
+    cols = {k: v for b in blocks for k, v in b["cols"].items()}
+    densest = sorted(cols.values(), key=len, reverse=True)[:ARBITER_COLUMNS]
+    densest = (densest * ARBITER_COLUMNS)[:ARBITER_COLUMNS]
+    one = {"start": blocks[0]["start"], "n": sum(b["n"] for b in blocks), "gap": blocks[0]["gap"],
+           "cols": {**cols, **{f"arbiter/{i}": text for i, text in enumerate(densest)}}}
+    trace_inputs = _indent("trace", [{**one, "cols": cols}] * 7)
+    trace = _indent("trace", [one] * 7)
+    rows = row_bytes()
+    rest = debugger.rest_bytes(others) + rows["coordinator"]
+    allowed = debugger.INLINE_CAP_BYTES - debugger.DOWNLOAD_HEADROOM_BYTES - rest
+    replay_24h = _indent("replay", rep)
+    base = sum(parts.values()) - parts["payload_snapshots"]
+    for label, snap in (("all 7 snapshots", full_snaps), ("snapshots thinned to 2", thin_snaps)):
+        need = base + snap + trace + rows["stores"] + rows["diagnostics"]
+        print(f"RESULT {label}: non_replay={need} left_for_replay={allowed - need} "
+              f"replay_half={replay_24h} fits={allowed - need >= replay_24h} unit=byte")
+    print(f"RESULT rest_sections={'the download' if whole else 'coordinator only (bare bundle)'} "
+          f"rest={rest} limit={allowed} unit=byte")
+    week = {**parts, "payload_snapshots": full_snaps, "trace": trace,
+            "lifecycle": _indent("lifecycle", dbg.get("lifecycle") or []), "replay": replay_24h}
+    print("RESULT section_bytes_168h " + " ".join(f"{k}={v}" for k, v in sorted(week.items()))
+          + " unit=byte")
+    print(f"RESULT trace_columns_inputs={len(cols)} unit=count")
+    print(f"RESULT trace_day_inputs={trace_inputs // 7} trace_week_inputs={trace_inputs} unit=byte")
+    print(f"RESULT trace_week_with_arbiter_bound={trace} unit=byte")
+    print(f"RESULT draw_rows map_rows={draw_range.MAP_ROWS} window_rows={draw_range.WINDOW} "
+          f"stores={rows['stores']} diagnostics={rows['diagnostics']} "
+          f"coordinator={rows['coordinator']} unit=byte")
+
+
+class _Coord:
+    integration_version = "synthetic"
+    optimization_running = False
+    solve_failures = 0
+    prices = ()
+
+    def __init__(self) -> None:
+        self.accuracy = types.SimpleNamespace(samples=[])
+        self.data = None
+
+    def async_add_listener(self, _listener):
+        return lambda: None
+
+
+def writes(enabled: bool, columns: int = COLUMNS, change: float = 0.3) -> list[int]:
+    """Bytes the debug store's saves write on each of seven synthetic days."""
+    from harness import FakeEntry, FakeHass
+    from homeassistant.helpers import storage
+    from homeassistant.util import dt as dt_util
+    from heatpump_optimizer.const import CONF_DEBUG_COLLECT
+    storage._DISK.clear()
+    entities = {f"col_{i}_entity": f"sensor.col_{i}" for i in range(columns)}
+    hass = FakeHass()
+    entry = FakeEntry(entry_id="w", data=entities, options={CONF_DEBUG_COLLECT: enabled})
+    coord = _Coord()
+    written = [0] * 7
+    t0 = datetime(2026, 1, 12, tzinfo=timezone.utc)
+    now = {"t": t0}
+    saves = []
+    entry.async_create_background_task = lambda _h, coro, name=None: saves.append(coro)
+
+    async def drive() -> None:
+        await debugger.async_setup_debugger(hass, entry, coord)
+        collector = debugger.collector_for(coord)
+        rng = random.Random(1939)
+        for minute in range(7 * 1440):
+            at = t0 + timedelta(minutes=minute)
+            now["t"] = at
+            dt_util.freeze(at)
+            for i in range(columns):
+                if rng.random() < change:
+                    hass.states.set(f"sensor.col_{i}", types.SimpleNamespace(
+                        state=f"{20 + rng.random() * 5:.3f}"))
+            if collector is not None:
+                if minute % 30 == 0:
+                    coord.data = {"mode": "auto", "current_action": {"power": 1.0},
+                                  "indoor_temperature": 21.0, "learners_frozen": False,
+                                  "input_health": "ok"}
+                    collector.observe(coord)
+                collector.sample(at, {})
+            while saves:
+                before = dict(storage._DISK)
+                await saves.pop(0)
+                for key, text in storage._DISK.items():
+                    if text is not before.get(key):
+                        written[minute // 1440] += len(text.encode())
+        dt_util.freeze(None)
+
+    asyncio.run(drive())
+    return written
+
+
+def replay_null(path: Path) -> None:
+    import copy
+    import debug_ingest
+    import debug_replay
+    bundle = debug_ingest.load_bundle(path)
+
+    def offenders(doc: dict) -> list:
+        verdict = debug_replay.run_seeded(debug_replay.offender_window(doc))
+        return (verdict.get("results") or {}).get("agreement") or []
+
+    half = offenders(bundle["replay"])
+    traced = offenders(debug_replay.trace_document(bundle))
+    moved = copy.deepcopy(bundle)
+    for block in moved["trace"]:
+        block["cols"]["dhw_temp_entity"] = ",".join([PERTURB_DHW_C] + [""] * (block["n"] - 1))
+    perturbed = offenders(debug_replay.trace_document(moved))
+    print(f"RESULT offenders_replay_half={len(half)} offenders_trace={len(traced)} "
+          f"equal={half == traced} unit=count")
+    print(f"RESULT offenders_perturbed={len(perturbed)} moved={perturbed != traced} unit=count")
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--bundle", type=Path)
+    ap.add_argument("--writes", action="store_true")
+    ap.add_argument("--replay-null", type=Path)
+    ap.add_argument("--columns", type=int, default=COLUMNS)
+    ap.add_argument("--change", type=float, default=0.3, help="share of minutes a column changes")
+    a = ap.parse_args()
+    if a.bundle:
+        budget(a.bundle)
+    if a.replay_null:
+        replay_null(a.replay_null)
+    if a.writes:
+        for enabled in (True, False):
+            per_day = writes(enabled, a.columns, a.change)
+            print(f"RESULT option_{'on' if enabled else 'off'} store_bytes_written_per_day="
+                  f"{per_day} unit=byte")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/draw_map_linearity.py b/dev/audit/harnesses/draw_map_linearity.py
index 62a2735ad5..59a31ab234 100644
--- a/dev/audit/harnesses/draw_map_linearity.py
+++ b/dev/audit/harnesses/draw_map_linearity.py
@@ -29,6 +29,12 @@ same if it were false.
             after (closed-loop levels are confounded: the feedback loop
             lowers the set-point because the draw is high); NULL: step sizes
             shuffled across events; PERTURBATION: a planted gain recovered
+  sweep     the last sweep's yield (``draw_range.diagnostics_view``'s
+            ``last_sweep``) read by ``debug_ingest.sweep_levels``: a level is
+            weighed by its steady minutes and one without them is collapsed,
+            never a point; draw on level, minutes-weighted; NULL: the same
+            levels weighed by presence. Synthetic: ``debug_ingest.planted_sweep``.
+            A bundle with no sweep on record prints ``sweep=none``
   ceiling   the ceiling store's gates (``draw_range.fold``): rows written at
             the ceiling, ceiling-store rows, and (bundle only) cycles whose
             action ran the system-identification experiment, the only
@@ -56,6 +62,22 @@ import sys
 
 import numpy as np
 
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+sys.path.insert(0, str(repo_root(__file__) / "tools" / "replay"))
+import debug_ingest  # noqa: E402
+
 from heatpump_optimizer import draw_range as dr
 from heatpump_optimizer.pump_arbiter import FLOW_GATE_C
 from heatpump_optimizer.thermal_model import flow_setpoint_for_level, modulation_floor_flow_c
@@ -102,7 +124,7 @@ def synthetic(rng):
         for _ in range(int(rng.integers(4, 40))):
             draw = 3.2 if sp >= 54.5 else 2.2 + 0.04 * (sp - 40.0)
             minutes.append((sp, draw + 0.35 * rng.standard_normal(), inlet, int(rng.random() > 0.2)))
-    return cfg, store, minutes[:1440], None
+    return cfg, store, minutes[:1440], None, debug_ingest.planted_sweep()
 
 
 def from_bundle(path, minutes_csv):
@@ -117,16 +139,18 @@ def from_bundle(path, minutes_csv):
     if minutes_csv:
         with open(minutes_csv, encoding="utf-8") as fh:
             minutes = [tuple(float(v) for v in row[:4]) for row in csv.reader(fh) if row and row[0][0].isdigit()]
-    return cfg, store, minutes, (cycles, len(acc.get("ceiling", [])), acc)
+    view = (data.get("coordinator") or {}).get("draw_range")
+    sweep = view.get("last_sweep") if isinstance(view, dict) else None
+    return cfg, store, minutes, (cycles, len(acc.get("ceiling", [])), acc), sweep
 
 
 def main(argv):
     rng = np.random.default_rng(SEED)
     if "--bundle" in argv:
         mins = argv[argv.index("--minutes") + 1] if "--minutes" in argv else None
-        cfg, store, minutes, extra = from_bundle(argv[argv.index("--bundle") + 1], mins)
+        cfg, store, minutes, extra, sweep = from_bundle(argv[argv.index("--bundle") + 1], mins)
     else:
-        cfg, store, minutes, extra = synthetic(rng)
+        cfg, store, minutes, extra, sweep = synthetic(rng)
     p_min, p_max, heat_c, lift = cfg["p_min"], cfg["p_max"], cfg["heat_c"], cfg["lift"]
 
     if minutes:
@@ -182,6 +206,17 @@ def main(argv):
         flat.observe(level * asked, asked, p_min, p_max)
     print(f"RESULT ask_null_proportional={dr.ask_evidence(flat)}")
 
+    levels = None if sweep is None else debug_ingest.sweep_levels(sweep)
+    if levels is None:
+        print("RESULT sweep=none")
+    else:
+        kept = levels["kept"]
+        fit, null = debug_ingest.sweep_fit(kept), debug_ingest.sweep_fit([(x, y, 1.0) for x, y, _ in kept])
+        print(f"RESULT sweep_levels_kept={len(kept)} collapsed={len(levels['collapsed'])} "
+              f"steady_minutes={sum(w for _x, _y, w in kept):g}")
+        print(f"RESULT sweep_draw_on_level_gain={'none' if fit is None else round(fit[0], 3)} "
+              f"null_weighed_by_presence={'none' if null is None else round(null[0], 3)}")
+
     at_ceiling = int(np.sum(s[:, 2] >= s[:, 3] - dr.CEILING_TOLERANCE_K))
     print(f"RESULT store_rows_at_ceiling={at_ceiling}")
     if extra is not None:
diff --git a/dev/audit/harnesses/r11_cycle_p2_mutants.py b/dev/audit/harnesses/r11_cycle_p2_mutants.py
new file mode 100644
index 0000000000..9b07f66dbe
--- /dev/null
+++ b/dev/audit/harnesses/r11_cycle_p2_mutants.py
@@ -0,0 +1,154 @@
+#!/usr/bin/env python3
+"""R11-SEAM-cycle-reporting-p2: the targeted mutation proof of carries 2, 3, 5 and 6.
+
+Each edit in ``MUTANTS`` is applied alone to a fresh ``git archive HEAD`` copy of
+the tree. The drivers then run in that copy: ``tests/debug_collect.py`` and the
+gate checks of ``tools/replay/debug_ingest.py``, ``debug_replay.py`` and
+``dbg_bundle_gen.py``. One line per mutant names the checks that failed; the
+unedited copy runs first as the null and must fail none. A driver that exits
+non-zero with no failing check is reported as a crash, never as a pass. An
+edit whose text is not in the tree exactly once raises.
+
+    python3 dev/audit/harnesses/r11_cycle_p2_mutants.py
+
+``GENERATOR`` holds three statements of ``tools/replay/dbg_bundle_gen.py``'s bundle
+builder, which no gate check runs. Their driver generates a one-day bundle in the
+copy and ingests it (``debug_ingest.py --bundle``); a non-zero exit of either is
+the kill. Its null runs first too.
+
+Exit 0 when the null is clean and every mutant fails at least one check.
+"""
+from __future__ import annotations
+
+import contextlib
+import io
+import os
+import re
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+ROOT = repo_root(__file__)
+D = "custom_components/heatpump_optimizer/"
+MUTANTS = [
+ ("hook reads None", D+"debugger.py", "arbiter_cells(pump_arbiter.state_for(coordinator).last_pass)", "arbiter_cells(None)"),
+ ("view drops map_rows", D+"draw_range.py", '    if "map_rows" in stored:\n', '    if False:\n'),
+ ("view drops window_rows", D+"draw_range.py", '    if stored["samples"]:\n', '    if False:\n'),
+ ("_fits reads the constant cap", D+"debugger.py", "    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= limit\n", "    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= INLINE_CAP_BYTES\n"),
+ ("async_bundle drops the limit", D+"debugger.py", "fit_download, bundle, attempt, end, start, limit)", "fit_download, bundle, attempt, end, start)"),
+ ("rest_bytes measures nothing", D+"debugger.py", "    return frame(sections) - frame({})\n", "    return 0\n"),
+ ("rest_bytes measured at top level", D+"debugger.py", 'json.dumps({"data": {**rest, "debug": None}}, indent=2, default=_wire)', 'json.dumps({**rest, "debug": None}, indent=2, default=_wire)'),
+ ("diagnostics judges with the constant cap", D+"diagnostics.py", 'f"{DOMAIN}_{entry.entry_id}_debug", limit,', 'f"{DOMAIN}_{entry.entry_id}_debug",'),
+ ("diagnostics measures nothing", D+"diagnostics.py", "limit = debugger.INLINE_CAP_BYTES - debugger.rest_bytes(sections)", "limit = debugger.INLINE_CAP_BYTES"),
+ ("sweep level kept whatever its minutes", "tools/replay/debug_ingest.py", "if read and cells[2] >= SEGMENT_STEADY_MIN:", "if read:"),
+ ("sweep fit weighs by presence", "tools/replay/debug_ingest.py", "    gain = sum(w * (x - mx) * (y - my) for x, y, w in points) / sxx\n", "    gain = sum((x - mx) * (y - my) for x, y, w in points) / sum((x - mx) ** 2 for x, y, w in points)\n"),
+]
+GENERATOR = [
+    ("the generator's cycle row is never built", "        row = {\n            \"t\": dt_util.now().isoformat(),",
+     "        row = None\n        _ = {\n            \"t\": dt_util.now().isoformat(),"),
+    ("the generator builds no trace", "    trace = trace_blocks(fixture)\n", "    pass\n"),
+    ("the generator emits an empty trace", "    trace = trace_blocks(fixture)\n", "    trace = []\n"),
+]
+
+
+def generates(tree: str) -> list[str]:
+    """Generate a one-day bundle in ``tree`` and ingest it: the failing step, if any."""
+    env = dict(os.environ, PYTHONPATH="tests/hastub:tests")
+    with tempfile.TemporaryDirectory() as out:
+        for step in (["tools/replay/dbg_bundle_gen.py", "--days", "1", "--out", out],
+                     ["tools/replay/debug_ingest.py", "--bundle", str(Path(out) / "bundle.json")]):
+            done = subprocess.run([sys.executable, *step], cwd=tree, capture_output=True,
+                                  text=True, env=env)
+            if done.returncode:
+                tail = (done.stderr.strip().splitlines() or done.stdout.strip().splitlines() or ["?"])[-1]
+                return [f"{step[0]} exits {done.returncode}: {tail}"]
+    return []
+
+
+def drive() -> int:
+    """Run in a tree's root: print ``FAILNAME <check>`` per failing check."""
+    env = dict(os.environ, PYTHONPATH="tests/hastub")
+    run = subprocess.run([sys.executable, "tests/debug_collect.py"], capture_output=True,
+                         text=True, env=env)
+    bad = [m for m in re.findall(r"^  FAIL (.*)$", run.stdout, re.M) if not m.startswith("a16:")]
+    if run.returncode and not bad:
+        bad = ["CRASH tests/debug_collect.py: " + (run.stderr.strip().splitlines() or ["?"])[-1]]
+    for path in ("tests/hastub", "tests", "custom_components", "tools/replay"):
+        sys.path.insert(0, path)
+    import dbg_bundle_gen
+    import debug_ingest
+    import debug_replay
+    for mod in (debug_ingest, debug_replay, dbg_bundle_gen):
+        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
+            rows = mod.gate_checks()
+        bad += [name for name, ok, _note in rows if not ok]
+    for name in bad:
+        print("FAILNAME", name)
+    return 1 if bad else 0
+
+
+def failing(tree: str) -> list[str]:
+    out = subprocess.run([sys.executable, str(Path(tree) / Path(__file__).relative_to(ROOT)),
+                          "--drive"], cwd=tree, capture_output=True, text=True)
+    names = re.findall(r"^FAILNAME (.*)$", out.stdout, re.M)
+    if out.returncode and not names:
+        names = ["CRASH the driver: " + (out.stderr.strip().splitlines() or ["?"])[-1]]
+    return names
+
+
+def main() -> int:
+    survived = 0
+    with tempfile.TemporaryDirectory() as tree:
+        archive = subprocess.run(["git", "-C", str(ROOT), "archive", "HEAD"], capture_output=True,
+                                 check=True).stdout
+        subprocess.run(["tar", "-x", "-C", tree], input=archive, check=True)
+        null = failing(tree)
+        print(f"RESULT null failing={len(null)} unit=count")
+        for label, path, old, new in MUTANTS:
+            target = Path(tree) / path
+            text = target.read_text(encoding="utf-8")
+            if text.count(old) != 1:
+                raise SystemExit(f"{label}: the mutated text is in {path} {text.count(old)} times")
+            target.write_text(text.replace(old, new), encoding="utf-8")
+            names = failing(tree)
+            target.write_text(text, encoding="utf-8")
+            survived += not names
+            print(f"RESULT mutant={label!r} failing={len(names)} unit=count")
+            for name in names:
+                print(f"    {name[:140]}")
+        null_gen = generates(tree)
+        print(f"RESULT generator_null failing={len(null_gen)} unit=count")
+        target = Path(tree) / "tools/replay/dbg_bundle_gen.py"
+        text = target.read_text(encoding="utf-8")
+        for label, old, new in GENERATOR:
+            if text.count(old) != 1:
+                raise SystemExit(f"{label}: the mutated text is there {text.count(old)} times")
+            target.write_text(text.replace(old, new), encoding="utf-8")
+            names = generates(tree)
+            target.write_text(text, encoding="utf-8")
+            survived += not names
+            print(f"RESULT mutant={label!r} failing={len(names)} unit=count")
+            for name in names:
+                print(f"    {name[:140]}")
+    total = len(MUTANTS) + len(GENERATOR)
+    print(f"RESULT mutants={total} survived={survived} unit=count")
+    return 1 if null or null_gen or survived else 0
+
+
+if __name__ == "__main__":
+    sys.exit(drive() if sys.argv[1:] == ["--drive"] else main())
diff --git a/dev/audit/rounds/round11/D3/pins-sysid/guard_pins.json b/dev/audit/rounds/round11/D3/pins-sysid/guard_pins.json
new file mode 100644
index 0000000000..08de2c65c5
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-sysid/guard_pins.json
@@ -0,0 +1,374 @@
+[
+ {
+  "name": "4a189db92053760e",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if refusal is not None:\n            return refusal\n",
+  "new": "        if False:\n            return refusal\n"
+ },
+ {
+  "name": "b4f7503c6959449d",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if solution.shape[0] >= 4:\n        cov_s = np.linalg.inv(gram)\n",
+  "new": "    if solution.shape[0] > 4:\n        cov_s = np.linalg.inv(gram)\n"
+ },
+ {
+  "name": "f6016f6adb9683a8",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if solution.shape[0] >= 4:\n        cov_s = np.linalg.inv(gram)\n",
+  "new": "    if False:\n        cov_s = np.linalg.inv(gram)\n"
+ },
+ {
+  "name": "80cb9a8152f72e57",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            return refusal\n        gains_kw = float(np.clip(gains_kw, 0.0, 2.0))\n",
+  "new": "            return refusal\n        gains_kw = float((gains_kw))\n"
+ },
+ {
+  "name": "0d5a6ef5041b90f9",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    if fits(q, bound):\n",
+  "new": "                    if False:\n"
+ },
+ {
+  "name": "88732fcb7c604858",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "FAST_MODE_SETTLE_TAUS = 3.0\n",
+  "new": "FAST_MODE_SETTLE_TAUS = 6.0\n"
+ },
+ {
+  "name": "559484953b5cdd5d",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n",
+  "new": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):\n        return 0.0\n"
+ },
+ {
+  "name": "cb38833c854f6257",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n",
+  "new": "    if not (c_r >= 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n"
+ },
+ {
+  "name": "fa6fdd76e6fa619d",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n",
+  "new": "    if not (c_r > 1e-9 and c_s >= 1e-9 and k_s > 1e-9):\n        return 0.0\n"
+ },
+ {
+  "name": "c1ce480d20083d83",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if False:\n"
+ },
+ {
+  "name": "6f546669421ba07b",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)\n",
+  "new": "    settle_band = (config.settle_hours)\n"
+ },
+ {
+  "name": "d8e588be2e0aba89",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "e7edbe5bae5e180a",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 < ua <= 5.0):\n"
+ },
+ {
+  "name": "a1ba3ad7c4c53dd5",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if len(dts) < 5:\n",
+  "new": "    if len(dts) <= 5:\n"
+ },
+ {
+  "name": "56294c2224449394",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    return _held_state(model, observed, outdoor).buffer_tank_temperature >= flow - 0.01\n",
+  "new": "    return _held_state(model, observed, outdoor).buffer_tank_temperature > flow - 0.01\n"
+ },
+ {
+  "name": "6c7eefdfaf64ea5a",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not base_u > 1e-6:\n",
+  "new": "    if not base_u >= 1e-6:\n"
+ },
+ {
+  "name": "a6c42cff101ffc65",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n",
+  "new": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):\n"
+ },
+ {
+  "name": "7c25d8795fa2d46c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band >= 1e-9:\n"
+ },
+ {
+  "name": "907d16324ff11dda",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r >= 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n"
+ },
+ {
+  "name": "990cdd83373504ad",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9) or not settle_band > 1e-9:\n"
+ },
+ {
+  "name": "d0f2d18b2b49232c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r > 1e-9 and c_s >= 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n"
+ },
+ {
+  "name": "4467ecd198f47483",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if FAST_MODE_SETTLE_TAUS * tau_fast <= settle_band:\n",
+  "new": "    if FAST_MODE_SETTLE_TAUS * tau_fast < settle_band:\n"
+ },
+ {
+  "name": "822c0c6477ed703e",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0\n",
+  "new": "            or self._baseline_temp is None or not 1e-3 <= dt <= 2.0\n"
+ },
+ {
+  "name": "adc459d2db521041",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0\n",
+  "new": "            or self._baseline_temp is None or not 1e-3 < dt < 2.0\n"
+ },
+ {
+  "name": "a23ed12204379870",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if hw <= UA_ADOPTION_HALFWIDTH_BAR:\n",
+  "new": "        if hw < UA_ADOPTION_HALFWIDTH_BAR:\n"
+ },
+ {
+  "name": "95090bc58c6535b2",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        \"\"\"\n        usable = self._usable_samples()\n        if len(usable) < 6:\n",
+  "new": "        \"\"\"\n        usable = self._usable_samples()\n        if len(usable) <= 6:\n"
+ },
+ {
+  "name": "505422349a01c3ff",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:\n",
+  "new": "            if dt_h < 1e-3 or dt_h > 2.0:\n"
+ },
+ {
+  "name": "7dbbb95252ced538",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:\n",
+  "new": "            if dt_h <= 1e-3 or dt_h >= 2.0:\n"
+ },
+ {
+  "name": "aa6d264aa0411bcd",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if len(rows) < 5:\n",
+  "new": "        if len(rows) <= 5:\n"
+ },
+ {
+  "name": "b8d5ec03e8eba5c7",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if len(rows) < 5:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "756f3bebd6a42efc",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        prior_sd = 0.5 / max(self.config.thermal_mass_prior, 0.1)\n",
+  "new": "        prior_sd = 0.5 / (self.config.thermal_mass_prior)\n"
+ },
+ {
+  "name": "84372c0eb1502d14",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        k_hat = max(float(pass1[0]), 0.0)\n",
+  "new": "        k_hat = (float(pass1[0]))\n"
+ },
+ {
+  "name": "20f72103eda78713",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                if h_prev <= 1e-6:\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "4eeb366191982f92",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if len(d2_all) >= 3:\n",
+  "new": "        if len(d2_all) > 3:\n"
+ },
+ {
+  "name": "44bb0ce0b258242c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if sigma2 > 0.0 and sigma2 > x1_spread2 / 9.0:\n",
+  "new": "        if sigma2 > 0.0 and sigma2 >= x1_spread2 / 9.0:\n"
+ },
+ {
+  "name": "10665a84dc064489",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if rank < 2:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "d7421c10ed63c281",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if rank < 2:\n",
+  "new": "            if rank <= 2:\n"
+ },
+ {
+  "name": "501a5e7cda702183",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if drift_c_per_h is not None:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "20cde1046cbd5681",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):\n",
+  "new": "            if not (-0.5 <= gains_kw < 2.0):\n"
+ },
+ {
+  "name": "6cfdb101dc87a6ea",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):\n",
+  "new": "            if not (-0.5 < gains_kw <= 2.0):\n"
+ },
+ {
+  "name": "d203230963349f60",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            gains_kw = float(np.clip(gains_kw, 0.0, 2.0))\n",
+  "new": "            gains_kw = float((gains_kw))\n"
+ },
+ {
+  "name": "5654f855fcc27724",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:\n",
+  "new": "        if drift_c_per_h is not None and a.shape[1] > 4:\n"
+ },
+ {
+  "name": "4593852cf3862b3c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "784e362919d88a92",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua < 5.0):\n"
+ },
+ {
+  "name": "a5b06d898bf0ba03",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            and abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h\n",
+  "new": "            and abs(drift_c_per_h) <= self.config.sensor_drift_prior_c_per_h\n"
+ },
+ {
+  "name": "c51115b0104a8bf5",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                if abs(den) > 1e-6:\n",
+  "new": "                if abs(den) >= 1e-6:\n"
+ },
+ {
+  "name": "5104733df3085998",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if x.size >= 3:\n",
+  "new": "            if x.size > 3:\n"
+ },
+ {
+  "name": "440c0a6d5ee72d19",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            return self.identify()\n        usable = self._usable_samples()\n        if len(usable) < 6:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n",
+  "new": "            return self.identify()\n        usable = self._usable_samples()\n        if len(usable) <= 6:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n"
+ },
+ {
+  "name": "809e8d14f04e1127",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            return self.identify()\n        usable = self._usable_samples()\n        if len(usable) < 6:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n",
+  "new": "            return self.identify()\n        usable = self._usable_samples()\n        if False:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n"
+ },
+ {
+  "name": "0137ee1f014fb759",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):\n",
+  "new": "        if bool(np.any((dts < 1e-3) | (dts > 2.0))):\n"
+ },
+ {
+  "name": "24aa39e8c4c6d26a",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):\n",
+  "new": "        if bool(np.any((dts <= 1e-3) | (dts >= 2.0))):\n"
+ },
+ {
+  "name": "ae8f84354933d191",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    np.log(max(ua0, 1e-3)),\n",
+  "new": "                    np.log((ua0)),\n"
+ },
+ {
+  "name": "9460d3802a8903d6",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    np.log(max(cr0 * mult, 1e-2)),\n",
+  "new": "                    np.log((cr0 * mult)),\n"
+ },
+ {
+  "name": "de6bbadf1499bae9",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if cost < best_cost:\n",
+  "new": "            if cost <= best_cost:\n"
+ },
+ {
+  "name": "373207a8e12c37c5",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    np.clip(candidate[clip[0]], clip[1], clip[2])\n",
+  "new": "                    (candidate[clip[0]])\n"
+ },
+ {
+  "name": "291748b42a54c1f6",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if np.isfinite(next_cost) and next_cost < cost:\n",
+  "new": "            if np.isfinite(next_cost) or next_cost < cost:\n"
+ },
+ {
+  "name": "sibling-d8e588be-tau-upper",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau < 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "sibling-e7edbe5b-ua-upper",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua < 5.0):\n"
+ },
+ {
+  "name": "sibling-a6c42cff-c_r",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n",
+  "new": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r >= 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n"
+ },
+ {
+  "name": "sibling-a6c42cff-c_s",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n",
+  "new": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s >= 1e-9 and k_s > 1e-9):\n"
+ },
+ {
+  "name": "sibling-4593852c-tau-upper",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 <= tau < 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "sibling-784e3629-ua-lower",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 <= tau <= 200.0) or not (0.01 < ua <= 5.0):\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-sysid/run.sh b/dev/audit/rounds/round11/D3/pins-sysid/run.sh
new file mode 100755
index 0000000000..4f50169df1
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-sysid/run.sh
@@ -0,0 +1,11 @@
+#!/bin/bash
+# R11-D3-PINS-sysid mutation proof: the spec beside this file through the tracked mutant driver.
+# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-sysid/run.sh
+# Every spec entry is one wave finding's one-line patch (D3 wave judge, a826f55f8c), re-located at
+# main by its text inside the finding's enclosing function, its `old` widened by neighbouring lines
+# until it occurs once; mutant_run.py runs its NULL mutant first. A KILLED line is a pin failing under
+# the patch; the NULL line SURVIVED is tests/guard_pins.py passing on the unedited tree.
+set -u
+here=dev/audit/rounds/round11/D3/pins-sysid
+python3 tools/audit/seat/mutant_run.py --spec "$here/guard_pins.json" \
+  --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 2bc67ae27b..170b2d44cf 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.1.13' measured='10.1.13'",
+  "result": "documented='10.1.14' measured='10.1.14'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index e8fd47e414..6c9075dd66 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.1.13' measured='10.1.13' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.1.14' measured='10.1.14' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.2.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.2.0' measured='2025.2.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.2.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.2.0' measured='2025.2.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.2.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.2.0' measured='2025.2.0' | **true** |  |
diff --git a/dev/governance/config/policy_budgets.json b/dev/governance/config/policy_budgets.json
index b501496df2..6054ffb4c6 100644
--- a/dev/governance/config/policy_budgets.json
+++ b/dev/governance/config/policy_budgets.json
@@ -122,7 +122,7 @@
     "tools/audit/briefs/D12.md": 997,
     "tools/audit/briefs/D13.md": 1217,
     "tools/audit/briefs/D14.md": 472,
-    "dev/governance/dimensions/D15.md": 824,
+    "dev/governance/dimensions/D15.md": 832,
     "dev/governance/dimensions/D16.md": 1523,
     "dev/governance/dimensions/D17.md": 450,
     "dev/governance/dimensions/DX0.md": 799,
diff --git a/dev/governance/dimensions/D15.md b/dev/governance/dimensions/D15.md
index f6630b08ab..ffc104ba7e 100644
--- a/dev/governance/dimensions/D15.md
+++ b/dev/governance/dimensions/D15.md
@@ -24,7 +24,7 @@ a lead.
 2. **Privacy gate.** `tests/replay.py`'s `LEAK_PROBES` controls green, then `debug_ingest.py` stage 2 (replay half); elsewhere credential keys hold only `**REDACTED**`. Either failing stops the run.
 3. **Ingest.** `tools/replay/debug_ingest.py --bundle`; `--corrupt accuracy` is its perturbation; a check passing on an empty section is vacuous.
 4. **Store replay.** Each store document through its loader and `store._sanitize` against `store.DOMAINS`: quarantined leaves, refused versions.
-5. **Timeline replay.** `tools/replay/debug_replay.py --bundle`, stores seeded, over the replay half: the lane's judges, offenders per cycle.
+5. **Timeline replay.** `tools/replay/debug_replay.py --bundle`, stores seeded, over the replay half or `--trace` any trace window: the lane's judges, offenders per cycle.
 6. **Monitor re-run.** Bias and MAE per window, stated; `Cusum` and `SnapshotRing.observe_bias` against the recorded `accuracy_drift` latch.
 7. **Row scan.** `cycle_rows` and `payload_snapshots`: solve failures, `solve_wall_ms` outliers, stale feeds, action against plan, each self-test re-derived.
 8. **Anomaly to seam.** Each step-7 anomaly to its `tests/seam_map.json` seam, reproduced by `debug_replay.py --start/--end` over its window, with the perturbation that moves it.
diff --git a/dev/programme/delivery/3978.md b/dev/programme/delivery/3978.md
new file mode 100644
index 0000000000..5eea357d3a
--- /dev/null
+++ b/dev/programme/delivery/3978.md
@@ -0,0 +1 @@
+- [#3978](https://github.com/tvofi/heatpump_optimizer/pull/3978) — **open**, test: R11 D3 pins for the sysid seam (R11-D3-PINS-sysid)
diff --git a/dev/programme/delivery/3984.md b/dev/programme/delivery/3984.md
new file mode 100644
index 0000000000..6230373ee9
--- /dev/null
+++ b/dev/programme/delivery/3984.md
@@ -0,0 +1 @@
+- [#3984](https://github.com/tvofi/heatpump_optimizer/pull/3984) — **open**, cycle seam: part F minute trace and bundle readers (R11-SEAM-cycle-reporting p2) (R11-SEAM-cycle-reporting)
diff --git a/docs/architecture.md b/docs/architecture.md
index 4984b1983c..ac1ae87658 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -293,8 +293,9 @@ custom_components/heatpump_optimizer/
 ├── datetime.py           # The away-override return instant, as one datetime entity
 ├── frontend.py           # Serves and registers the Lovelace card
 ├── services.py           # The domain's 15 services: schemas, handlers and registration
-├── debugger.py           # A week of cycle rows for one entry, kept across a
-│                         #   reload and carried by Download diagnostics
+├── debugger.py           # A week of cycle rows and a minute trace of the inputs
+│                         #   for one entry, kept across a reload and carried by
+│                         #   Download diagnostics
 ├── replay_doc.py         # The replay document's allowlist and sanitiser, one
 │                         #   copy for that bundle and the repository's export
 ├── diagnostics.py        # Redacted config-entry diagnostics, that bundle included
diff --git a/docs/configuration.md b/docs/configuration.md
index 81abcff338..69f51979ee 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1234,7 +1234,7 @@ opt-in learners are on **Advanced learning features**.
 | Allow this much extra age | 1.0 | 0.5–10.0, 0.5 steps | Raise it if sensors that deliberately report rarely are being flagged. |
 | Learn my comfort preference from overrides | off | on/off | Every temperature override says the plan went too far one way. This adjusts the comfort weight from that, shows the result on its own sensor, and has a reset button. |
 | Allow a one-off measurement experiment | off | on/off | Lets the optimizer run a small deliberate heating step on a mild, cheap night to measure your house directly instead of inferring it over weeks. Kept too small to notice, and stopped if the temperature drifts. |
-| Collect a week of debug data | off | on/off | Records one small row per optimization cycle and one full snapshot a day for seven days, then stops by itself. Download diagnostics then carries the week for a bug report. The `debug_collect` service and the Learning Finalize Debug Collection button drive the same collection. |
+| Collect a week of debug data | off | on/off | Records one small row per optimization cycle, one full snapshot a day, and once a minute the readings of the sensors and switches this entry reads, for seven days, then stops by itself. Download diagnostics then carries the week for a bug report. The `debug_collect` service and the Learning Finalize Debug Collection button drive the same collection. |
 | Estimate prices past the published horizon | on | on/off | Tomorrow's prices arrive around 13:00. Until then this uses your learned daily price shape instead of a flat repeat, and the plan marks which hours are estimated. |
 
 ### Advanced learning features
@@ -1580,8 +1580,21 @@ payloads (a price feed that is failing publishes nothing, so the gap is the
 only record of it) and the outage streak the collection ended in. Turning the
 option off deletes what was collected. Download diagnostics on the entry
 carries the week and those
-results; a week over 8 MiB is carried as its summary and the name of the store
-file under `.storage/` that holds the rows.
+results. While the collection runs it also records, once a minute, the reading
+of every sensor and switch the entry is set up to read. Each reading is stored
+under the entry's own setting name, such as `indoor_temp_entity`, never under
+an entity's name or id. A number is kept to two decimals, and the only text
+kept is an on/off or selector state; anything else is left blank, and so is
+any value the download's own redaction removes. The diagnostics file is kept
+within 8 MiB by dropping, in this order, all but the first and the newest
+daily snapshot, then hours of the recorded-history part, then the oldest days
+of minute readings, then the recorded-history part itself; the file lists what
+it dropped. A week still over 8 MiB is carried as its summary and the name of
+the store file under `.storage/` that holds the rows. The minute readings make
+the stored collection larger, and the whole collection is rewritten once an
+hour: on an entry reading about 27 sensors that is roughly 11 to 17 MB written
+on its seventh day, against under 2 MB without the minute readings, so leave
+the option off when no bug report needs it.
 
 ---
 
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index 912440f80a..405fc43436 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -852,7 +852,7 @@ figure of its own.* The page shows, top to bottom:
   the token, the entry name, every `person.*` and `calendar.*` entity id and
   the location removed.
 - **Debug collection.** Off until a bug report asks for one: **Start**
-  records a week of cycles into the diagnostics file, and the row counts the
+  records a week of cycles and minute readings into the diagnostics file, and the row counts the
   records and the days left. Once it has finished, the first press of
   **Start** only warns that starting again discards the finished collection;
   download the diagnostics first, then press it again.
diff --git a/tests/closures.json b/tests/closures.json
index a30774723e..ae7b8be19e 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1331,6 +1331,7 @@
    "tests/hastub/homeassistant/util/dt.py",
    "tests/nightly_ha.py",
    "tests/replay.py",
+   "tools/replay/debug_ingest.py",
    "tools/replay/export.py"
   ],
   "tests/deployment_shape.py": [
@@ -5199,6 +5200,7 @@
    "dev/audit/harnesses/cop_scale_probe_sweep.py",
    "dev/audit/harnesses/d15_bundle_reads.py",
    "dev/audit/harnesses/d15_restart_gaps.py",
+   "dev/audit/harnesses/d15_trace_budget.py",
    "dev/audit/harnesses/d1_s3_02_queued_apply.py",
    "dev/audit/harnesses/d6_page_anchors.py",
    "dev/audit/harnesses/d907_kernel_band.py",
@@ -5484,6 +5486,7 @@
    "dev/audit/harnesses/r11_comments_production_reconcile.py",
    "dev/audit/harnesses/r11_comments_ratchet_mutants.py",
    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
+   "dev/audit/harnesses/r11_cycle_p2_mutants.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
    "dev/audit/harnesses/r11_denominator_planted.py",
    "dev/audit/harnesses/r11_fabric_alpha_tie.py",
@@ -6017,6 +6020,7 @@
    "dev/audit/rounds/round11/D3/pins-fabric/run.sh",
    "dev/audit/rounds/round11/D3/pins-plant/run.sh",
    "dev/audit/rounds/round11/D3/pins-solver/run.sh",
+   "dev/audit/rounds/round11/D3/pins-sysid/run.sh",
    "dev/audit/rounds/round11/D3/s1/box_report.py",
    "dev/audit/rounds/round11/D3/s1/build_report.py",
    "dev/audit/rounds/round11/D3/s1/build_report_rem.py",
@@ -6873,7 +6877,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 56.1
+   "seconds": 59.9
   },
   "tests/dst_checks.py": {
    "rc": 0,
diff --git a/tests/debug_collect.py b/tests/debug_collect.py
index 6a71a3baa0..a556fb864d 100644
--- a/tests/debug_collect.py
+++ b/tests/debug_collect.py
@@ -770,9 +770,20 @@ def _ha_download(payload):
                           indent=2, default=str).encode())
 
 
+def _sections(payload):
+    """A download's keys beside the debug bundle, as ``rest_bytes`` measures them."""
+    return {key: value for key, value in payload.items() if key != "debug"}
+
+
+def _entry_file(payload):
+    """The entry's part of the download, before Home Assistant's own sections."""
+    return len(json.dumps({"data": payload}, indent=2, default=debugger._wire).encode())
+
+
 async def _near_cap():
-    """A bundle carried inline at exactly its cap, with the headroom set to the
-    size of the rest of the file: the downloaded file must then fit the cap."""
+    """A bundle carried inline at exactly its cap: the bundle, the entry's other
+    keys as measured, and the headroom set to Home Assistant's own share of the
+    file. The downloaded file must then fit the cap."""
     dt_util.freeze(T0)
     coord = FakeCoordinator()
     coord.integration_version = "0.0.0"
@@ -787,27 +798,52 @@ async def _near_cap():
     saved = debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES
     try:
         debugger._COLLECTORS.pop(coord)
-        rest = _ha_download(await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry))
+        bare = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
+        rest = debugger.rest_bytes(_sections(bare))
         debugger._COLLECTORS[coord] = collector
         bundle = await collector.async_bundle(
             coord, diagnostics_mod._coordinator_snapshot(coord), entry)
-        debugger.DOWNLOAD_HEADROOM_BYTES = rest
-        debugger.INLINE_CAP_BYTES = debugger.download_bytes(bundle) + rest
+        debugger.DOWNLOAD_HEADROOM_BYTES = _ha_download(bare) - _entry_file(bare)
+        debugger.INLINE_CAP_BYTES = (debugger.download_bytes(bundle) + rest
+                                     + debugger.DOWNLOAD_HEADROOM_BYTES)
         payload = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
-        return payload["debug"], _ha_download(payload), debugger.INLINE_CAP_BYTES
+        exact = (debugger.download_bytes(payload["debug"])
+                 + debugger.rest_bytes(_sections(payload)) == _entry_file(payload))
+        again = diagnostics_mod._without_values(diagnostics_mod.async_redact_data(
+            diagnostics_mod._without_private_ids(_sections(payload)),
+            diagnostics_mod.TO_REDACT), frozenset(diagnostics_mod._private_values(
+                [dict(entry.data), dict(entry.options)])))
+        growth = debugger.download_bytes(payload["debug"]) - debugger.download_bytes(bundle)
+        return (payload["debug"], _ha_download(payload), debugger.INLINE_CAP_BYTES,
+                exact, again == _sections(payload) and rest > 0,
+                (growth, debugger.DOWNLOAD_HEADROOM_BYTES, saved[1]))
     finally:
         debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES = saved
         debugger._COLLECTORS.pop(coord, None)
         dt_util.freeze(None)
 
 
-near, near_file, near_cap = asyncio.run(_near_cap())
+near, near_file, near_cap, near_exact, near_idem, near_unmeasured = asyncio.run(_near_cap())
 R.check(
     "a bundle carried inline at exactly its cap gives a download, written with indent=2 "
     "as Home Assistant writes it, that fits the cap",
     "inline" not in near and len(near["cycle_rows"]) == 300 and near_file <= near_cap,
     f"download {near_file}B against the cap {near_cap}B",
 )
+R.check(
+    "the bundle's bytes and the other sections' sum to the entry's part of the file "
+    "exactly, and redacting the redacted sections again changes nothing",
+    near_exact and near_idem,
+    f"exact={near_exact} idempotent={near_idem}",
+)
+print(f"RESULT near_cap_redaction_growth={near_unmeasured[0]} "
+      f"home_assistant_share={near_unmeasured[1]} headroom={near_unmeasured[2]} unit=byte")
+R.check(
+    "what the cap does not measure, the bundle's growth under redaction and Home "
+    "Assistant's own sections, fits the headroom on the near-cap download",
+    near_unmeasured[0] + near_unmeasured[1] <= near_unmeasured[2],
+    str(near_unmeasured),
+)
 R.check(
     "the headroom for the rest of the download is 256 KiB",
     debugger.DOWNLOAD_HEADROOM_BYTES == 256 * 1024,
@@ -1069,7 +1105,9 @@ R.check(
     str(no_price["debug"]["manifest"].get("replay")),
 )
 whole = asyncio.run(_replay_download(raw=True))
-whole_size = debugger.download_bytes(whole) + debugger.DOWNLOAD_HEADROOM_BYTES
+# The file's cap: the bundle, the headroom, and the entry's other keys as measured.
+_replay_rest = debugger.rest_bytes(_sections(asyncio.run(_replay_download())))
+whole_size = debugger.download_bytes(whole) + debugger.DOWNLOAD_HEADROOM_BYTES + _replay_rest
 short = asyncio.run(_replay_download(cap=whole_size - 1))
 R.check(
     "a replay half that would take the download past the inline cap gives way to the "
@@ -1078,14 +1116,17 @@ R.check(
     and short["debug"]["replay"]["window"]["start"] == (T0 + timedelta(hours=18)).isoformat()
     and len(short["debug"]["replay"]["states"]["sensor.indoor_temp"]) == 7
     and debugger.download_bytes(short["debug"]) + debugger.DOWNLOAD_HEADROOM_BYTES
-    <= whole_size - 1,
+    + _replay_rest <= whole_size - 1,
     str(short["debug"].get("manifest", {}).get("replay")),
 )
 bare_size = debugger.download_bytes({**whole, "replay": None,
                                      "manifest": {**whole["manifest"],
                                                   "replay": "over the inline cap at every "
-                                                  "window tried"}})
-none_fit = asyncio.run(_replay_download(cap=bare_size + debugger.DOWNLOAD_HEADROOM_BYTES + 10))
+                                                  "window tried", "dropped": [
+                                                      "replay: over the inline cap at every "
+                                                      "window tried"]}})
+none_fit = asyncio.run(_replay_download(
+    cap=bare_size + debugger.DOWNLOAD_HEADROOM_BYTES + _replay_rest + 10))
 R.check(
     "when no window fits the inline cap the replay half is empty, the manifest says so, "
     "and the rest of the bundle stays inline",
@@ -1577,6 +1618,10 @@ async def _planted_download(value_pass=True):
     collector.snapshots = [{"t": T0.isoformat(), "cycle": 1,
                             "data": json.dumps({"msg": _leak_text("snapshot")})}]
     collector.self_tests = {"feeds": {"error": _leak_text("self-test")}}
+    # Part F's sections: a trace cell and a lifecycle row, each carrying the text.
+    collector.trace = [{"start": T0.isoformat(), "n": 1, "gap": "0",
+                        "cols": {"heat_pump_mode_entity": _leak_text("trace")}}]
+    collector.lifecycle = [{"t": T0.isoformat(), "event": "load", "version": _leak_text("life")}]
     dt_util.freeze(T0 + timedelta(days=1))
     saved = _value_pass(value_pass)
     try:
@@ -2188,23 +2233,23 @@ def _literal_classes(tree):
 
 
 _census = []
-for _cls, _key, _state, _unit, _read in _PRECEDENCE_ROWS:
-    _pub = _published(_key, _state, _unit, _read, PUBLISHED)
+for _cls, _key, _reading, _unit, _read in _PRECEDENCE_ROWS:
+    _pub = _published(_key, _reading, _unit, _read, PUBLISHED)
     _entry = (_pub["input_problems"] or [{}])[0]
     _limit = _entry.get("max_age_minutes")
-    _row = f"{_cls}/{_key}"
+    _census_row = f"{_cls}/{_key}"
     _bounded = isinstance(_limit, (int, float))
     _ok_pre = (_entry.get("problem") == _cls and _entry.get("age_minutes") == 5.0
-               and _bounded == (_row not in _UNBOUNDED_ROWS))
+               and _bounded == (_census_row not in _UNBOUNDED_ROWS))
     if not _bounded:
-        _census.append({"row": _row, "pre": _ok_pre, "unbounded": True})
+        _census.append({"row": _census_row, "pre": _ok_pre, "unbounded": True})
         continue
     _at = PUBLISHED + timedelta(minutes=(_limit if _ok_pre else 0) - 5 + 1)
     _exported = diagnostics_mod._inputs_at(_pub, _at)
-    _reread = _published(_key, _state, _unit, _read, _at)
+    _reread = _published(_key, _reading, _unit, _read, _at)
     _at_read = diagnostics_mod._inputs_at(_pub, PUBLISHED)
     _census.append({
-        "row": _row, "pre": _ok_pre, "unbounded": False,
+        "row": _census_row, "pre": _ok_pre, "unbounded": False,
         "exported": _exported["input_problems"][0]["problem"] if _ok_pre else None,
         "reread": _reread["input_problems"][0]["problem"] if _ok_pre else None,
         "stale_agree": _ok_pre and _exported["stale_inputs"] == _reread["stale_inputs"],
@@ -2253,4 +2298,580 @@ R.check(
     _smoke is not None and _smoke["n"] == 2 and _smoke["min"] == 9806.0,
     str(_smoke),
 )
+# -- part F (R10-DRAW-MAP-EVIDENCE): the minute trace, lifecycle rows, schema 2 --
+sys.path.insert(0, "tools/replay")
+import dataclasses  # noqa: E402
+from heatpump_optimizer import draw_range  # noqa: E402
+
+import debug_ingest  # noqa: E402
+
+_cols = debugger.trace_columns({
+    "indoor_temp_entity": "sensor.indoor", "price_source": "entity",
+    "away_calendar": "calendar.family", "presence": ["person.anna", "sensor.b", "sensor.c"],
+    "zones": {"floor": "sensor.floor"}, "boost_minutes": 30})
+R.check(
+    "the trace's columns are the config keys holding an entity id, a list's indexed and a "
+    "mapping's by its sub-key; a person and a calendar are never a column, and no key "
+    "is spelled like an entity id",
+    _cols == {"indoor_temp_entity": "sensor.indoor", "presence[0]": "sensor.b",
+              "presence[1]": "sensor.c", "zones/floor": "sensor.floor"}
+    and not any("." in key for key in _cols),
+    str(_cols),
+)
+_cells = {
+    ("sensor.t", "21.456"): "21.46", ("sensor.t", "21.0"): "21", ("sensor.t", "-0.001"): "0",
+    ("sensor.t", "nan"): "~", ("sensor.t", "inf"): "~", ("sensor.t", None): "~",
+    ("sensor.t", "unavailable"): "unavailable", ("sensor.t", "cloudy"): "~",
+    ("select.m", "heat"): "heat", ("switch.b", "on"): "on", ("input_select.m", "Eco mode"): "Eco mode",
+    ("input_boolean.x", "off"): "off", ("binary_sensor.d", "on"): "on",
+    ("select.m", "59.334591"): "59.33", ("select.m", "59.334591,18.063240"): "~",
+    ("select.m", "person.anna"): "~", ("select.m", "Storgatan 12"): "~",
+    ("select.m", "tibber-secret-0123456789abcdef"): "~", ("select.m", ""): "~",
+    ("climate.c", "heat"): "~",
+}
+_got = {key: debugger.trace_cell(*key) for key in _cells}
+R.check(
+    "a trace cell: a number at two decimals (a full-precision coordinate leaves as the "
+    "replay half's), text only from an on/off or selector entity and only as the export "
+    "passes it, a gap for no state, a non-finite number, a comma, a person id, an "
+    "address, a token, empty text or another domain's text",
+    _got == _cells, str({k: v for k, v in _got.items() if v != _cells[k]}),
+)
+_trace_eve = T0.replace(hour=23, minute=55)
+_block = debugger.trace_open(_trace_eve)
+_steps = [debugger.trace_add(_block, _trace_eve, {"a": "1", "b": "x"}),
+          debugger.trace_add(_block, _trace_eve, {"a": "9", "b": "x"}),
+          debugger.trace_add(_block, _trace_eve + timedelta(minutes=2), {"a": "1", "b": "y", "c": "5"}),
+          debugger.trace_add(_block, _trace_eve + timedelta(minutes=3), {"a": "2", "c": "5"}),
+          debugger.trace_add(_block, _trace_eve + timedelta(minutes=5), {"a": "2"})]
+_enc = debugger.trace_encode(_block)
+R.check(
+    "a trace block: an unchanged cell is empty, a minute already written is skipped, a "
+    "skipped minute is counted in the gap column, a column new to the block opens with "
+    "a gap, one gone from it reads a gap, and the next UTC day opens a new block",
+    _steps == [True, True, True, True, False]
+    and _enc == {"start": _trace_eve.isoformat(), "n": 3, "gap": "0,1,",
+                 "cols": {"a": "1,,2", "b": "x,y,~", "c": "~,5,"}},
+    f"{_steps} {_enc}",
+)
+_summary = debugger.trace_summary([_enc, {**_enc, "start": (_trace_eve + timedelta(minutes=10)).isoformat()}])
+R.check(
+    "the manifest's trace summary counts the minutes held and the minutes between the "
+    "first and the last that are not, and says the arbiter column is absent",
+    _summary["minutes"] == 6 and _summary["missing_minutes"] == 14 - 6
+    and _summary["first_minute"] == _trace_eve.isoformat() and _summary["columns"] == ["a", "b", "c"]
+    and _summary["arbiter"].startswith("absent")
+    and debug_ingest.decode_trace([_enc, {**_enc, "start": (_trace_eve + timedelta(minutes=10)).isoformat()}])[
+        "missing"] == _summary["missing_minutes"],
+    str(_summary),
+)
+def _passed(record):
+    """The arbiter cells one fired minute of the trace holds, from a setup whose
+    coordinator's arbiter state has ``record`` as its last pass."""
+    async def run():
+        timers = []
+        saved = debugger.async_track_time_interval
+        debugger.async_track_time_interval = lambda hass, action, every: (
+            timers.append(action) or (lambda: None))
+        coord = _coord()
+        try:
+            coord.async_add_listener = lambda listener: (lambda: None)
+            coord.integration_version = "9.9.9"
+            debugger.pump_arbiter.state_for(coord).last_pass = record
+            await debugger.async_setup_debugger(
+                FakeHass(), FakeEntry(entry_id="arb", options={CONF_DEBUG_COLLECT: True}), coord)
+            collector = debugger.collector_for(coord)
+            collector.record(coord, {"mode": "auto"}, T0)
+            timers[-1](T0 + timedelta(seconds=30))
+            return {key: cell for block in collector.trace_blocks()
+                    for key, cell in block["cols"].items()}
+        finally:
+            debugger.async_track_time_interval = saved
+            debugger._COLLECTORS.pop(coord, None)
+    return asyncio.run(run())
+
+
+_none = _passed(None)
+_arb = debugger.arbiter_cells({
+    "origin": "sweep", "written_c": 41.234, "defrost": True, "held": False, "t": T0,
+    "note": "Storgatan 12"})
+_PassRecord = dataclasses.make_dataclass("_PassRecord", [("origin", str), ("kw", float)])
+_arb_dc = _passed(_PassRecord("gate", 1.005))
+_arb_cls = _passed(_PassRecord)
+# The arbiter's own record, as a Control pass leaves it on ``ArbiterState``.
+_real_pass = draw_range.PassRecord(
+    at=T0, written_c=41.234, gate_c=20.0, ceiling_c=55.0, floor_c=None, level_kw=1.5,
+    band_low_kw=0.6, band_high_kw=3.0, heat_ceiling_c=55.0, inlet_c=30.126, drawn_kw=None,
+    outdoor_c=-2.0, duty="space", mode="heat", defrost=True, origin="sweep")
+_arb_real = _passed(_real_pass)
+_arb_summary = debugger.trace_summary([{"start": T0.isoformat(), "n": 1, "gap": "0",
+                                        "cols": _arb_real}])
+R.check(
+    "the arbiter's pass record, a mapping or a dataclass instance, becomes prefixed columns "
+    "where the arbiter publishes one, through the same cell rules; none where it does not "
+    "(nor for a dataclass type), and the manifest says which",
+    _none == {} and _arb == {"arbiter/origin": "sweep", "arbiter/written_c": "41.23",
+                             "arbiter/defrost": "1", "arbiter/held": "0", "arbiter/t": "~",
+                             "arbiter/note": "~"}
+    and _arb_summary["arbiter"] == "present"
+    and _arb_dc == {"arbiter/origin": "gate", "arbiter/kw": "1"} and _arb_cls == {},
+    f"{_none} {_arb} {_arb_dc} {_arb_cls}",
+)
+R.check(
+    "the trace's hook reads the arbiter's own state: a pass record on ArbiterState.last_pass "
+    "lands as arbiter cells, its defrost flag 1, its mode, duty and origin as text, its "
+    "instant and an unread value as gaps; no record, no cells (carry 3)",
+    _arb_real.get("arbiter/defrost") == "1" and _arb_real.get("arbiter/mode") == "heat"
+    and _arb_real.get("arbiter/duty") == "space" and _arb_real.get("arbiter/origin") == "sweep"
+    and _arb_real.get("arbiter/written_c") == "41.23" and _arb_real.get("arbiter/at") == "~"
+    and _arb_real.get("arbiter/floor_c") == "~"
+    and set(_arb_real) == {f"arbiter/{f.name}" for f in dataclasses.fields(draw_range.PassRecord)}
+    and _none == {},
+    str(_arb_real),
+)
+
+# Carry 6: the download's draw-range view carries the rows a band fit reads, taken
+# from the store record itself, so a plain download (no debug week) can run the fit.
+from types import SimpleNamespace as _NS  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
+
+_dv_cap = _NS(plan_writes_power=lambda: False, can_duty_cycle=lambda: False)
+_dv_params = ThermalParameters(max_electrical_power=4.0, min_electrical_power=0.5)
+_dv_draw = draw_range.DrawRange()
+_dv_draw.map.rows.append((29563210, 2) + (None,) * 13 + ("hold", "space"))
+_dv_draw.map.rows.append((29563240, 24, 41.5, 25.0, 55.0, 38.2, 1.38, 0.5, 4.0, 55.0, 30.5,
+                          0.6, -2.3, 1.75, 0.18, "plan", "space"))
+_dv_draw.observe(2.0, 2.0, 0.5, 4.0, (35.0, 45.0))
+_dv_draw.observe(1.25, 1.5, 0.5, 4.0, None)
+_dv_view = draw_range.diagnostics_view(_dv_draw, _dv_params, _dv_cap, 0.0)
+_dv_stored = _dv_draw.as_dict()
+_dv_window = _dv_view.get("window_rows") or {}
+_dv_empty = draw_range.diagnostics_view(draw_range.DrawRange(), _dv_params, _dv_cap, 0.0)
+_dv_old = draw_range.DrawRange.from_dict({"samples": [[2.0, 2.0]], "config": [0.5, 4.0]})
+R.check(
+    "the draw-range view carries the map rows as the store record's column strings and "
+    "the running window as one string per column, equal cell for cell to the stored "
+    "samples; a window stored before its commands has only its two columns; an empty "
+    "store has neither key (carry 6)",
+    _dv_view.get("map_rows") == _dv_stored["map_rows"]
+    and _dv_stored["map_rows"]["origin"] == "hold,plan"
+    and _dv_window == {"drawn_kw": "2.0,1.25", "asked_kw": "2.0,1.5",
+                       "written_c": "35.0,", "ceiling_c": "45.0,"}
+    and [[float(c) if c else None for c in row] for row in zip(
+        *(col.split(",") for col in _dv_window.values()))] == _dv_stored["samples"]
+    and tuple(_dv_window) == draw_range.WINDOW_COLUMNS
+    and draw_range.diagnostics_view(_dv_old, _dv_params, _dv_cap, 0.0).get("window_rows")
+    == {"drawn_kw": "2.0", "asked_kw": "2.0"}
+    and "map_rows" not in _dv_empty and "window_rows" not in _dv_empty,
+    f"{_dv_view.get('window_rows')} / {sorted(_dv_empty)}",
+)
+
+
+def _states(**values):
+    hass = FakeHass()
+    for entity_id, state in values.items():
+        hass.states.set(entity_id.replace("__", "."), types.SimpleNamespace(state=state))
+    return hass
+
+
+async def _traced():
+    """Setup with the option on and off; the minute callback, a reload, the store."""
+    storage._DISK.clear()
+    storage._VERSIONS.clear()
+    timers = []
+    saved = debugger.async_track_time_interval
+    debugger.async_track_time_interval = lambda hass, action, every: (
+        timers.append((action, every)) or (lambda: None))
+    try:
+        hass = _states(sensor__indoor="21.04", select__mode="heat")
+        off = FakeEntry(entry_id="toff", options={CONF_DEBUG_COLLECT: False},
+                        data={"indoor_temp_entity": "sensor.indoor"})
+        await debugger.async_setup_debugger(hass, off, FakeCoordinator())
+        off_timers, off_disk = len(timers), dict(storage._DISK)
+        entry = FakeEntry(entry_id="tr", options={CONF_DEBUG_COLLECT: True}, data={
+            "indoor_temp_entity": "sensor.indoor", "heat_pump_mode_entity": "select.mode"})
+        coord = _coord()
+        coord.async_add_listener = lambda listener: (lambda: None)
+        coord.integration_version = "9.9.9"
+        await debugger.async_setup_debugger(hass, entry, coord)
+        collector = debugger.collector_for(coord)
+        action, every = timers[-1]
+        action(T0)  # before the first payload: no collection yet
+        before = collector.trace_blocks()
+        collector.record(coord, {"mode": "auto", "learners_frozen": True,
+                                 "learner_freeze_reason": "defrost", "input_health": "stale"}, T0)
+        for minute in range(3):
+            if minute == 2:
+                hass.states.set("sensor.indoor", types.SimpleNamespace(state="21.5"))
+            action(T0 + timedelta(minutes=minute, seconds=30))
+        await debugger.async_unload_debugger(coord)
+        stored = json.loads(storage._DISK[f"{DOMAIN}_tr_debug"])
+        coord2 = _coord()
+        coord2.async_add_listener = lambda listener: (lambda: None)
+        coord2.integration_version = "9.9.10"
+        await debugger.async_setup_debugger(hass, entry, coord2)
+        again = debugger.collector_for(coord2)
+        action2, _every = timers[-1]
+        action2(T0 + timedelta(minutes=9))
+        return {"off_timers": off_timers, "off_disk": off_disk, "every": every,
+                "before": before, "stored": stored, "again": again}
+    finally:
+        debugger.async_track_time_interval = saved
+        for coord_ in list(debugger._COLLECTORS):
+            debugger._COLLECTORS.pop(coord_, None)
+
+
+_traced_run = asyncio.run(_traced())
+_stored_trace = _traced_run["stored"].get("trace") or [{}]
+R.check(
+    "with the debug option off no minute timer is registered and nothing is stored "
+    "(the trace's null control); with it on, one timer a minute",
+    _traced_run["off_timers"] == 0 and _traced_run["off_disk"] == {}
+    and _traced_run["every"] == debugger.TRACE_EVERY == timedelta(minutes=1),
+    str(_traced_run["off_timers"]),
+)
+R.check(
+    "the minute timer samples nothing before the collection starts, then each mapped "
+    "input once a minute, and the unload's flush stores the open block",
+    _traced_run["before"] == []
+    and _stored_trace == [{"start": T0.isoformat(), "n": 3, "gap": "0,,",
+                           "cols": {"heat_pump_mode_entity": "heat,,",
+                                    "indoor_temp_entity": "21.04,,21.5"}}],
+    str(_traced_run["stored"].get("trace")),
+)
+_life = [(row["event"], row.get("version")) for row in _traced_run["again"].lifecycle]
+R.check(
+    "lifecycle rows: the collection's start, the unload's close and the next load, "
+    "each with the release that ran it",
+    _life == [("start", "9.9.9"), ("close", "9.9.9"), ("load", "9.9.10")],
+    str(_traced_run["again"].lifecycle),
+)
+R.check(
+    "a reload keeps the stored trace block and opens the next one beside it",
+    [b["n"] for b in _traced_run["again"].trace_blocks()] == [3, 1]
+    and _traced_run["again"].trace_blocks()[1]["start"] == (T0 + timedelta(minutes=9)).isoformat(),
+    str(_traced_run["again"].trace_blocks()),
+)
+_row_f = _traced_run["stored"]["rows"][0]
+R.check(
+    "a cycle row carries the learner freeze, its reason and the input verdict, inside "
+    "the debug store's declared domain",
+    (_row_f.get("learners_frozen"), _row_f.get("freeze_reason"), _row_f.get("input_health"))
+    == (True, "defrost", "stale")
+    and admitted("debug", {"rows": [_row_f], "trace": _stored_trace,
+                           "lifecycle": _traced_run["stored"]["lifecycle"]}),
+    str(_row_f),
+)
+
+
+async def _bad_blocks():
+    storage._DISK.clear()
+    storage._VERSIONS.clear()
+    key = f"{DOMAIN}_dbg_debug"
+    good = {"start": T0.isoformat(), "n": 1, "gap": "0", "cols": {"a": "1"}}
+    storage._DISK[key] = json.dumps({"started_at": T0.isoformat(), "rows": [], "snapshots": [],
+                                      "trace": [good, {**good, "n": "x"}, {**good, "n": 0},
+                                                {**good, "start": "no"},
+                                                {**good, "cols": {"a": 1}}, "x"]})
+    storage._VERSIONS[key] = 1
+    collector, _ = _collector()
+    await collector.async_load()
+    return collector.trace
+
+
+R.check(
+    "a stored trace block outside its domain is dropped alone; the rest loads",
+    asyncio.run(_bad_blocks()) == [{"start": T0.isoformat(), "n": 1, "gap": "0", "cols": {"a": "1"}}],
+)
+for _n in range(debugger.LIFECYCLE_ROWS + 3):
+    _traced_run["again"].mark("load", T0 + timedelta(minutes=_n))
+R.check(
+    "a reload storm keeps only the newest lifecycle rows, 500 of them",
+    debugger.LIFECYCLE_ROWS == 500 and len(_traced_run["again"].lifecycle) == debugger.LIFECYCLE_ROWS
+    and _traced_run["again"].lifecycle[-1]["t"] == (T0 + timedelta(minutes=debugger.LIFECYCLE_ROWS + 2)).isoformat(),
+)
+
+
+# The block's and the collector's edges, each at the input that separates its branch.
+_late = debugger.trace_open(T0)
+for _m, _cells_m in enumerate(({"a": "1"}, {"a": "1"}, {"a": "1"}, {"a": "2", "d": "7"})):
+    debugger.trace_add(_late, T0 + timedelta(minutes=_m), _cells_m)
+_bad_start = {"start": "never", "n": 2, "gap": "0,", "cols": {"a": "1,"}}
+R.check(
+    "a column new after three samples opens with one gap then two unchanged cells; a "
+    "block with an unreadable start counts toward nothing, its minutes included; an "
+    "empty trace holds 0 minutes",
+    debugger.trace_encode(_late)["cols"]["d"] == "~,,,7"
+    and debugger.trace_summary([_bad_start])["first_minute"] is None
+    and debugger.trace_summary([_bad_start, debugger.trace_encode(_late)])["missing_minutes"] == 0
+    and debugger.trace_summary([])["minutes"] == 0,
+    str(debugger.trace_encode(_late)),
+)
+
+
+def _edges():
+    collector, _spawned = _collector()
+    collector.started_at = T0
+    collector.sample(T0 + timedelta(hours=23, minutes=59), {"arbiter/origin": "plan"})
+    collector.sample(T0 + timedelta(days=1), {"arbiter/origin": "plan"})
+    rolled = [b["start"] for b in collector.trace_blocks()]
+    stored = list(collector.trace)
+    collector.sample(T0 + debugger.COLLECT_SPAN, {"arbiter/origin": "plan"})
+    collector.sample(T0 + debugger.COLLECT_SPAN + timedelta(minutes=1), {"arbiter/origin": "plan"})
+    after = sum(b["n"] for b in collector.trace_blocks())
+    cols = collector.trace_blocks()[0]["cols"]
+    collector.restart()
+    return rolled, stored, after, cols, collector.trace_blocks(), collector.lifecycle
+
+
+_rolled, _stored_b, _after, _cols_e, _restarted, _life_r = _edges()
+R.check(
+    "a collector with no mapped column still samples its extra cells; the next UTC day "
+    "stores the closed block and opens another; at and past seven days nothing more is "
+    "sampled; a restart clears the trace and the lifecycle rows",
+    _rolled == [(T0 + timedelta(hours=23, minutes=59)).isoformat(), (T0 + timedelta(days=1)).isoformat()]
+    and len(_stored_b) == 1 and _after == 2 and _cols_e == {"arbiter/origin": "plan"}
+    and _restarted == [] and _life_r == [],
+    f"{_rolled} {_stored_b} {_after} {_cols_e}",
+)
+
+
+# The drop order at the inline cap: a perturbation that adds columns walks it.
+def _fit_bundle(days, snaps=7):
+    trace = [{"start": (T0 + timedelta(days=d)).isoformat(), "n": 1, "gap": "0",
+              "cols": {"k": "x" * 2000}} for d in range(days)]
+    return {"schema": debugger.BUNDLE_SCHEMA, "manifest": {"replay": None, "dropped": []},
+            "replay": None, "trace": trace, "cycle_rows": [],
+            "payload_snapshots": [{"t": str(i), "data": "s" * 3000} for i in range(snaps)]}
+
+
+def _doc_of(since, end=T0 + timedelta(days=7)):
+    hours = int((end - since).total_seconds() // 3600)
+    return {"window": {"start": since.isoformat(), "end": end.isoformat()}, "rows": "r" * (100 * hours)}
+
+
+def _fit_at(cap, build=_doc_of, **kw):
+    saved = debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES
+    debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES = cap, 0
+    try:
+        return debugger.fit_download(_fit_bundle(**kw), build, T0 + timedelta(days=7), T0)
+    finally:
+        debugger.INLINE_CAP_BYTES, debugger.DOWNLOAD_HEADROOM_BYTES = saved
+
+
+def _size(**kw):
+    bundle = _fit_at(10 ** 9, **kw)
+    return debugger.download_bytes(bundle)
+
+
+_full = _size(days=7)
+_cuts = {}
+_huge = lambda since: {**_doc_of(since), "rows": "r" * 10 ** 6}  # noqa: E731
+for _label, _cap, _build in (("all", _full, _doc_of), ("thin", _full - 1, _doc_of),
+                             ("window", _full - 20000, _doc_of), ("trace", _full - 33000, _doc_of),
+                             ("none", _full, _huge), ("over", 1000, _doc_of)):
+    _fitted = _fit_at(_cap, build=_build, days=7)
+    _cuts[_label] = (_fitted["manifest"]["dropped"], len(_fitted["payload_snapshots"]),
+                     len(_fitted["trace"]), (_fitted["replay"] or {}).get("window", {}).get("start"))
+R.check(
+    "at the inline cap the download is cut in the note's order, each cut listed: "
+    "snapshots thinned to the first and newest, then a shorter replay window, then the "
+    "trace's oldest blocks, then the replay half; the cycle rows never",
+    _cuts["all"] == ([], 7, 7, T0.isoformat())
+    and _cuts["thin"][0] == ["payload_snapshots: kept the first and the newest of 7"]
+    and _cuts["thin"][1:] == (2, 7, T0.isoformat())
+    and _cuts["window"][0][0].startswith("payload_snapshots") and len(_cuts["window"][0]) == 2
+    and _cuts["window"][0][1].startswith("replay: window cut to")
+    and _cuts["window"][2] == 7 and _cuts["window"][3] != T0.isoformat()
+    and _cuts["trace"][0][-1].startswith("trace: the oldest") and 0 < _cuts["trace"][2] < 7
+    and _cuts["trace"][3] == (T0 + timedelta(days=6, hours=18)).isoformat()
+    and _cuts["none"][0][-1] == "replay: over the inline cap at every window tried"
+    and _cuts["none"][2:] == (7, None)
+    and _cuts["over"][2] == 0,
+    "\n".join(f"{k}: {v}" for k, v in _cuts.items()),
+)
+_one = _fit_at(_full - 15200 - 1, days=7)
+for _gone_cap in range(_full - 16000, _full - 46000, -200):
+    _one = _fit_at(_gone_cap, days=7)
+    if any(d.startswith("trace") for d in _one["manifest"]["dropped"]):
+        break
+_three = _fit_at(_size(days=0, snaps=3, build=None) - 1, build=None, days=0, snaps=3)
+_two = _fit_at(_size(days=1, snaps=2, build=None) - 1, build=None, days=1, snaps=2)
+R.check(
+    "thinning keeps the first and the newest snapshot, three snapshots are thinned and "
+    "two never are, and the first trace cut drops one block",
+    [x["t"] for x in _fit_at(_full - 1, days=7)["payload_snapshots"]] == ["0", "6"]
+    and [x["t"] for x in _three["payload_snapshots"]] == ["0", "2"]
+    and len(_two["payload_snapshots"]) == 2
+    and not any(d.startswith("payload") for d in _two["manifest"]["dropped"])
+    and _two["manifest"]["dropped"] == ["trace: the oldest 1 of 1 blocks"]
+    and _one["manifest"]["dropped"][-1] == "trace: the oldest 1 of 7 blocks",
+    f"{_three['manifest']} {_two['manifest']} {_one['manifest']['dropped']}",
+)
+_nobuild = _fit_at(_size(days=2, build=None) - 1, build=None, days=2)
+R.check(
+    "with no replay half the snapshots and then the trace are still cut to the cap",
+    _nobuild["manifest"]["dropped"] == ["payload_snapshots: kept the first and the newest of 7"]
+    and _nobuild["replay"] is None,
+    str(_nobuild["manifest"]),
+)
+
+
+# Carry 2: the cap is cut and judged against what the rest of the file measures.
+# The entry's other keys here weigh more than the headroom constant. The cap is
+# one byte under the whole file. So the measured limit must reach the drop order
+# (one trace day goes), or ``capped`` alone sees the overrun and summarises.
+async def _heavy_download(fits=None, days=4):
+    dt_util.freeze(T0)
+    coord = FakeCoordinator()
+    coord.integration_version = "0.0.0"
+    entry = FakeEntry(entry_id="heavy", options={CONF_DEBUG_COLLECT: True})
+    entry.runtime_data = coord
+    hass = _disk_hass(tempfile.gettempdir())
+    collector = debugger.DebugCollector(hass, "heavy", lambda c: c.close())
+    collector.started_at = T0
+    collector.rows = [_row()] * 5
+    collector.trace = _fit_bundle(days)["trace"]
+    snapshot = {"weighs": ["w" * 1000] * 300}
+    saved = (debugger.INLINE_CAP_BYTES, debugger._fits, diagnostics_mod._coordinator_snapshot)
+    diagnostics_mod._coordinator_snapshot = lambda _coord: snapshot
+    try:
+        bare = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
+        rest = debugger.rest_bytes(_sections(bare))
+        debugger._COLLECTORS[coord] = collector
+        whole = debugger.download_bytes(await collector.async_bundle(coord, snapshot, entry))
+        debugger.INLINE_CAP_BYTES = whole + rest + debugger.DOWNLOAD_HEADROOM_BYTES - 1
+        if fits is not None:
+            debugger._fits = fits
+        payload = await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
+        return payload["debug"], _ha_download(payload), debugger.INLINE_CAP_BYTES, rest
+    finally:
+        debugger.INLINE_CAP_BYTES, debugger._fits, diagnostics_mod._coordinator_snapshot = saved
+        debugger._COLLECTORS.pop(coord, None)
+        dt_util.freeze(None)
+
+
+_heavy, _heavy_file, _heavy_cap, _heavy_rest = asyncio.run(_heavy_download())
+R.check(
+    "with the entry's other sections heavier than the headroom, a download one byte over "
+    "its cap drops the oldest trace day and stays inline, and the file fits the cap (carry 2)",
+    _heavy_rest > debugger.DOWNLOAD_HEADROOM_BYTES and "inline" not in _heavy
+    and _heavy["manifest"]["dropped"] == ["trace: the oldest 1 of 4 blocks"]
+    and len(_heavy["trace"]) == 3 and len(_heavy["cycle_rows"]) == 5
+    and _heavy_file <= _heavy_cap,
+    f"rest={_heavy_rest} file={_heavy_file} cap={_heavy_cap} "
+    f"dropped={_heavy.get('manifest', {}).get('dropped')} inline={_heavy.get('inline')}",
+)
+_real_fits = debugger._fits
+_unmeasured, _un_file, _un_cap, _un_rest = asyncio.run(_heavy_download(
+    fits=lambda bundle, _limit: _real_fits(bundle, debugger.INLINE_CAP_BYTES)))
+R.check(
+    "its null: with the drop order fitting to the constant cap and only the last judge "
+    "measured, the same download drops no trace day and comes back as the summary",
+    _unmeasured.get("inline") is False and "trace" not in _unmeasured
+    and _unmeasured["manifest"]["dropped"] == []
+    and _unmeasured["cap_bytes"] == _un_cap - _un_rest,
+    str({k: v for k, v in _unmeasured.items() if k != "manifest"}),
+)
+
+
+def _boom_doc(*_a, **_k):
+    raise RuntimeError("history broke")
+
+
+_saved_doc = debugger.replay_document
+debugger.replay_document = _boom_doc
+try:
+    _broke = asyncio.run(_replay_download(raw=True))
+finally:
+    debugger.replay_document = _saved_doc
+
+
+async def _no_entry():
+    hass, entry, coord, collector = _replay_install()
+    try:
+        return await collector.async_bundle(coord)
+    finally:
+        debugger._COLLECTORS.pop(coord, None)
+
+
+_bare = asyncio.run(_no_entry())
+R.check(
+    "a replay half that fails to build leaves the manifest saying the recorder could not "
+    "be read and the bundle fitted without it; with no entry the bundle is not fitted "
+    "and has no replay half",
+    _broke["replay"] is None
+    and _broke["manifest"]["replay"] == "the recorder could not be read: RuntimeError('history broke')"
+    and _bare["replay"] is None and _bare["manifest"]["replay"] is None
+    and _bare["manifest"]["dropped"] == [],
+    f"{_broke['manifest'].get('replay')} {_bare['manifest'].get('replay')}",
+)
+
+
+# The planted leak: private values reach the trace through the mapped inputs.
+async def _trace_download(value_pass=True):
+    hass, entry, coord, collector = _replay_install(plant_entry={
+        "name": NAME, "heat_pump_mode_entity": "select.mode",
+        "heat_pump_backup_heater_entity": "switch.backup",
+        "heat_pump_defrost_entity": "binary_sensor.anna_defrost"})
+    collector.columns = debugger.trace_columns({**entry.data, **entry.options})
+    for minute, (mode, indoor) in enumerate((
+            (NAME, EXACT[0]), ("person.anna", "21.0"), (TOKEN, "21.0"), ("heat", "21.0"))):
+        hass.states.set("select.mode", types.SimpleNamespace(state=mode))
+        hass.states.set("sensor.indoor", types.SimpleNamespace(state=indoor))
+        hass.states.set("switch.backup", types.SimpleNamespace(state="on"))
+        collector.sample(T0 + timedelta(minutes=minute), {})
+    dt_util.freeze(T0 + timedelta(days=1))
+    saved = _value_pass(value_pass)
+    try:
+        return await diagnostics_mod.async_get_config_entry_diagnostics(hass, entry)
+    finally:
+        _value_pass_restore(saved)
+        debugger._COLLECTORS.pop(coord, None)
+        dt_util.freeze(None)
+
+
+def _trace_leaks(download):
+    blob = json.dumps((download.get("debug") or {}).get("trace"))
+    return [text for text in (*PRIVATE, "person.anna", "calendar.family", "sensor.indoor",
+                              "select.mode") if text in blob]
+
+
+_leaky = asyncio.run(_trace_download(value_pass=False))
+_clean_tr = asyncio.run(_trace_download())
+_decoded = debug_ingest.decode_trace(_clean_tr["debug"]["trace"])
+# Mapped back to entities through the download's own config, as a D15 seat maps them.
+_by_key = debugger.trace_columns(_clean_tr["config"])
+_traced_states = {_by_key[key]: [[m.isoformat(), v, None, None]
+                                 for m, v in zip(_decoded["minutes"], vals) if v is not None]
+                  for key, vals in _decoded["cols"].items()}
+R.check(
+    "the planted leak's control: with the value pass broken, the entry's name planted as "
+    "a selector's state reaches the download's trace (the probe is not vacuous)",
+    NAME in _trace_leaks(_leaky),
+    str(_trace_leaks(_leaky)),
+)
+R.check(
+    "planted in the trace's inputs, the entry's name, a full-precision coordinate, a "
+    "person id and a token appear nowhere in the download's trace, no entity id is a "
+    "trace key, the name's cell decodes as a flagged gap, and the decoded trace passes "
+    "export.violations",
+    _trace_leaks(_clean_tr) == []
+    and _decoded["redacted"] == {"heat_pump_mode_entity": 1}
+    and _decoded["cols"]["heat_pump_mode_entity"] == [None, None, None, "heat"]
+    and _decoded["cols"]["indoor_temp_entity"][0] == "59.33"
+    and not _decoded["broken"]
+    and export.violations({"states": _traced_states}) == []
+    and _clean_tr["debug"]["schema"] == "hpo-debug/2"
+    and _clean_tr["debug"]["manifest"]["trace"]["minutes"] == 4,
+    f"leaks={_trace_leaks(_clean_tr)} decoded={_decoded['cols']} redacted={_decoded['redacted']} "
+    f"broken={_decoded['broken']} violations={export.violations({'states': _traced_states})} "
+    f"manifest={_clean_tr['debug']['manifest'].get('trace')}",
+)
+R.check(
+    "the manifest names each section's version, and the debug download is version 2",
+    _clean_tr["debug"]["manifest"]["sections"] == debugger.SECTION_VERSIONS
+    and debugger.SECTION_VERSIONS["trace"] == 1 and debugger.SECTION_VERSIONS["cycle_rows"] == 2,
+    str(_clean_tr["debug"]["manifest"].get("sections")),
+)
 sys.exit(R.close("DEBUG COLLECT CHECKS"))
diff --git a/tests/features.py b/tests/features.py
index a25b9719b3..c7e9e7cb1d 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -77312,7 +77312,7 @@ R.check("UX-5 an empty reason is no cause", _ok and _got is None, str(_got))
 
 # -- R9-DBG-1 (#1939): the debug collector -------------------------------------
 # A week of what the install saw and did, behind the learning page's option,
-# handed to Home Assistant's own diagnostics download as an hpo-debug/1 bundle.
+# handed to Home Assistant's own diagnostics download as an hpo-debug/2 bundle.
 # Driven through the real coordinator's listener API: one row per newly
 # published payload (a listener call that publishes nothing new adds none: the
 # null control), one payload snapshot a day, one save an hour, a reload
@@ -77609,10 +77609,10 @@ async def _dbg_bundle():
 
 _dbg_b, _dbg_dg, _dbg_dg_off = _dbg_aio.run(_dbg_bundle())
 R.check(
-    "DBG-1 the bundle has the pre-study's hpo-debug/1 sections",
-    _dbg_b["schema"] == "hpo-debug/1"
+    "DBG-1 the bundle has the pre-study's sections and part F's, as hpo-debug/2",
+    _dbg_b["schema"] == "hpo-debug/2"
     and set(_dbg_b) == {"schema", "manifest", "replay", "cycle_rows", "payload_snapshots",
-                        "stores", "diagnostics"}
+                        "stores", "diagnostics", "trace", "lifecycle"}
     and _dbg_b["manifest"]["cycles"] == 3 and len(_dbg_b["cycle_rows"]) == 3
     and _dbg_b["replay"] is None,
     str({k: _dbg_b.get(k) for k in ("schema", "manifest")}),
@@ -77636,7 +77636,7 @@ _dbg_dsnap = ((_dbg_dg.get("debug") or {}).get("payload_snapshots") or [{}])[0].
 R.check(
     "DBG-1 Download diagnostics carries the bundle through its own redaction: a name "
     "and a coordinate are redacted inside a payload snapshot",
-    _dbg_dg.get("debug", {}).get("schema") == "hpo-debug/1"
+    _dbg_dg.get("debug", {}).get("schema") == "hpo-debug/2"
     and _dbg_dsnap.get("name") == _DBG_REDACTED
     and _dbg_dsnap.get("solar_diagnostics") == {"latitude": _DBG_REDACTED, "longitude": _DBG_REDACTED},
     str(_dbg_dsnap)[:300],
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 6149b1e08e..d1936bd662 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.1.13
+# claims-for: 10.1.14
 #
-# v10.1.13: Checked actuator writes and live-input freshness. The stamp empties the list; the
+# v10.1.14: Minute readings in the debug collection. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index ace9442bb4..e25ad62711 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,9 +62,9 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.1.13
+# claims-for: 10.1.14
 #
-# v10.1.13: Checked actuator writes and live-input freshness. The stamp empties the list; the
+# v10.1.14: Minute readings in the debug collection. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 config_flow # R11-OWNER-FAULT-HOLD (#3872): the pump-entities page gains the fault_hold option (a BooleanSelector, default on) beside the Fault alarm entity, so the seed, the seeded render and the plain render each gain the key; all three moved leaves are "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture stores the option, so every other fixture is byte-identical to the merge base (env_drift.py --all, one environment), which is the null.
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index e813a2b26f..057ee0a418 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -15,6 +15,8 @@ from types import SimpleNamespace
 from unittest import mock
 
 import asyncio
+import contextlib
+import dataclasses
 import logging
 import math
 import sys
@@ -41,6 +43,8 @@ from heatpump_optimizer import arbiter_record, topology
 from heatpump_optimizer import grid_fee as grid_fee_mod
 from heatpump_optimizer import price_model as price_model_mod
 from heatpump_optimizer import tariff as tariff_mod
+from heatpump_optimizer import sysid as sysid_mod
+from heatpump_optimizer.mixing_valve import THROTTLING_MODES as _sidA2_THROTTLING
 from heatpump_optimizer.wood_fuel import wood_slots_to_kw
 from homeassistant.util import dt as dt_util
 from dataclasses import replace
@@ -1753,6 +1757,1440 @@ def _hold_hour_pins() -> dict[str, bool]:
     }
 
 
+# --------------------------------------------------------------------------
+# R11-SEAM-cycle-reporting-p2: the D3 wave's surviving mutants of
+# coordinator.py's cycle and reporting seam (#3755, ADR-011). Each pin drives
+# the production symbol at the input the judge's probe moved on and asserts
+# the outcome; none restates the production expression.
+
+
+def _crp_safe(fn):
+    """A pin's verdict, with the root logger held quiet: a raise is a failed
+    pin, and the failures these drive on purpose are not the run's to print."""
+    logging.disable(logging.CRITICAL)
+    try:
+        return bool(fn())
+    except Exception:
+        return False
+    finally:
+        logging.disable(logging.NOTSET)
+
+
+def _crp_mod():
+    from heatpump_optimizer import coordinator
+    return coordinator
+
+
+def _crp_coord(states=None, **extra):
+    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
+           "indoor_temp_entity": "sensor.indoor",
+           "outdoor_temp_entity": "sensor.outdoor", **extra}
+    return _crp_mod().HeatPumpOptimizerCoordinator(
+        FakeHass(dict(states or {})), FakeEntry(data=cfg))
+
+
+def _crp_pin_fafb0d2c():
+    """The solve_failures repair issue is raised at the third failed solve."""
+    co = _crp_mod()
+    coord = _crp_coord()
+    raised_at = []
+    with mock.patch.object(
+            co, "_create_issue",
+            lambda *a, **k: raised_at.append(coord._solve_failures)):
+        for _ in range(8):
+            co._note_solve_failure(coord, RuntimeError("pin"))
+    return raised_at == [3]
+
+
+def _crp_fallbacks(broken, cycles=10):
+    """(in-process solves, cycles carried, what ended the run) of
+    ``_await_optimize`` over a worker that is unusable every cycle."""
+    co = _crp_mod()
+    hass = FakeHass({})
+    solves = []
+
+    async def unusable(*a, **k):
+        raise co.ProcessWorkerUnavailable("pin: worker unusable")
+
+    async def healthy(*a, **k):
+        return "worker-plan"
+
+    async def run():
+        n = 0
+        for _ in range(cycles):
+            try:
+                await co._await_optimize(hass, object(), object())
+            except Exception as err:
+                return n, type(err).__name__
+            n += 1
+        return n, None
+
+    with mock.patch.object(co, "_await_process", unusable if broken else healthy), \
+            mock.patch.object(co, "optimize_in_process",
+                              lambda *a: solves.append(1) or "inproc-plan"):
+        carried, ended = asyncio.run(run())
+    return len(solves), carried, ended
+
+
+def _crp_pin_676e8bfb():
+    """Three in-process fallbacks, then the solve is skipped; a healthy
+    worker never falls back."""
+    return (_crp_fallbacks(True) == (3, 3, "UpdateFailed")
+            and _crp_fallbacks(False) == (0, 10, None))
+
+
+def _crp_pin_b028ad9d():
+    """A previous plan is handed to the fresh optimizer; a cold start is not."""
+    co = _crp_mod()
+    plan = SimpleNamespace(power_schedule=[0.5, 1.5, 2.5, 0.0])
+    warm = co._warm_seeded(SimpleNamespace(_optimization_result=plan), SimpleNamespace())
+    cold = co._warm_seeded(SimpleNamespace(_optimization_result=None), SimpleNamespace())
+    seeded = getattr(warm, "_prev_shipped_plan", None)
+    return (seeded is not None and [float(v) for v in seeded] == [0.5, 1.5, 2.5, 0.0]
+            and not hasattr(cold, "_prev_shipped_plan"))
+
+
+def _crp_manual_coord(with_override):
+    from heatpump_optimizer import const, manual_plan
+    hass = FakeHass()
+    hass.states.set("sensor.indoor", FakeState("21.4"))
+    hass.states.set("sensor.outdoor", FakeState("-3.0"))
+    coord = _crp_mod().HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
+        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
+        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
+        const.CONF_DHW_TANK_VOLUME: 180.0}))
+    asyncio.run(coord._update_current_state())
+    if with_override:
+        now = dt_util.now()
+        coord._manual_override = manual_plan.build_override(
+            dhw_slots=[{"start": (now + timedelta(hours=1)).isoformat(),
+                        "end": (now + timedelta(hours=3)).isoformat()}],
+            space_slots=None, expires_at=now + timedelta(hours=12), now=now)
+    return coord
+
+
+def _crp_pin_ac6bedc7():
+    """An active manual override is published as ``manual_plan``; none is not."""
+    held = _crp_manual_coord(True)._build_data_dict()
+    free = _crp_manual_coord(False)._build_data_dict()
+    return bool(held.get("manual_plan")) and "manual_plan" not in free
+
+
+def _crp_plan_views(n, **kw):
+    from heatpump_optimizer.optimizer import OptimizationResult
+    t0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)
+    base = dict(
+        power_schedule=[1.0] * n, room_temp_trajectory=[21.0] * (n + 1),
+        slab_temp_trajectory=[22.0] * (n + 1),
+        timestamps=[t0 + timedelta(minutes=15 * i) for i in range(n)],
+        prices=[1.0 + 0.1 * i for i in range(n)],
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0,
+        savings_percentage=0.0, optimal_setpoints=[21.0] * n, status="optimal",
+        outdoor_temps=[-2.0] * n, dhw_power_schedule=[0.0] * n,
+        dhw_temp_trajectory=[50.0] * (n + 1),
+    )
+    base.update(kw)
+    me = SimpleNamespace(
+        _opt_config=SimpleNamespace(dt_hours=0.25),
+        _thermal_params=ThermalParameters(),
+        _dhw_confidence_band=lambda temps, dt: ([None] * len(temps), [None] * len(temps)))
+    return _crp_mod().HeatPumpOptimizerCoordinator._build_plan_views(
+        me, OptimizationResult(**base))
+
+
+def _crp_pin_4498461f():
+    """An adopted valve hold schedule is published with the space plan."""
+    held = _crp_plan_views(4, valve_target_schedule=[38.04, 40.0, 41.26, 39.0])
+    free = _crp_plan_views(4)
+    return (held["space_plan"].get("valve_target_schedule") == [38.0, 40.0, 41.3, 39.0]
+            and "valve_target_schedule" not in free["space_plan"])
+
+
+def _crp_pin_3304e65b():
+    """A result with no step publishes two empty plans, not populated-empty ones."""
+    return _crp_plan_views(0) == {"space_plan": {}, "dhw_plan": {}}
+
+
+def _crp_contract(kwh=10.0, sek=12.0, fee=3.0, mean=1.5, fixed=None):
+    coord = _crp_coord(**({"contract_fixed_price": fixed} if fixed is not None else {}))
+    now = dt_util.now()
+    coord._ledger.add(now, "spot", kwh=kwh, sek=sek)
+    if fee:
+        coord._ledger.add(now, "grid_fee", kwh=kwh, sek=fee)
+    if mean is not None:
+        coord._ledger.observe_meta_mean(now, "spot_price", mean)
+    return coord._contract_comparison()
+
+
+def _crp_pin_6aeb83e5():
+    """A booked grid-fee line is carried by the contract comparison."""
+    return (_crp_contract().get("grid_fee_sek") == 3.0
+            and "grid_fee_sek" not in _crp_contract(fee=0.0))
+
+
+def _crp_pin_d06a2d8e():
+    """A recorded spot mean prices the monthly-average contract and can win."""
+    out = _crp_contract()
+    won = _crp_contract(mean=1.0, fixed=1.4)
+    none = _crp_contract(mean=None)
+    return (out.get("monthly_avg_spot_sek") == 15.0
+            and out.get("load_profile_value_per_kwh") == 0.3
+            and won.get("cheapest") == "monthly_avg_spot"
+            and "monthly_avg_spot_sek" not in none)
+
+
+def _crp_sweep(dmin=None, flat_kw=None):
+    """The DHW setpoint sweep of an entry whose every demand window has
+    learned a zero-kWh heaviest draw: (recommended, meets per candidate,
+    cost per candidate). ``flat_kw`` holds every candidate's electrical
+    draw at one figure, so every candidate costs the same."""
+    from heatpump_optimizer.dhw_draws import labels_for
+    extra = {"dhw_enabled": True}
+    if dmin is not None:
+        extra.update(dhw_min_temperature=dmin, dhw_setpoint=60.0)
+    coord = _crp_coord(**extra)
+    coord._prices = [{"total": 1.0, "start": "x"}] * 24
+    for label in labels_for(coord._ctx._thermal_params.dhw_demand_windows):
+        coord._dhw_learner.draw_stats.reservoirs[label] = [0.0] * 20
+    if flat_kw is None:
+        out = coord._dhw_setpoint_sweep(None)
+    else:
+        with mock.patch.object(_crp_mod(), "power_for_heat_per_cop_kw",
+                               lambda *a, **k: flat_kw):
+            out = coord._dhw_setpoint_sweep(1.0)
+    return (out["recommended_setpoint"],
+            tuple(c["meets_heaviest_window"] for c in out["candidates"]),
+            tuple(c["cost_per_day"] for c in out["candidates"]))
+
+
+def _crp_pin_faf82299():
+    """A candidate below the tank minimum has no usable energy, not negative
+    energy: against a zero heaviest window it still meets."""
+    rec, meets, _ = _crp_sweep(55.0)
+    return rec == 48 and all(meets)
+
+
+def _crp_pin_feed2751():
+    """A candidate whose usable energy equals the heaviest window meets it."""
+    rec, meets, _ = _crp_sweep(48.0)
+    return rec == 48 and meets[0] is True
+
+
+def _crp_pin_29bad645():
+    """A cost tie stays with the cooler setpoint."""
+    rec, meets, costs = _crp_sweep(None, flat_kw=0.5)
+    return all(meets) and set(costs) == {0.5} and rec == 48
+
+
+def _crp_pin_d8101520():
+    """A capacity tariff with no peak and no fuse offers no headroom figure
+    in a month it does not bill, and 0 kW in one it does."""
+    co = _crp_mod()
+    coord = _crp_coord(peak_tariff_enabled=True, peak_tariff_price_per_kw=50.0,
+                       peak_tariff_months="Nov-Mar")
+
+    def at(when):
+        with mock.patch.object(co.dt_util, "now", lambda *a, **k: when):
+            return coord._power_headroom()
+
+    off = at(datetime(2026, 7, 15, 12, tzinfo=timezone.utc))
+    on = at(datetime(2026, 1, 15, 12, tzinfo=timezone.utc))
+    return (not off.get("available") and bool(on.get("available"))
+            and on.get("limit_kw") == 0.0)
+
+
+def _crp_thermal_view(two_tank):
+    coord = _crp_coord({"sensor.indoor": FakeState("21.0"),
+                        "sensor.outdoor": FakeState("-5.0")})
+    coord._current_state.wood_tank_temperature = 55.0
+    with mock.patch.object(ThermalParameters, "two_tank_modelled",
+                           new_callable=mock.PropertyMock, return_value=two_tank):
+        return coord._thermal_view()
+
+
+def _crp_pin_205660ee():
+    """A two-tank install publishes its wood-tank keys; any other does not."""
+    two, one = _crp_thermal_view(True), _crp_thermal_view(False)
+    return (two.get("two_tank_modelled") is True
+            and two.get("wood_tank_temperature") == 55.0
+            and "two_tank_modelled" not in one
+            and "wood_tank_temperature" not in one)
+
+
+def _crp_ledger_lines(actual_kw):
+    """The ledger lines one settled quarter-hour books through
+    ``_accumulate_energy``, and the saves it schedules."""
+    coord = _crp_coord()
+    saves = []
+    coord._schedule_ledger_save = lambda: saves.append(1)
+    when = dt_util.now().replace(day=15, hour=12, minute=0, second=0, microsecond=0)
+    pending = {"when": when, "price": 1.5, "spot_price": 1.0, "power": 0.0,
+               "dhw_power": 0.0, "space_reason": "cheap", "dhw_reason": "idle"}
+    coord._accumulate_energy(SimpleNamespace(actual_power_kw=actual_kw), 0.25, pending)
+    months = coord._ledger.as_dict()["months"]
+    lines = sorted(k for m in months.values() for k in m.get("lines", {}))
+    return lines, len(saves)
+
+
+def _crp_pin_ab918806():
+    """An interval that used no energy books no ledger line, and still saves."""
+    return (_crp_ledger_lines(0.0) == ([], 1)
+            and "spot" in _crp_ledger_lines(2.0)[0])
+
+
+def _crp_caps(p_max, heat_kw, outdoor=-3.0):
+    """``_capacity_caps`` over two steps, one learned envelope bucket of
+    ``heat_kw`` and a COP held at 1."""
+    from heatpump_optimizer import const
+    params = ThermalParameters.from_config({const.CONF_HEAT_PUMP_MAX_POWER: p_max})
+    me = SimpleNamespace(
+        _config=SimpleNamespace(capacity_curve_enabled=True), _thermal_params=params,
+        _thermal_model=SimpleNamespace(params=params, compute_cop=lambda o, humidity=None: 1.0),
+        _capacity_envelope={int(np.floor(outdoor / 3.0)): [heat_kw, const.CAPACITY_MIN_SAMPLES]})
+    out = _crp_mod().HeatPumpOptimizerCoordinator._capacity_caps(
+        me, np.array([outdoor, outdoor]))
+    return None if out is None else [float(v) for v in out]
+
+
+def _crp_pin_79db73ec():
+    """A 0.1 kW nameplate is too small to cap; just above it the curve caps."""
+    return _crp_caps(0.1, 0.02) is None and _crp_caps(0.1001, 0.02) is not None
+
+
+def _crp_pin_9c82d861():
+    """A learned capacity exactly 1e-9 kW under nameplate caps nothing;
+    one clearly under it does."""
+    return _crp_caps(1.0, 1.0 - 1e-9) is None and _crp_caps(1.0, 0.8) == [0.8, 0.8]
+
+
+class _CrpOwner:
+    """A bare owner (hashable: driving_grade keys its drivers by owner)."""
+
+
+def _crp_close_day(book, prior=40.0):
+    me = _CrpOwner()
+    me._score_day, me._operation_score = dict(book), prior
+    me._schedule_ledger_save = lambda: None
+    _crp_mod().HeatPumpOptimizerCoordinator._close_score_day(me)
+    return me._operation_score, me._score_day
+
+
+def _crp_day(kwh=5.0, mean=1.0, hours=2.0):
+    return {"day": "2026-01-10", "kwh": kwh, "sek": kwh * 0.8 * mean,
+            "spot_sum": mean * hours, "spot_h": hours}
+
+
+def _crp_pin_134126ee():
+    """A day of exactly 0.2 kWh, and one of exactly one priced hour, is
+    scored; a day under either is skipped."""
+    return (_crp_close_day(_crp_day(kwh=0.2))[0] != 40.0
+            and _crp_close_day(_crp_day(hours=1.0))[0] != 40.0
+            and _crp_close_day(_crp_day(kwh=0.1))[0] == 40.0
+            and _crp_close_day(_crp_day(hours=0.5))[0] == 40.0)
+
+
+def _crp_pin_b7623a64():
+    """A day whose mean spot is exactly 0.01 is a free day: the score holds
+    and the streak starts; a day above it is scored."""
+    score, book = _crp_close_day(_crp_day(mean=0.01))
+    return (score == 40.0 and book.get("free_streak") == 1.0
+            and _crp_close_day(_crp_day(mean=0.02))[0] != 40.0)
+
+
+def _crp_fuse(answer, prior=None, echo=True, amps=25):
+    """One ``_maybe_run_fuse_advisor`` pass over a what-if that answers
+    ``answer``: (the advisor record, calls made)."""
+    from heatpump_optimizer.const import CONF_MAIN_FUSE_A, CONF_MAIN_FUSE_PHASES
+    from heatpump_optimizer.entry_config import EntryConfig
+    co = _crp_mod()
+    cls = co.HeatPumpOptimizerCoordinator
+    cfg = EntryConfig.from_mapping({CONF_MAIN_FUSE_A: amps, CONF_MAIN_FUSE_PHASES: 3})
+    calls = []
+
+    async def simulate(overrides, limited=True, base=None, steady=False):
+        calls.append(dict(overrides))
+        out = dict(answer)
+        if echo:
+            out["overrides"] = {"power_cap_kw": overrides["power_cap_kw"]}
+        return out
+
+    me = _CrpOwner()  # weak-referenceable: the solve gate is keyed on its owner
+    me.__dict__.update(
+        hass=FakeHass({}), _config=cfg, effective_config=cfg, _ledger_store=None,
+        _fuse_advisor_at=None, _fuse_advisor=dict(prior or {}),
+        _pump_signals=SimpleNamespace(space_blocked=False, dhw_blocked=False, mode=None),
+        _baseline_house_load=lambda n: np.full(n, 0.5), async_simulate=simulate)
+    me._fuse_kw = lambda: cls._fuse_kw(me)
+
+    async def nothing_stored(_store):
+        return None
+
+    now = datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc)
+    with mock.patch.object(co.dt_util, "now", lambda: now), \
+            mock.patch.object(co, "_stored_fuse_advisor", nothing_stored):
+        asyncio.run(cls._maybe_run_fuse_advisor(me, SimpleNamespace()))
+    return me._fuse_advisor, len(calls)
+
+
+def _crp_fuse_answer(breach, base=None, sim=None):
+    return {"power_cap_breach_c": breach, "baseline_min_room_temperature": base,
+            "min_room_temperature": sim, "projected_peak_kw": 9.0,
+            "cost_delta_sek_steady": 1.0}
+
+
+def _crp_pin_ceee2440():
+    """A failed what-if on a fresh advisor records the error; on an advisor
+    that holds a verdict it keeps the verdict."""
+    fresh, n = _crp_fuse({"error": "solver_failed"})
+    verdict = {"month": "2026-06", "candidate_kw": 13.8, "feasible": True}
+    kept, _ = _crp_fuse({"error": "x"}, prior=verdict)
+    return (n == 1 and fresh.get("error") == "solver_failed"
+            and fresh.get("month") == "2026-07" and "candidate_fuse_a" in fresh
+            and kept == verdict)
+
+
+def _crp_pin_341d807c():
+    """A 0.05 K comfort shortfall is still a feasible smaller fuse; a
+    larger one is not."""
+    tie, n = _crp_fuse(_crp_fuse_answer(0.05))
+    over, _ = _crp_fuse(_crp_fuse_answer(0.06))
+    return n == 1 and tie.get("feasible") is True and over.get("feasible") is False
+
+
+def _crp_valve_ratio(totals):
+    from heatpump_optimizer import mixing_valve
+    mode = sorted(mixing_valve.THROTTLING_MODES)[0]
+    me = SimpleNamespace(
+        _thermal_params=ThermalParameters(mixing_valve_mode=mode),
+        _opt_config=SimpleNamespace(min_temp=20.0, max_temp=23.0),
+        _prices=[{"total": t} for t in totals])
+    view = _crp_mod().HeatPumpOptimizerCoordinator._mixing_valve_view(me)
+    return view["valve_target_recommendation"]["price_ratio"]
+
+
+def _crp_pin_d5ce59f9():
+    """A zero or missing price total is no price: the valve ratio is the
+    cheapest over the dearest of the positive ones."""
+    return (_crp_valve_ratio([0.0, 0.1, 0.2]) == 0.5
+            and _crp_valve_ratio([None, 1.0, 1.0]) == 1.0
+            and _crp_valve_ratio([0.0, 0.2]) is None)
+
+
+def _crp_narrative_kwh(step):
+    plan = SimpleNamespace(
+        timestamps=["t0", "t1", "t2", "t3"], prices=[1.0, 2.0, 1.0, 2.0],
+        power_schedule=[3.0, 3.0, 0.0, 0.0],
+        space_reasons=["cheap_hour", "cheap_hour", "", ""],
+        dhw_power_schedule=[0.0, 0.0, 6.0, 0.0], dhw_reasons=["", "", "dhw_reheat", ""])
+    me = SimpleNamespace(
+        _optimization_result=plan, _opt_config=SimpleNamespace(time_step_minutes=step),
+        hass=SimpleNamespace(config=SimpleNamespace(language="en")), currency="SEK")
+    out = _crp_mod().HeatPumpOptimizerCoordinator._narrative_view(me)
+    return round(sum(float(i.get("kwh", 0.0)) for i in out["items"]), 6)
+
+
+def _crp_pin_7398de95():
+    """A step under one minute is narrated as a one-minute step."""
+    one = _crp_narrative_kwh(1.0)
+    return one > 0.0 and _crp_narrative_kwh(0.5) == one and _crp_narrative_kwh(0.0) == one
+
+
+class _CrpInfo(logging.Handler):
+    def __init__(self):
+        super().__init__(logging.DEBUG)
+        self.infos = []
+
+    def emit(self, record):
+        if record.levelno == logging.INFO:
+            self.infos.append(record.getMessage())
+
+
+def _crp_diagnose_infos(report):
+    """The INFO lines ``async_diagnose_interval`` logs when the worker
+    answers ``report``."""
+    co = _crp_mod()
+    coord = _crp_coord()
+
+    async def answer(hass, fn, *args):
+        return report
+
+    logger = logging.getLogger(co.__name__)
+    handler, level = _CrpInfo(), logger.level
+    logger.addHandler(handler)
+    logger.setLevel(logging.DEBUG)
+    logging.disable(logging.NOTSET)
+    try:
+        with mock.patch.object(co, "_await_process", answer), \
+                mock.patch.object(co, "_store_diagnosis", lambda coord, rep: None):
+            out = asyncio.run(coord.async_diagnose_interval())
+    finally:
+        logging.disable(logging.CRITICAL)
+        logger.removeHandler(handler)
+        logger.setLevel(level)
+    return [m for m in handler.infos if "No settled interval" in m], out
+
+
+def _crp_pin_65175bb2():
+    """With no settled interval the service says so once, at INFO; with a
+    report it says nothing."""
+    report = SimpleNamespace(verdict="ok")
+    said, out = _crp_diagnose_infos(None)
+    return len(said) == 1 and out is None and _crp_diagnose_infos(report) == ([], report)
+
+
+def _cycle_reporting_pins() -> dict[str, bool]:
+    return {
+        "fafb0d2c solve_failures issue at the third failed solve": _crp_safe(_crp_pin_fafb0d2c),
+        "676e8bfb three in-process fallbacks before the skip": _crp_safe(_crp_pin_676e8bfb),
+        "b028ad9d previous plan seeds the fresh optimizer": _crp_safe(_crp_pin_b028ad9d),
+        "ac6bedc7 active override publishes manual_plan": _crp_safe(_crp_pin_ac6bedc7),
+        "4498461f valve hold schedule in the space plan": _crp_safe(_crp_pin_4498461f),
+        "6aeb83e5 grid fee in the contract comparison": _crp_safe(_crp_pin_6aeb83e5),
+        "d06a2d8e monthly-average contract priced and ranked": _crp_safe(_crp_pin_d06a2d8e),
+        "faf82299 candidate below tank minimum has zero usable energy": _crp_safe(_crp_pin_faf82299),
+        "feed2751 usable energy equal to heaviest window meets": _crp_safe(_crp_pin_feed2751),
+        "d8101520 no headroom figure off-season": _crp_safe(_crp_pin_d8101520),
+        "205660ee two-tank keys in the thermal view": _crp_safe(_crp_pin_205660ee),
+        "ab918806 zero-energy interval books no ledger line": _crp_safe(_crp_pin_ab918806),
+        "3304e65b zero-step result publishes empty plans": _crp_safe(_crp_pin_3304e65b),
+        "79db73ec 0.1 kW nameplate is not capped": _crp_safe(_crp_pin_79db73ec),
+        "9c82d861 capacity 1e-9 kW under nameplate caps nothing": _crp_safe(_crp_pin_9c82d861),
+        "134126ee 0.2 kWh and one priced hour are scored": _crp_safe(_crp_pin_134126ee),
+        "b7623a64 mean spot 0.01 is a free day": _crp_safe(_crp_pin_b7623a64),
+        "29bad645 sweep cost tie keeps the cooler setpoint": _crp_safe(_crp_pin_29bad645),
+        "ceee2440 failed what-if on a fresh fuse advisor records the error": _crp_safe(_crp_pin_ceee2440),
+        "341d807c 0.05 K shortfall is a feasible fuse": _crp_safe(_crp_pin_341d807c),
+        "d5ce59f9 zero price total is outside the valve ratio": _crp_safe(_crp_pin_d5ce59f9),
+        "7398de95 sub-minute step narrated at one minute": _crp_safe(_crp_pin_7398de95),
+        "65175bb2 no settled interval logs one INFO": _crp_safe(_crp_pin_65175bb2),
+    }
+
+
+# --- R11-D3-PINS-sysid, part A1
+# Survivor pins for sysid.py, part A1 (D3 wave, boxes D3-g32/g37/g39). Tests only.
+
+
+# The #1308 first-order plant of tests/features.py:_drift_drive (the one-state fit path).
+_sidA1_UA, _sidA1_C, _sidA1_G, _sidA1_TOUT, _sidA1_BASE, _sidA1_COP = 0.20, 10.0, 0.30, 2.0, 20.5, 3.0
+_sidA1_NOW = datetime(2026, 4, 10, 23, 0, tzinfo=timezone.utc)
+_sidA1_ROOMS = np.full(20, 20.0)
+
+
+def _sidA1_first_order(seed, sigma_c=0.02, cadence_min=30):
+    """The production arm/step protocol on a first-order plant; returns sid.result."""
+    rng = np.random.default_rng(seed)
+    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(
+        settle_hours=1.0, step_hours=2.0, relax_hours=2.0, max_excursion_c=0.8,
+        gains_prior_kw=_sidA1_G, thermal_mass_prior=_sidA1_C))
+    if not sid.arm(now=_sidA1_NOW, plant=None):
+        return None
+    cad = timedelta(minutes=cadence_min)
+    k = _sidA1_UA / _sidA1_C
+    temp_true = measured = _sidA1_BASE
+    now = _sidA1_NOW
+    while now < _sidA1_NOW + timedelta(hours=6) and sid.active:
+        override = sid.step(now=now, room_temp=measured, outdoor_temp=_sidA1_TOUT, price=0.2,
+                            price_horizon=np.full(96, 0.4), learner_samples=0, max_power_kw=5.0,
+                            cop=_sidA1_COP, plan_power_kw=0.0)
+        q = override * _sidA1_COP if override else 0.0
+        t_ss = _sidA1_TOUT + (q + _sidA1_G) / _sidA1_UA
+        temp_true = t_ss + (temp_true - t_ss) * np.exp(-k * cadence_min / 60.0)
+        measured = temp_true + (rng.normal(0.0, sigma_c) if sigma_c else 0.0)
+        now += cad
+    return sid.result
+
+
+def _sidA1_slab_outcome(ua, room_cap, gains):
+    """_slab_outcome on a converged point (log UA, log C_r, G), slab pair (8, 0.5)."""
+    s = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
+    x = np.array([np.log(ua), np.log(room_cap), gains])
+    path_error = lambda v: np.linspace(-0.01, 0.01, _sidA1_ROOMS.size) * (1.0 + v[0] ** 2) + 1e-3 * v[2]  # noqa: E731
+    return s._slab_outcome(x, _sidA1_ROOMS, path_error, 8.0, 0.5, lambda a, b: path_error)
+
+
+def _sidA1_one_state_halfwidth():
+    # b4f7503c / f6016f6a: seed-1000 completed one-state fit (four-column main path) publishes
+    # ua_profile_halfwidth 0.3196; under either mutant the fallback covariance gives 0.1420
+    # (move 0.18, 55 %); tolerance 1e-3 relative.
+    r = _sidA1_first_order(1000)
+    if r is None or not r.completed or r.ua_profile_halfwidth is None:
+        return False
+    return abs(r.ua_profile_halfwidth - 0.31963411254337787) <= 1e-3 * 0.31963411254337787
+
+
+def _sidA1_slab_refusal_returned():
+    # 4a189db9: an implausible converged slab fit is refused by name, never published completed.
+    a = _sidA1_slab_outcome(0.2, 4.0, 2.5)
+    b = _sidA1_slab_outcome(0.005, 4.0, 0.4)
+    return (a.completed is False and a.reason == "fitted gains outside plausible bounds"
+            and a.internal_gains_kw is None
+            and b.completed is False and b.reason == "fitted parameters outside plausible bounds"
+            and b.heat_loss_kw_per_c is None)
+
+
+def _sidA1_slab_gains_clipped():
+    # 80cb9a81: a fitted intercept of -0.3 kW (inside the refusal band) is published clipped to 0.0.
+    r = _sidA1_slab_outcome(0.2, 4.0, -0.3)
+    return r.completed is True and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+def _sidA1_sizer_bisects():
+    # 0d5a6ef5: the D2-s4-02 cell (UA 0.20, C 8, G 0.3; 6 kW, COP 3, 21 -> 2 C) sizes 4.353515625 kW
+    # by bisection; with the branch off the grid restart gives 4.3125 (move 0.041); tolerance 1e-6 kW.
+    s = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
+    q = s._size_step_power(6.0, 3.0, 21.0, 2.0, sysid_mod.HousePlant(ua=0.20, capacity=8.0, gains=0.3))
+    return q is not None and abs(float(q) - 4.353515625) <= 1e-6
+
+
+def _sidA1_fast_mode_admitted():
+    # 88732fcb: tau_fast 0.25 h (c_r = c_s = 1, k_s = 2) against the default 1 h shortest phase is
+    # admitted to the one-state fit; at 6 taus it would be refused as too slow.
+    return sysid_mod.slab_mode_one_state_identifiability(1.0, 1.0, 2.0, sysid_mod.SysIdConfig()) == (True, "ok")
+
+
+def _sidA1_tau_fast_k_s_bound():
+    # 55948495: k_s exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 1.2e9 h).
+    return sysid_mod.slab_mode_tau_fast(2.0, 3.0, 1e-9) == 0.0
+
+
+def _sidA1_tau_fast_c_r_bound():
+    # cb38833c: c_r exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 2e-9 h).
+    return sysid_mod.slab_mode_tau_fast(1e-9, 3.0, 0.5) == 0.0
+
+
+def _sidA1_tau_fast_c_s_bound():
+    # fa6fdd76: c_s exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 2e-9 h).
+    return sysid_mod.slab_mode_tau_fast(3.0, 1e-9, 0.5) == 0.0
+
+
+def _sidA1_pins() -> dict[str, bool]:
+    return {
+        "4a189db9 slab fit refusal is returned (D3-wave-4a189db92053760e)": _money_safe(_sidA1_slab_refusal_returned),
+        "b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d)": _money_safe(_sidA1_one_state_halfwidth),
+        "f6016f6a one-state UA half-width covariance branch (D3-wave-f6016f6adb9683a8)": _money_safe(_sidA1_one_state_halfwidth),
+        "80cb9a81 slab fit gains clipped to 0 (D3-wave-80cb9a8152f72e57)": _money_safe(_sidA1_slab_gains_clipped),
+        "0d5a6ef5 sizer bisection step (D3-wave-0d5a6ef5041b90f9)": _money_safe(_sidA1_sizer_bisects),
+        "88732fcb fast slab mode admitted at 3 taus (D3-wave-88732fcb7c604858)": _money_safe(_sidA1_fast_mode_admitted),
+        "55948495 tau_fast k_s floor (D3-wave-559484953b5cdd5d)": _money_safe(_sidA1_tau_fast_k_s_bound),
+        "cb38833c tau_fast c_r floor (D3-wave-cb38833c854f6257)": _money_safe(_sidA1_tau_fast_c_r_bound),
+        "fa6fdd76 tau_fast c_s floor (D3-wave-fa6fdd76e6fa619d)": _money_safe(_sidA1_tau_fast_c_s_bound),
+    }
+
+
+# --- R11-D3-PINS-sysid, part A2
+# Survivor pins, part A2: sysid.py _slab_refusal, _slab_series, _valve_regulates,
+# adoption_decision, slab_mode_identifiability, slab_mode_one_state_identifiability.
+
+
+_sidA2_GAINS = 0.3
+_sidA2_ONE_STATE_UNSET = "slab constants not configured; the one-state fit cannot be interpreted on this plant"
+_sidA2_TWO_STATE_UNSET = "slab constants not configured; the two-state slab fit cannot be seeded on this plant"
+_sidA2_NO_BASE_U = "no configured heat-loss coefficient to scale"
+_sidA2_OUT_OF_BAND = "fitted parameters outside plausible bounds"
+
+
+def _sidA2_refusal(ua, room_cap, slab_mass=0.0):
+    return sysid_mod._slab_refusal(ua, room_cap, _sidA2_GAINS, slab_mass)
+
+
+def _sidA2_one_state(c_r, c_s, k_s, settle, step, relax):
+    cfg = sysid_mod.SysIdConfig(settle_hours=settle, step_hours=step, relax_hours=relax)
+    return sysid_mod.slab_mode_one_state_identifiability(c_r, c_s, k_s, cfg)
+
+
+# --- c1ce480d (medium): the tau/UA plausibility band refuses out-of-band fits
+def _sidA2_c1ce480d():
+    # tau = 250/0.5 = 500 h, tau = 0.05 h, ua = 6 kW/K: each refused by the band alone.
+    for ua, rc in ((0.5, 250.0), (1.0, 0.05), (6.0, 60.0)):
+        r = _sidA2_refusal(ua, rc)
+        if r is None or r.completed or r.reason != _sidA2_OUT_OF_BAND:
+            return False
+    return _sidA2_refusal(0.5, 5.0) is None  # in band: accepted
+
+
+# --- 6f546669 (medium): the settle band is the SHORTEST phase, not settle_hours
+def _sidA2_6f546669():
+    # c_r=c_s=k_s=1 -> tau_fast 0.5 h, needs 1.5 h; shortest phase 1 h -> refused.
+    for s, st, r in ((3.0, 1.0, 2.0), (2.0, 2.0, 1.0)):
+        ok, why = _sidA2_one_state(1.0, 1.0, 1.0, s, st, r)
+        if ok or not why.startswith("slab mode too slow"):
+            return False
+    return True
+
+
+# --- d8e588be: tau == 0.1 h exactly is inside the band
+def _sidA2_d8e588be():
+    return _sidA2_refusal(1.0, 0.1) is None and _sidA2_refusal(2.0, 0.1, 0.1) is None
+
+
+# --- e7edbe5b: ua == 0.01 kW/K exactly is inside the band (tau 10 h)
+def _sidA2_e7edbe5b():
+    return _sidA2_refusal(0.01, 0.1) is None
+
+
+# --- a1ba3ad7: exactly five intervals (six rows) is enough for the series
+def _sidA2_a1ba3ad7():
+    t0 = datetime(2026, 1, 10, 23, 0, tzinfo=timezone.utc)
+    rows = [
+        sysid_mod.SysIdSample(
+            when=t0 + timedelta(minutes=30 * i), room_temp=21.0 + 0.05 * i,
+            outdoor_temp=0.0, power_kw=3.0, phase="step",
+        )
+        for i in range(6)
+    ]
+    series = sysid_mod._slab_series(rows)
+    return series is not None and len(series[3]) == 5
+
+
+# --- 56294c22: a held tank at flow - 0.01 exactly counts as regulating
+def _sidA2_56294c22():
+    mode = sorted(_sidA2_THROTTLING)[0]
+    plant = dataclasses.replace(ThermalParameters(), mixing_valve_mode=mode, mixing_valve_target=21.0)
+    outdoor = 0.0
+    flow = ThermalModel(plant).flow_target_for_indoor(plant.mixing_valve_target, outdoor)
+    real = sysid_mod._held_state
+    # the tie needs the tank to the bit, so the held state is supplied
+    sysid_mod._held_state = lambda model, o, out: SimpleNamespace(buffer_tank_temperature=flow - 0.01)
+    try:
+        return sysid_mod._valve_regulates(plant, 20.5, outdoor) is True
+    finally:
+        sysid_mod._held_state = real
+
+
+def _sidA2_adopt(**kw):
+    res = sysid_mod.SysIdResult(
+        completed=True, ua_profile_halfwidth=0.01, heat_loss_kw_per_c=0.5, reason="ok"
+    )
+    return sysid_mod.adoption_decision(res, dataclasses.replace(ThermalParameters(), **kw))
+
+
+# --- 6c7eefdf: a base UA of exactly 1e-6 is "no configured coefficient"
+def _sidA2_6c7eefdf():
+    for kw in (
+        dict(heat_loss_coefficient=1e-6),
+        dict(two_zone_enabled=True, upper_floor_heat_loss=5e-7, lower_floor_heat_loss=5e-7),
+    ):
+        d = _sidA2_adopt(**kw)
+        if d.admit or d.reason != _sidA2_NO_BASE_U:
+            return False
+    return _sidA2_adopt(heat_loss_coefficient=2e-6).admit  # null: just above admits
+
+
+# --- a6c42cff: slab_mode_identifiability refuses k_s == 1e-9 exactly
+def _sidA2_a6c42cff():
+    p = dataclasses.replace(
+        ThermalParameters(), room_thermal_mass=10.0, slab_thermal_mass=20.0, slab_heat_transfer=1e-9
+    )
+    if float(p.slab_heat_transfer) != 1e-9:
+        return False  # input not reached; constructor moved it
+    return sysid_mod.slab_mode_identifiability(p) == (False, _sidA2_TWO_STATE_UNSET)
+
+
+# --- 7c25d879: all phases 1e-9 h exactly -> band refused as unset
+def _sidA2_7c25d879():
+    return _sidA2_one_state(1e-3, 1e-3, 1e7, 1e-9, 1e-9, 1e-9) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- 907d1632: c_r == 1e-9 exactly refused as unset (default config)
+def _sidA2_907d1632():
+    cfg = sysid_mod.SysIdConfig()
+    return sysid_mod.slab_mode_one_state_identifiability(1e-9, 0.2, 1.0, cfg) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- d0f2d18b: c_s == 1e-9 exactly refused as unset (default config)
+def _sidA2_d0f2d18b():
+    cfg = sysid_mod.SysIdConfig()
+    return sysid_mod.slab_mode_one_state_identifiability(0.2, 1e-9, 1.0, cfg) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- 990cdd83: k_s == 1e-9 exactly refused as unset (default config)
+def _sidA2_990cdd83():
+    cfg = sysid_mod.SysIdConfig()
+    return sysid_mod.slab_mode_one_state_identifiability(2e-9, 2e-9, 1e-9, cfg) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- 4467ecd1: 3 tau_fast == shortest phase exactly (3.0 h) admits
+def _sidA2_4467ecd1():
+    # c_r=c_s=2, k_s=1 -> tau_fast 1.0 h; 3 tau_fast = 3.0 h, settle 3.0 h.
+    return _sidA2_one_state(2.0, 2.0, 1.0, 3.0, 4.0, 4.0) == (True, "ok")
+
+
+# --- d8e588be's and e7edbe5b's line, upper edges: tau == 200 h and ua == 5.0 kW/K
+# exactly are inside the band (the line's other two CMP_BOUND sites, one anchor)
+def _sidA2_upper_edges():
+    return _sidA2_refusal(1.0, 200.0) is None and _sidA2_refusal(5.0, 50.0) is None
+
+
+# --- a6c42cff's line, c_r and c_s: a room or slab mass of exactly 1e-9 is refused
+# as unset. ThermalParameters floors both at construction, so the value is
+# written to the attribute afterwards, which the class does not stop.
+def _sidA2_two_state_mass_floor(name):
+    p = dataclasses.replace(
+        ThermalParameters(), room_thermal_mass=10.0, slab_thermal_mass=20.0, slab_heat_transfer=1.0
+    )
+    if sysid_mod.slab_mode_identifiability(p) != (True, "ok"):
+        return False  # null: the same plant with both masses set is identifiable
+    setattr(p, name, 1e-9)
+    return sysid_mod.slab_mode_identifiability(p) == (False, _sidA2_TWO_STATE_UNSET)
+
+
+_sidA2_TABLE = (
+    ("c1ce480d _slab_refusal tau/UA band refuses (D3-wave-c1ce480d20083d83)", _sidA2_c1ce480d),
+    ("6f546669 one-state band is shortest phase (D3-wave-6f546669421ba07b)", _sidA2_6f546669),
+    ("d8e588be _slab_refusal tau 0.1 inclusive (D3-wave-d8e588be2e0aba89)", _sidA2_d8e588be),
+    ("e7edbe5b _slab_refusal ua 0.01 inclusive (D3-wave-e7edbe5bae5e180a)", _sidA2_e7edbe5b),
+    ("a1ba3ad7 _slab_series five intervals suffice (D3-wave-a1ba3ad7c4c53dd5)", _sidA2_a1ba3ad7),
+    ("56294c22 _valve_regulates tank tie regulates (D3-wave-56294c2224449394)", _sidA2_56294c22),
+    ("6c7eefdf adoption base UA 1e-6 refused (D3-wave-6c7eefdfaf64ea5a)", _sidA2_6c7eefdf),
+    ("a6c42cff two-state k_s 1e-9 refused (D3-wave-a6c42cff101ffc65)", _sidA2_a6c42cff),
+    ("7c25d879 one-state band 1e-9 refused (D3-wave-7c25d8795fa2d46c)", _sidA2_7c25d879),
+    ("907d1632 one-state c_r 1e-9 refused (D3-wave-907d16324ff11dda)", _sidA2_907d1632),
+    ("990cdd83 one-state k_s 1e-9 refused (D3-wave-990cdd83373504ad)", _sidA2_990cdd83),
+    ("d0f2d18b one-state c_s 1e-9 refused (D3-wave-d0f2d18b2b49232c)", _sidA2_d0f2d18b),
+    ("4467ecd1 one-state settle tie admits (D3-wave-4467ecd198f47483)", _sidA2_4467ecd1),
+    ("d8e588be/e7edbe5b line: _slab_refusal tau 200 and ua 5.0 inclusive", _sidA2_upper_edges),
+    ("a6c42cff line: two-state c_r 1e-9 refused", lambda: _sidA2_two_state_mass_floor("room_thermal_mass")),
+    ("a6c42cff line: two-state c_s 1e-9 refused", lambda: _sidA2_two_state_mass_floor("slab_thermal_mass")),
+)
+
+
+def _sidA2_pins() -> dict[str, bool]:
+    return {name: _money_safe(fn) for name, fn in _sidA2_TABLE}
+
+
+# --- R11-D3-PINS-sysid, part B
+# Survivor pins, part B: SystemIdentification._unadoptable and SystemIdentification.identify.
+#
+# Each pin drives the production method with its probe's discriminating input and asserts the
+# outcome the probe measured at the baseline (da9dee363d). Discrete outcomes throughout.
+
+
+_sidB_T0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
+
+
+# ---- _unadoptable helpers ------------------------------------------------------------------------
+def _sidB_unadopt(dt_h, hw=None):
+    """_unadoptable on two settle samples dt_h apart (the dst_checks recipe); hw stubs the declared
+    night's halfwidth when given, and the call count of that collaborator is returned too."""
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig())
+    sid.samples = [
+        s.SysIdSample(_sidB_T0, 20.0, -2.0, 0.0, s.PHASE_SETTLING),
+        s.SysIdSample(_sidB_T0 + timedelta(seconds=round(dt_h * 3600.0, 6)), 20.0, -2.0, 0.0,
+                      s.PHASE_SETTLING),
+    ]
+    sid._slab_pair, sid._slab_prior, sid._baseline_temp = (8.0, 0.5), (0.2, 6.0), 20.0
+    seen = []
+    real = s._declared_night_halfwidth
+
+    def hook(*a):
+        v = real(*a) if hw is None else hw
+        seen.append(v)
+        return v
+
+    s._declared_night_halfwidth = hook
+    try:
+        why = sid._unadoptable(1.0, -2.0)
+    finally:
+        s._declared_night_halfwidth = real
+    return why, len(seen)
+
+
+# ---- identify helpers ----------------------------------------------------------------------------
+def _sidB_series(gaps_h, ua=0.12, c=6.0, g=0.5):
+    """tests/features.py:_sid_samples' plant (UA 0.12, C 6.0, G 0.5, step 3 kW then relax, outdoor 0,
+    room 20.7, Euler at <= 10-min substeps), sampled at the given interval lengths (hours)."""
+    s = sysid_mod
+    n = len(gaps_h) + 1
+    n_step = 12 if n >= 30 else max(2, (2 * n) // 5)
+    when, temp, out = datetime(2026, 2, 10, 0, 0, tzinfo=timezone.utc), 20.7, []
+    for i in range(n):
+        phase, power = (s.PHASE_STEP, 3.0) if i < n_step else (s.PHASE_RELAX, 0.0)
+        out.append(s.SysIdSample(when, temp, 0.0, power, phase))
+        if i < n - 1:
+            dt = gaps_h[i]
+            k = max(1, int(np.ceil(dt * 6 - 1e-9)))
+            for _ in range(k):
+                temp += (dt / k) * (power + g - ua * temp) / c
+            when = when + timedelta(seconds=round(dt * 3600.0, 6))
+    return out
+
+
+def _sidB_samples(temps, outs, powers, phases, hours):
+    s = sysid_mod
+    return [s.SysIdSample(when=_sidB_T0 + timedelta(hours=h), room_temp=float(t), outdoor_temp=float(o),
+                          power_kw=float(p), phase=ph)
+            for t, o, p, ph, h in zip(temps, outs, powers, phases, hours)]
+
+
+def _sidB_plant(ua=0.2, cap=5.0, gains=0.3, q=(3.7, 6.0, 0.0), hours=(1.0, 2.0, 2.0), dt_h=0.25,
+                noise=0.0, seed=0):
+    """An exact first-order house sampled every dt_h through settle, step and relax (starting at the
+    settle equilibrium), with optional white sensor noise (degC) from a seeded generator."""
+    s = sysid_mod
+    rng = np.random.default_rng(seed)
+    phases = []
+    for ph, n in zip((s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX), hours):
+        phases += [ph] * int(round(n / dt_h))
+    phases.append(s.PHASE_RELAX)
+    qs = {s.PHASE_SETTLING: q[0], s.PHASE_STEP: q[1], s.PHASE_RELAX: q[2]}
+    temps, t = [], (q[0] + gains) / ua
+    for ph in phases:
+        temps.append(t)
+        t_inf = (qs[ph] + gains) / ua
+        t = t_inf + (t - t_inf) * math.exp(-ua / cap * dt_h)
+    hrs = [i * dt_h for i in range(len(phases))]
+    meas = [tt + noise * rng.standard_normal() for tt in temps]
+    return _sidB_samples(meas, [0.0] * len(phases), [qs[p] for p in phases], phases, hrs)
+
+
+
+
+def _sidB_alt(n):
+    s = sysid_mod
+    return ([s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX] * 8)[:n]
+
+
+def _sidB_exact_series(k, p, qs, outs, t0=20.0):
+    """T[i+1] = T[i] - k (T[i] - Tout[i]) + p q[i] at dt = 1 h, phases alternating so no in-phase
+    triple exists (no noise estimate)."""
+    temps = [t0]
+    for q, o in zip(qs, outs):
+        temps.append(temps[-1] - k * (temps[-1] - o) + p * q)
+    n = len(temps)
+    return _sidB_samples(temps, list(outs) + [0.0], list(qs) + [0.0], _sidB_alt(n), list(range(n)))
+
+
+def _sidB_collinear_series(c=2.0, k=0.25, outs=(24.0, 28.0, 26.0, 32.0, 30.0, 27.0, 34.0, 29.0, 31.0),
+                           t0=20.0):
+    """power = c * (Tout - T) on every row: the delta and power columns are exactly collinear."""
+    temps, qs = [t0], []
+    for o in outs:
+        x = o - temps[-1]
+        qs.append(c * x)
+        temps.append(temps[-1] + k * x)
+    n = len(temps)
+    return _sidB_samples(temps, list(outs) + [0.0], qs + [0.0], _sidB_alt(n), list(range(n)))
+
+
+def _sidB_sigma_tie_series():
+    """Three in-phase triples built so sigma2 == x1_spread2 / 9 exactly in float64 (0.03125 each)."""
+    s = sysid_mod
+    S, T, R = s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX
+    u = 0.125
+    temps = [20.0, 20.0 + u, 20.0, 21.0, 21.0 + 2 * u, 21.0, 22.0, 22.0 + 2 * u, 22.0, 21.5]
+    phases = [S, S, S, T, T, T, R, R, R, S]
+    devs = [1, -1, 0.25, -0.25, 0.25, -0.25, 0, 0, 0]
+    outs = [t + 20 + d for t, d in zip(temps[:9], devs)] + [0.0]
+    return _sidB_samples(temps, outs, [2, 2, 2, 5, 5, 5, 0, 0, 0, 2], phases, list(range(10)))
+
+
+def _sidB_fit(samples, config=None):
+    sid = sysid_mod.SystemIdentification(config)
+    sid.samples = list(samples)
+    return sid.identify()
+
+
+# ---- the pins ------------------------------------------------------------------------------------
+def _sidB_822c0c64():
+    # Settle interval exactly 1e-3 h is outside the open lower edge: the declared-night halfwidth is
+    # never consulted and nothing is refused, even with a halfwidth (1.0) far past the bar.
+    why, consulted = _sidB_unadopt(1e-3, hw=1.0)
+    return why is None and consulted == 0
+
+
+def _sidB_adc459d2():
+    # Settle interval exactly 2.0 h is inside the closed upper edge: the real declared-night halfwidth
+    # (log 0.1116 > bar 0.0953 on this plant) is consulted and the night refused.
+    why, consulted = _sidB_unadopt(2.0)
+    return consulted == 1 and why is not None and "adoption bar" in why
+
+
+def _sidB_a23ed122():
+    # A declared-night halfwidth exactly at the adoption bar is adoptable (None).
+    why, consulted = _sidB_unadopt(0.25, hw=sysid_mod.UA_ADOPTION_HALFWIDTH_BAR)
+    return consulted == 1 and why is None
+
+
+def _sidB_95090bc5():
+    # Exactly six usable samples (five 15-min intervals) reach the fit and complete.
+    r = _sidB_fit(_sidB_series([0.25] * 5))
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_50542234():
+    # One interval exactly 1e-3 h long is dropped, leaving four: refused for too few intervals.
+    r = _sidB_fit(_sidB_series([0.25, 0.25, 1e-3, 0.25, 0.25]))
+    return (not r.completed) and r.reason == "not enough usable intervals"
+
+
+def _sidB_7dbbb952():
+    # One interval exactly 2.0 h long is kept, so five intervals remain and the fit completes.
+    r = _sidB_fit(_sidB_series([0.25, 0.25, 2.0, 0.25, 0.25]))
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_aa6d264a():
+    # Seven samples, one 1e-3 h interval dropped: exactly five usable intervals reach the fit.
+    r = _sidB_fit(_sidB_series([0.25, 1e-3, 0.25, 0.25, 0.25, 0.25]))
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_b8d5ec03():
+    # Seven samples whose 3 h gap and 3.5 h gap leave four intervals: refused before any fit.
+    s = sysid_mod
+    S, T, R = s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX
+    smp = _sidB_samples([20, 20.2, 20.3, 20.1, 20.4, 19.9, 20.0], [0] * 7, [3, 3, 6, 6, 0, 0, 0],
+                        [S, S, T, T, R, R, R], [0, 0.5, 1, 4, 4.5, 8, 8.5])
+    r = _sidB_fit(smp)
+    return (not r.completed) and r.reason == "not enough usable intervals"
+
+
+def _sidB_756f3beb():
+    # thermal_mass_prior 0.05 is floored at 0.1 in the gains-prior width: on this noisy night the
+    # prior then lets the gains run, and the fit is refused on them.
+    r = _sidB_fit(_sidB_plant(noise=0.03, seed=4), sysid_mod.SysIdConfig(thermal_mass_prior=0.05))
+    return (not r.completed) and r.reason == "fitted gains outside plausible bounds"
+
+
+def _sidB_84372c0e():
+    # A noisy 30-min night (0.2 degC, seed 57) whose first-pass slope is negative: with k_hat clamped
+    # at 0 the in-phase second differences alone put sigma2 ~1.15x past spread/9 -> refused on noise.
+    r = _sidB_fit(_sidB_plant(noise=0.2, dt_h=0.5, seed=57))
+    return (not r.completed) and r.reason == "sensor noise dominates the excursion"
+
+
+def _sidB_20f72103():
+    # A duplicate relax sample at zero interval, 0.5 degC warmer: its zero-interval triple is skipped
+    # in the noise estimate, sigma2 stays ~0.5x spread/9, and the fit completes.
+    smp = _sidB_plant()
+    x = smp[15]
+    smp.insert(16, sysid_mod.SysIdSample(when=x.when, room_temp=x.room_temp + 0.5,
+                                       outdoor_temp=x.outdoor_temp, power_kw=x.power_kw, phase=x.phase))
+    r = _sidB_fit(smp)
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_4eeb3661():
+    # Exactly three in-phase triples (0.75 h per phase at 15 min, 0.2 degC noise, seed 0) feed the
+    # noise estimate; sigma2 ~2.1x spread/9 -> refused on noise.
+    r = _sidB_fit(_sidB_plant(hours=(0.75, 0.75, 0.75), noise=0.2, seed=0)[:9])
+    return (not r.completed) and r.reason == "sensor noise dominates the excursion"
+
+
+def _sidB_44bb0ce0():
+    # sigma2 exactly equal to spread/9 is not refused on noise; the fit goes on to refuse on signs.
+    r = _sidB_fit(_sidB_sigma_tie_series())
+    return (not r.completed) and r.reason == "fit gave implausible signs"
+
+
+def _sidB_10665a84():
+    # Power exactly proportional to the delta column: the two-column fallback is rank 1 -> refused.
+    r = _sidB_fit(_sidB_collinear_series())
+    return (not r.completed) and r.reason == "step gave insufficient excitation"
+
+
+def _sidB_d7421c10():
+    # Constant power: the three-column solve cannot separate the intercept, the two-column fallback
+    # has full rank 2 and completes (UA 2.0, C 4.0 on this exact series).
+    r = _sidB_fit(_sidB_exact_series(0.5, 0.25, [4.0] * 9,
+                                     [0.0, 4.0, -2.0, 8.0, 2.0, -4.0, 6.0, 0.0, 10.0]))
+    return r.completed and r.reason == "ok"
+
+
+_sidB_PINS = [
+    ("822c0c6477ed703e", "_unadoptable skips dt == 1e-3 h", _sidB_822c0c64),
+    ("adc459d2db521041", "_unadoptable consults dt == 2.0 h", _sidB_adc459d2),
+    ("a23ed12204379870", "_unadoptable adopts hw at bar", _sidB_a23ed122),
+    ("95090bc58c6535b2", "identify fits six samples", _sidB_95090bc5),
+    ("505422349a01c3ff", "identify drops 1e-3 h interval", _sidB_50542234),
+    ("7dbbb95252ced538", "identify keeps 2.0 h interval", _sidB_7dbbb952),
+    ("aa6d264aa0411bcd", "identify fits five intervals", _sidB_aa6d264a),
+    ("b8d5ec03e8eba5c7", "identify refuses four intervals", _sidB_b8d5ec03),
+    ("756f3bebd6a42efc", "identify floors thermal_mass_prior", _sidB_756f3beb),
+    ("84372c0eb1502d14", "identify clamps k_hat at zero", _sidB_84372c0e),
+    ("20f72103eda78713", "identify skips zero-interval triple", _sidB_20f72103),
+    ("4eeb366191982f92", "identify uses three-triple noise", _sidB_4eeb3661),
+    ("44bb0ce0b258242c", "identify admits sigma2 tie", _sidB_44bb0ce0),
+    ("10665a84dc064489", "identify refuses rank-1 fallback", _sidB_10665a84),
+    ("d7421c10ed63c281", "identify completes rank-2 fallback", _sidB_d7421c10),
+]
+
+
+def _sidB_pins() -> dict[str, bool]:
+    return {f"{k[:8]} {what} (D3-wave-{k})": _money_safe(fn) for k, what, fn in _sidB_PINS}
+
+
+# --- R11-D3-PINS-sysid, part C
+# Survivor pins, part C: SystemIdentification.identify() outcome guards (D3 wave, box D3-g35).
+#
+# Every pin drives ``SystemIdentification.identify()`` on a synthetic, exact
+# first-order step test (C dT/dt = Q + G - UA (T - T_out), sampled every
+# 10 minutes; the sensor reads T + drift * t). The `_sidC_forced` pins are
+# equality-boundary mutants (``<=`` against ``<`` at a literal bound). No fitted
+# float lands on such a bound with margin. So the ONE normal-equation solve in
+# identify() is replaced by a test double returning a chosen coefficient vector
+# of dyadic floats. Every value the guard then reads (gains, tau, UA, drift) is
+# an exact float product of those coefficients, so the bound is met exactly on
+# any BLAS build. Everything downstream of the solve is production code: the
+# clip, the bounds, the confidence and the settle cross-check.
+
+
+_sidC_T0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
+
+
+def _sidC_plant(ua=0.2, cap=3.0, gains=0.3, q=4.0, t_out=0.0, settle_n=6, step_n=12,
+                relax_n=12, cadence_min=10.0, drift=0.0, last_settle_room=None):
+    """Exact first-order plant, steady at the settle input, sampled at a cadence.
+
+    Settle and relax carry power 0, the step ``q``. The sensor reads T + drift * t."""
+    k = ua / cap
+    temp = t_out + gains / ua
+    dt = cadence_min / 60.0
+    out = []
+    t = 0.0
+    for phase, n, power in ((sysid_mod.PHASE_SETTLING, settle_n, 0.0),
+                            (sysid_mod.PHASE_STEP, step_n, q),
+                            (sysid_mod.PHASE_RELAX, relax_n, 0.0)):
+        for _ in range(n):
+            out.append(sysid_mod.SysIdSample(
+                when=_sidC_T0 + timedelta(hours=t), room_temp=float(temp + drift * t),
+                outdoor_temp=float(t_out), power_kw=float(power), phase=phase))
+            t_ss = t_out + (power + gains) / ua
+            temp = t_ss + (temp - t_ss) * math.exp(-k * dt)
+            t += dt
+    if last_settle_room is not None:
+        idx = max(i for i, s in enumerate(out) if s.phase == sysid_mod.PHASE_SETTLING)
+        out[idx].room_temp = float(last_settle_room)
+    return out
+
+
+def _sidC_identify(samples, **cfg):
+    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(**cfg))
+    sid.samples = list(samples)
+    return sid.identify()
+
+
+class _sidC_Scaled(np.ndarray):
+    """What the forced solve returns: identify() divides it by its column scale
+    to undo the equilibration, and that division yields the chosen vector exactly."""
+
+    def __truediv__(self, other):
+        return np.array(self._sidC_target, dtype=float)
+
+
+@contextlib.contextmanager
+def _sidC_forced_solve(target):
+    """The first np.linalg.solve call (identify()'s normal-equation solve) returns
+    ``target`` once unscaled; later calls reach numpy unchanged."""
+    real = np.linalg.solve
+    calls = [0]
+
+    def fake(a, b, *args, **kwargs):
+        calls[0] += 1
+        if calls[0] == 1:
+            arr = np.zeros(len(target)).view(_sidC_Scaled)
+            arr._sidC_target = list(target)
+            return arr
+        return real(a, b, *args, **kwargs)
+
+    np.linalg.solve = fake
+    try:
+        yield calls
+    finally:
+        np.linalg.solve = real
+
+
+def _sidC_forced(target, samples=None, **cfg):
+    """identify() over clean plant data with the solve forced to ``target`` =
+    [UA/C, 1/C, intercept, drift column]. The default window has a two-sample
+    settle, so the settle cross-check (it needs three) is not what decides."""
+    if samples is None:
+        samples = _sidC_plant(settle_n=2)
+    with _sidC_forced_solve(target) as calls:
+        res = _sidC_identify(samples, **cfg)
+    if calls[0] < 1:
+        raise AssertionError("identify() never reached its normal-equation solve")
+    return res
+
+
+# --- 501a5e7cda702183: the drift term is subtracted from the intercept --------
+def _sidC_drift_out_of_gains() -> bool:
+    # A sensor drifting +0.01 C/h on a 0.3 kW house: the gains come back clean
+    # (baseline 0.30000005, completed); without the subtraction the intercept
+    # keeps the drift, and the settle cross-check refuses the window.
+    r = _sidC_identify(_sidC_plant(drift=0.01))
+    return (r.completed and r.reason == "ok" and r.internal_gains_kw is not None
+            and abs(r.internal_gains_kw - 0.3) < 1e-3)
+
+
+# --- 20cde1046cbd5681: gains of exactly 2.0 kW are admitted ---------------------
+def _sidC_gains_upper_edge() -> bool:
+    # UA/C 1/8, 1/C 1/4 (C = 4), intercept 1/2 -> gains exactly 2.0 kW, drift 0.
+    r = _sidC_forced([0.125, 0.25, 0.5, 0.0])
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 2.0
+
+
+# --- 6cfdb101dc87a6ea: gains of exactly -0.5 kW are admitted (and clip to 0) ----
+def _sidC_gains_lower_edge() -> bool:
+    # intercept -1/8, C = 4 -> gains exactly -0.5 kW: inside the band, clips to 0.0.
+    r = _sidC_forced([0.125, 0.25, -0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+# --- d203230963349f60: a small negative gains fit is published as 0 -------------
+def _sidC_gains_clip() -> bool:
+    # A house whose free heat is -0.3 kW (a real fit, no double): inside the
+    # band, so admitted, and published clipped to 0.0 (mutant: -0.29999998).
+    r = _sidC_identify(_sidC_plant(gains=-0.3))
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+# --- 5654f855fcc27724: the excursion credited is the drift-corrected one --------
+def _sidC_excursion_drift_corrected() -> bool:
+    # A 0.1 kW step (room moves ~0.06 C) read by a sensor drifting 0.015 C/h
+    # (~0.07 C over the window): the drift-corrected excursion is no larger than
+    # the drift's own span, so the window earns confidence exactly 0.0. Crediting
+    # the uncorrected (drift-inflated) excursion instead gives 0.133.
+    r = _sidC_identify(_sidC_plant(drift=0.015, q=0.1))
+    return r.completed and r.reason == "ok" and r.confidence == 0.0
+
+
+# --- 4593852cf3862b3c: tau of exactly 0.1 h is admitted -------------------------
+def _sidC_tau_lower_edge() -> bool:
+    # UA/C 10 -> tau = 1/10 (the same double as the literal 0.1); C = 1/4, UA 2.5.
+    r = _sidC_forced([10.0, 4.0, 2.0, 0.0])
+    return (r.completed and r.reason == "ok" and r.time_constant_hours == 0.1
+            and r.heat_loss_kw_per_c == 2.5)
+
+
+# --- 784e362919d88a92: UA of exactly 5.0 kW/C is admitted -----------------------
+def _sidC_ua_upper_edge() -> bool:
+    # UA/C 5/4, 1/C 1/4 -> C = 4, UA exactly 5.0, tau 0.8.
+    r = _sidC_forced([1.25, 0.25, 0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.heat_loss_kw_per_c == 5.0
+
+
+# --- a5b06d898bf0ba03: a drift equal to its prior skips the settle cross-check --
+def _sidC_drift_at_prior_skips_crosscheck() -> bool:
+    # Drift column 1/256 over UA/C 1/8 -> fitted drift exactly 1/32 C/h, and the
+    # prior set to 1/32: not below it, so the settle cross-check does not run.
+    # The full six-sample settle is there: run, it disagrees (UA 0.5 fitted
+    # against the settle's ~0.16) and refuses.
+    r = _sidC_forced([0.125, 0.25, 0.1, 0.00390625], samples=_sidC_plant(),
+                     sensor_drift_prior_c_per_h=0.03125)
+    return (r.completed and r.reason == "ok" and r.sensor_drift_c_per_h == 0.03125)
+
+
+# --- c51115b0104a8bf5: a settle dT of exactly 1e-6 C skips the cross-check ------
+def _sidC_settle_dt_guard() -> bool:
+    # The last settle reading is 1e-6 C above a 0 C outdoor, so den = 1e-6
+    # exactly, a difference of two given floats. The baseline skips the
+    # cross-check and completes: fit drift 0.0147 < prior 0.02, noise 0.022
+    # against a 0.140 refusal threshold (margins, not ulps). Dividing by den
+    # refuses the window.
+    r = _sidC_identify(_sidC_plant(last_settle_room=1e-6))
+    return r.completed and r.reason == "ok"
+
+
+# --- 4593852c's and 784e3629's line, the other edges: tau of exactly 200 h and
+# UA of exactly 0.01 kW/C are admitted (the line's other CMP_BOUND sites, one anchor)
+def _sidC_tau_upper_edge() -> bool:
+    # UA/C 1/200, 1/C 1/4 -> C = 4, UA 0.02, tau exactly 200.0.
+    r = _sidC_forced([0.005, 0.25, 0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.time_constant_hours == 200.0
+
+
+def _sidC_ua_lower_edge() -> bool:
+    # UA/C 1/100, 1/C 1 -> C = 1, UA exactly 0.01, tau 100.
+    r = _sidC_forced([0.01, 1.0, 0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.heat_loss_kw_per_c == 0.01
+
+
+_sidC_PINS = (
+    ("501a5e7c drift subtracted from gains (D3-wave-501a5e7cda702183)", _sidC_drift_out_of_gains),
+    ("20cde104 gains 2.0 kW edge admitted (D3-wave-20cde1046cbd5681)", _sidC_gains_upper_edge),
+    ("6cfdb101 gains -0.5 kW edge admitted (D3-wave-6cfdb101dc87a6ea)", _sidC_gains_lower_edge),
+    ("d2032309 negative gains clip to zero (D3-wave-d203230963349f60)", _sidC_gains_clip),
+    ("5654f855 excursion drift-corrected (D3-wave-5654f855fcc27724)", _sidC_excursion_drift_corrected),
+    ("4593852c tau 0.1 h edge admitted (D3-wave-4593852cf3862b3c)", _sidC_tau_lower_edge),
+    ("784e3629 UA 5.0 edge admitted (D3-wave-784e362919d88a92)", _sidC_ua_upper_edge),
+    ("4593852c/784e3629 line: tau 200 h edge admitted", _sidC_tau_upper_edge),
+    ("4593852c/784e3629 line: UA 0.01 edge admitted", _sidC_ua_lower_edge),
+    ("a5b06d89 drift at prior skips settle check (D3-wave-a5b06d898bf0ba03)", _sidC_drift_at_prior_skips_crosscheck),
+    ("c51115b0 settle dT 1e-6 skips settle check (D3-wave-c51115b0104a8bf5)", _sidC_settle_dt_guard),
+)
+
+
+def _sidC_pins() -> dict[str, bool]:
+    return {name: _money_safe(fn) for name, fn in _sidC_PINS}
+
+
+# --- R11-D3-PINS-sysid, part D
+# Part D survivor pins for sysid.py: _lm_solve and SystemIdentification.identify_slab.
+
+
+_sidD_NOW = datetime(2026, 1, 15, 23, 30, tzinfo=timezone.utc)
+
+
+def _sidD_sid(prior=None, n_settle=2, n_step=8, n_relax=12, dt=0.5, dts=None,
+              g=0.3, bad_row=None):
+    """An armed SystemIdentification on the shipped declared slab plant, its samples rolled
+    through the module's own two-state rollout (the D3-g36 probes' slab_sid)."""
+    p = ThermalParameters()
+    p.two_zone_enabled = False
+    ms, ks = float(p.slab_thermal_mass), float(p.slab_heat_transfer)
+    ua0, cr0 = float(p.heat_loss_coefficient), float(p.room_thermal_mass)
+    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
+    sid.arm(_sidD_NOW)
+    sid._slab_pair = (ms, ks)
+    sid._slab_prior = prior if prior is not None else (ua0, cr0)
+    sid._two_zone_plant = None
+    n = n_settle + n_step + n_relax
+    powers = np.array([0.5] * n_settle + [4.0] * n_step + [0.0] * n_relax, float)
+    dt_arr = np.full(n - 1, dt) if dts is None else np.asarray(dts, float)
+    outd = np.zeros(n)
+    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, ms, ks, 20.0, outd[:-1],
+                                                 powers[:-1], dt_arr, None), float)
+    phases = ([sysid_mod.PHASE_SETTLING] * n_settle + [sysid_mod.PHASE_STEP] * n_step
+              + [sysid_mod.PHASE_RELAX] * n_relax)
+    when, out = _sidD_NOW, []
+    for i in range(n):
+        out.append(sysid_mod.SysIdSample(when, float(rooms[i]), 0.0, float(powers[i]), phases[i]))
+        if i < n - 1:
+            when += timedelta(hours=float(dt_arr[i]))
+    if bad_row is not None:
+        out[3].room_temp = bad_row
+    sid.samples = out
+    return sid
+
+
+def _sidD_cfg():
+    return ThermalParameters()
+
+
+def _sidD_full_solve_band():
+    # 3-parameter full solve whose unconstrained optimum is log UA = log(1e3): the iterate
+    # must stay projected onto the UA band's top, log(1e2). Calls _lm_solve directly (a
+    # full identify_slab fit runs unbounded under the mutant).
+    target = np.array([np.log(1e3), 0.0, 0.0])
+    x, _ = sysid_mod._lm_solve(lambda v: v - target, np.zeros(3))
+    return abs(float(x[0]) - sysid_mod.SLAB_LOG_UA_HI) < 1e-9
+
+
+def _sidD_single_clip():
+    # profiled 2-parameter solve with clip=(1, -5, 10) and optimum 20 at index 1: held at 10.
+    t = np.array([0.0, 20.0])
+    x, _ = sysid_mod._lm_solve(lambda v: v - t, np.zeros(2), clip=(1, -5.0, 10.0))
+    return abs(float(x[1]) - 10.0) < 1e-9
+
+
+def _sidD_no_uphill_step():
+    # residual atan(x) from x0=2: the first Gauss-Newton step overshoots to |x|~3.5 and raises
+    # the cost; one iteration may only return a point no worse than the start.
+    x0 = np.array([2.0])
+    start = float(np.arctan(x0) @ np.arctan(x0))
+    _, cost = sysid_mod._lm_solve(lambda v: np.arctan(v), x0, max_iter=1, clip=None)
+    return cost <= start
+
+
+def _sidD_six_samples_fit():
+    # 6 usable samples (1 settle, 2 step, 3 relax) is enough: the fit completes.
+    return _sidD_sid(n_settle=1, n_step=2, n_relax=3).identify_slab().completed is True
+
+
+def _sidD_five_samples_reason():
+    r = _sidD_sid(n_settle=1, n_step=2, n_relax=2).identify_slab()
+    return (not r.completed) and r.reason == "not enough samples"
+
+
+def _sidD_short_interval_is_gap():
+    # one 3.6 s interval (dt = 1e-3 h) on a 22-sample night is a cadence gap: refused.
+    d = np.full(21, 0.5)
+    d[5] = 1e-3
+    r = _sidD_sid(dts=d).identify_slab()
+    return (not r.completed) and r.reason.startswith("slab mode too slow")
+
+
+def _sidD_two_hour_interval_ok():
+    # one interval of exactly 2.0 h is not a cadence gap: the fit completes.
+    d = np.full(21, 0.5)
+    d[5] = 2.0
+    return _sidD_sid(dts=d).identify_slab().completed is True
+
+
+class _sidD_Stop(Exception):
+    pass
+
+
+def _sidD_zero_ua_prior():
+    # an arm-time UA prior of 0.0 still hands the solver three seeds whose residual is finite
+    # (the mutant's log(0) seed raises ValueError in the rollout). The solver is replaced by a
+    # recorder that evaluates the seed and stops: a full fit from the log(1e-3) seed runs
+    # unbounded under the sibling band-projection mutant 5104733d.
+    p = _sidD_cfg()
+    sid = _sidD_sid(prior=(0.0, float(p.room_thermal_mass)))
+    seen = []
+
+    def record(residual, x0, *a, **k):
+        v = residual(np.asarray(x0, float))
+        seen.append(bool(np.all(np.isfinite(x0))) and math.isfinite(float(v @ v)))
+        if len(seen) == 3:
+            raise _sidD_Stop()
+        return np.asarray(x0, float), float(v @ v)
+
+    real = sysid_mod._lm_solve
+    sysid_mod._lm_solve = record
+    try:
+        sid.identify_slab()
+    except _sidD_Stop:
+        pass
+    finally:
+        sysid_mod._lm_solve = real
+    return seen == [True, True, True]
+
+
+def _sidD_tiny_cr_prior():
+    # C_r prior 0.003 kWh/K puts every seed under the 1e-2 floor; published total capacity is
+    # slab 5.0 + 0.01 = 5.01 (mutant 5.001: a 1.8e-3 relative move; tolerance 1e-6 relative).
+    p = _sidD_cfg()
+    r = _sidD_sid(prior=(float(p.heat_loss_coefficient), 0.003)).identify_slab()
+    return r.completed and abs(r.thermal_mass_kwh_per_c - 5.01) / 5.01 < 1e-6
+
+
+def _sidD_overflow_row_reason():
+    # one room reading of 1e160 makes every multi-start cost non-finite: refused "fit failed"
+    # (the mutant keeps a non-finite tie and refuses on plausible bounds instead).
+    with np.errstate(all="ignore"):
+        r = _sidD_sid(bad_row=1e160).identify_slab()
+    return (not r.completed) and r.reason == "fit failed"
+
+
+def _sidD_safe(fn):
+    try:
+        with warnings.catch_warnings():
+            warnings.simplefilter("ignore")
+            return bool(fn())
+    except Exception:
+        return False
+
+
+def _sidD_pins() -> dict[str, bool]:
+    table = [
+        ("5104733d full-solve UA band projection (D3-wave-5104733df3085998)", _sidD_full_solve_band),
+        ("440c0a6d slab fit admits 6 samples (D3-wave-440c0a6d5ee72d19)", _sidD_six_samples_fit),
+        ("809e8d14 slab 5-sample refusal reason (D3-wave-809e8d14f04e1127)", _sidD_five_samples_reason),
+        ("0137ee1f slab 3.6 s interval is a gap (D3-wave-0137ee1f014fb759)", _sidD_short_interval_is_gap),
+        ("24aa39e8 slab 2.0 h interval admitted (D3-wave-24aa39e8c4c6d26a)", _sidD_two_hour_interval_ok),
+        ("ae8f8435 slab zero UA prior fits (D3-wave-ae8f84354933d191)", _sidD_zero_ua_prior),
+        ("9460d380 slab C_r seed floor capacity (D3-wave-9460d3802a8903d6)", _sidD_tiny_cr_prior),
+        ("de6bbadf slab non-finite night fit failed (D3-wave-de6bbadf1499bae9)", _sidD_overflow_row_reason),
+        ("373207a8 _lm_solve single-parameter clip (D3-wave-373207a8e12c37c5)", _sidD_single_clip),
+        ("291748b4 _lm_solve rejects uphill step (D3-wave-291748b42a54c1f6)", _sidD_no_uphill_step),
+    ]
+    return {name: _sidD_safe(fn) for name, fn in table}
+
+
 # --- R11-D3-PINS-fabric
 # The learners seam's surviving coordinator.py mutants (#3755, class I1),
 # judged at a826f55f8c; ADR-011 fixes the shape and the group's architect
@@ -3460,6 +4898,12 @@ def main() -> int:
         R.check(f"R11-D3-PINS-money {name}", ok)
     for name, ok in _hold_hour_pins().items():
         R.check(f"R11-SEAM-inputs-freshness hold_current_hour: {name}", ok)
+    for name, ok in _cycle_reporting_pins().items():
+        R.check(f"R11-SEAM-cycle-reporting-p2 {name}", ok)
+
+    for part in (_sidA1_pins, _sidA2_pins, _sidB_pins, _sidC_pins, _sidD_pins):
+        for name, ok in part().items():
+            R.check(f"R11-D3-PINS-sysid {name}", ok)
     for name, ok in _lrn_pins().items():
         R.check(f"R11-D3-PINS-fabric {name}", ok)
     for name, ok in _solver_pins_D().items():
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.22030666.json b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.22030666.json
new file mode 100644
index 0000000000..2fa08a619f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.22030666.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:<module> CONST 22030666",
+  "killed_by": "tests/guard_pins.py",
+  "old": "WORKER_FALLBACK_CAP = 3",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CONST (`WORKER_FALLBACK_CAP = 6`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 676e8bfb416ff635)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.91309606.json b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.91309606.json
new file mode 100644
index 0000000000..b7a8acd1a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/@module.CONST.91309606.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:<module> CONST 91309606",
+  "killed_by": "tests/guard_pins.py",
+  "old": "SOLVE_FAILURE_ISSUE_COUNT = 3",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CONST (`SOLVE_FAILURE_ISSUE_COUNT = 6`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave fafb0d2c15e72efb)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._accumulate_energy.GUARD_OFF.8a2d264d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._accumulate_energy.GUARD_OFF.8a2d264d.json
new file mode 100644
index 0000000000..2418207df9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._accumulate_energy.GUARD_OFF.8a2d264d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._accumulate_energy GUARD_OFF 8a2d264d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if energy <= 0:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave ab918806fc8b4af6)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_data_dict.GUARD_OFF.9e714704.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_data_dict.GUARD_OFF.9e714704.json
new file mode 100644
index 0000000000..8dae38ff71
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_data_dict.GUARD_OFF.9e714704.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_data_dict GUARD_OFF 9e714704",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if manual_state is not None:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave ac6bedc70bb82ff7)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.GUARD_OFF.29e1e3b4.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.GUARD_OFF.29e1e3b4.json
new file mode 100644
index 0000000000..4d89e07d9d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.GUARD_OFF.29e1e3b4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views GUARD_OFF 29e1e3b4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if result.valve_target_schedule:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 4498461fcf451835)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.GUARD_OFF.76e4a528.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.GUARD_OFF.76e4a528.json
new file mode 100644
index 0000000000..8a8b7d6590
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.GUARD_OFF.76e4a528.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views GUARD_OFF 76e4a528",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not n:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 3304e65ba361587f)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CMP_BOUND.3fea1a1d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CMP_BOUND.3fea1a1d.json
new file mode 100644
index 0000000000..4251a5256e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CMP_BOUND.3fea1a1d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._capacity_caps CMP_BOUND 3fea1a1d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if p_max <= 0.1:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`if p_max < 0.1:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 79db73ec81b29f23)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CMP_BOUND.a84c93c2.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CMP_BOUND.a84c93c2.json
new file mode 100644
index 0000000000..bf790de914
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.CMP_BOUND.a84c93c2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._capacity_caps CMP_BOUND a84c93c2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if cap_i < p_max - 1e-9:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`if cap_i <= p_max - 1e-9:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 9c82d861621b8087)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._close_score_day.CMP_BOUND.45c379dc.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._close_score_day.CMP_BOUND.45c379dc.json
new file mode 100644
index 0000000000..bd06360ab2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._close_score_day.CMP_BOUND.45c379dc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._close_score_day CMP_BOUND 45c379dc",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if kwh < 0.2 or hours < 1.0:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`if kwh <= 0.2 or hours < 1.0:`) took it from rc=0 failed=0 to rc=1 failed=1; CMP_BOUND (`if kwh < 0.2 or hours <= 1.0:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 134126ee4914191f)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._close_score_day.CMP_BOUND.842b328c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._close_score_day.CMP_BOUND.842b328c.json
new file mode 100644
index 0000000000..cc190867bc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._close_score_day.CMP_BOUND.842b328c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._close_score_day CMP_BOUND 842b328c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if mean_spot <= 0.01:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`if mean_spot < 0.01:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave b7623a645f34e628)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.450b12c2.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.450b12c2.json
new file mode 100644
index 0000000000..f222ec9303
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.450b12c2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison GUARD_OFF 450b12c2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if kwh > 0 and mean_spot is not None:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave d06a2d8e53342785)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.7938d901.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.7938d901.json
new file mode 100644
index 0000000000..5c2461ba1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.7938d901.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison GUARD_OFF 7938d901",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if fee_line[\"sek\"]:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 6aeb83e5435c9cac)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.d173962a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.d173962a.json
new file mode 100644
index 0000000000..4a85d6b9f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.d173962a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP d173962a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            usable_kwh = c_dhw * max(t - params.dhw_min_temp, 0.0)",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CLAMP_DROP (`usable_kwh = c_dhw * (t - params.dhw_min_temp)`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave faf822994582adfc)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CMP_BOUND.87537df1.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CMP_BOUND.87537df1.json
new file mode 100644
index 0000000000..75ff513ba6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CMP_BOUND.87537df1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CMP_BOUND 87537df1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            meets = usable_kwh >= heaviest",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`meets = usable_kwh > heaviest`) took it from rc=0 failed=0 to rc=1 failed=2 (D3-wave feed2751f4116bd1)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CMP_BOUND.eaa0ffbe.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CMP_BOUND.eaa0ffbe.json
new file mode 100644
index 0000000000..61c8c08cff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CMP_BOUND.eaa0ffbe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CMP_BOUND eaa0ffbe",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if meets and (best is None or cost_day < best[\"cost_per_day\"]):",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`if meets and (best is None or cost_day <= best[\"cost_per_day\"]):`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 29bad645ca2c2438)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.CMP_BOUND.3441549e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.CMP_BOUND.3441549e.json
new file mode 100644
index 0000000000..1deb1c1b1b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.CMP_BOUND.3441549e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor CMP_BOUND 3441549e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            \"feasible\": breach <= 0.05,",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`\"feasible\": breach < 0.05,`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 341d807c3a3d361d)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.GUARD_OFF.56051759.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.GUARD_OFF.56051759.json
new file mode 100644
index 0000000000..d8953246ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.GUARD_OFF.56051759.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor GUARD_OFF 56051759",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if \"candidate_kw\" not in self._fuse_advisor:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave ceee24404849933e)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._mixing_valve_view.CMP_BOUND.f91a6b56.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._mixing_valve_view.CMP_BOUND.f91a6b56.json
new file mode 100644
index 0000000000..50ed2bfe66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._mixing_valve_view.CMP_BOUND.f91a6b56.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._mixing_valve_view CMP_BOUND f91a6b56",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        positives = [t for t in totals if t > 0.0]",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`positives = [t for t in totals if t >= 0.0]`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave d5ce59f9731dfc83)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._narrative_view.CLAMP_DROP.e7bcbc6b.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._narrative_view.CLAMP_DROP.e7bcbc6b.json
new file mode 100644
index 0000000000..e8e64ac462
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._narrative_view.CLAMP_DROP.e7bcbc6b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._narrative_view CLAMP_DROP e7bcbc6b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        dt_hours = max(getattr(self, \"_ctx\", self)._opt_config.time_step_minutes, 1.0) / 60.0",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CLAMP_DROP (`dt_hours = (getattr(self, \"_ctx\", self)._opt_config.time_step_minutes) / 60.0`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 7398de952c9d1510)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._power_headroom.CMP_BOUND.ab7034b4.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._power_headroom.CMP_BOUND.ab7034b4.json
new file mode 100644
index 0000000000..de3182e67c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._power_headroom.CMP_BOUND.ab7034b4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._power_headroom CMP_BOUND ab7034b4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        elif tariff.enabled and tariff.sample_factor(dt_util.now()) > 0.0:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): CMP_BOUND (`elif tariff.enabled and tariff.sample_factor(dt_util.now()) >= 0.0:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave d8101520588009d9)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._thermal_view.GUARD_OFF.809d621e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._thermal_view.GUARD_OFF.809d621e.json
new file mode 100644
index 0000000000..0b292204ec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._thermal_view.GUARD_OFF.809d621e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._thermal_view GUARD_OFF 809d621e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if ctx._thermal_params.two_tank_modelled:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 205660ee362d1a07)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_diagnose_interval.GUARD_OFF.45fc694e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_diagnose_interval.GUARD_OFF.45fc694e.json
new file mode 100644
index 0000000000..c1b4ce9885
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_diagnose_interval.GUARD_OFF.45fc694e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_diagnose_interval GUARD_OFF 45fc694e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if report is None:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave 65175bb211f70f26)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_warm_seeded.GUARD_OFF.6fee1acd.json b/tests/mutation_ledger/killed_by/coordinator.py/_warm_seeded.GUARD_OFF.6fee1acd.json
new file mode 100644
index 0000000000..5792fdca84
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_warm_seeded.GUARD_OFF.6fee1acd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_warm_seeded GUARD_OFF 6fee1acd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if result is not None:",
+  "reason": "Recorded by the R11-SEAM-cycle-reporting-p2 fixer (tests/guard_pins.py, whole script): GUARD_OFF (`if False:`) took it from rc=0 failed=0 to rc=1 failed=1 (D3-wave b028ad9d6c702965)."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/@module.CONST.daa4c5c4.json b/tests/mutation_ledger/killed_by/debugger.py/@module.CONST.daa4c5c4.json
new file mode 100644
index 0000000000..6701b2a3a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/@module.CONST.daa4c5c4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:<module> CONST daa4c5c4",
+  "killed_by": "tests/debug_collect.py",
+  "old": "LIFECYCLE_ROWS = 500",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`LIFECYCLE_ROWS = 1000`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_history.GUARD_OFF.b2c5a82b.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_history.GUARD_OFF.b2c5a82b.json
new file mode 100644
index 0000000000..c29ed38871
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_history.GUARD_OFF.b2c5a82b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector._async_history GUARD_OFF b2c5a82b",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if \"recorder\" not in self._hass.config.components:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_history.RETURN_DEL.fd1763eb.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_history.RETURN_DEL.fd1763eb.json
new file mode 100644
index 0000000000..3064de3859
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_history.RETURN_DEL.fd1763eb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector._async_history RETURN_DEL fd1763eb",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        return (lambda since: build((since, end))), None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_replay.GUARD_OFF.b2c5a82b.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_replay.GUARD_OFF.b2c5a82b.json
deleted file mode 100644
index 39d72c9306..0000000000
--- a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector._async_replay.GUARD_OFF.b2c5a82b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector._async_replay GUARD_OFF b2c5a82b",
-  "killed_by": "tests/debug_collect.py",
-  "old": "        if \"recorder\" not in self._hass.config.components:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 3fb386d5044e4ca10b5f30c1c6f380139d5ad3e8: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.async_bundle.GUARD_OFF.7d189d75.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.async_bundle.GUARD_OFF.7d189d75.json
deleted file mode 100644
index 511df76be8..0000000000
--- a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.async_bundle.GUARD_OFF.7d189d75.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.async_bundle GUARD_OFF 7d189d75",
-  "killed_by": "tests/debug_collect.py",
-  "old": "        if entry is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 3fb386d5044e4ca10b5f30c1c6f380139d5ad3e8: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.async_bundle.GUARD_OFF.8e819eed.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.async_bundle.GUARD_OFF.8e819eed.json
new file mode 100644
index 0000000000..5b4cbc8fe0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.async_bundle.GUARD_OFF.8e819eed.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.async_bundle GUARD_OFF 8e819eed",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if entry is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.mark.GUARD_OFF.90eabd00.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.mark.GUARD_OFF.90eabd00.json
new file mode 100644
index 0000000000..5fe39b1ffc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.mark.GUARD_OFF.90eabd00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.mark GUARD_OFF 90eabd00",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if self.started_at is None or self.final:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.CMP_BOUND.8efd676b.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.CMP_BOUND.8efd676b.json
new file mode 100644
index 0000000000..3091079482
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.CMP_BOUND.8efd676b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.sample CMP_BOUND 8efd676b",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if now - self.started_at >= COLLECT_SPAN:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if now - self.started_at > COLLECT_SPAN:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.05fd2329.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.05fd2329.json
new file mode 100644
index 0000000000..c005e4ba9d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.05fd2329.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.sample GUARD_OFF 05fd2329",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if self._block is None or not trace_add(self._block, minute, cells):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.83d76f40.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.83d76f40.json
new file mode 100644
index 0000000000..24e34e23b0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.83d76f40.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.sample GUARD_OFF 83d76f40",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if self._closed or self.final or self.started_at is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.8efd676b.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.8efd676b.json
new file mode 100644
index 0000000000..3873690909
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.8efd676b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.sample GUARD_OFF 8efd676b",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if now - self.started_at >= COLLECT_SPAN:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.d41cc0dc.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.d41cc0dc.json
new file mode 100644
index 0000000000..92569bc7df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.sample.GUARD_OFF.d41cc0dc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.sample GUARD_OFF d41cc0dc",
+  "killed_by": "tests/debug_collect.py",
+  "old": "            if self._block is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.trace_blocks.RETURN_DEL.e9d4cf6c.json b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.trace_blocks.RETURN_DEL.e9d4cf6c.json
new file mode 100644
index 0000000000..536d73e03d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/DebugCollector.trace_blocks.RETURN_DEL.e9d4cf6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:DebugCollector.trace_blocks RETURN_DEL e9d4cf6c",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        return self.trace + ([trace_encode(self._block)] if self._block else [])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_arbiter_cell.GUARD_OFF.21176a63.json b/tests/mutation_ledger/killed_by/debugger.py/_arbiter_cell.GUARD_OFF.21176a63.json
new file mode 100644
index 0000000000..f2e4905d65
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_arbiter_cell.GUARD_OFF.21176a63.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_arbiter_cell GUARD_OFF 21176a63",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if isinstance(value, (int, float)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_arbiter_cell.RETURN_DEL.489e4cbe.json b/tests/mutation_ledger/killed_by/debugger.py/_arbiter_cell.RETURN_DEL.489e4cbe.json
new file mode 100644
index 0000000000..b003003f24
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_arbiter_cell.RETURN_DEL.489e4cbe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_arbiter_cell RETURN_DEL 489e4cbe",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return _trace_text(value) if isinstance(value, str) else TRACE_GAP",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_attempts.CMP_BOUND.a52c493b.json b/tests/mutation_ledger/killed_by/debugger.py/_attempts.CMP_BOUND.a52c493b.json
new file mode 100644
index 0000000000..3149c712ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_attempts.CMP_BOUND.a52c493b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_attempts CMP_BOUND a52c493b",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if len(snaps) > 2:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(snaps) >= 2:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_attempts.GUARD_OFF.a52c493b.json b/tests/mutation_ledger/killed_by/debugger.py/_attempts.GUARD_OFF.a52c493b.json
new file mode 100644
index 0000000000..470501b753
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_attempts.GUARD_OFF.a52c493b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_attempts GUARD_OFF a52c493b",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if len(snaps) > 2:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_block_span.GUARD_OFF.99b3b67a.json b/tests/mutation_ledger/killed_by/debugger.py/_block_span.GUARD_OFF.99b3b67a.json
new file mode 100644
index 0000000000..ba553edfe6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_block_span.GUARD_OFF.99b3b67a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_block_span GUARD_OFF 99b3b67a",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if start is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_block_span.RETURN_DEL.5f922716.json b/tests/mutation_ledger/killed_by/debugger.py/_block_span.RETURN_DEL.5f922716.json
new file mode 100644
index 0000000000..ebd069afb3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_block_span.RETURN_DEL.5f922716.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_block_span RETURN_DEL 5f922716",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return start, start + TRACE_EVERY * (block[\"n\"] - 1 + skipped), block[\"n\"]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_blocks.CMP_BOUND.2489c0bf.json b/tests/mutation_ledger/killed_by/debugger.py/_blocks.CMP_BOUND.2489c0bf.json
new file mode 100644
index 0000000000..fe3283fc2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_blocks.CMP_BOUND.2489c0bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_blocks CMP_BOUND 2489c0bf",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        and admitted(\"debug\", {\"trace\": [item]}) and item[\"n\"] > 0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and admitted(\"debug\", {\"trace\": [item]}) and item[\"n\"] >= 0`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_blocks.CMP_BOUND.829964de.json b/tests/mutation_ledger/killed_by/debugger.py/_blocks.CMP_BOUND.829964de.json
new file mode 100644
index 0000000000..a6b2160766
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_blocks.CMP_BOUND.829964de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_blocks CMP_BOUND 829964de",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if isinstance(item, dict) and {\"start\", \"n\", \"gap\", \"cols\"} <= item.keys()",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if isinstance(item, dict) and {\"start\", \"n\", \"gap\", \"cols\"} < item.keys()`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_fits.CMP_BOUND.06c8f88a.json b/tests/mutation_ledger/killed_by/debugger.py/_fits.CMP_BOUND.06c8f88a.json
new file mode 100644
index 0000000000..51d97950fd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_fits.CMP_BOUND.06c8f88a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_fits CMP_BOUND 06c8f88a",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= limit",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES < limit`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_placed.RETURN_DEL.f92c8763.json b/tests/mutation_ledger/killed_by/debugger.py/_placed.RETURN_DEL.f92c8763.json
new file mode 100644
index 0000000000..8adb14743d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_placed.RETURN_DEL.f92c8763.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_placed RETURN_DEL f92c8763",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return {**base, **({\"replay\": doc} if doc is not None else {}), \"manifest\": manifest}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_trace_cuts.GUARD_OFF.716212a8.json b/tests/mutation_ledger/killed_by/debugger.py/_trace_cuts.GUARD_OFF.716212a8.json
new file mode 100644
index 0000000000..2047625066
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_trace_cuts.GUARD_OFF.716212a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_trace_cuts GUARD_OFF 716212a8",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if index:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_trace_cuts.GUARD_OFF.c4b86e14.json b/tests/mutation_ledger/killed_by/debugger.py/_trace_cuts.GUARD_OFF.c4b86e14.json
new file mode 100644
index 0000000000..8d61c720e7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_trace_cuts.GUARD_OFF.c4b86e14.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_trace_cuts GUARD_OFF c4b86e14",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if replayed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_trace_number.GUARD_OFF.fee322f8.json b/tests/mutation_ledger/killed_by/debugger.py/_trace_number.GUARD_OFF.fee322f8.json
new file mode 100644
index 0000000000..818ec7dfe9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_trace_number.GUARD_OFF.fee322f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_trace_number GUARD_OFF fee322f8",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if not math.isfinite(number):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_trace_number.RETURN_DEL.9a0b60f2.json b/tests/mutation_ledger/killed_by/debugger.py/_trace_number.RETURN_DEL.9a0b60f2.json
new file mode 100644
index 0000000000..27b0b06d47
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_trace_number.RETURN_DEL.9a0b60f2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_trace_number RETURN_DEL 9a0b60f2",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return text[:-2] if text.endswith(\".0\") else text",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/_trace_text.RETURN_DEL.b8f2daad.json b/tests/mutation_ledger/killed_by/debugger.py/_trace_text.RETURN_DEL.b8f2daad.json
new file mode 100644
index 0000000000..791f3a1b1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/_trace_text.RETURN_DEL.b8f2daad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:_trace_text RETURN_DEL b8f2daad",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return text if ok else TRACE_GAP",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.BOOLOP.6c634f7d.json b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.BOOLOP.6c634f7d.json
new file mode 100644
index 0000000000..7676638e17
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.BOOLOP.6c634f7d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:arbiter_cells BOOLOP 6c634f7d",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if dataclasses.is_dataclass(record) and not isinstance(record, type):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if dataclasses.is_dataclass(record) or not isinstance(record, type):`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.GUARD_OFF.6c634f7d.json b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.GUARD_OFF.6c634f7d.json
new file mode 100644
index 0000000000..bc02b958a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.GUARD_OFF.6c634f7d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:arbiter_cells GUARD_OFF 6c634f7d",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if dataclasses.is_dataclass(record) and not isinstance(record, type):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.GUARD_OFF.9abf8e54.json b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.GUARD_OFF.9abf8e54.json
new file mode 100644
index 0000000000..a199810a3d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.GUARD_OFF.9abf8e54.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:arbiter_cells GUARD_OFF 9abf8e54",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if not isinstance(record, Mapping):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.RETURN_DEL.811b66bc.json b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.RETURN_DEL.811b66bc.json
new file mode 100644
index 0000000000..176f82be9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/arbiter_cells.RETURN_DEL.811b66bc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:arbiter_cells RETURN_DEL 811b66bc",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return {f\"{ARBITER_PREFIX}{name}\": _arbiter_cell(value) for name, value in record.items()}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/fit_download.CLAMP_DROP.06a6e359.json b/tests/mutation_ledger/killed_by/debugger.py/fit_download.CLAMP_DROP.06a6e359.json
new file mode 100644
index 0000000000..53d7bc8501
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/fit_download.CLAMP_DROP.06a6e359.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:fit_download CLAMP_DROP 06a6e359",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        max(start, end - span) for span in REPLAY_SPANS)]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(start) for span in REPLAY_SPANS)]`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/fit_download.RETURN_DEL.a3bfce87.json b/tests/mutation_ledger/killed_by/debugger.py/fit_download.RETURN_DEL.a3bfce87.json
new file mode 100644
index 0000000000..354c799e60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/fit_download.RETURN_DEL.a3bfce87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:fit_download RETURN_DEL a3bfce87",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return next((attempt for attempt in attempts if _fits(attempt, limit)), attempts[-1])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.CLAMP_DROP.ac88b0d7.json b/tests/mutation_ledger/killed_by/debugger.py/fit_replay.CLAMP_DROP.ac88b0d7.json
deleted file mode 100644
index 6dd8b5f7cb..0000000000
--- a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.CLAMP_DROP.ac88b0d7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/debugger.py:fit_replay CLAMP_DROP ac88b0d7",
-  "killed_by": "tests/debug_collect.py",
-  "old": "    for since in dict.fromkeys(max(start, end - span) for span in REPLAY_SPANS):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 3fb386d5044e4ca10b5f30c1c6f380139d5ad3e8: CLAMP_DROP (`for since in dict.fromkeys((start) for span in REPLAY_SPANS):`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.CMP_BOUND.16472376.json b/tests/mutation_ledger/killed_by/debugger.py/fit_replay.CMP_BOUND.16472376.json
deleted file mode 100644
index fa0630e05b..0000000000
--- a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.CMP_BOUND.16472376.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/debugger.py:fit_replay CMP_BOUND 16472376",
-  "killed_by": "tests/debug_collect.py",
-  "old": "        if download_bytes(whole) + DOWNLOAD_HEADROOM_BYTES <= INLINE_CAP_BYTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 55dc8d9c2c59c2ab614cb7c5d4b0ae9807401b50: CMP_BOUND (`if download_bytes(whole) + DOWNLOAD_HEADROOM_BYTES < INLINE_CAP_BYTES:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.GUARD_OFF.16472376.json b/tests/mutation_ledger/killed_by/debugger.py/fit_replay.GUARD_OFF.16472376.json
deleted file mode 100644
index 1bbb9a90ae..0000000000
--- a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.GUARD_OFF.16472376.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/debugger.py:fit_replay GUARD_OFF 16472376",
-  "killed_by": "tests/debug_collect.py",
-  "old": "        if download_bytes(whole) + DOWNLOAD_HEADROOM_BYTES <= INLINE_CAP_BYTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 3fb386d5044e4ca10b5f30c1c6f380139d5ad3e8: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.RETURN_DEL.92b2abb8.json b/tests/mutation_ledger/killed_by/debugger.py/fit_replay.RETURN_DEL.92b2abb8.json
deleted file mode 100644
index 0760385223..0000000000
--- a/tests/mutation_ledger/killed_by/debugger.py/fit_replay.RETURN_DEL.92b2abb8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/debugger.py:fit_replay RETURN_DEL 92b2abb8",
-  "killed_by": "tests/debug_collect.py",
-  "old": "    return None, \"over the inline cap at every window tried\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 3fb386d5044e4ca10b5f30c1c6f380139d5ad3e8: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/rest_bytes.RETURN_DEL.33bd2c6d.json b/tests/mutation_ledger/killed_by/debugger.py/rest_bytes.RETURN_DEL.33bd2c6d.json
new file mode 100644
index 0000000000..a53418e3ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/rest_bytes.RETURN_DEL.33bd2c6d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:rest_bytes RETURN_DEL 33bd2c6d",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return frame(sections) - frame({})",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_add.BOOLOP.25d1d5ab.json b/tests/mutation_ledger/killed_by/debugger.py/trace_add.BOOLOP.25d1d5ab.json
new file mode 100644
index 0000000000..bcdaaa3292
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_add.BOOLOP.25d1d5ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_add BOOLOP 25d1d5ab",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if at is not None and minute <= at:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if at is not None or minute <= at:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_add.CMP_BOUND.25d1d5ab.json b/tests/mutation_ledger/killed_by/debugger.py/trace_add.CMP_BOUND.25d1d5ab.json
new file mode 100644
index 0000000000..0eaf52678d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_add.CMP_BOUND.25d1d5ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_add CMP_BOUND 25d1d5ab",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if at is not None and minute <= at:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if at is not None and minute < at:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.25d1d5ab.json b/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.25d1d5ab.json
new file mode 100644
index 0000000000..bdcd0e41f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.25d1d5ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_add GUARD_OFF 25d1d5ab",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if at is not None and minute <= at:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.4e311860.json b/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.4e311860.json
new file mode 100644
index 0000000000..a752dd6b3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.4e311860.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_add GUARD_OFF 4e311860",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if minute.date() != block[\"start\"].date():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.fb2a3370.json b/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.fb2a3370.json
new file mode 100644
index 0000000000..660b1b0f1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_add.GUARD_OFF.fb2a3370.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_add GUARD_OFF fb2a3370",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if key not in cols:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_add.RETURN_DEL.80a0007e.json b/tests/mutation_ledger/killed_by/debugger.py/trace_add.RETURN_DEL.80a0007e.json
new file mode 100644
index 0000000000..8d382f0f5f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_add.RETURN_DEL.80a0007e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_add RETURN_DEL 80a0007e",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_cell.GUARD_OFF.4cd28db0.json b/tests/mutation_ledger/killed_by/debugger.py/trace_cell.GUARD_OFF.4cd28db0.json
new file mode 100644
index 0000000000..654c001c2d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_cell.GUARD_OFF.4cd28db0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_cell GUARD_OFF 4cd28db0",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if state is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_cell.GUARD_OFF.98e4df50.json b/tests/mutation_ledger/killed_by/debugger.py/trace_cell.GUARD_OFF.98e4df50.json
new file mode 100644
index 0000000000..4f3c838c47
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_cell.GUARD_OFF.98e4df50.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_cell GUARD_OFF 98e4df50",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if state in _TRACE_WORDS:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_cell.RETURN_DEL.279cc236.json b/tests/mutation_ledger/killed_by/debugger.py/trace_cell.RETURN_DEL.279cc236.json
new file mode 100644
index 0000000000..e47c62b62f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_cell.RETURN_DEL.279cc236.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_cell RETURN_DEL 279cc236",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return _trace_text(state) if entity_id.partition(\".\")[0] in TRACE_TEXT_DOMAINS else TRACE_GAP",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_columns.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..f6d0b93f7a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_columns RETURN_DEL a8227ccf",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.BOOLOP.13155644.json b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.BOOLOP.13155644.json
new file mode 100644
index 0000000000..321a0f2256
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.BOOLOP.13155644.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_columns.walk BOOLOP 13155644",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if isinstance(node, str) and replay_doc.ENTITY_ID.match(node):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if isinstance(node, str) or replay_doc.ENTITY_ID.match(node):`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.1212bf82.json b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.1212bf82.json
new file mode 100644
index 0000000000..f5b2cdec55
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.1212bf82.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_columns.walk GUARD_OFF 1212bf82",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        elif isinstance(node, list):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.13155644.json b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.13155644.json
new file mode 100644
index 0000000000..f652af5a1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.13155644.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_columns.walk GUARD_OFF 13155644",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if isinstance(node, str) and replay_doc.ENTITY_ID.match(node):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.88d2030a.json b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.88d2030a.json
new file mode 100644
index 0000000000..1d07069460
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_columns.walk.GUARD_OFF.88d2030a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_columns.walk GUARD_OFF 88d2030a",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        elif isinstance(node, Mapping):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_open.RETURN_DEL.bc19da18.json b/tests/mutation_ledger/killed_by/debugger.py/trace_open.RETURN_DEL.bc19da18.json
new file mode 100644
index 0000000000..c9a5f1659d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_open.RETURN_DEL.bc19da18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_open RETURN_DEL bc19da18",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return {\"start\": minute, \"at\": None, \"n\": 0, \"gap\": [], \"cols\": {}, \"last\": {}}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/debugger.py/trace_summary.GUARD_OFF.02ee7100.json b/tests/mutation_ledger/killed_by/debugger.py/trace_summary.GUARD_OFF.02ee7100.json
new file mode 100644
index 0000000000..ba40efa9df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/debugger.py/trace_summary.GUARD_OFF.02ee7100.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/debugger.py:trace_summary GUARD_OFF 02ee7100",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if not spans:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.GUARD_OFF.531ac815.json b/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.GUARD_OFF.531ac815.json
new file mode 100644
index 0000000000..f2c2b52c92
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.GUARD_OFF.531ac815.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/diagnostics.py:async_get_config_entry_diagnostics GUARD_OFF 531ac815",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if collector is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.RETURN_DEL.29978684.json b/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.RETURN_DEL.29978684.json
new file mode 100644
index 0000000000..7fa49d3d59
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.RETURN_DEL.29978684.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/diagnostics.py:async_get_config_entry_diagnostics RETURN_DEL 29978684",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    return redact({**sections, \"debug\": bundle})",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.RETURN_DEL.761dddb6.json b/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.redact.RETURN_DEL.21f991df.json
similarity index 71%
rename from tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.RETURN_DEL.761dddb6.json
rename to tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.redact.RETURN_DEL.21f991df.json
index 6561ec1515..22fe4a780c 100644
--- a/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.RETURN_DEL.761dddb6.json
+++ b/tests/mutation_ledger/killed_by/diagnostics.py/async_get_config_entry_diagnostics.redact.RETURN_DEL.21f991df.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/diagnostics.py:async_get_config_entry_diagnostics RETURN_DEL 761dddb6",
+  "anchor": "custom_components/heatpump_optimizer/diagnostics.py:async_get_config_entry_diagnostics.redact RETURN_DEL 21f991df",
   "killed_by": "tests/debug_collect.py",
-  "old": "    return redacted",
+  "old": "        return redacted",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/diagnostics_view.GUARD_OFF.2a6c1ef3.json b/tests/mutation_ledger/killed_by/draw_range.py/diagnostics_view.GUARD_OFF.2a6c1ef3.json
new file mode 100644
index 0000000000..c8c641d226
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/diagnostics_view.GUARD_OFF.2a6c1ef3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:diagnostics_view GUARD_OFF 2a6c1ef3",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if stored[\"samples\"]:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/diagnostics_view.GUARD_OFF.8317c37e.json b/tests/mutation_ledger/killed_by/draw_range.py/diagnostics_view.GUARD_OFF.8317c37e.json
new file mode 100644
index 0000000000..1c1f815694
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/diagnostics_view.GUARD_OFF.8317c37e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:diagnostics_view GUARD_OFF 8317c37e",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if \"map_rows\" in stored:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json b/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json
new file mode 100644
index 0000000000..c4139c6e52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:<module> CONST 745545cd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "FAST_MODE_SETTLE_TAUS = 3.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`FAST_MODE_SETTLE_TAUS = 6.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json
new file mode 100644
index 0000000000..15450e1f4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power GUARD_OFF 1dc96d9b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    if fits(q, bound):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json
new file mode 100644
index 0000000000..7c06486ccd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._slab_outcome CLAMP_DROP 016f09c9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        gains_kw = float(np.clip(gains_kw, 0.0, 2.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`gains_kw = float((gains_kw))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json
new file mode 100644
index 0000000000..7bbc98aa9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._slab_outcome GUARD_OFF 0e512205",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if refusal is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json
new file mode 100644
index 0000000000..d182515bcc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND 628390f0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if hw <= UA_ADOPTION_HALFWIDTH_BAR:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if hw < UA_ADOPTION_HALFWIDTH_BAR:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json
new file mode 100644
index 0000000000..7bf1f88299
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND 9330e956",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`or self._baseline_temp is None or not 1e-3 < dt < 2.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json
new file mode 100644
index 0000000000..e8417e096e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 7c0715b8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        prior_sd = 0.5 / max(self.config.thermal_mass_prior, 0.1)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`prior_sd = 0.5 / (self.config.thermal_mass_prior)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json
new file mode 100644
index 0000000000..5183548452
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP bea40588",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        k_hat = max(float(pass1[0]), 0.0)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`k_hat = (float(pass1[0]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json
new file mode 100644
index 0000000000..f63cbd8f33
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP e8d1b88d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            gains_kw = float(np.clip(gains_kw, 0.0, 2.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`gains_kw = float((gains_kw))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json
new file mode 100644
index 0000000000..18a44faf53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 1c5445b4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json
new file mode 100644
index 0000000000..4f8b9eb3e1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 20f2f43d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if rank < 2:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if rank <= 2:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json
new file mode 100644
index 0000000000..6c1922ae1c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 3e0642e4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(rows) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(rows) <= 5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json
new file mode 100644
index 0000000000..77396dd379
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 7025e9c1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if abs(den) > 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if abs(den) >= 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json
new file mode 100644
index 0000000000..2674813249
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(usable) <= 6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json
new file mode 100644
index 0000000000..41e948d56b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 9b28838f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and abs(drift_c_per_h) <= self.config.sensor_drift_prior_c_per_h`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json
new file mode 100644
index 0000000000..fe3c71ea9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND d2773033",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if dt_h < 1e-3 or dt_h > 2.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json
new file mode 100644
index 0000000000..37d755b971
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND dbfdf84b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (-0.5 < gains_kw <= 2.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json
new file mode 100644
index 0000000000..259f1b724d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e0931a59",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if drift_c_per_h is not None and a.shape[1] > 4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json
new file mode 100644
index 0000000000..f5b02fd177
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e99b2bc2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(d2_all) >= 3:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(d2_all) > 3:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json
new file mode 100644
index 0000000000..5a33fb06de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 20f2f43d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if rank < 2:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json
new file mode 100644
index 0000000000..7188f4bf8a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 3e0642e4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(rows) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json
new file mode 100644
index 0000000000..0b1412a5df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 8ea824b2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if h_prev <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json
new file mode 100644
index 0000000000..c70931a285
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 9304334f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if drift_c_per_h is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json
new file mode 100644
index 0000000000..4a04e0957e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CLAMP_DROP 6ca2df8a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.log(max(ua0, 1e-3)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.log((ua0)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json
new file mode 100644
index 0000000000..96f30081a0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CLAMP_DROP 73b72613",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.log(max(cr0 * mult, 1e-2)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.log((cr0 * mult)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json
new file mode 100644
index 0000000000..3075e8e222
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND 21c9402c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if cost < best_cost:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if cost <= best_cost:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json
new file mode 100644
index 0000000000..2532097d3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(usable) <= 6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json
new file mode 100644
index 0000000000..cb39c7ac06
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND d0694ab6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if bool(np.any((dts < 1e-3) | (dts > 2.0))):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json
new file mode 100644
index 0000000000..a913de8e2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab GUARD_OFF 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json
new file mode 100644
index 0000000000..633024561f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve BOOLOP 32465940",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if np.isfinite(next_cost) and next_cost < cost:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if np.isfinite(next_cost) or next_cost < cost:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json
new file mode 100644
index 0000000000..22bf90ff93
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CLAMP_DROP 32da5ad4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.clip(candidate[clip[0]], clip[1], clip[2])",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`(candidate[clip[0]])`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json
new file mode 100644
index 0000000000..d5c5a616cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CMP_BOUND cd9b1eb9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if x.size >= 3:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if x.size > 3:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json
new file mode 100644
index 0000000000..8388e3ed0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth CMP_BOUND 501fd0e7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if solution.shape[0] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if solution.shape[0] > 4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json
new file mode 100644
index 0000000000..dd02042c75
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth GUARD_OFF 501fd0e7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if solution.shape[0] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json
new file mode 100644
index 0000000000..df3c143e9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND ae78329c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json
new file mode 100644
index 0000000000..ed7eff9de9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal GUARD_OFF ae78329c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json
new file mode 100644
index 0000000000..cf644b7c5b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series CMP_BOUND 9cd2a896",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if len(dts) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(dts) <= 5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json b/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json
new file mode 100644
index 0000000000..77c702624c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_valve_regulates CMP_BOUND 5aed2efd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return _held_state(model, observed, outdoor).buffer_tank_temperature >= flow - 0.01",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return _held_state(model, observed, outdoor).buffer_tank_temperature > flow - 0.01`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json b/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json
new file mode 100644
index 0000000000..05c1be348c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:adoption_decision CMP_BOUND 1b70e91e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not base_u > 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not base_u >= 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json
new file mode 100644
index 0000000000..30ca1aa6de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_identifiability CMP_BOUND 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json
new file mode 100644
index 0000000000..7ae0399952
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CLAMP_DROP b592c18f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`settle_band = (config.settle_hours)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json
new file mode 100644
index 0000000000..4b4483b8a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CMP_BOUND bf407db9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if FAST_MODE_SETTLE_TAUS * tau_fast <= settle_band:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if FAST_MODE_SETTLE_TAUS * tau_fast < settle_band:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json
new file mode 100644
index 0000000000..b5ce213865
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CMP_BOUND f4619cef",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band >= 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json
new file mode 100644
index 0000000000..988f15c4e6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_tau_fast CMP_BOUND 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/nightly_ha.py b/tests/nightly_ha.py
index a156b1d573..78a1fa735c 100644
--- a/tests/nightly_ha.py
+++ b/tests/nightly_ha.py
@@ -110,7 +110,8 @@ saves in menu mode, and dumps any stall while it is open.
 A16 is the size check the debugger pre-study owed this lane (#1940, its
 section 8): a planted week goes through ``diagnostics`` and then the file the
 diagnostics download writes (``ha_download_writer``), once as many rows as
-``INLINE_CAP_BYTES`` carries inline, less a 512-row margin (carried whole, the
+``INLINE_CAP_BYTES`` carries inline beside the entry's other keys as measured
+(``debugger.rest_bytes``), less a 512-row margin (carried whole, the
 file within the cap), and once a megabyte past it (the summary, the file
 within the cap).
 
@@ -991,11 +992,14 @@ async def _async_check_a16(checks: Checks, hass, entry) -> None:
     per_row = (debugger.download_bytes({"cycle_rows": [row, row]})
                - debugger.download_bytes({"cycle_rows": [row]}))
     try:
-        # As many rows as the cap carries inline, less 512 for the coordinator
-        # snapshot the download adds to the bundle.
+        # As many rows as the cap carries inline: the cap less the entry's other
+        # keys as the download measures them, the headroom and the empty bundle
+        # (its coordinator snapshot included), and a 512-row margin.
         collector.rows = []
-        base = debugger.download_bytes(await collector.async_bundle(coord))
-        inline_rows = (cap - debugger.DOWNLOAD_HEADROOM_BYTES - base) // per_row - 512
+        empty = await diag.async_get_config_entry_diagnostics(hass, entry)
+        rest = debugger.rest_bytes({k: v for k, v in empty.items() if k != "debug"})
+        base = debugger.download_bytes(empty["debug"])
+        inline_rows = (cap - rest - debugger.DOWNLOAD_HEADROOM_BYTES - base) // per_row - 512
         collector.rows = [row] * inline_rows
         inline = await diag.async_get_config_entry_diagnostics(hass, entry)
         # A megabyte or so past it, the rows sharing one dict.
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index d1e7e8208b..c9e8c3ce0d 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -3846,6 +3846,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/gates",
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
     "dev/audit/rounds/round11/D3/judge-retake/sysid",
+    "dev/audit/rounds/round11/D3/pins-fabric",
     "dev/audit/rounds/round11/D3/pins-plant",
     "dev/audit/rounds/round11/D3/pins-solver",
     "dev/audit/rounds/round11/D3/s1",
@@ -3893,6 +3894,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach",
     "dev/audit/rounds/round11/D3/s2/run_prev",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
     "dev/audit/rounds/round11/D4",
     "dev/audit/rounds/round11/D4/leads",
     "dev/audit/rounds/round11/D4/s1",
@@ -4646,6 +4655,7 @@
     "tests/nightly_ha.py",
     "tests/nightly_status.py",
     "tests/plan_view.py",
+    "tests/plants.py",
     "tests/profiles.py",
     "tests/replay.py",
     "tests/rolling.py",
@@ -7422,6 +7432,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/gates/.gitattributes",
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red/.gitattributes",
     "dev/audit/rounds/round11/D3/judge-retake/sysid/.gitattributes",
+    "dev/audit/rounds/round11/D3/pins-fabric/.gitattributes",
     "dev/audit/rounds/round11/D3/pins-plant/.gitattributes",
     "dev/audit/rounds/round11/D3/pins-solver/.gitattributes",
     "dev/audit/rounds/round11/D3/s1/.gitattributes",
@@ -7469,6 +7480,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach/.gitattributes",
     "dev/audit/rounds/round11/D3/s2/run_prev/.gitattributes",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3/.gitattributes",
     "dev/audit/rounds/round11/D4/.gitattributes",
     "dev/audit/rounds/round11/D4/leads/.gitattributes",
     "dev/audit/rounds/round11/D4/s1/.gitattributes",
@@ -8767,6 +8786,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/gates",
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
     "dev/audit/rounds/round11/D3/judge-retake/sysid",
+    "dev/audit/rounds/round11/D3/pins-fabric",
     "dev/audit/rounds/round11/D3/pins-plant",
     "dev/audit/rounds/round11/D3/pins-solver",
     "dev/audit/rounds/round11/D3/s1",
@@ -8814,6 +8834,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach",
     "dev/audit/rounds/round11/D3/s2/run_prev",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
     "dev/audit/rounds/round11/D4",
     "dev/audit/rounds/round11/D4/leads",
     "dev/audit/rounds/round11/D4/s1",
diff --git a/tools/replay/dbg_bundle_gen.py b/tools/replay/dbg_bundle_gen.py
index 02e8b344a5..4dbab9357d 100644
--- a/tools/replay/dbg_bundle_gen.py
+++ b/tools/replay/dbg_bundle_gen.py
@@ -1,11 +1,13 @@
 #!/usr/bin/env python3
-"""Generate a synthetic-week ``hpo-debug/1`` debugger bundle.
+"""Generate a synthetic-week ``hpo-debug/2`` debugger bundle.
 
 Promoted from the R9-DBG-0 prototype at ``eae236d66``. Drives
 ``tests/replay.py:run_fixture`` over the committed DHW-only fixture repeated
 day by day, records a slim per-cycle row plus one payload snapshot per day,
 and harvests every ``heatpump_optimizer_*`` store document from the HA-stub
-disk.
+disk. Its minute trace is the fixture's mapped inputs sampled each minute
+through the collector's own encoder (``debugger.trace_cell``, ``trace_add``), so
+a replay of the trace and of the replay half read the same week.
 
     PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 7 --out DIR
     PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 1 --out DIR
@@ -67,6 +69,39 @@ def extend_fixture(days: int) -> dict:
     return fixture
 
 
+def _value_at(rows: list, minute) -> str | None:
+    """The state in force at ``minute`` in sorted export rows, ``None`` before them."""
+    from datetime import datetime
+    found = None
+    for updated, state, _attrs, _reported in rows:
+        if datetime.fromisoformat(updated) > minute:
+            break
+        found = state
+    return found
+
+
+def trace_blocks(fixture: dict) -> list[dict]:
+    """The fixture's window sampled each minute as the collector samples it."""
+    from datetime import datetime, timezone
+    from heatpump_optimizer import debugger
+    entry = fixture["entry"]
+    columns = debugger.trace_columns({**entry.get("data", {}), **entry.get("options", {})})
+    states = fixture["states"]
+    minute = datetime.fromisoformat(fixture["window"]["start"]).astimezone(timezone.utc)
+    end = datetime.fromisoformat(fixture["window"]["end"]).astimezone(timezone.utc)
+    blocks, block = [], None
+    while minute < end:
+        cells = {key: debugger.trace_cell(eid, _value_at(states.get(eid, []), minute))
+                 for key, eid in columns.items()}
+        if block is None or not debugger.trace_add(block, minute, cells):
+            if block is not None:
+                blocks.append(debugger.trace_encode(block))
+            block = debugger.trace_open(minute)
+            debugger.trace_add(block, minute, cells)
+        minute += debugger.TRACE_EVERY
+    return blocks + ([debugger.trace_encode(block)] if block else [])
+
+
 def build_bundle(days: int, drop: set[str] | None = None) -> dict:
     drop = drop or set()
     fixture = extend_fixture(days)
@@ -111,6 +146,8 @@ def build_bundle(days: int, drop: set[str] | None = None) -> dict:
             "outdoor_temp": data.get("outdoor_temperature"),
             "dhw_temp": data.get("dhw_temperature"),
             "accuracy_sample": sample,
+            "learners_frozen": data.get("learners_frozen"),
+            "input_health": data.get("input_health"),
         }
         for key in drop:
             row.pop(key, None)
@@ -145,9 +182,14 @@ def build_bundle(days: int, drop: set[str] | None = None) -> dict:
         diagnostics_view = diag_mod._coordinator_snapshot(coord)
 
     version = (ROOT / "VERSION").read_text().strip()
+    from heatpump_optimizer import debugger
+    trace = trace_blocks(fixture)
     return {
         "schema": SCHEMA,
         "manifest": {
+            "sections": dict(debugger.SECTION_VERSIONS),
+            "trace": debugger.trace_summary(trace),
+            "dropped": [],
             "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "generator": GENERATOR,
             "integration_version": version,
@@ -157,6 +199,8 @@ def build_bundle(days: int, drop: set[str] | None = None) -> dict:
             "dropped_slim_fields": sorted(drop),
         },
         "replay": fixture,
+        "trace": trace,
+        "lifecycle": [],
         "cycle_rows": rows,
         "payload_snapshots": payload_snapshots,
         "stores": stores,
@@ -169,9 +213,34 @@ def gate_checks() -> list[tuple[str, bool, str]]:
     one = extend_fixture(1)
     two = extend_fixture(2)
     entity = next(iter(one["states"]))
+    from datetime import datetime, timezone
+    from heatpump_optimizer import debugger
+    blocks = trace_blocks(one)
+    decoded = debug_ingest.decode_trace(blocks)
+    columns = debugger.trace_columns({**one["entry"]["data"], **one["entry"].get("options", {})})
+    window = [datetime.fromisoformat(one["window"][k]).astimezone(timezone.utc)
+              for k in ("start", "end")]
+
+    def held(eid: str, minute) -> str:  # the oracle: the newest row not after the minute
+        rows = [r for r in one["states"].get(eid, []) if datetime.fromisoformat(r[0]) <= minute]
+        return debugger.trace_cell(eid, rows[-1][1] if rows else None)
+
+    probes = [0, 600, len(decoded["minutes"]) - 1]
+    wrong = [(key, i) for key, eid in columns.items() for i in probes
+             if (decoded["cols"][key][i] or debugger.TRACE_GAP) != held(eid, decoded["minutes"][i])]
     return [
-        ("debug generator: schema id is hpo-debug/1",
-         SCHEMA == "hpo-debug/1", SCHEMA),
+        ("debug generator: the trace arm samples every minute of the window, in UTC-day blocks",
+         decoded["minutes"][0] == window[0] and decoded["minutes"][-1] == window[1] - debugger.TRACE_EVERY
+         and decoded["missing"] == 0 and len(blocks) == 2
+         and debugger.trace_summary(blocks)["minutes"] == 1440,
+         f"{decoded['minutes'][0]} {decoded['minutes'][-1]} {len(blocks)}"),
+        ("debug generator: each traced minute holds the cell of the state in force then",
+         not wrong and len(columns) > 3, str(wrong[:5])),
+        ("debug generator: before an entity's first row no state is in force",
+         _value_at([], window[0]) is None
+         and _value_at(one["states"][entity], window[0] - debugger.TRACE_EVERY * 10 ** 6) is None, ""),
+        ("debug generator: schema id is hpo-debug/2",
+         SCHEMA == "hpo-debug/2", SCHEMA),
         ("debug generator: extend_fixture(1) keeps the committed window",
          one["window"] == json.loads(FIXTURE.read_text())["window"],
          str(one["window"])),
diff --git a/tools/replay/debug_ingest.py b/tools/replay/debug_ingest.py
index c727bd7ae5..8e127fb478 100644
--- a/tools/replay/debug_ingest.py
+++ b/tools/replay/debug_ingest.py
@@ -1,11 +1,18 @@
 #!/usr/bin/env python3
-"""Ingest and validate an ``hpo-debug/1`` debugger bundle.
+"""Ingest and validate an ``hpo-debug/1`` or ``hpo-debug/2`` debugger bundle.
 
 Generalises the R9-DBG-0 smoke (``dbg_ingest_smoke.py`` at ``eae236d66``):
 schema and manifest, ``export.violations`` over the replay half with a
 planted-credential null control, every store document through
 ``store._sanitize`` and ``AccuracyTracker.from_dict``, and the accuracy
 monitor re-derived from the store window vs the bundle's own cycle rows.
+Version 2 adds the minute trace and the lifecycle rows (R10-DRAW-MAP-EVIDENCE
+part F): every trace block decodes to its own count, the manifest's minutes and
+missing minutes are re-derived, no trace key is spelled like an entity id, and
+a cell either diagnostics pass redacted is counted as a flagged gap. On a
+version 1 bundle each of those checks is unfinished, never passed. The last
+sweep in the download's draw-range view is read with each level weighed by its
+steady minutes (``sweep_levels``); with no sweep on record it is unfinished.
 
     PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_ingest.py --bundle B.json
     PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_ingest.py --bundle B.json --corrupt accuracy
@@ -18,6 +25,7 @@ import importlib.util
 import json
 import os
 import sys
+from datetime import datetime, timedelta
 from pathlib import Path
 
 for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
@@ -31,7 +39,13 @@ for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"
     if s not in sys.path:
         sys.path.insert(0, s)
 
-SCHEMA = "hpo-debug/1"
+SCHEMAS = ("hpo-debug/1", "hpo-debug/2")
+SCHEMA = SCHEMAS[-1]
+#: ``homeassistant.components.diagnostics.REDACTED``: what both passes write.
+REDACTED = "**REDACTED**"
+TRACE_GAP = "~"  # ``debugger.TRACE_GAP``
+TRACE_CHECKS = ("trace-present", "trace-decodes", "trace-manifest", "trace-keys",
+                "trace-arbiter", "lifecycle-rows")
 PLANTED_SECRET = "sk-ant-api03-abcdefghijklmnop1234567890"
 
 
@@ -72,18 +86,156 @@ def unwrap_download(doc: dict) -> dict:
 class Results:
     def __init__(self) -> None:
         self.fails: list[str] = []
+        self.passed: list[str] = []
+        self.unfinished: list[str] = []
 
     def check(self, name: str, ok: bool, note: str = "") -> None:
         mark = "ok" if ok else "FAIL"
         print(f"  {mark}: {name}" + (f" -- {note}" if note else ""))
-        if not ok:
-            self.fails.append(name)
+        (self.passed if ok else self.fails).append(name)
+
+    def unfinish(self, name: str, why: str) -> None:
+        """A check the bundle cannot answer: neither passed nor failed."""
+        print(f"  unfinished: {name} -- {why}")
+        self.unfinished.append(name)
+
+
+def decode_trace(blocks: list) -> dict:
+    """The trace as ``minutes`` (each sampled minute) and ``cols`` (key -> the value
+    in force at each, ``None`` for a gap), with what could not be read.
+
+    An empty cell repeats the cell before it; ``TRACE_GAP`` is no reading; a cell
+    holding ``REDACTED`` is a gap counted under ``redacted``. A column whose cell
+    count is not its block's (a redaction that spanned a separator) is a gap
+    for that block, listed under ``broken``.
+    """
+    minutes: list[datetime] = []
+    cols: dict[str, list] = {}
+    redacted: dict[str, int] = {}
+    broken: list[str] = []
+    for index, block in enumerate(blocks):
+        n, gaps = block.get("n"), str(block.get("gap", "")).split(",")
+        if not isinstance(n, int) or len(gaps) != n or not all(c.isdigit() for c in gaps if c):
+            broken.append(f"block {index}: gap")
+            continue
+        at = datetime.fromisoformat(block["start"])
+        offset = len(minutes)
+        for i, cell in enumerate(gaps):
+            at += timedelta(minutes=(1 + int(cell or 0)) if i else 0)
+            minutes.append(at)
+        for series in cols.values():
+            series.extend([None] * n)
+        for key, text in (block.get("cols") or {}).items():
+            series = cols.setdefault(key, [None] * (offset + n))
+            cells = str(text).split(",")
+            if len(cells) != n:
+                broken.append(f"block {index}: {key}")
+                continue
+            value = None
+            for i, cell in enumerate(cells):
+                if REDACTED in cell:
+                    value, redacted[key] = None, redacted.get(key, 0) + 1
+                elif cell:
+                    value = None if cell == TRACE_GAP else cell
+                series[offset + i] = value
+    span = int((minutes[-1] - minutes[0]) / timedelta(minutes=1)) + 1 if minutes else 0
+    return {"minutes": minutes, "cols": cols, "redacted": redacted, "broken": broken,
+            "missing": span - len(minutes)}
+
+
+def trace_stage(bundle: dict, results: Results) -> None:
+    """Stage 5: the trace and the lifecycle rows; unfinished on a version 1 bundle."""
+    print("stage 5: the minute trace and the lifecycle rows")
+    if bundle.get("schema") != "hpo-debug/2":
+        for name in TRACE_CHECKS:
+            results.unfinish(name, f"{bundle.get('schema')!r} carries no trace")
+        return
+    summary = (bundle.get("manifest") or {}).get("trace") or {}
+    decoded = decode_trace(bundle.get("trace") or [])
+    keys = list(decoded["cols"])
+    print(f"RESULT trace_minutes={len(decoded['minutes'])} unit=count")
+    print(f"RESULT trace_missing_minutes={decoded['missing']} unit=count")
+    print(f"RESULT trace_columns={len(keys)} unit=count")
+    print(f"RESULT trace_redacted_cells={sum(decoded['redacted'].values())} unit=count")
+    results.check("trace-present", bool(decoded["minutes"]), f"{len(keys)} columns")
+    results.check("trace-decodes", not decoded["broken"], "; ".join(decoded["broken"]))
+    results.check("trace-manifest", summary.get("minutes") == len(decoded["minutes"])
+                  and summary.get("missing_minutes") == decoded["missing"],
+                  f"manifest={summary.get('minutes')}/{summary.get('missing_minutes')} "
+                  f"decoded={len(decoded['minutes'])}/{decoded['missing']}")
+    results.check("trace-keys", not any("." in key for key in keys),
+                  ",".join(k for k in keys if "." in k))
+    if summary.get("arbiter") == "present":
+        results.check("trace-arbiter", any(k.startswith("arbiter/") for k in keys))
+    else:
+        results.unfinish("trace-arbiter", str(summary.get("arbiter")))
+    rows = bundle.get("lifecycle")
+    results.check("lifecycle-rows", isinstance(rows, list) and all(
+        isinstance(r, dict) and {"t", "event"} <= r.keys() for r in rows),
+        f"{len(rows) if isinstance(rows, list) else rows!r} rows")
+
+
+def sweep_levels(record: object) -> dict | None:
+    """``draw_range.diagnostics_view``'s ``last_sweep`` as a fit may read it.
+
+    A level is weighed by its steady minutes, never by its presence: one under
+    ``draw_range.SEGMENT_STEADY_MIN`` of them, or with no drawn mean, is
+    ``collapsed`` and never a point. ``kept`` rows are ``(level_kw,
+    drawn_mean_kw, steady_minutes)``. ``None`` for a record whose shape is not
+    the sweep's.
+    """
+    from heatpump_optimizer.draw_range import SEGMENT_STEADY_MIN
+    levels = record.get("levels") if isinstance(record, dict) else None
+    if not isinstance(levels, list) or not all(isinstance(level, dict) for level in levels):
+        return None
+    kept, collapsed = [], []
+    for level in levels:
+        cells = [level.get(key) for key in ("level_kw", "drawn_mean_kw", "steady_minutes")]
+        read = all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in cells)
+        if read and cells[2] >= SEGMENT_STEADY_MIN:
+            kept.append(tuple(float(c) for c in cells))
+        else:
+            collapsed.append(level.get("level_kw"))
+    return {"kept": kept, "collapsed": collapsed}
+
+
+def sweep_fit(points: list[tuple[float, float, float]]) -> tuple[float, float] | None:
+    """Drawn mean on level, least squares with each point weighed by its third
+    cell (its steady minutes): ``(gain, offset_kw)``, or ``None`` under two
+    distinct levels."""
+    total = sum(w for _x, _y, w in points)
+    if total <= 0 or len({x for x, _y, _w in points}) < 2:
+        return None
+    mx = sum(x * w for x, _y, w in points) / total
+    my = sum(y * w for _x, y, w in points) / total
+    sxx = sum(w * (x - mx) ** 2 for x, _y, w in points)
+    gain = sum(w * (x - mx) * (y - my) for x, y, w in points) / sxx
+    return gain, my - gain * mx
+
+
+def sweep_stage(bundle: dict, results: Results) -> None:
+    """Stage 6: the last sweep's yield in the download's draw-range view."""
+    print("stage 6: the last sweep, each level weighed by its steady minutes")
+    view = (bundle.get("diagnostics") or {}).get("draw_range")
+    record = view.get("last_sweep") if isinstance(view, dict) else None
+    if record is None:
+        results.unfinish("sweep-levels", "no sweep on record in the draw-range view")
+        return
+    levels = sweep_levels(record)
+    results.check("sweep-levels", levels is not None, f"last_sweep is {type(record).__name__}")
+    if levels is None:
+        return
+    fit = sweep_fit(levels["kept"])
+    print(f"RESULT sweep_levels_kept={len(levels['kept'])} unit=count")
+    print(f"RESULT sweep_levels_collapsed={len(levels['collapsed'])} unit=count")
+    print(f"RESULT sweep_steady_minutes={sum(w for _x, _y, w in levels['kept']):g} unit=minute")
+    print(f"RESULT sweep_draw_on_level_gain={'none' if fit is None else round(fit[0], 3)} unit=ratio")
 
 
 def ingest(bundle: dict, *, corrupt: str = "") -> Results:
     results = Results()
     print("stage 1: schema and manifest")
-    results.check("schema", bundle.get("schema") == SCHEMA,
+    results.check("schema", bundle.get("schema") in SCHEMAS,
                   f"schema={bundle.get('schema')!r}")
     manifest = bundle.get("manifest") or {}
     results.check("manifest-cycles", isinstance(manifest.get("cycles"), int)
@@ -175,6 +327,8 @@ def ingest(bundle: dict, *, corrupt: str = "") -> Results:
                       f"shared={len(shared)}/{len(held)}")
     else:
         results.check("bias-rederived", False, "no accuracy samples to re-derive")
+    trace_stage(bundle, results)
+    sweep_stage(bundle, results)
     return results
 
 
@@ -189,8 +343,12 @@ def _mini_bundle() -> dict:
     }
     return {
         "schema": SCHEMA,
-        "manifest": {"cycles": 1, "integration_version": "gate", "days": 1},
+        "manifest": {"cycles": 1, "integration_version": "gate", "days": 1,
+                     "trace": {"minutes": 3, "missing_minutes": 1, "arbiter": "absent: gate"}},
         "replay": replay,
+        "trace": [{"start": "2026-01-15T12:00:00+00:00", "n": 3, "gap": "0,,1",
+                   "cols": {"indoor_temp_entity": "21.5,,21.75", "heat_pump_mode_entity": "heat,,~"}}],
+        "lifecycle": [{"t": "2026-01-15T12:00:00+00:00", "event": "start", "version": "gate"}],
         "cycle_rows": [{"t": sample["t"], "accuracy_sample": {
             k: sample[k] for k in sample if k != "t"}}],
         "payload_snapshots": [],
@@ -252,6 +410,7 @@ def _via_file(doc: dict, reader=None) -> dict:
 def gate_checks() -> list[tuple[str, bool, str]]:
     """Cheap ingest arms for ``tests/entities.py``; no coordinator tick."""
     import io
+    import tempfile
     from contextlib import redirect_stdout
     bundle = _mini_bundle()
     buf = io.StringIO()
@@ -265,6 +424,46 @@ def gate_checks() -> list[tuple[str, bool, str]]:
     repeat = _quiet_ingest(_tail_repeat_bundle())
     tampered = _quiet_ingest(_tail_repeat_bundle(tamper=True))
     disjoint = _quiet_ingest(_tail_repeat_bundle(disjoint=True))
+    older = _quiet_ingest({**copy.deepcopy(bundle), "schema": "hpo-debug/1"})
+    split = copy.deepcopy(bundle)
+    split["trace"][0]["cols"]["heat_pump_mode_entity"] = REDACTED + ",~"
+    cut = _quiet_ingest(split)
+    hidden = copy.deepcopy(bundle)
+    hidden["trace"][0]["cols"]["heat_pump_mode_entity"] = f"heat,{REDACTED},"
+    decoded = decode_trace(hidden["trace"])
+    good = bundle["trace"][0]
+    gaps = [decode_trace([{**good, "gap": gap}])["broken"] for gap in ("0,", "0,x,1")]
+    dotted = copy.deepcopy(bundle)
+    dotted["trace"][0]["cols"]["sensor.indoor"] = "1,,"
+    keyed = _quiet_ingest(dotted)
+
+    def variant(**change) -> Results:
+        changed = copy.deepcopy(bundle)
+        for key, value in change.items():
+            *path, last = key.split("__")
+            node = changed
+            for part in path:
+                node = node[part]
+            node[last] = value
+        return _quiet_ingest(changed)
+
+    arms = {
+        "schema": variant(schema="hpo-debug/9").fails,
+        "empty": variant(trace=[]).fails,
+        "manifest": variant(manifest__trace={**bundle["manifest"]["trace"], "minutes": 4}).fails,
+        "claimed": variant(manifest__trace={**bundle["manifest"]["trace"], "arbiter": "present"}).fails,
+        "lifecycle": variant(lifecycle=[{"t": "2026-01-15T12:00:00+00:00"}]).fails,
+    }
+    present = copy.deepcopy(bundle)
+    present["manifest"]["trace"]["arbiter"] = "present"
+    present["trace"][0]["cols"]["arbiter/origin"] = "plan,,"
+    arbiter = _quiet_ingest(present)
+    lead = decode_trace([{**good, "cols": {"a": "5,,", "b": ",,7"}}])["cols"]["b"]
+    with tempfile.TemporaryDirectory() as tmp:
+        path = Path(tmp) / "bundle.json"
+        path.write_text(json.dumps(bundle))
+        with redirect_stdout(io.StringIO()):
+            rc = main(["--bundle", str(path)])
     return [
         ("debug ingest: schema, stores, accuracy, bias, planted leak",
          not clean.fails, ",".join(clean.fails)),
@@ -284,6 +483,89 @@ def gate_checks() -> list[tuple[str, bool, str]]:
          "bias-rederived" in tampered.fails, ",".join(tampered.fails)),
         ("debug ingest: rows sharing no sample with the store fail bias-rederived (not vacuous)",
          "bias-rederived" in disjoint.fails, ",".join(disjoint.fails)),
+        ("debug ingest: an hpo-debug/1 bundle leaves every trace check unfinished, none passed",
+         set(TRACE_CHECKS) <= set(older.unfinished)
+         and not set(TRACE_CHECKS) & set(older.passed + older.fails),
+         f"unfinished={older.unfinished} passed={older.passed}"),
+        ("debug ingest: a trace column a redaction shortened fails trace-decodes",
+         "trace-decodes" in cut.fails, ",".join(cut.fails)),
+        ("debug ingest: a redacted cell decodes as a counted gap, and the next empty cell "
+         "repeats the gap, not the value before it",
+         decoded["cols"]["heat_pump_mode_entity"] == ["heat", None, None]
+         and decoded["redacted"] == {"heat_pump_mode_entity": 1}
+         and decoded["cols"]["indoor_temp_entity"] == ["21.5", "21.5", "21.75"]
+         and decoded["missing"] == 1, str(decoded["cols"])),
+        ("debug ingest: a gap column of the wrong count or holding a non-number breaks its block",
+         gaps == [["block 0: gap"], ["block 0: gap"]], str(gaps)),
+        ("debug ingest: a trace key spelled like an entity id fails trace-keys",
+         "trace-keys" in keyed.fails and "trace-keys" not in clean.fails, ",".join(keyed.fails)),
+        ("debug ingest: an unknown schema, an empty trace, a manifest whose minutes disagree, "
+         "a claimed arbiter column that is missing and a lifecycle row without its event "
+         "each fail their own check",
+         arms == {"schema": ["schema"], "empty": ["trace-present", "trace-manifest"],
+                  "manifest": ["trace-manifest"], "claimed": ["trace-arbiter"],
+                  "lifecycle": ["lifecycle-rows"]}, str(arms)),
+        ("debug ingest: a present arbiter column passes trace-arbiter; an absent one leaves it "
+         "unfinished",
+         "trace-arbiter" in arbiter.passed and "trace-arbiter" in clean.unfinished,
+         f"{arbiter.passed} {clean.unfinished}"),
+        ("debug ingest: a column opening on an empty cell decodes a gap until its first value",
+         lead == [None, None, "7"], str(lead)),
+        ("debug ingest: the CLI ingests a clean bundle and exits 0", rc == 0, str(rc)),
+        *_sweep_gate_checks(clean),
+    ]
+
+
+#: A planted sweep: the draw follows the level at ``SWEEP_GAIN``; one level kept two
+#: steady minutes of a warm-up transient, one a single minute, and one none.
+SWEEP_GAIN = 1.0
+
+
+def planted_sweep() -> dict:
+    levels = [{"fraction": None, "level_kw": kw, "held_c": 30.0 + 5.0 * kw,
+               "steady_minutes": 40, "drawn_mean_kw": SWEEP_GAIN * kw, "inlet_mean_c": 30.0}
+              for kw in (1.5, 2.0, 2.5, 3.0)]
+    levels.insert(0, {**levels[0], "level_kw": 1.0, "steady_minutes": 2, "drawn_mean_kw": 2.2})
+    levels.insert(0, {**levels[0], "level_kw": 0.75, "steady_minutes": 1, "drawn_mean_kw": 3.0})
+    levels.insert(0, {**levels[0], "level_kw": 0.5, "steady_minutes": 0, "drawn_mean_kw": None})
+    return {"started_s": 0.0, "metered_kwh": 1.0, "levels": levels}
+
+
+def _sweep_gate_checks(clean: Results) -> list[tuple[str, bool, str]]:
+    levels = sweep_levels(planted_sweep())
+    weighed = sweep_fit(levels["kept"])
+    by_presence = sweep_fit([(kw, drawn, 1.0) for kw, drawn, _minutes in levels["kept"]])
+    base = _mini_bundle()
+
+    def staged(record: object) -> Results:
+        return _quiet_ingest({**copy.deepcopy(base), "diagnostics": {
+            **base["diagnostics"], "draw_range": {"last_sweep": record}}})
+
+    held, bad = staged(planted_sweep()), staged({"levels": [3]})
+    return [
+        ("debug ingest: a sweep level with no steady minutes, or fewer than a steady run's, is "
+         "collapsed, never a point, and the kept levels carry their minutes as weights",
+         levels["collapsed"] == [0.5, 0.75] and [w for _x, _y, w in levels["kept"]] == [2.0] + [40.0] * 4,
+         str(levels)),
+        ("debug ingest: the sweep's fit weighs a level by its steady minutes; weighed by "
+         "presence (the null) the two-minute level moves the gain further from the planted one",
+         weighed is not None and by_presence is not None
+         and abs(weighed[0] - SWEEP_GAIN) < 0.1 < abs(by_presence[0] - SWEEP_GAIN)
+         and sweep_fit(levels["kept"][:1]) is None and sweep_fit([]) is None,
+         f"weighed={weighed} by_presence={by_presence}"),
+        ("debug ingest: levels with no weight between them give no fit, and weights summing "
+         "to one give the line through them",
+         sweep_fit([(1.0, 1.0, 0.0), (2.0, 2.0, 0.0)]) is None
+         and sweep_fit([(1.0, 3.0, 0.5), (2.0, 5.0, 0.5)]) == (2.0, 1.0),
+         str(sweep_fit([(1.0, 3.0, 0.5), (2.0, 5.0, 0.5)]))),
+        ("debug ingest: a lifecycle row holding exactly its instant and its event passes",
+         "lifecycle-rows" in _quiet_ingest({**copy.deepcopy(base), "lifecycle": [
+             {"t": "2026-01-15T12:00:00+00:00", "event": "start"}]}).passed, ""),
+        ("debug ingest: a download with a sweep on record passes sweep-levels, one without "
+         "leaves it unfinished, and a record that is not a sweep's fails it",
+         "sweep-levels" in held.passed and "sweep-levels" in clean.unfinished
+         and "sweep-levels" in bad.fails and sweep_levels("x") is None,
+         f"{held.passed} {clean.unfinished} {bad.fails}"),
     ]
 
 
@@ -294,7 +576,9 @@ def main(argv: list[str] | None = None) -> int:
     args = parser.parse_args(argv)
     results = ingest(load_bundle(args.bundle), corrupt=args.corrupt)
     ok = not results.fails
-    print(f"RESULT stages_ok={12 - len(results.fails)}/12 unit=count")
+    ran = len(results.passed) + len(results.fails)
+    print(f"RESULT stages_ok={len(results.passed)}/{ran} unit=count")
+    print(f"RESULT unfinished={len(results.unfinished)} unit=count")
     print(f"RESULT smoke_verdict={'pass' if ok else 'fail'} unit=verdict")
     return 0 if ok else 1
 
diff --git a/tools/replay/debug_replay.py b/tools/replay/debug_replay.py
index d423a7740b..1ad7a8ea14 100644
--- a/tools/replay/debug_replay.py
+++ b/tools/replay/debug_replay.py
@@ -10,6 +10,15 @@ loads so the tick starts from learned state. It does not edit
 
     PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B.json
     PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --fixture F.json --start ISO --end ISO
+    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B.json --trace --start ISO --end ISO
+
+``--trace`` replays from the minute trace (R10-DRAW-MAP-EVIDENCE part F): each
+column is mapped back to its entity through the replay half's own entry, the
+way ``debugger.trace_columns`` keyed it, and its minute values replace that
+entity's rows; every other entity keeps the replay half's rows. Attributes are
+the replay half's, in force at the minute (its first, before it begins), so a
+price forecast outside the replay half is not the one the install had. The
+document says which entities were rebuilt (``downsampled``).
 """
 from __future__ import annotations
 
@@ -20,7 +29,7 @@ import json
 import os
 import sys
 import tempfile
-from datetime import datetime, timedelta
+from datetime import datetime, timedelta, timezone
 from pathlib import Path
 
 for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
@@ -103,13 +112,16 @@ def _carry_attrs(rows: list) -> list:
 
 def trim_replay(replay_doc: dict, start: datetime, end: datetime,
                 pad: timedelta = timedelta(hours=6)) -> dict:
-    """A windowed copy of an ``hpo-replay/1`` document (the smoke's tail-day)."""
+    """A windowed copy of an ``hpo-replay/1`` document (the smoke's tail-day): each
+    entity's row in force at the padded start, then every row after it. A trace
+    writes a row only on a change, so a value held all day has none inside the pad."""
     out = copy.deepcopy(replay_doc)
     out["window"] = {"start": start.isoformat(), "end": end.isoformat()}
     keep_from = start - pad
     for entity_id, rows in list((out.get("states") or {}).items()):
         filled = _carry_attrs(rows)
-        keep = [r for r in filled if datetime.fromisoformat(r[0]) >= keep_from]
+        before = [r for r in filled if datetime.fromisoformat(r[0]) < keep_from]
+        keep = before[-1:] + [r for r in filled if datetime.fromisoformat(r[0]) >= keep_from]
         if keep:
             out["states"][entity_id] = keep
         else:
@@ -117,6 +129,52 @@ def trim_replay(replay_doc: dict, start: datetime, end: datetime,
     return out
 
 
+def _attrs_in_force(rows: list, minutes: list[datetime]) -> list:
+    """The attributes in force at each of ``minutes`` (ascending) in carried rows; the
+    first row's before them."""
+    stamps = [datetime.fromisoformat(row[0]) for row in rows]
+    out, index, found = [], 0, rows[0][2] if rows else None
+    for minute in minutes:
+        while index < len(rows) and stamps[index] <= minute:
+            found, index = rows[index][2], index + 1
+        out.append(found)
+    return out
+
+
+def trace_document(bundle: dict) -> dict:
+    """The replay half's document with each traced input rebuilt from the trace."""
+    from heatpump_optimizer import debugger
+    skeleton = bundle.get("replay")
+    if not isinstance(skeleton, dict) or not isinstance(skeleton.get("entry"), dict):
+        raise SystemExit("REFUSED: no replay half to map the trace's columns through; "
+                         "its entry is the only key from a column to its entity")
+    entry = skeleton["entry"]
+    columns = debugger.trace_columns({**(entry.get("data") or {}), **(entry.get("options") or {})})
+    decoded = debug_ingest.decode_trace(bundle.get("trace") or [])
+    if not decoded["minutes"]:
+        raise SystemExit("REFUSED: the bundle carries no trace minute")
+    doc = copy.deepcopy(skeleton)
+    traced = []
+    for key, entity_id in sorted(columns.items()):
+        series = decoded["cols"].get(key)
+        if series is None or all(value is None for value in series):
+            continue
+        attrs = _attrs_in_force(_carry_attrs(skeleton.get("states", {}).get(entity_id, [])),
+                                decoded["minutes"])
+        rows, previous = [], None
+        for minute, value, held in zip(decoded["minutes"], series, attrs):
+            if value is not None and value != previous:
+                rows.append([minute.isoformat(), value, held, None])
+                previous = value
+        doc.setdefault("states", {})[entity_id] = rows
+        traced.append(entity_id)
+    first, last = decoded["minutes"][0], decoded["minutes"][-1] + timedelta(minutes=1)
+    doc["window"] = {"start": first.isoformat(), "end": last.isoformat()}
+    doc["downsampled"] = {"source": "trace", "entities": traced,
+                          "redacted_cells": sum(decoded["redacted"].values())}
+    return doc
+
+
 def run_seeded(replay_doc: dict, stores: dict | None = None,
                step_minutes: int | None = None) -> dict:
     import replay as replay_mod
@@ -166,7 +224,54 @@ def gate_checks() -> list[tuple[str, bool, str]]:
                     if r[2] and r[2].get("raw_today"))
     stub._DISK.clear()
     stub._DISK.update(before)
+    import dbg_bundle_gen
+    traced = trace_document({"replay": replay, "trace": dbg_bundle_gen.trace_blocks(replay)})
+    refusals = []
+    for bad in ({}, {"replay": replay, "trace": []}):
+        try:
+            trace_document(bad)
+        except SystemExit as err:
+            refusals.append(str(err).split(":")[0])
+    # The window's edge: rows two hours and one hour before the padded start, one on
+    # it and one after it. The newest row before the edge is the one in force there.
+    edge = start - timedelta(hours=6)
+    stamps = [(edge + timedelta(hours=h)).isoformat() for h in (-2, -1, 0, 1)]
+    kept = trim_replay({"window": replay["window"], "states": {"sensor.x": [
+        [stamp, str(i), None, None] for i, stamp in enumerate(stamps)]}},
+        start, start + timedelta(hours=2))["states"]["sensor.x"]
+    in_force = _attrs_in_force(
+        [[stamps[1], "a", {"k": 1}, "r1"], [stamps[3], "b", {"k": 2}, "r2"]],
+        [datetime.fromisoformat(stamp) for stamp in stamps])
+    # The rebuilt rows: one per change of the traced value, and an input the trace
+    # holds no column for keeps the replay half's own rows.
+    indoor = replay["entry"]["data"]["indoor_temp_entity"]
+    blocks = dbg_bundle_gen.trace_blocks(replay)
+    series = debug_ingest.decode_trace(blocks)["cols"]["indoor_temp_entity"]
+    changes = [v for i, v in enumerate(series) if v is not None and (i == 0 or v != series[i - 1])]
+    untraced = trace_document({"replay": replay, "trace": [
+        {**b, "cols": {k: v for k, v in b["cols"].items() if k != "indoor_temp_entity"}}
+        for b in blocks]})
     return [
+        ("debug replay: trim_replay keeps the one row in force at the padded start, the row "
+         "on it once and every row after it",
+         [row[1] for row in kept] == ["1", "2", "3"], str(kept)),
+        ("debug replay: the attributes in force at a minute are the newest row's at or before "
+         "it, and the first row's before any",
+         in_force == [{"k": 1}, {"k": 1}, {"k": 1}, {"k": 2}], str(in_force)),
+        ("debug replay: a traced input's rows are its trace's changes, in order; an input "
+         "with no trace column keeps the replay half's rows and is not named as rebuilt",
+         [row[1] for row in traced["states"][indoor]] == changes and len(changes) > 1
+         and untraced["states"][indoor] == replay["states"][indoor]
+         and indoor not in untraced["downsampled"]["entities"],
+         f"{len(traced['states'][indoor])} rows against {len(changes)} changes"),
+        ("debug replay: a trace document spans the trace's minutes and names the entities it "
+         "rebuilt; no replay half or no trace minute is refused",
+         traced["window"] == {"start": datetime.fromisoformat(replay["window"]["start"]).astimezone(
+             timezone.utc).isoformat(), "end": datetime.fromisoformat(replay["window"]["end"]).astimezone(
+             timezone.utc).isoformat()}
+         and replay["entry"]["data"]["indoor_temp_entity"] in traced["downsampled"]["entities"]
+         and refusals == ["REFUSED", "REFUSED"],
+         f"{traced['window']} {traced['downsampled']} {refusals}"),
         ("debug replay: store keys remap onto FakeEntry's test_entry",
          dest_acc in written and dest_en in written and "not_a_store" not in written,
          f"written={written}"),
@@ -192,11 +297,13 @@ def main(argv: list[str] | None = None) -> int:
     parser.add_argument("--offender", action="store_true",
                         help="trim around the synthetic-week agreement instant")
     parser.add_argument("--step-minutes", type=int)
+    parser.add_argument("--trace", action="store_true",
+                        help="replay the bundle's minute trace, not its replay half")
     args = parser.parse_args(argv)
     stores: dict = {}
     if args.bundle:
         bundle = debug_ingest.load_bundle(args.bundle)
-        replay_doc = bundle.get("replay") or {}
+        replay_doc = trace_document(bundle) if args.trace else bundle.get("replay") or {}
         stores = bundle.get("stores") or {}
     elif args.fixture:
         replay_doc = json.loads(args.fixture.read_text())

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
